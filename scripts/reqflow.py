#!/usr/bin/env python3
from __future__ import annotations

import argparse
import datetime as dt
import fcntl
import os
from contextlib import contextmanager
from pathlib import Path
import re
import subprocess
import sys
import tempfile

REQ_ID_RE = re.compile(r"REQ-\d{3,}")
TABLE_ROW_RE = re.compile(r"^\|\s*(REQ-\d{3,})\s*\|")
DETAIL_RE = re.compile(r"^#{3,4}\s+(REQ-\d{3,})\b", re.MULTILINE)
ALLOWED_STATUSES = {
    "待梳理", "已确认", "进行中", "开发完成", "待外部验收", "已完成", "已暂缓", "已取消"
}
HISTORICAL_ACTIVE_STATUSES = {"已取消", "已暂缓"}
PENDING_MARKERS = {
    "已取消": "## 已取消需求详情",
    "已暂缓": "## 已暂缓需求详情",
}


class ReqflowError(Exception):
    pass


def find_root() -> Path:
    current = Path.cwd().resolve()
    for candidate in (current, *current.parents):
        if (candidate / ".reqflow.yml").is_file():
            return candidate
    raise ReqflowError("当前目录及上级目录未找到 .reqflow.yml")


def primary_worktree_root(root: Path) -> Path:
    try:
        top_result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=root,
            text=True,
            capture_output=True,
        )
        if top_result.returncode != 0 or Path(top_result.stdout.strip()).resolve() != root.resolve():
            return root.resolve()
        common_result = subprocess.run(
            ["git", "rev-parse", "--git-common-dir"],
            cwd=root,
            text=True,
            capture_output=True,
        )
    except FileNotFoundError:
        return root.resolve()
    if common_result.returncode != 0:
        return root.resolve()
    common = Path(common_result.stdout.strip())
    if not common.is_absolute():
        common = (root / common).resolve()
    if common.name == ".git":
        return common.parent.resolve()
    return root.resolve()


def load_config(root: Path):
    values = {}
    worktrees = {}
    in_worktrees = False
    for raw in (root / ".reqflow.yml").read_text(encoding="utf-8").splitlines():
        if raw.strip() == "worktrees:":
            in_worktrees = True
            continue
        if in_worktrees:
            match = re.match(r"^    ([\w-]+):\s*(.+?)\s*$", raw)
            if match:
                worktrees[match.group(1)] = match.group(2)
                continue
            if raw.strip() and not raw.startswith("    "):
                in_worktrees = False
        match = re.match(r"^  (active|completed|pending_cancelled|coordinator):\s*(.+?)\s*$", raw)
        if match:
            values[match.group(1)] = match.group(2)
    missing = {"active", "completed", "pending_cancelled", "coordinator"} - values.keys()
    if missing or values.get("coordinator") not in worktrees:
        raise ReqflowError(".reqflow.yml 缺少需求池路径或协调 worktree 配置")
    coordinator_root = (primary_worktree_root(root) / worktrees[values["coordinator"]]).resolve()
    return (
        (root / values["active"]).resolve(),
        (root / values["completed"]).resolve(),
        (root / values["pending_cancelled"]).resolve(),
        coordinator_root,
    )


def require_coordinator(root: Path, coordinator_root: Path) -> None:
    if root.resolve() != coordinator_root or Path.cwd().resolve() != coordinator_root:
        raise ReqflowError(f"只有协调 worktree 根目录可以写需求池：{coordinator_root}")


def parse_row(line: str, path: Path, line_no: int):
    cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
    if len(cells) != 5 or not REQ_ID_RE.fullmatch(cells[0]):
        raise ReqflowError(f"{path}:{line_no} 总表行格式错误")
    return cells


def table_entries(text: str, path: Path):
    entries = []
    for line_no, line in enumerate(text.splitlines(), 1):
        if TABLE_ROW_RE.match(line):
            cells = parse_row(line, path, line_no)
            entries.append({"id": cells[0], "cells": cells, "line": line_no})
    return entries


def detail_entries(text: str):
    return [(match.group(1), match.start()) for match in DETAIL_RE.finditer(text)]


def section_text(text: str, start_marker: str, end_marker: str) -> str:
    start = text.index(start_marker) + len(start_marker)
    end = text.index(end_marker, start)
    return text[start:end]


def validate_documents(
    active_text: str,
    completed_text: str,
    active_path: Path,
    completed_path: Path,
    pending_text: str | None = None,
    pending_path: Path | None = None,
):
    errors = []
    for marker, text, path in (
        ("## 未完成需求总表", active_text, active_path),
        ("## 需求详情", active_text, active_path),
        ("## 已完成需求总表", completed_text, completed_path),
        ("## 实施与验收记录", completed_text, completed_path),
    ):
        if text.count(marker) != 1:
            errors.append(f"{path} 必需章节标记缺失或重复：{marker}")
    pending_markers_valid = True
    pending_order_valid = False
    if pending_text is not None:
        for marker in PENDING_MARKERS.values():
            if pending_text.count(marker) != 1:
                errors.append(f"{pending_path} 必需章节标记缺失或重复：{marker}")
                pending_markers_valid = False
        for marker in ("## 已取消需求总表", "## 已暂缓需求总表"):
            if pending_text.count(marker) != 1:
                errors.append(f"{pending_path} 必需章节标记缺失或重复：{marker}")
                pending_markers_valid = False
        if pending_markers_valid:
            pending_order_valid = all(
                pending_text.index(table_marker) < pending_text.index(detail_marker)
                for table_marker, detail_marker in (
                    ("## 已取消需求总表", "## 已取消需求详情"),
                    ("## 已暂缓需求总表", "## 已暂缓需求详情"),
                )
            )
            if not pending_order_valid:
                errors.append(f"{pending_path} 章节顺序错误：总表必须位于对应详情之前")
    active_rows = table_entries(active_text, active_path)
    completed_rows = table_entries(completed_text, completed_path)
    pending_rows = table_entries(pending_text, pending_path) if pending_text is not None else []
    rows_by_id = {}
    for source, rows in (("未完成", active_rows), ("已完成", completed_rows), ("取消与暂缓", pending_rows)):
        for row in rows:
            rows_by_id.setdefault(row["id"], []).append((source, row))
    for req_id, occurrences in sorted(rows_by_id.items()):
        if len(occurrences) > 1:
            locations = "、".join(f"{source}第{row['line']}行" for source, row in occurrences)
            errors.append(f"总表编号重复：{req_id}（{locations}）")
    active_details = detail_entries(active_text)
    completed_details = detail_entries(completed_text)
    pending_details = detail_entries(pending_text) if pending_text is not None else []
    for source, details in (("未完成", active_details), ("已完成", completed_details), ("取消与暂缓", pending_details)):
        seen = set()
        for req_id, _ in details:
            if req_id in seen:
                errors.append(f"{source}文档详情标题重复：{req_id}")
            seen.add(req_id)
    active_ids = {row["id"] for row in active_rows}
    completed_ids = {row["id"] for row in completed_rows}
    pending_ids = {row["id"] for row in pending_rows}
    all_ids = active_ids | completed_ids | pending_ids
    for req_id, _ in active_details + completed_details + pending_details:
        if req_id not in all_ids:
            errors.append(f"详情缺少总表条目：{req_id}")
    active_status = {row["id"]: row["cells"][3] for row in active_rows}
    pending_status = {row["id"]: row["cells"][3] for row in pending_rows}
    for row in active_rows:
        if row["cells"][3] in PENDING_MARKERS:
            errors.append(f"主需求池包含应独立整理的需求：{row['id']}（{row['cells'][3]}）")
    for row in completed_rows:
        if row["cells"][3] != "已完成":
            errors.append(f"已完成需求池状态错误：{row['id']}（{row['cells'][3]}）")
    if pending_text is not None and pending_markers_valid and pending_order_valid:
        for status, table_marker, detail_marker in (
            ("已取消", "## 已取消需求总表", "## 已取消需求详情"),
            ("已暂缓", "## 已暂缓需求总表", "## 已暂缓需求详情"),
        ):
            rows = table_entries(section_text(pending_text, table_marker, detail_marker), pending_path)
            for row in rows:
                if row["cells"][3] != status:
                    errors.append(f"{pending_path} 表格状态归属错误：{row['id']}（{row['cells'][3]}）")
        section_headings = sorted(
            (pending_text.index(marker), expected)
            for marker, expected in (
                ("## 已取消需求总表", None),
                ("## 已取消需求详情", "已取消"),
                ("## 已暂缓需求总表", None),
                ("## 已暂缓需求详情", "已暂缓"),
            )
        )
        for req_id, position in pending_details:
            expected_status = None
            for heading_position, status in section_headings:
                if heading_position < position:
                    expected_status = status
            if expected_status is None or pending_status.get(req_id) != expected_status:
                errors.append(f"{pending_path} 详情章节归属错误：{req_id}")
    for req_id, _ in active_details:
        if req_id in completed_ids:
            errors.append(f"已完成详情滞留在未完成文档：{req_id}")
        elif req_id not in active_ids:
            errors.append(f"主需求池详情与总表归属不一致：{req_id}")
    for req_id, _ in pending_details:
        if req_id not in pending_ids:
            errors.append(f"取消与暂缓详情与总表归属不一致：{req_id}")
        elif req_id in completed_ids and pending_status.get(req_id) == "待梳理":
            errors.append(f"待梳理详情与已完成总表冲突：{req_id}")
    for req_id, _ in completed_details:
        if req_id in active_ids and active_status[req_id] not in HISTORICAL_ACTIVE_STATUSES:
            errors.append(f"未完成需求在完成文档存在冲突详情：{req_id}")
    max_number = max((int(req_id[4:]) for req_id in all_ids), default=0)
    return errors, max_number


def ensure_valid(active_text: str, completed_text: str, active_path: Path, completed_path: Path,
                 pending_text: str | None = None, pending_path: Path | None = None) -> None:
    errors, _ = validate_documents(active_text, completed_text, active_path, completed_path,
                                   pending_text, pending_path)
    if errors:
        raise ReqflowError("需求池结构校验失败：\n" + "\n".join(f"- {error}" for error in errors))


def validate_cell(value: str, name: str) -> str:
    value = value.strip()
    if not value or "\n" in value or "\r" in value or "|" in value:
        raise ReqflowError(f"{name}不能为空、换行或包含 |")
    return value


def validate_date(value: str) -> str:
    try:
        dt.date.fromisoformat(value)
    except ValueError as error:
        raise ReqflowError(f"日期必须为 YYYY-MM-DD：{value}") from error
    return value


def insert_before(text: str, marker: str, content: str) -> str:
    if text.count(marker) != 1:
        raise ReqflowError(f"无法定位章节：{marker}")
    index = text.index(marker)
    return text[:index].rstrip() + "\n\n" + content.strip() + "\n\n" + text[index:].lstrip("\n")


def insert_detail(text: str, marker: str, req_id: str, detail: str) -> str:
    detail = detail.replace("{{REQ_ID}}", req_id).strip()
    if not detail:
        return text
    if not re.search(r"^#{3,4}\s+", detail, re.MULTILINE):
        detail = f"### {req_id} 需求记录\n\n{detail}"
    if req_id not in detail:
        raise ReqflowError(f"详情内容与 {req_id} 不一致")
    section_start = text.index(marker) + len(marker)
    remaining = text[section_start:]
    boundaries = []
    for pattern in (r"^###\s+REQ-\d{3,}\b", r"^##\s+"):
        match = re.search(pattern, remaining, re.MULTILINE)
        if match:
            boundaries.append(match.start())
    index = section_start + min(boundaries) if boundaries else len(text)
    return text[:index].rstrip() + "\n\n" + detail + "\n\n" + text[index:].lstrip("\n")


def remove_table_row(text: str, req_id: str):
    lines = text.splitlines()
    indexes = [index for index, line in enumerate(lines) if TABLE_ROW_RE.match(line) and line.strip().strip("|").split("|")[0].strip() == req_id]
    if len(indexes) != 1:
        raise ReqflowError(f"总表条目不存在或重复：{req_id}")
    index = indexes[0]
    row = parse_row(lines[index], Path("需求池"), index + 1)
    del lines[index]
    return "\n".join(lines).strip() + "\n", row


def take_detail(text: str, req_id: str):
    matches = [match for match in DETAIL_RE.finditer(text) if match.group(1) == req_id]
    if not matches:
        return text, ""
    if len(matches) > 1:
        raise ReqflowError(f"需求详情重复：{req_id}")
    start = matches[0].start()
    remaining = text[matches[0].end():]
    next_heading = re.search(r"^##\s+|^#{3,4}\s+REQ-\d{3,}\b", remaining, re.MULTILINE)
    end = matches[0].end() + next_heading.start() if next_heading else len(text)
    detail = text[start:end].strip()
    updated = (text[:start].rstrip() + "\n\n" + text[end:].lstrip("\n")).rstrip() + "\n"
    return updated, detail


def remove_requirement(text: str, req_id: str):
    updated, row = remove_table_row(text, req_id)
    updated, detail = take_detail(updated, req_id)
    return updated, row, detail


def add_requirement(text: str, marker: str, row: list[str], detail: str) -> str:
    req_id = row[0]
    updated = insert_before(text, marker, "| " + " | ".join(row) + " |")
    if detail:
        updated = insert_detail(updated, marker, req_id, detail)
    return updated


def temporary_write(path: Path, content: bytes) -> str:
    descriptor, name = tempfile.mkstemp(prefix=f".{path.name}.reqflow-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(name, path.stat().st_mode)
    except Exception:
        try:
            os.unlink(name)
        except FileNotFoundError:
            pass
        raise
    return name


def write_documents(active_path: Path, active_text: str, completed_path: Path, completed_text: str,
                    pending_path: Path | None = None, pending_text: str | None = None) -> None:
    contents = {
        active_path: active_text.encode("utf-8"),
        completed_path: completed_text.encode("utf-8"),
    }
    if pending_path is not None:
        contents[pending_path] = pending_text.encode("utf-8")
    originals = {path: path.read_bytes() for path in contents}
    temporary = {}
    replaced = []
    try:
        for path, content in contents.items():
            temporary[path] = temporary_write(path, content)
        for path in contents:
            os.replace(temporary[path], path)
            replaced.append(path)
    except Exception:
        for path in reversed(replaced):
            restore = temporary_write(path, originals[path])
            os.replace(restore, path)
        raise
    finally:
        for name in temporary.values():
            try:
                os.unlink(name)
            except FileNotFoundError:
                pass


def read_detail_file(value: str | None, required: bool = False) -> str:
    if not value:
        if required:
            raise ReqflowError("归档必须提供非空完成详情文件")
        return ""
    path = Path(value)
    if not path.is_file():
        raise ReqflowError(f"详情文件不存在：{path}")
    content = path.read_text(encoding="utf-8").strip()
    if required and not content:
        raise ReqflowError("完成详情文件不能为空")
    return content


@contextmanager
def locked(root: Path):
    lock_path = root / "tmp" / "reqflow.lock"
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    handle = lock_path.open("a+")
    try:
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        yield handle
    finally:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        finally:
            handle.close()


def read_documents(active_path: Path, completed_path: Path, pending_path: Path):
    return (
        active_path.read_text(encoding="utf-8"),
        completed_path.read_text(encoding="utf-8"),
        pending_path.read_text(encoding="utf-8"),
    )


def command_check(active_path: Path, completed_path: Path, pending_path: Path) -> int:
    active_text, completed_text, pending_text = read_documents(active_path, completed_path, pending_path)
    errors, max_number = validate_documents(
        active_text, completed_text, active_path, completed_path, pending_text, pending_path
    )
    if errors:
        print("需求池结构校验失败：")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"需求池结构正常，最大编号：REQ-{max_number:03d}")
    return 0


def command_register(root: Path, active_path: Path, completed_path: Path, pending_path: Path,
                     coordinator_root: Path, args) -> int:
    require_coordinator(root, coordinator_root)
    summary = validate_cell(args.summary, "需求摘要")
    status = validate_cell(args.status, "状态")
    if status not in ALLOWED_STATUSES or status == "已完成":
        raise ReqflowError(f"新需求状态无效：{status}")
    date = validate_date(args.date)
    attachments = "，".join(validate_cell(item, "附件") for item in (args.attachment or ["—"]))
    detail = read_detail_file(args.detail_file)
    with locked(root):
        active_text, completed_text, pending_text = read_documents(active_path, completed_path, pending_path)
        ensure_valid(active_text, completed_text, active_path, completed_path, pending_text, pending_path)
        _, max_number = validate_documents(
            active_text, completed_text, active_path, completed_path, pending_text, pending_path
        )
        req_id = f"REQ-{max_number + 1:03d}"
        row = [req_id, date, summary, status, attachments]
        if status in PENDING_MARKERS:
            new_pending = add_requirement(pending_text, PENDING_MARKERS[status], row, detail)
            new_active = active_text
        else:
            new_active = add_requirement(active_text, "## 需求详情", row, detail)
            new_pending = pending_text
        ensure_valid(new_active, completed_text, active_path, completed_path, new_pending, pending_path)
        write_documents(active_path, new_active, completed_path, completed_text, pending_path, new_pending)
    print(req_id)
    return 0


def command_update_status(root: Path, active_path: Path, completed_path: Path, pending_path: Path,
                          coordinator_root: Path, args) -> int:
    require_coordinator(root, coordinator_root)
    req_id = args.req_id
    if not REQ_ID_RE.fullmatch(req_id):
        raise ReqflowError(f"需求编号格式错误：{req_id}")
    status = validate_cell(args.status, "状态")
    if status not in ALLOWED_STATUSES or status == "已完成":
        raise ReqflowError("状态迁移不能跳过验收直接完成，请使用 complete 命令")
    summary = validate_cell(args.summary, "需求摘要") if args.summary else None
    attachments = None
    if args.attachment:
        attachments = "，".join(validate_cell(item, "附件") for item in args.attachment)
    detail_override = read_detail_file(args.detail_file, required=True) if args.detail_file else None
    with locked(root):
        active_text, completed_text, pending_text = read_documents(active_path, completed_path, pending_path)
        migration_errors, _ = validate_documents(
            active_text, completed_text, active_path, completed_path, pending_text, pending_path
        )
        migration_errors = [error for error in migration_errors
                            if not error.startswith("主需求池包含应独立整理的需求：")
                            and "详情章节归属错误：" not in error
                            and "表格状态归属错误：" not in error]
        if migration_errors:
            raise ReqflowError("需求池结构校验失败：\n" + "\n".join(
                f"- {error}" for error in migration_errors
            ))
        sources = []
        for source, text in (("active", active_text), ("pending", pending_text)):
            matches = [row for row in table_entries(text, active_path if source == "active" else pending_path)
                       if row["id"] == req_id]
            if matches:
                sources.append((source, text))
        if len(sources) != 1:
            raise ReqflowError(f"待迁移需求不存在或重复：{req_id}")
        source, source_text = sources[0]
        updated_source, row, detail = remove_requirement(source_text, req_id)
        if detail_override is not None:
            detail = detail_override
        row[2] = summary or row[2]
        row[3] = status
        row[4] = attachments or row[4]
        new_active = updated_source if source == "active" else active_text
        new_pending = updated_source if source == "pending" else pending_text
        if status in PENDING_MARKERS:
            new_pending = add_requirement(new_pending, PENDING_MARKERS[status], row, detail)
        else:
            new_active = add_requirement(new_active, "## 需求详情", row, detail)
        migration_errors, _ = validate_documents(
            new_active, completed_text, active_path, completed_path, new_pending, pending_path
        )
        migration_errors = [error for error in migration_errors
                            if not error.startswith("主需求池包含应独立整理的需求：")
                            and "详情章节归属错误：" not in error
                            and "表格状态归属错误：" not in error]
        if migration_errors:
            raise ReqflowError("需求池结构校验失败：\n" + "\n".join(
                f"- {error}" for error in migration_errors
            ))
        write_documents(active_path, new_active, completed_path, completed_text, pending_path, new_pending)
    print(f"{req_id} 已更新为 {status}")
    return 0


def completion_detail_with_date(detail: str, completed_date: str) -> str:
    if "完成日期" in detail:
        return detail
    heading = re.search(r"^#{3,4}\s+.*$", detail, re.MULTILINE)
    if heading:
        return detail[:heading.end()] + f"\n\n- 完成日期：{completed_date}" + detail[heading.end():]
    return f"- 完成日期：{completed_date}\n\n{detail}"


def command_complete(root: Path, active_path: Path, completed_path: Path, pending_path: Path,
                     coordinator_root: Path, args) -> int:
    require_coordinator(root, coordinator_root)
    req_id = args.req_id
    if not REQ_ID_RE.fullmatch(req_id):
        raise ReqflowError(f"需求编号格式错误：{req_id}")
    detail = read_detail_file(args.detail_file, required=True)
    completed_date = validate_date(args.completed_date)
    detail = completion_detail_with_date(detail, completed_date)
    summary = validate_cell(args.summary, "完成摘要") if args.summary else None
    attachments = None
    if args.attachment:
        attachments = "，".join(validate_cell(item, "附件") for item in args.attachment)
    with locked(root):
        active_text, completed_text, pending_text = read_documents(active_path, completed_path, pending_path)
        ensure_valid(active_text, completed_text, active_path, completed_path, pending_text, pending_path)
        sources = []
        for source, text in (("active", active_text), ("pending", pending_text)):
            matches = [row for row in table_entries(text, active_path if source == "active" else pending_path)
                       if row["id"] == req_id]
            if matches:
                sources.append((source, text, matches[0]["cells"][3]))
        if len(sources) != 1:
            raise ReqflowError(f"待归档需求不存在或重复：{req_id}")
        source, source_text, previous_status = sources[0]
        if previous_status in PENDING_MARKERS:
            raise ReqflowError("已取消或已暂缓需求不能直接归档完成，请先通过 update-status 恢复")
        updated_source, row, _ = remove_requirement(source_text, req_id)
        new_active = updated_source if source == "active" else active_text
        new_pending = updated_source if source == "pending" else pending_text
        row[2] = summary or row[2]
        row[3] = "已完成"
        row[4] = attachments or row[4]
        new_completed = add_requirement(completed_text, "## 实施与验收记录", row, detail)
        ensure_valid(new_active, new_completed, active_path, completed_path, new_pending, pending_path)
        write_documents(active_path, new_active, completed_path, new_completed, pending_path, new_pending)
    print(f"{req_id} 已归档（{completed_date}）")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="需求池编号登记、状态迁移、归档与结构校验")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("check", help="只读检查主需求池、取消与暂缓及已完成文档")
    register = subparsers.add_parser("register", help="协调 worktree 内分配编号并登记")
    register.add_argument("--summary", required=True)
    register.add_argument("--status", default="待梳理")
    register.add_argument("--date", default=dt.date.today().isoformat())
    register.add_argument("--attachment", action="append")
    register.add_argument("--detail-file")
    update = subparsers.add_parser("update-status", help="在主需求池与取消与暂缓表格间迁移需求")
    update.add_argument("req_id")
    update.add_argument("--status", required=True)
    update.add_argument("--summary")
    update.add_argument("--attachment", action="append")
    update.add_argument("--detail-file")
    complete = subparsers.add_parser("complete", help="协调 worktree 内归档需求")
    complete.add_argument("req_id")
    complete.add_argument("--detail-file", required=True)
    complete.add_argument("--summary")
    complete.add_argument("--attachment", action="append")
    complete.add_argument("--completed-date", default=dt.date.today().isoformat())
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        root = find_root()
        active_path, completed_path, pending_path, coordinator_root = load_config(root)
        if args.command == "check":
            return command_check(active_path, completed_path, pending_path)
        if args.command == "register":
            return command_register(root, active_path, completed_path, pending_path, coordinator_root, args)
        if args.command == "update-status":
            return command_update_status(root, active_path, completed_path, pending_path, coordinator_root, args)
        return command_complete(root, active_path, completed_path, pending_path, coordinator_root, args)
    except (ReqflowError, OSError) as error:
        print(f"错误：{error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())

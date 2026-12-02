import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "reqflow.py"
sys.path.insert(0, str(SCRIPT.parent))

ACTIVE = """# 未完成需求

## 未完成需求总表

| 编号 | 提出日期 | 需求摘要 | 状态 | 附件 |
|---|---|---|---|---|
| REQ-001 | 2026-01-01 | 旧需求 | 已确认 | — |

## 需求详情

复杂需求按编号在此追加，简单需求无需重复展开。

### REQ-001 旧需求

- 旧详情
"""

COMPLETED = """# 已完成需求

## 已完成需求总表

| 编号 | 提出日期 | 需求摘要 | 状态 | 附件 |
|---|---|---|---|---|

## 实施与验收记录
"""

PENDING = """# 已取消与已暂缓需求

## 已取消需求总表

| 编号 | 提出日期 | 需求摘要 | 状态 | 附件 |
|---|---|---|---|---|

## 已取消需求详情

## 已暂缓需求总表

| 编号 | 提出日期 | 需求摘要 | 状态 | 附件 |
|---|---|---|---|---|

## 已暂缓需求详情
"""

CONFIG = """version: 1
requirements:
  active: docs/requirements-pool.md
  completed: docs/requirements-pool-completed.md
  pending_cancelled: docs/requirements-pool-pending-cancelled.md
  coordinator: main
sessions:
  command: scripts/dev-session.sh
  default: main
  names: [main, s1]
  worktrees:
    main: .
    s1: ../s1
"""


class ReqflowTestCase(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)
        (self.root / "docs").mkdir()
        (self.root / "tmp").mkdir()
        self.active = self.root / "docs" / "requirements-pool.md"
        self.completed = self.root / "docs" / "requirements-pool-completed.md"
        self.pending = self.root / "docs" / "requirements-pool-pending-cancelled.md"
        self.active.write_text(ACTIVE)
        self.completed.write_text(COMPLETED)
        self.pending.write_text(PENDING)
        (self.root / ".reqflow.yml").write_text(CONFIG)

    def tearDown(self):
        self.tempdir.cleanup()

    def run_cli(self, *args, cwd=None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=cwd or self.root,
            text=True,
            capture_output=True,
            timeout=15,
        )

    def load_module(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("reqflow", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def add_suspended_requirement(self):
        self.pending.write_text(PENDING.replace(
            "## 已暂缓需求详情",
            "| REQ-002 | 2026-01-02 | 暂缓需求 | 已暂缓 | — |\n\n"
            "## 已暂缓需求详情\n\n### REQ-002 暂缓详情\n\n- 暂缓内容",
        ))

    def test_check_accepts_clean_fixture(self):
        result = self.run_cli("check")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("REQ-001", result.stdout)

    def test_check_rejects_duplicate_table_ids(self):
        self.completed.write_text(COMPLETED.replace(
            "## 实施与验收记录",
            "| REQ-001 | 2026-01-01 | 重复需求 | 已完成 | — |\n\n## 实施与验收记录",
        ))
        result = self.run_cli("check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("REQ-001", result.stdout + result.stderr)
        self.assertIn("重复", result.stdout + result.stderr)

    def test_check_rejects_orphan_detail(self):
        self.active.write_text(ACTIVE + "\n### REQ-002 孤立详情\n")
        result = self.run_cli("check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("REQ-002", result.stdout + result.stderr)

    def test_check_rejects_duplicate_detail_heading(self):
        self.active.write_text(ACTIVE + "\n### REQ-001 重复详情\n")
        result = self.run_cli("check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("REQ-001", result.stdout + result.stderr)

    def test_check_rejects_completed_detail_left_in_active(self):
        self.active.write_text(ACTIVE + "\n### REQ-002 已完成但滞留\n")
        self.completed.write_text(COMPLETED.replace(
            "## 实施与验收记录",
            "| REQ-002 | 2026-01-02 | 已完成需求 | 已完成 | — |\n\n## 实施与验收记录",
        ))
        result = self.run_cli("check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("REQ-002", result.stdout + result.stderr)

    def test_check_rejects_suspended_status_in_active(self):
        self.active.write_text(ACTIVE.replace("已确认", "已暂缓"))
        result = self.run_cli("check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("REQ-001", result.stdout + result.stderr)

    def test_check_allows_cancelled_history_in_completed(self):
        self.pending.write_text(PENDING.replace(
            "## 已取消需求详情",
            "| REQ-002 | 2026-01-02 | 取消需求 | 已取消 | — |\n\n## 已取消需求详情",
        ))
        self.completed.write_text(COMPLETED + "\n### REQ-002 取消历史\n")
        result = self.run_cli("check")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_check_allows_suspended_table_before_cancelled(self):
        reordered = """# 已取消与已暂缓需求

## 已暂缓需求总表

| REQ-002 | 2026-01-02 | 暂缓需求 | 已暂缓 | — |

## 已暂缓需求详情

### REQ-002 暂缓详情

## 已取消需求总表

| REQ-003 | 2026-01-03 | 取消需求 | 已取消 | — |

## 已取消需求详情

### REQ-003 取消详情
"""
        self.pending.write_text(reordered)
        result = self.run_cli("check")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_register_pending_stays_in_active(self):
        result = self.run_cli("register", "--summary", "新待梳理需求", "--date", "2026-11-27")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("REQ-002", self.active.read_text())
        self.assertNotIn("REQ-002", self.pending.read_text())
        self.assertEqual(self.run_cli("check").returncode, 0)

    def test_register_suspended_detail_stays_in_suspended_section(self):
        detail = self.root / "detail.md"
        detail.write_text("### {{REQ_ID}} 暂缓详情\n\n- 内容\n")
        result = self.run_cli(
            "register", "--summary", "带详情的暂缓需求", "--status", "已暂缓", "--detail-file", str(detail)
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        text = self.pending.read_text()
        self.assertGreater(text.index("### REQ-002"), text.index("## 已暂缓需求详情"))
        self.assertEqual(self.run_cli("check").returncode, 0)

    def test_check_rejects_suspended_detail_in_cancelled_section(self):
        misplaced = PENDING.replace(
            "## 已暂缓需求总表",
            "| REQ-002 | 2026-01-02 | 暂缓需求 | 已暂缓 | — |\n\n## 已暂缓需求总表",
        ).replace("## 已取消需求详情", "## 已取消需求详情\n\n### REQ-002 错误落区\n")
        self.pending.write_text(misplaced)
        result = self.run_cli("check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("REQ-002", result.stdout + result.stderr)

    def test_check_missing_pending_marker_returns_validation_error(self):
        self.pending.write_text(PENDING.replace("## 已暂缓需求详情", "## 缺失章节"))
        result = self.run_cli("check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("必需章节", result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stdout + result.stderr)

    def test_check_reversed_pending_markers_returns_validation_error(self):
        reversed_markers = PENDING.replace("## 已暂缓需求总表", "## 临时标记").replace(
            "## 已暂缓需求详情", "## 已暂缓需求总表"
        ).replace("## 临时标记", "## 已暂缓需求详情")
        self.pending.write_text(reversed_markers)
        result = self.run_cli("check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("章节顺序", result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stdout + result.stderr)

    def test_register_continues_after_three_digit_ids(self):
        self.active.write_text(ACTIVE.replace("REQ-001", "REQ-999"))
        first = self.run_cli("register", "--summary", "四位编号一", "--date", "2026-11-27")
        second = self.run_cli("register", "--summary", "四位编号二", "--date", "2026-11-27")
        self.assertEqual(first.stdout.strip(), "REQ-1000")
        self.assertEqual(second.stdout.strip(), "REQ-1001")
        self.assertEqual(self.run_cli("check").returncode, 0)

    def test_check_rejects_detail_in_different_document_from_row(self):
        row = "| REQ-001 | 2026-01-01 | 旧需求 | 已取消 | — |"
        self.active.write_text(ACTIVE.replace(
            "| REQ-001 | 2026-01-01 | 旧需求 | 已确认 | — |", ""
        ))
        self.pending.write_text(PENDING.replace(
            "## 已取消需求详情", row + "\n\n## 已取消需求详情"
        ))
        result = self.run_cli("check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("归属", result.stdout + result.stderr)

    def test_concurrent_register_assigns_unique_ids(self):
        commands = [
            ["register", "--summary", f"并发需求{letter}", "--date", "2026-11-27"]
            for letter in ("A", "B")
        ]
        processes = [
            subprocess.Popen(
                [sys.executable, str(SCRIPT), *command],
                cwd=self.root,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            for command in commands
        ]
        results = [process.communicate(timeout=15) + (process.returncode,) for process in processes]
        self.assertTrue(all(result[2] == 0 for result in results), results)
        ids = sorted(set(re.findall(r"REQ-\d{3}", self.active.read_text())))
        self.assertEqual(ids, ["REQ-001", "REQ-002", "REQ-003"])
        self.assertEqual(self.run_cli("check").returncode, 0)

    def test_register_rejects_non_coordinator_subdirectory(self):
        other = self.root / "other"
        other.mkdir()
        result = self.run_cli("register", "--summary", "越权登记", cwd=other)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("协调", result.stdout + result.stderr)
        self.assertNotIn("越权登记", self.active.read_text())
        self.assertNotIn("越权登记", self.pending.read_text())

    def test_primary_worktree_root_ignores_unrelated_parent(self):
        module = self.load_module()

        def fake_git(args, **kwargs):
            if "--show-toplevel" in args:
                return subprocess.CompletedProcess(args, 0, stdout=str(self.root.parent) + "\n")
            return subprocess.CompletedProcess(args, 0, stdout=str(self.root.parent / ".git") + "\n")

        with mock.patch.object(module.subprocess, "run", side_effect=fake_git):
            self.assertEqual(module.primary_worktree_root(self.root), self.root.resolve())

    def test_primary_worktree_root_falls_back_without_git(self):
        module = self.load_module()
        with mock.patch.object(module.subprocess, "run", side_effect=FileNotFoundError):
            self.assertEqual(module.primary_worktree_root(self.root), self.root.resolve())

    @unittest.skipIf(shutil.which("git") is None, "git is required for linked-worktree coverage")
    def test_register_rejects_linked_worktree(self):
        subprocess.run(["git", "init", "-b", "main"], cwd=self.root, check=True, capture_output=True)
        subprocess.run(["git", "add", ".reqflow.yml", "docs"], cwd=self.root, check=True)
        subprocess.run(
            ["git", "-c", "user.name=Reqflow Test", "-c", "user.email=reqflow@example.invalid",
             "commit", "-m", "fixture"],
            cwd=self.root, check=True, capture_output=True,
        )
        linked = self.root / "linked"
        subprocess.run(
            ["git", "worktree", "add", str(linked), "-b", "secondary"],
            cwd=self.root, check=True, capture_output=True,
        )
        result = self.run_cli("register", "--summary", "secondary 越权登记", cwd=linked)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("协调", result.stdout + result.stderr)
        self.assertNotIn("secondary 越权登记", self.active.read_text())

    def test_update_status_moves_suspended_to_active(self):
        self.add_suspended_requirement()
        result = self.run_cli("update-status", "REQ-002", "--status", "已确认")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("REQ-002", self.pending.read_text())
        self.assertIn("| REQ-002 | 2026-01-02 | 暂缓需求 | 已确认 | — |", self.active.read_text())
        self.assertIn("### REQ-002 暂缓详情", self.active.read_text())
        self.assertEqual(self.run_cli("check").returncode, 0)

    def test_update_status_replaces_detail_when_provided(self):
        self.add_suspended_requirement()
        detail = self.root / "updated-detail.md"
        detail.write_text("### {{REQ_ID}} 更新后的详情\n\n- 三项余额展示\n")
        result = self.run_cli(
            "update-status", "REQ-002", "--status", "已确认", "--detail-file", str(detail)
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        text = self.active.read_text()
        self.assertIn("### REQ-002 更新后的详情", text)
        self.assertIn("三项余额展示", text)
        self.assertNotIn("暂缓内容", text)
        self.assertEqual(self.run_cli("check").returncode, 0)

    def test_update_status_moves_active_to_cancelled(self):
        result = self.run_cli("update-status", "REQ-001", "--status", "已取消")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("REQ-001", self.active.read_text())
        self.assertIn("| REQ-001 | 2026-01-01 | 旧需求 | 已取消 | — |", self.pending.read_text())
        self.assertIn("### REQ-001 旧需求", self.pending.read_text())
        self.assertEqual(self.run_cli("check").returncode, 0)

    def test_update_status_allows_legacy_suspended_status_in_active(self):
        self.active.write_text(ACTIVE.replace("已确认", "已暂缓"))
        result = self.run_cli("update-status", "REQ-001", "--status", "已暂缓")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("REQ-001", self.active.read_text())
        self.assertIn("| REQ-001 | 2026-01-01 | 旧需求 | 已暂缓 | — |", self.pending.read_text())
        self.assertEqual(self.run_cli("check").returncode, 0)

    def test_update_status_allows_remaining_legacy_requirements(self):
        legacy = ACTIVE.replace("已确认", "已暂缓").replace(
            "## 需求详情",
            "| REQ-002 | 2026-01-02 | 第二个旧需求 | 已暂缓 | — |\n\n## 需求详情",
        )
        self.active.write_text(legacy)
        first = self.run_cli("update-status", "REQ-001", "--status", "已暂缓")
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        self.assertIn("REQ-001", self.pending.read_text())
        self.assertIn("REQ-002", self.active.read_text())
        self.assertNotEqual(self.run_cli("check").returncode, 0)
        second = self.run_cli("update-status", "REQ-002", "--status", "已暂缓")
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        self.assertEqual(self.run_cli("check").returncode, 0)

    def test_update_status_repairs_suspended_detail_section(self):
        misplaced = PENDING.replace(
            "## 已暂缓需求总表",
            "| REQ-002 | 2026-01-02 | 暂缓需求 | 已暂缓 | — |\n\n## 已暂缓需求总表",
        ).replace("## 已取消需求详情", "## 已取消需求详情\n\n### REQ-002 暂缓详情\n")
        self.pending.write_text(misplaced)
        result = self.run_cli("update-status", "REQ-002", "--status", "已暂缓")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        text = self.pending.read_text()
        self.assertGreater(text.index("### REQ-002"), text.index("## 已暂缓需求详情"))
        self.assertEqual(self.run_cli("check").returncode, 0)

    def test_update_status_repairs_suspended_table_section(self):
        misplaced = PENDING.replace(
            "## 已取消需求详情",
            "| REQ-002 | 2026-01-02 | 错放需求 | 待梳理 | — |\n\n## 已取消需求详情\n\n### REQ-002 错放详情\n",
        )
        self.pending.write_text(misplaced)
        result = self.run_cli("update-status", "REQ-002", "--status", "已暂缓")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        text = self.pending.read_text()
        self.assertIn("| REQ-002 | 2026-01-02 | 错放需求 | 已暂缓 | — |", text)
        self.assertGreater(text.index("### REQ-002"), text.index("## 已暂缓需求详情"))
        self.assertEqual(self.run_cli("check").returncode, 0)

    def test_update_status_rejects_completed_transition(self):
        before = self.active.read_bytes()
        result = self.run_cli("update-status", "REQ-001", "--status", "已完成")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.active.read_bytes(), before)

    def test_complete_moves_row_and_detail(self):
        detail = self.root / "completion.md"
        detail.write_text("### {{REQ_ID}} 完成记录\n\n- 验收证据\n")
        result = self.run_cli(
            "complete", "REQ-001", "--detail-file", str(detail), "--completed-date", "2026-11-27"
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        active_text = self.active.read_text()
        completed_text = self.completed.read_text()
        self.assertNotIn("| REQ-001 |", active_text)
        self.assertNotIn("### REQ-001", active_text)
        self.assertIn("| REQ-001 | 2026-01-01 | 旧需求 | 已完成 | — |", completed_text)
        self.assertIn("### REQ-001 完成记录", completed_text)
        self.assertIn("完成日期：2026-11-27", completed_text)
        self.assertIn("验收证据", completed_text)
        self.assertEqual(self.run_cli("check").returncode, 0)

    def test_complete_rejects_suspended_requirement(self):
        self.add_suspended_requirement()
        detail = self.root / "completion.md"
        detail.write_text("### {{REQ_ID}} 完成记录\n\n- 验收证据\n")
        before = self.pending.read_bytes()
        result = self.run_cli("complete", "REQ-002", "--detail-file", str(detail))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("不能直接归档", result.stdout + result.stderr)
        self.assertEqual(self.pending.read_bytes(), before)

    def test_invalid_document_does_not_change_files(self):
        self.active.write_text(ACTIVE.replace("## 需求详情", "## 缺失章节"))
        before_active = self.active.read_bytes()
        before_completed = self.completed.read_bytes()
        result = self.run_cli("register", "--summary", "不能写入")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.active.read_bytes(), before_active)
        self.assertEqual(self.completed.read_bytes(), before_completed)

    def test_second_replace_failure_restores_both_files(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("reqflow", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        before_active = self.active.read_bytes()
        before_completed = self.completed.read_bytes()
        original_replace = os.replace
        calls = {"count": 0}

        def fail_second(*args):
            calls["count"] += 1
            if calls["count"] == 2:
                raise OSError("模拟第二次替换失败")
            return original_replace(*args)

        with mock.patch("reqflow.os.replace", side_effect=fail_second):
            with self.assertRaises(OSError):
                module.write_documents(self.active, "新未完成", self.completed, "新已完成")
        self.assertEqual(self.active.read_bytes(), before_active)
        self.assertEqual(self.completed.read_bytes(), before_completed)


if __name__ == "__main__":
    unittest.main()

# Reqflow

[English](README.md)

Reqflow 是一个项目无关的 Agent Skill，用于需求驱动交付：现有能力核查、需求登记、分诊、开发协调、验证、取消/暂缓、完成和归档。它也支持使用 Git worktree、固定端口和独立数据库的并行开发 session。可选的 Python 标准库 CLI 为 Markdown 需求池提供文件锁、结构校验、原子写入和失败恢复。

Skill 本身不包含任何项目名、业务库名、凭据或厂商专用路径。采用它的项目通过 `.reqflow.yml` 和项目说明提供这些信息。

## 为什么需要它

开发完成或编译通过，不等于需求已经完成。Reqflow 把验收证据、需求文档写入权和开发环境隔离变成明确的检查步骤，尤其适合多个 AI 代理或多个开发 session 同时工作的项目。

## 适用场景

- **持续维护的需求池**：使用 Markdown 文档记录未完成和已完成需求，希望保留编号、历史、验收证据和遗留事项。
- **AI 辅助开发**：一个主会话协调多个实施代理，需要避免子代理自行改号、提前归档或夸大验证结果。
- **少量并行开发 session**：多个 worktree 同时开发，需要固定端口、独立业务库和测试库，避免互相清理数据或覆盖构建产物。
- **验收要求明确的需求**：权限、资金、文件证据、数据库迁移、共享接口等改动，需要按风险执行真实 API、UI、幂等或副作用验证。
- **轻量流程治理**：希望保留“登记 → 开发 → 验证 → 归档”的可追溯性，但暂时不需要引入完整的项目管理平台。

Reqflow 的判断依据是协作和验收复杂度，而不是代码仓库的行数。单仓库、多模块仓库以及前后端混合项目都可以使用。

## 推荐规模

以下是基于文档协调成本的使用建议，不是程序硬限制：

| 维度 | 推荐范围 | 原因 |
|---|---|---|
| 协作方式 | 个人或小型团队，一个明确的协调 session | 需求池采用单写入者，避免并发取号和覆盖文档 |
| 并行开发 | 通常 1～3 个本地 session | 便于固定分配 worktree、端口和数据库，并人工确认资源归属 |
| 需求数量 | 数十条到数百条 Markdown 记录 | 便于搜索、审查和保留历史；数量更大时文档维护成本会明显增加 |
| 验收方式 | 本机验证为主，少量明确的外部验收 | 能清楚区分开发完成、待外部验收和已完成 |
| 流程要求 | 轻量登记、状态流转和证据链接 | 不需要复杂审批、跨部门 SLA 或组织级报表 |

当并行 session 长期超过少量固定实例、多个协调者需要同时写需求池，或者需求数量增长到文档难以检索和审查时，应使用专业 Issue 系统承载需求数据；Reqflow 仍可作为本地开发和验收的检查清单。

## 不适用场景

- 一次性、无需跟踪的微小修改，引入完整登记和归档流程反而增加成本。
- 需要大量动态 session、随机端口、容器编排或自动资源调度的平台。
- 多个协调者高频并发写入，需要事务、分布式锁、细粒度权限或服务端审计的系统。
- 需要复杂审批流、跨部门协作、组织级权限、仪表盘和报表的大型团队。
- 希望 skill 自己强制执行隔离、自动运行全部测试或自动发布 GitHub 仓库的场景。Reqflow 负责流程判断和检查，实际隔离仍由项目脚本与测试守卫执行。

## 核心特点

Reqflow 的特点可以概括为：**轻量、可验证、可并行、有边界、易迁移**。

### 1. 面向完整需求闭环

它不是普通的待办清单，而是覆盖“现有能力核查 → 需求提出 → 查重登记 → 准入分诊 → 开发 → 真实验证 → 外部验收 → 完成归档”的完整过程。已经完全支持的能力直接说明入口，不重复登记；部分支持时只登记缺失能力。每个阶段都有明确的进入条件，避免代码写完就被误认为需求完成。

### 2. 以验收证据定义完成

Reqflow 明确区分开发完成、待外部验收和已完成：实现结束不代表验证完成；只剩真机或生产服务等外部事项时才进入待外部验收；所有适用的本地和外部验收通过后，才能归档为已完成。类型检查、编译成功或代理自报完成，都不能单独作为归档依据。已取消和已暂缓需求进入独立文档并保留完整历史，必须先恢复为活动状态，不能直接归档完成。

### 3. 单协调者，避免多代理破坏需求池

配置的协调 session 独占需求池写入权，统一查重、分配编号和更新状态。其他实施 session 只提交需求草稿和验证报告；写入前必须重新读取全部已配置需求文档，发现重复编号或并发冲突时停止，而不是擅自改号。启用随附 CLI 后，登记、状态迁移和归档统一经过文件锁、锁内取号、结构校验和原子替换，不能直接编辑 Markdown 绕过。

### 4. 原生考虑多 session 隔离

Reqflow 在开发开始前自动评估隔离需求，分别推荐留在当前环境、独立 worktree 并复用当前 session、或独立 worktree + session，并说明依据、收益、成本、所需资源和下一步。它将 worktree、端口和数据库视为一套绑定资源：一个 worktree 必须显式绑定一个 session，API、前端、业务库和测试库必须属于同一 session，非标准 feature worktree 不会被自动猜测归属。端口冲突只阻塞对应服务；独立测试在安全绑定后仍可继续。Skill 负责协调和检查，真正的隔离仍由项目脚本与测试守卫执行。

### 5. 对高风险操作设置授权边界

“马上处理”“自己想办法”“其他 session 无所谓”都不会被解释为充分授权。没有明确请求，Reqflow 不会创建 worktree、复制其他工作区的未提交改动、终止进程、清理数据、提交、合并、推送、发布或操作外部资源，避免 AI 代理为了赶进度扩大操作范围。

### 6. 项目无关，可渐进采用

项目差异集中在 `.reqflow.yml`，Skill 本身不绑定特定业务、框架或数据库。单 worktree 项目无需虚构 session；已有 Markdown 需求池和启动脚本的项目可以直接适配；不需要部署服务、引入数据库或安装大型依赖。项目可以只采用需求流程，也可以同时启用多 session 隔离。

### 7. 轻量，但不掩盖能力边界

Reqflow 最适合个人、小型团队和少量固定并行 session，不试图替代 Jira、Linear 等专业系统。当需要多协调者高频并发、复杂审批、组织级权限或事务保证时，应把需求数据迁移到专业 Issue 系统，而不是继续堆叠文档流程。

### 8. 可验证、可开源、可维护

仓库提供压力场景和正常路径测试记录，支持只读 `doctor`，采用标准 Agent Skills 结构和相对文档引用，并提供中英文 README 与配置示例。MIT 许可证允许自由使用、修改和分发，公开内容不包含项目专属路径或敏感配置。

一句话总结：**Reqflow 不是替团队增加一套重型管理流程，而是把 AI 参与的需求交付变得可追踪、可验收、可并行，同时保持足够轻量。**

## 仓库结构

```text
skills/reqflow/
├── SKILL.md
└── references/
    ├── workflow.md
    ├── multi-session.md
    └── cli.md
scripts/reqflow.py
templates/
├── requirements-pool.md
├── requirements-pool-completed.md
└── requirements-pool-pending-cancelled.md
examples/reqflow.yml
tests/
├── scenarios.md
└── test_reqflow.py
README.md
README.zh-CN.md
LICENSE
```

## 安装

### 安装到单个项目

在采用 Reqflow 的项目根目录执行：

```bash
mkdir -p .agents/skills
cp -R /path/to/reqflow-skill/skills/reqflow .agents/skills/

if [ ! -e .reqflow.yml ]; then
  cp /path/to/reqflow-skill/examples/reqflow.yml .reqflow.yml
fi
```

这些命令用于首次安装。升级时，应有意识地只替换已安装的 `reqflow` 技能目录，并保留项目已有的 `.reqflow.yml`。

Kimi Code 也识别 `.kimi-code/skills/`。其他兼容 Agent Skills 的运行时可使用各自文档规定的项目技能目录。

### 安装给当前用户

```bash
mkdir -p ~/.agents/skills
if [ ! -e ~/.agents/skills/reqflow ] && [ ! -L ~/.agents/skills/reqflow ]; then
  ln -s /absolute/path/to/reqflow-skill/skills/reqflow ~/.agents/skills/reqflow
fi
```

如果运行时不会自动重新加载技能目录，请重启运行时。

### 可选的需求池 CLI

对于新建的 Markdown 需求池，可以复制 CLI 和三份模板；以下命令不会覆盖已有项目文件：

```bash
mkdir -p scripts docs
if [ ! -e scripts/reqflow.py ]; then
  cp /path/to/reqflow-skill/scripts/reqflow.py scripts/
fi
for file in requirements-pool.md requirements-pool-completed.md requirements-pool-pending-cancelled.md; do
  if [ ! -e "docs/$file" ]; then
    cp "/path/to/reqflow-skill/templates/$file" docs/
  fi
done
```

CLI 通过 `fcntl` 支持 macOS/Linux，使用模板提供的中文状态名和固定章节标记。已有文档采用其他结构时，先阅读 `skills/reqflow/references/cli.md` 再做适配，不要直接对真实历史运行写命令。

## 配置

将 `examples/reqflow.yml` 复制为 `.reqflow.yml` 并按项目调整。需求文档路径相对于仓库根目录；worktree 路径也相对于仓库根目录，`.` 表示主 worktree。

```yaml
version: 1
requirements:
  active: docs/requirements-pool.md
  completed: docs/requirements-pool-completed.md
  pending_cancelled: docs/requirements-pool-pending-cancelled.md
  coordinator: main
sessions:
  command: scripts/dev-session.sh
  default: main
  names: [main, s1, s2]
  worktrees:
    main: .
    s1: ../project-s1
    s2: ../project-s2
```

配置契约：

| 字段 | 要求 |
|---|---|
| `version` | 必须为 `1`。 |
| `requirements.active`、`requirements.completed` | 写入需求时必填，路径相对于仓库根目录。 |
| `requirements.pending_cancelled` | 纯流程模式可选，使用随附 CLI 时必填；独立保存已取消、已暂缓需求及其历史。 |
| `requirements.coordinator` | 启用 `sessions` 或使用 CLI 时必填，必须指向一个已配置 session；纯流程且未启用 `sessions` 时由当前单 session 协调。 |
| `sessions.command` | 启用 sessions 时必填。Reqflow 固定调用 `<command> <session> print`，项目必须提供这个只读命令契约。 |
| `sessions.default` | 指定默认 worktree/session，但不会据此隐式绑定非标准 worktree。 |
| `sessions.names`、`sessions.worktrees` | 必须一起配置；每个 session 对应一个相对于仓库根目录的 worktree 路径。 |

session 命令由项目提供。成功打印配置并不等于已经验证隔离。不使用并行 session 的项目可以完全省略 `sessions`：当前单开发 session 无需 session 绑定或命令。此类项目仍可在确认后使用 worktree-only 代码隔离并顺序共享运行资源；只有需要独立 session 运行资源时才需要补充配置。

项目说明仍然是构建命令、测试命令、状态名称、文档格式和风险验收规则的权威来源。缺少配置时，Reqflow 会停止并报告，而不是自行猜测。启用 CLI 后，所有需求池写入都必须通过 CLI，并在每次写入后执行 `check`；不能直接编辑 Markdown 绕过锁和结构校验。实施前还要同时读取根目录与涉及模块的项目约定。

## 使用

可以通过自然语言自动触发：

- “登记这个需求。”
- “在 s1 开始开发 REQ-42。”
- “检查 REQ-42 是否满足完成条件。”
- “只运行 reqflow doctor，不修改任何内容。”

Kimi Code 也支持手动调用：

```text
/skill:reqflow doctor
/skill:reqflow check
/skill:reqflow register <需求描述>
/skill:reqflow update-status REQ-42 已暂缓
/skill:reqflow complete REQ-42
```

每次只执行用户请求的阶段及其前置检查。具体门禁见 `skills/reqflow/references/workflow.md` 和 `skills/reqflow/references/multi-session.md`。

### 环境推荐

`start` 包含只读环境评估，可能给出三种推荐：

- **当前 worktree + 当前 session**：没有明确的代码或运行资源隔离需求。
- **独立 worktree + 当前 session**：需要代码、分支或依赖隔离，但运行资源仍可顺序共享。
- **独立 worktree + 独立 session**：需要同时运行服务，或端口、数据库、运行环境、共享外部副作用存在实际隔离需求。

每次推荐都会说明观察到的事实、预期收益、配置和维护成本、所需资源及下一步。任务规模和预计耗时本身不构成隔离理由。用户明确选择环境时保留其选择，同时报告冲突和缺失资源。

## 安全边界

推荐本身不授权创建 worktree 或建立、变更 session 绑定。用户确认由已配置或明确选择的值组成的具体方案后，Reqflow 可以执行该方案中的操作。对已有配置绑定进行只读核验不需要重新绑定授权。`sessions.worktrees` 只提供 worktree 路径，没有 branch/base 字段；创建前的 branch/base 必须来自其他明确的项目说明或用户选择。

笼统的催促不等于明确授权。创建/绑定确认不延伸为复制未提交改动、停止已识别进程、修改 Git 历史、发布仓库、动态分配端口、改选数据库或操作外部资源的授权。

端口冲突只阻塞受影响的服务。session 和数据库绑定安全后，独立测试仍可继续，但测试通过不能证明被阻塞的服务或端到端流程已经验收。

## 验证

使用 `PYTHONDONTWRITEBYTECODE=1 python3 tests/test_reqflow.py -v` 运行 CLI 测试。测试在临时目录覆盖并发登记、协调 worktree 权限、状态迁移、结构校验、归档和失败恢复，不接触真实需求文档。

`tests/scenarios.md` 包含提前归档、危险 session 捷径、并发登记、证据缺失、环境推荐和创建授权等可重复压力场景，也保存了人工记录的基线与 skill 引导结果。场景文档不是自动测试套件，也不是逐字对话记录归档。

## 许可证

MIT，见 `LICENSE`。

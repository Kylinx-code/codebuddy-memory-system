# CODEBUDDY.md This file provides guidance to CodeBuddy when working with code in this repository.

## 常用命令

```bash
# 查看记忆系统状态（统计各层记忆数量和规则文件）
python3 scripts/memory_consolidator.py status

# 执行完整提炼管道：收集 daily-memories → 提取 → 过滤 → 去重 → 分类 → 写 MEMORY.md
python3 scripts/memory_consolidator.py consolidate

# 归档超过 7 天的临时记忆到 archive/ 子目录
python3 scripts/memory_consolidator.py archive

# 周审查：自动归档 + 检查 MEMORY.md 行数 + 统计各项目活跃度
python3 scripts/memory_consolidator.py review

# 部署 macOS launchd 定时任务（每日 23:00 提炼 + 每周日 22:00 审查）
bash scripts/schedule_setup.sh install

# 查看 launchd 定时任务运行状态
bash scripts/schedule_setup.sh status

# 卸载 launchd 定时任务
bash scripts/schedule_setup.sh uninstall

# 手动执行每日提炼（等同于每天 23:00 自动任务）
bash scripts/run.sh consolidate

# 手动执行每周审查（等同于每周日 22:00 自动任务）
bash scripts/run.sh review

# 查看记忆系统状态（通过 run.sh 入口）
bash scripts/run.sh status
```

本项目无测试框架、无构建步骤、无外部依赖。Python 3.9+ 标准库即可运行。

## 架构概览

### 六层记忆架构

本系统为 CodeBuddy IDE 提供跨会话的持久化记忆能力，分为六层：

| 层级 | 文件/来源 | 内容 | 更新方式 |
|------|-----------|------|----------|
| L1 | `~/.codebuddy/SOUL.md` | AI 行为准则 | 季度手动 |
| L2 | `~/.codebuddy/USER.md` | 用户画像（技能、目标、偏好） | 对话中自动 |
| L3 | `~/.codebuddy/CODEBUDDY.md` | 全局配置（环境、项目速览） | 手动维护 |
| L4 | `~/.codebuddy/memery/MEMORY.md` | 永久记忆（每日自动提炼结果） | `consolidate` 命令 |
| L5 | `~/.codebuddy/memery/daily-memories/` | 按天记录的临时工作日志（7 天保留） | 对话即时写入 |
| L6 | CodeBuddy `update_memory` 工具 | 碎片化知识条目 | AI 自动管理 |

L5 以下数据存放于 `~/.codebuddy/memery/` 目录，不在此仓库内。本仓库仅包含提炼引擎和调度脚本的源代码。

### 提炼管道（`memory_consolidator.py`）

核心脚本 `scripts/memory_consolidator.py`（约 530 行，纯标准库）实现了 6 步提炼管道：

1. **信息提取** (`extract_from_markdown`) — 从 L5 `daily-memories/*.md` 中解析 Markdown，提取项目名、条目类型（要点/决策/偏好/待办/进度）和内容文本。同时专门提取「决策记录」章节。
2. **去重** (`deduplicate`) — 基于 Jaccard 相似度（阈值 0.8）进行去重。中文按单字分词，英文按空格分词取 >2 字符单词。去重时保留优先级更高的条目。
3. **过滤琐碎** (`is_trivial`) — 按关键词列表（测试、format、typo 等）和内容长度（< 5 字符）过滤无意义的临时条目。
4. **优先级打分** (`_calculate_priority`) — 基础分 5，类型加权（决策 +3、偏好 +2、进度 +1、待办 -1），关键词加权（架构、设计、安全、部署等 +2）。得分范围 0-10。
5. **按项目分类** (`categorize`) — 按项目分组，每组内按优先级降序排列，单个项目最多保留 30 条（`MAX_MEMORY_ITEMS`）。
6. **写 MEMORY.md** (`write_memory_md`) — 按项目总优先级排序，生成 Markdown 文件。每类条目有对应前缀（决策🔑、偏好⭐ 等）。行数上限 200（`MEMORY_MAX_LINES`），超出则截断并标注。

### 数据模型

`MemoryItem` 类持有单条记忆的核心字段：
- `project` — 所属项目名
- `content` — 文本内容
- `item_type` — 类型枚举：要点/决策/偏好/待办/进度
- `priority` — 优先级分数（0-10）
- `source_date` — 来源文件的日期（如 "2026-05-23"）
- `keywords` — 匹配到的高优先级关键词集合
- `token_set()` — 混合中英文分词，用于 Jaccard 计算

### 关键常量与阈值

| 常量 | 值 | 说明 |
|------|-----|------|
| `MEMERY_ROOT` | `~/.codebuddy/memery` | 记忆存储根目录 |
| `MAX_DAYS` | 7 | 提炼范围（最近 N 天的临时记忆） |
| `JACCARD_THRESHOLD` | 0.8 | 去重相似度阈值 |
| `MEMORY_MAX_LINES` | 200 | MEMORY.md 最大行数（适配 CodeBuddy autoMemory 上下文窗口） |
| `MAX_MEMORY_ITEMS` | 30 | 单项目最大记忆条目数 |

### `schedule_setup.sh`

macOS launchd 部署脚本，管理两个 Agent：
- `com.hawk.codebuddy.memory-consolidation` — 每日 23:00 执行 `consolidate`
- `com.hawk.codebuddy.memory-review` — 每周日 22:00 执行 `review`

日志输出到 `~/.codebuddy/logs/`。plist 文件存放在 `~/Library/LaunchAgents/`。

### 记忆的完整生命周期

```
对话发生 → AI 写入 L5 daily-memories/YYYY-MM-DD.md
         ↓ （7 天窗口内有效）
每日 23:00 → consolidate 管道运行
         → 提取 → 过滤 → 去重 → 分类 → 写入 L4 MEMORY.md（≤ 200 行）
         ↓ （> 7 天或手动触发）
archive  → L5 文件移入 daily-memories/archive/
review   → 检查容量 + 输出活跃度报告
```

### 与 CodeBuddy IDE 的交互方式

本系统本身不运行在仓库内。它通过 CodeBuddy 的以下机制工作：
- IDE 的 `update_memory` 工具（L6 碎片记忆），由 AI 在对话中自动调用
- IDE 在会话启动时自动加载 `~/.codebuddy/` 下的 L1-L3 文件和规则系统
- `memory_consolidator.py` 由 launchd 定时触发，独立于 IDE 运行
- L4 MEMORY.md 和 L5 daily-memories 是 IDE 通过文件系统读取的共享数据

### 规则系统

规则文件位于 `~/.codebuddy/rules/`（不在本仓库内），CodeBuddy 在每次会话中自动加载：
- `code-style.md` — Python/JS 代码风格约定
- `communication.md` — 沟通语言和格式偏好
- `project-conventions.md` — 项目级约定（DRG/DIP 医疗术语、英语学习笔记等）
- `git-workflow.md` — Conventional Commits 格式和 Git 安全红线

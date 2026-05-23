# CodeBuddy 记忆系统

> 为 [CodeBuddy](https://www.codebuddy.ai/) 打造的六层持久化记忆系统 — 让 AI 助手在任何会话中都能了解你是谁、在做什么、做过什么决策。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)
[![零依赖](https://img.shields.io/badge/依赖-0-brightgreen.svg)]()

**Language:** [English Documentation](README.md)

---

## 为什么需要这个

CodeBuddy 的会话是无状态的 — 每次对话都是全新开始。没有记忆系统，AI 助手会忘记：

- 你正在做哪些项目
- 已经做出的技术决策
- 你的偏好和编码风格
- 跨多个会话的进度

本项目通过**六层持久化记忆架构**解决这个问题，自动记录、提炼并在合适时机提供正确的上下文。

## 架构设计

```
L1  SOUL.md            AI 行为准则（如"主动而非被动"）
L2  USER.md            你的画像 — 技能、目标、偏好
L3  CODEBUDDY.md       全局配置 — 环境、项目、引用
L4  MEMORY.md          永久记忆 — 每晚自动提炼
L5  daily-memories/    临时记忆 — 按天的工作日志
L6  update_memory      碎片记忆 — CodeBuddy 内置持久化
```

### 提炼管道

每天 23:00，系统运行 6 步提炼管道：

```
daily-memories/*.md
  → 1. 信息提取（决策、偏好、待办、进度）
  → 2. 去重（Jaccard 相似度 ≥ 0.8）
  → 3. 过滤琐碎（测试、拼写、格式调整）
  → 4. 优先级打分（关键词：架构、设计、安全）
  → 5. 按项目分类
  → 6. 写入 MEMORY.md（上限 200 行）
```

## 快速开始

### 环境要求

- Python 3.9+（纯标准库 — 零外部依赖）
- macOS（launchd 调度支持）
- [CodeBuddy](https://www.codebuddy.ai/) IDE 或 CLI

### 安装

```bash
# 克隆仓库
git clone https://github.com/Kylinx-code/memory-system.git
cd memory-system

# 检查环境
python3 scripts/memory_consolidator.py status
```

### 部署定时任务

```bash
# 安装 launchd 任务（每日提炼 + 每周审查）
bash scripts/schedule_setup.sh install

# 确认运行状态
bash scripts/schedule_setup.sh status
```

## 使用方法

### 全自动模式（无需操作）

系统在后台自动运行：
- 每天 23:00 — 将临时记忆提炼为 MEMORY.md
- 每周日 22:00 — 审查、归档、清理

### 手动命令

**通过 `run.sh` 便捷执行（推荐）：**

```bash
# 手动每日提炼（等同于 23:00 自动任务）
bash scripts/run.sh consolidate

# 手动每周审查（等同于周日 22:00 自动任务）
bash scripts/run.sh review

# 查看系统状态
bash scripts/run.sh status
```

**直接调用 Python 脚本：**

```bash
python3 scripts/memory_consolidator.py status
python3 scripts/memory_consolidator.py consolidate
python3 scripts/memory_consolidator.py archive
python3 scripts/memory_consolidator.py review
```

## 项目结构

```
.
├── scripts/
│   ├── memory_consolidator.py   # 核心引擎（500+ 行，纯标准库）
│   ├── run.sh                   # 手动执行便捷入口
│   └── schedule_setup.sh        # macOS launchd 部署脚本
├── docs/
│   └── memory-system-guide.md   # 完整使用指南
├── .gitignore
├── LICENSE                      # MIT
├── CHANGELOG.md
├── CODEBUDDY.md                 # CodeBuddy IDE 项目指南
├── README.md                    # 英文版
└── README.zh-CN.md              # 你正在看
```

## 关键设计决策

| 决策 | 理由 |
|------|------|
| 零外部依赖 | 最大化跨环境可移植性 |
| 纯 Python 标准库 | 无需 pip install，开箱即用 |
| Jaccard 阈值 0.8 | 在中文文本去重的精度和召回率之间取得平衡 |
| MEMORY.md 上限 200 行 | 尊重 CodeBuddy autoMemory 的上下文窗口 |
| 临时记忆保留 7 天 | 控制数据量，归档保留历史 |

## 路线图

- [ ] 跨平台调度支持（Linux systemd、Windows Task Scheduler）
- [ ] 语义相关性排名的记忆搜索
- [ ] CI 自动化测试流水线
- [ ] 自定义提取器插件架构

## 参与贡献

欢迎提交 Pull Request。重大变更请先提交 Issue 讨论。

## 许可证

[MIT](LICENSE) © 2026 段晓航 (Kylinx-code)

---

*为 CodeBuddy 打造，灵感来自 CSDN 社区的六层记忆架构。*

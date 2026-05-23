# CodeBuddy 记忆系统使用指南

> 段晓航 · 2026-05-23 · 基于六层记忆架构

---

## 一、系统概览

你的 CodeBuddy 记忆系统共六层，确保 AI 始终了解你的背景、偏好和项目进度。

| 层级 | 名称 | 文件 | 作用 | 更新方式 |
|------|------|------|------|----------|
| L1 | 灵魂文件 | `SOUL.md` | AI 行为准则 | 季度手动 |
| L2 | 用户画像 | `USER.md` | 你是谁 | 对话中自动 |
| L3 | 全局配置 | `CODEBUDDY.md` | 环境+项目速览 | 手动维护 |
| L4 | 永久记忆 | `MEMORY.md` | 提炼的要点 | 每日自动 |
| L5 | 临时记忆 | `daily-memories/` | 每天工作记录 | 对话即时写入 |
| L6 | 碎片记忆 | CodeBuddy 内置 | 离散知识点 | 自动管理 |

## 二、日常使用

### 2.1 你不需要做任何事

记忆系统全自动运行。当你和 CodeBuddy 对话时：

- ✅ 完成代码修改 → AI 自动记录到 L5
- ✅ 做出技术决策 → AI 自动记录
- ✅ 提到新偏好 → AI 自动更新 L2
- ✅ 每天 23:00 → 自动提炼到 L4 永久记忆
- ✅ 每周日 22:00 → 自动审查清理

### 2.2 你可以主动操作

| 你想做的事 | 怎么说 |
|------------|--------|
| 强制记住某事 | "请记住：我喜欢用中文注释" |
| 更新记忆 | "更改记忆，我现在用 Python 3.12" |
| 删除记忆 | "删除关于 XXX 的记忆" |
| 查看记忆状态 | "查看记忆系统状态" |

### 2.3 手动命令

```bash
# 查看状态
python3 scripts/memory_consolidator.py status

# 手动提炼（不等 23:00）
python3 scripts/memory_consolidator.py consolidate

# 手动归档过期记忆
python3 scripts/memory_consolidator.py archive

# 手动审查
python3 scripts/memory_consolidator.py review
```

## 三、文件速查

### 核心文件

| 文件 | 路径 | 大小限制 |
|------|------|----------|
| AI 行为准则 | `~/.codebuddy/SOUL.md` | 无 |
| 用户画像 | `~/.codebuddy/USER.md` | 无 |
| 全局配置 | `~/.codebuddy/CODEBUDDY.md` | 无 |
| 永久记忆 | `~/.codebuddy/memery/MEMORY.md` | 200 行 |
| 用户详细画像 | `~/.codebuddy/memery/1c32f36c-..._memery.md` | 无 |

### 规则文件

| 规则 | 路径 |
|------|------|
| 代码规范 | `~/.codebuddy/rules/code-style.md` |
| 沟通规范 | `~/.codebuddy/rules/communication.md` |
| 项目约定 | `~/.codebuddy/rules/project-conventions.md` |
| Git 规范 | `~/.codebuddy/rules/git-workflow.md` |

### 项目记忆

| 项目 | 路径 |
|------|------|
| memory-system | `~/.codebuddy/memery/projects/memory-system/` |
| 英语学习 | `~/.codebuddy/memery/projects/learn-english/` |
| Python 学习 | `~/.codebuddy/memery/projects/learnpython/` |

## 四、定时任务管理

```bash
# 部署（首次/更新后）
bash scripts/schedule_setup.sh install

# 查看运行状态
bash scripts/schedule_setup.sh status

# 卸载
bash scripts/schedule_setup.sh uninstall
```

## 五、日常记忆格式

当你和 CodeBuddy 对话时，AI 会在 `daily-memories/2026-05-23.md` 中记录：

```markdown
### [项目名] 完成了什么
- 类型: 项目开发/学习进度/问题排查
- 要点: 具体做了什么
- 决策: 关键决定及理由
- 状态: 进行中/已完成
```

这些记录会每晚被提炼脚本处理，去重、过滤后写入 `MEMORY.md`。

## 六、常见问题

**Q: 记忆会不会太多？**
A: L4 MEMORY.md 限制在 200 行以内。L5 临时记忆 7 天后自动归档。L6 建议控制在 20 条以内。

**Q: 记忆和规则有什么区别？**
A: 记忆是 AI "记住"的事实（你喜欢什么）。规则是 AI "必须遵守"的约束（代码注释用中文）。

**Q: 如何修改 AI 的行为？**
A: 改 `SOUL.md` 和 `rules/` 下的规则文件，CodeBuddy 重启后自动生效。

**Q: 提炼脚本报错怎么办？**
A: 查看日志 `~/.codebuddy/logs/memory-consolidation-error.log`。

---

*指南版本 1.0，随系统升级更新。*

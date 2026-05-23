#!/usr/bin/env python3
"""
记忆提炼脚本 — memory_consolidator.py
=======================================
将 daily-memories/ 中的临时记忆提炼为 MEMORY.md 永久记忆。

提炼管道：
  1. 信息提取：从 Markdown 中提取工作记录、决策、偏好、待办
  2. 去重：基于 Jaccard 相似度（阈值 0.8）精确+模糊去重
  3. 过滤：剔除琐碎信息（测试、拼写修复、格式调整等）
  4. 优先级排序：关键词加权（架构、设计、决策 → 高权重）
  5. 按项目分类：便于 AI 快速检索
  6. 写入 MEMORY.md

用法：
  python3 memory_consolidator.py consolidate   # 执行提炼
  python3 memory_consolidator.py status        # 查看状态
  python3 memory_consolidator.py archive       # 归档超过7天的记忆
  python3 memory_consolidator.py review        # 周审查（清理过期+合并重复）
"""

import os
import re
import sys
import json
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict

# ============================================================
# 配置
# ============================================================

MEMERY_ROOT = Path.home() / ".codebuddy" / "memery"
DAILY_DIR = MEMERY_ROOT / "daily-memories"
ARCHIVE_DIR = DAILY_DIR / "archive"
MEMORY_MD = MEMERY_ROOT / "MEMORY.md"
MAX_DAYS = 7  # 提炼最近 N 天的临时记忆
JACCARD_THRESHOLD = 0.8
MEMORY_MAX_LINES = 200  # MEMORY.md 最大行数（适配 CodeBuddy autoMemory）
MAX_MEMORY_ITEMS = 30  # 每个项目最多保留的记忆条目


# ============================================================
# 数据模型
# ============================================================

class MemoryItem:
    """单条记忆条目"""
    def __init__(self, project: str, content: str, item_type: str = "要点",
                 priority: int = 0, source_date: str = "", keywords: set = None):
        self.project = project
        self.content = content
        self.item_type = item_type  # 要点/决策/偏好/待办/进度
        self.priority = priority
        self.source_date = source_date
        self.keywords = keywords or set()

    def token_set(self) -> set:
        """提取用于 Jaccard 比较的 token 集合"""
        # 中文按字符分词，英文按空格分词
        tokens = set()
        # 提取中文连续字符
        chinese_chars = re.findall(r'[\u4e00-\u9fff]+', self.content)
        for c in chinese_chars:
            tokens.update(c)  # 单字
        # 提取英文单词
        english_words = re.findall(r'[a-zA-Z]+', self.content.lower())
        tokens.update(w for w in english_words if len(w) > 2)
        return tokens

    def jaccard_similarity(self, other: 'MemoryItem') -> float:
        """计算与另一条记忆的 Jaccard 相似度"""
        s1 = self.token_set()
        s2 = other.token_set()
        if not s1 or not s2:
            return 0.0
        intersection = s1 & s2
        union = s1 | s2
        return len(intersection) / len(union) if union else 0.0

    def __repr__(self):
        return f"MemoryItem({self.project}, {self.content[:30]}...)"


# ============================================================
# 步骤1: 信息提取
# ============================================================

def extract_from_markdown(filepath: Path) -> list:
    """从 daily-memory Markdown 文件中提取记忆条目"""
    items = []
    if not filepath.exists():
        return items

    text = filepath.read_text(encoding="utf-8")
    source_date = filepath.stem  # 如 "2026-05-23"

    current_project = "通用"
    in_record = False
    current_type = "要点"
    current_lines = []

    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue

        # 检测项目标题
        proj_match = re.match(r'^###\s*\[(.+?)\]', line)
        if proj_match:
            # 保存上一条记录
            if current_lines:
                items.append(_build_item(current_project, current_type,
                                         current_lines, source_date))
                current_lines = []
            current_project = proj_match.group(1).strip()
            continue

        # 检测类型标记
        type_match = re.match(r'^-\s*类型:\s*(.+)', line)
        if type_match:
            current_type = type_match.group(1).strip()
            continue

        # 检测要点/内容行
        content_match = re.match(r'^-\s*(要点|内容|决策|进度):\s*(.+)', line)
        if content_match:
            current_lines.append(content_match.group(2).strip())
            continue

        # 普通内容行（在前置标题后的内容）
        if re.match(r'^-\s*(.+)', line):
            current_lines.append(re.match(r'^-\s*(.+)', line).group(1).strip())

    # 保存最后一条
    if current_lines:
        items.append(_build_item(current_project, current_type,
                                 current_lines, source_date))

    # 也提取"决策记录"部分
    decision_section = False
    for line in text.split("\n"):
        line = line.strip()
        if "## 决策记录" in line:
            decision_section = True
            continue
        if decision_section and line.startswith("## ") and "决策" not in line:
            decision_section = False
            continue
        if decision_section and line.startswith("- "):
            content = line[2:].strip()
            items.append(MemoryItem(
                project=current_project,
                content=content,
                item_type="决策",
                priority=8,
                source_date=source_date
            ))

    return items


def _build_item(project: str, item_type: str, lines: list,
                source_date: str) -> MemoryItem:
    """构建 MemoryItem"""
    content = "；".join(lines)
    priority = _calculate_priority(content, item_type)
    keywords = _extract_keywords(content)
    return MemoryItem(
        project=project,
        content=content,
        item_type=item_type,
        priority=priority,
        source_date=source_date,
        keywords=keywords
    )


# ============================================================
# 步骤2: 去重
# ============================================================

def deduplicate(items: list) -> list:
    """基于 Jaccard 相似度去重，保留优先级更高的"""
    if len(items) <= 1:
        return items

    unique = []
    for item in sorted(items, key=lambda x: x.priority, reverse=True):
        is_dup = False
        for existing in unique:
            if item.jaccard_similarity(existing) >= JACCARD_THRESHOLD:
                is_dup = True
                break
        if not is_dup:
            unique.append(item)
    return unique


# ============================================================
# 步骤3: 过滤琐碎
# ============================================================

TRIVIAL_PATTERNS = [
    r'^测试',
    r'^format',
    r'^lint',
    r'^typo',
    r'^格式',
    r'^拼写',
    r'^try',
    r'^test',
]


def is_trivial(item: MemoryItem) -> bool:
    """判断是否为琐碎信息"""
    content = item.content.lower()
    # 过短
    if len(item.content) < 5:
        return True
    # 匹配琐碎模式
    for pattern in TRIVIAL_PATTERNS:
        if re.match(pattern, content):
            return True
    return False


# ============================================================
# 步骤4: 优先级排序
# ============================================================

HIGH_PRIORITY_KEYWORDS = [
    "架构", "设计", "决策", "安全", "性能",
    "architecture", "design", "decision", "security",
    "部署", "上线", "发布", "deploy", "release",
]


def _calculate_priority(content: str, item_type: str) -> int:
    """根据关键词和类型计算优先级（0-10）"""
    score = 5  # 默认中等

    # 类型权重
    type_weights = {"决策": 3, "偏好": 2, "进度": 1, "待办": -1}
    score += type_weights.get(item_type, 0)

    # 关键词权重
    for kw in HIGH_PRIORITY_KEYWORDS:
        if kw in content:
            score += 2
            break  # 只加一次

    return min(max(score, 0), 10)


def _extract_keywords(content: str) -> set:
    """提取关键词"""
    keywords = set()
    for kw in HIGH_PRIORITY_KEYWORDS:
        if kw in content:
            keywords.add(kw)
    return keywords


# ============================================================
# 步骤5: 按项目分类
# ============================================================

def categorize(items: list) -> dict:
    """按项目分类记忆条目"""
    categorized = defaultdict(list)
    for item in items:
        categorized[item.project].append(item)

    # 每个项目内按优先级排序，限制最大条目数
    result = {}
    for project, proj_items in categorized.items():
        sorted_items = sorted(proj_items, key=lambda x: x.priority, reverse=True)
        result[project] = sorted_items[:MAX_MEMORY_ITEMS]

    return result


# ============================================================
# 步骤6: 写入 MEMORY.md
# ============================================================

def write_memory_md(categorized: dict):
    """将分类后的记忆写入 MEMORY.md"""
    now = datetime.now().strftime("%Y-%m-%dT%H:%M:%S+08:00")
    lines = []
    lines.append("# 永久记忆\n")
    lines.append(f"> 最后更新: {now}")
    lines.append(f"> 来源: 从最近 {MAX_DAYS} 天 daily-memories 提炼\n")
    lines.append("---\n")

    # 按项目优先级排序（有更多高优条目的项目排前面）
    def project_sort_key(proj_items):
        return sum(i.priority for i in proj_items[1])

    sorted_projects = sorted(categorized.items(),
                             key=project_sort_key, reverse=True)

    for project, items in sorted_projects:
        lines.append(f"## {project}\n")
        for item in items:
            prefix = {"决策": "🔑", "偏好": "⭐", "待办": "📋",
                      "进度": "📊", "要点": "•"}.get(item.item_type, "•")
            lines.append(f"- {prefix} [{item.item_type}] {item.content}")
        lines.append("")

    content = "\n".join(lines)

    # 控制行数
    all_lines = content.split("\n")
    if len(all_lines) > MEMORY_MAX_LINES:
        content = "\n".join(all_lines[:MEMORY_MAX_LINES])
        content += "\n\n> ⚠️ 记忆条目过多，已截断。请运行 `review` 命令清理。\n"

    MEMORY_MD.write_text(content, encoding="utf-8")
    return len(content.split("\n"))


# ============================================================
# 主命令
# ============================================================

def cmd_consolidate():
    """执行完整提炼管道"""
    print("🧠 记忆提炼开始...")

    # 1. 收集最近 N 天的临时记忆
    daily_files = _get_recent_daily_files()
    if not daily_files:
        print("  ⚠️ 没有找到临时记忆文件，跳过")
        return

    print(f"  📂 读取到 {len(daily_files)} 个临时记忆文件")

    # 2. 提取信息
    all_items = []
    for fp in daily_files:
        items = extract_from_markdown(fp)
        all_items.extend(items)
    print(f"  📝 提取到 {len(all_items)} 条原始记忆")

    if not all_items:
        print("  ⚠️ 没有提取到有效记忆，跳过")
        return

    # 3. 过滤琐碎
    before_filter = len(all_items)
    all_items = [i for i in all_items if not is_trivial(i)]
    print(f"  🧹 过滤琐碎: {before_filter} → {len(all_items)}")

    # 4. 去重
    before_dedup = len(all_items)
    all_items = deduplicate(all_items)
    print(f"  🔗 去重 (Jaccard={JACCARD_THRESHOLD}): {before_dedup} → {len(all_items)}")

    # 5. 分类
    categorized = categorize(all_items)
    print(f"  📊 分类到 {len(categorized)} 个项目")

    # 6. 写入
    lines = write_memory_md(categorized)
    print(f"  ✅ MEMORY.md 已更新 ({lines} 行)")

    # 打印摘要
    print("\n📋 项目概览:")
    for project, items in categorized.items():
        decisions = sum(1 for i in items if i.item_type == "决策")
        prefs = sum(1 for i in items if i.item_type == "偏好")
        print(f"  [{project}] {len(items)}条 (决策:{decisions}, 偏好:{prefs})")


def cmd_status():
    """查看记忆系统状态"""
    print("📊 记忆系统状态\n")

    # 统计 daily-memories
    daily_files = _get_recent_daily_files()
    archive_files = list(ARCHIVE_DIR.glob("*.md")) if ARCHIVE_DIR.exists() else []
    print(f"  L5 临时记忆: {len(daily_files)} 活跃, {len(archive_files)} 已归档")

    # 检查 MEMORY.md
    if MEMORY_MD.exists():
        content = MEMORY_MD.read_text(encoding="utf-8")
        lines = content.count("\n")
        proj_count = content.count("## ")
        print(f"  L4 永久记忆: {lines} 行, {proj_count} 个项目")
    else:
        print("  L4 永久记忆: 尚未生成")

    # 核心文件检查
    for name in ["SOUL.md", "USER.md", "CODEBUDDY.md"]:
        path = MEMERY_ROOT / name
        status = "✅" if path.exists() else "❌"
        print(f"  L1-L3 {name}: {status}")

    # 规则
    rules_dir = Path.home() / ".codebuddy" / "rules"
    if rules_dir.exists():
        rule_files = list(rules_dir.glob("*.md"))
        print(f"  规则系统: {len(rule_files)} 个规则文件")
        for rf in rule_files:
            print(f"    - {rf.name}")

    # 项目记忆
    projects_dir = MEMERY_ROOT / "projects"
    if projects_dir.exists():
        proj_dirs = [d for d in projects_dir.iterdir() if d.is_dir()]
        print(f"  项目记忆: {len(proj_dirs)} 个项目")
        for pd in proj_dirs:
            ctx = pd / "context.md"
            print(f"    - {pd.name} {'✅' if ctx.exists() else '⚠️ 无 context.md'}")


def cmd_archive():
    """归档超过 7 天的临时记忆"""
    cutoff = datetime.now() - timedelta(days=MAX_DAYS)
    count = 0

    for fp in DAILY_DIR.glob("*.md"):
        try:
            date = datetime.strptime(fp.stem, "%Y-%m-%d")
        except ValueError:
            continue

        if date < cutoff:
            ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
            dest = ARCHIVE_DIR / fp.name
            fp.rename(dest)
            count += 1
            print(f"  📦 已归档: {fp.name}")

    if count == 0:
        print("  ✅ 无需归档")
    else:
        print(f"  ✅ 共归档 {count} 个文件")


def cmd_review():
    """每周审查"""
    print("🔍 记忆周审查\n")

    # 1. 先归档
    cmd_archive()

    # 2. 检查 MEMORY.md 大小
    if MEMORY_MD.exists():
        content = MEMORY_MD.read_text(encoding="utf-8")
        lines = content.count("\n")
        if lines > MEMORY_MAX_LINES:
            print(f"  ⚠️ MEMORY.md 超过 {MEMORY_MAX_LINES} 行，建议手动清理")

    # 3. 统计各项目记忆数量
    all_items = []
    for fp in _get_recent_daily_files():
        all_items.extend(extract_from_markdown(fp))

    proj_counts = defaultdict(int)
    for item in all_items:
        proj_counts[item.project] += 1

    print("\n  项目活跃度:")
    for proj, count in sorted(proj_counts.items(), key=lambda x: x[1], reverse=True):
        bar = "█" * min(count, 20)
        print(f"    [{proj}] {bar} {count}")


# ============================================================
# 工具函数
# ============================================================

def _get_recent_daily_files() -> list:
    """获取最近 N 天的临时记忆文件（排除 archive）"""
    if not DAILY_DIR.exists():
        return []

    cutoff = datetime.now() - timedelta(days=MAX_DAYS)
    files = []

    for fp in DAILY_DIR.glob("*.md"):
        if "archive" in fp.parts:
            continue
        try:
            date = datetime.strptime(fp.stem, "%Y-%m-%d")
        except ValueError:
            continue
        if date >= cutoff:
            files.append(fp)

    return sorted(files)


# ============================================================
# CLI 入口
# ============================================================

def main():
    if len(sys.argv) < 2:
        print("用法: python3 memory_consolidator.py <command>")
        print("命令: consolidate | status | archive | review")
        sys.exit(1)

    command = sys.argv[1]
    commands = {
        "consolidate": cmd_consolidate,
        "status": cmd_status,
        "archive": cmd_archive,
        "review": cmd_review,
    }

    if command not in commands:
        print(f"未知命令: {command}")
        print(f"可用命令: {', '.join(commands.keys())}")
        sys.exit(1)

    commands[command]()


if __name__ == "__main__":
    main()

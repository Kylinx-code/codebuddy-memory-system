#!/bin/bash
# 记忆系统手动执行入口
# 用法: bash scripts/run.sh [consolidate|review|archive|status]
#       ./scripts/run.sh consolidate    # 手动触发每日提炼
#       ./scripts/run.sh review         # 手动触发周审查+清理

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
CONSOLIDATOR="$SCRIPT_DIR/memory_consolidator.py"

echo "========================================"
echo "  CodeBuddy 记忆系统 — 手动执行"
echo "========================================"
echo ""

case "${1:-help}" in
    consolidate)
        echo "📋 任务: 每日记忆提炼（等同于每天 23:00 自动任务）"
        echo ""
        python3 "$CONSOLIDATOR" consolidate
        ;;
    review)
        echo "📋 任务: 每周审查清理（等同于每周日 22:00 自动任务）"
        echo ""
        python3 "$CONSOLIDATOR" review
        ;;
    archive)
        python3 "$CONSOLIDATOR" archive
        ;;
    status)
        python3 "$CONSOLIDATOR" status
        ;;
    help|*)
        echo "可用子命令:"
        echo "  consolidate  手动执行每日提炼（收集→提取→过滤→去重→分类→写入）"
        echo "  review       手动执行每周审查（归档过期+检查容量+活跃度报告）"
        echo "  archive      仅归档超过 7 天的临时记忆"
        echo "  status       查看记忆系统当前状态"
        echo ""
        echo "示例: bash scripts/run.sh consolidate"
        exit 1
        ;;
esac

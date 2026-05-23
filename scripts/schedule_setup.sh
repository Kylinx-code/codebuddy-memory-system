#!/bin/bash
# 记忆系统定时任务部署脚本
# 用法: bash schedule_setup.sh [install|uninstall|status]

set -e

PLIST_DIR="$HOME/Library/LaunchAgents"
CONSOLIDATION_PLIST="$PLIST_DIR/com.hawk.codebuddy.memory-consolidation.plist"
REVIEW_PLIST="$PLIST_DIR/com.hawk.codebuddy.memory-review.plist"
LOG_DIR="$HOME/.codebuddy/logs"

# 确保日志目录存在
mkdir -p "$LOG_DIR"

install() {
    echo "📦 部署记忆系统定时任务..."

    # 每日提炼
    if [ -f "$CONSOLIDATION_PLIST" ]; then
        launchctl unload "$CONSOLIDATION_PLIST" 2>/dev/null || true
    fi
    launchctl load "$CONSOLIDATION_PLIST"
    echo "  ✅ daily-memory-consolidation: 每天 23:00"

    # 每周审查
    if [ -f "$REVIEW_PLIST" ]; then
        launchctl unload "$REVIEW_PLIST" 2>/dev/null || true
    fi
    launchctl load "$REVIEW_PLIST"
    echo "  ✅ weekly-memory-review: 每周日 22:00"

    echo ""
    echo "📋 当前状态:"
    status
}

uninstall() {
    echo "🗑️  卸载记忆系统定时任务..."

    if [ -f "$CONSOLIDATION_PLIST" ]; then
        launchctl unload "$CONSOLIDATION_PLIST" 2>/dev/null || true
        rm "$CONSOLIDATION_PLIST"
        echo "  ✅ 已移除 daily-memory-consolidation"
    fi

    if [ -f "$REVIEW_PLIST" ]; then
        launchctl unload "$REVIEW_PLIST" 2>/dev/null || true
        rm "$REVIEW_PLIST"
        echo "  ✅ 已移除 weekly-memory-review"
    fi
}

status() {
    echo "  每日提炼 (daily-memory-consolidation):"
    if launchctl list | grep -q "com.hawk.codebuddy.memory-consolidation"; then
        echo "    🟢 运行中"
    else
        echo "    🔴 未运行"
    fi

    echo "  每周审查 (weekly-memory-review):"
    if launchctl list | grep -q "com.hawk.codebuddy.memory-review"; then
        echo "    🟢 运行中"
    else
        echo "    🔴 未运行"
    fi
}

case "${1:-install}" in
    install)
        install
        ;;
    uninstall)
        uninstall
        ;;
    status)
        status
        ;;
    *)
        echo "用法: bash schedule_setup.sh [install|uninstall|status]"
        exit 1
        ;;
esac

# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-05-23

### Added
- `memory_consolidator.py` - Core memory consolidation engine with 6-stage pipeline
  - Information extraction from daily Markdown files
  - Jaccard similarity deduplication (threshold 0.8)
  - Trivial information filtering
  - Priority scoring with keyword weighting
  - Project-based categorization
  - MEMORY.md generation with line count limits
- `schedule_setup.sh` - macOS launchd deployment script for automated scheduling
- `docs/memory-system-guide.md` - Complete user guide (Chinese)
- Six-layer memory architecture: SOUL.md → USER.md → CODEBUDDY.md → MEMORY.md → daily-memories/ → fragment memories
- CLI commands: `consolidate`, `status`, `archive`, `review`
- macOS launchd integration for daily consolidation (23:00) and weekly review (Sunday 22:00)

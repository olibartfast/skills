#!/usr/bin/env bash
set -euo pipefail

exec npx skills@latest add olibartfast/skills \
  --skill orchestrate-ai-coding-workflows \
  --skill adapt-ai-assisted-teamwork \
  --skill choose-agent-workflow \
  --skill apply-spec-driven-development \
  --skill select-development-methodologies \
  --skill design-ai-systems \
  --skill audit-agent-platform \
  --yes \
  "$@"

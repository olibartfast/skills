#!/usr/bin/env bash
set -euo pipefail

exec npx skills@latest add olibartfast/skills \
  --skill modernize-cpp-design \
  --skill modernize-cpp-boundaries \
  --skill modernize-cpp-project-layout \
  --skill compose-cpp-components \
  --skill engineer-cpp-dataflows \
  --skill model-cpp-domain-services \
  --skill harden-cpp-services \
  --skill engineer-modern-cmake \
  --skill manage-cpp-dependencies \
  --skill test-cpp-software \
  --skill harden-cpp-software \
  --yes \
  "$@"

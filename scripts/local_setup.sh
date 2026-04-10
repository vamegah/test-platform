#!/usr/bin/env bash
set -euo pipefail

python -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate
pip install -r orchestrator/requirements.txt
pip install -r automation_framework/requirements.txt
pip install -r ai_module/requirements.txt
playwright install chromium

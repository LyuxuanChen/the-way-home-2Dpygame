#!/bin/bash
cd -- "$(dirname -- "$0")" || exit 1

if [ ! -x ".venv/bin/python" ]; then
    python3 -m venv .venv || exit 1
fi
task_python=".venv/bin/python"
if ! "$task_python" -c 'import pygame' >/dev/null 2>&1; then
    "$task_python" -m pip install -r requirements.txt || exit 1
fi
"$task_python" -m game.intro_samples "$@"

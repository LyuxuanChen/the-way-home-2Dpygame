#!/bin/bash
cd -- "$(dirname -- "$0")" || exit 1

if [ -x ".venv/bin/python" ]; then
    task_python=".venv/bin/python"
else
    python3 -m venv .venv || exit 1
    task_python=".venv/bin/python"
fi

if ! "$task_python" -c 'import pygame' >/dev/null 2>&1; then
    "$task_python" -m pip install -r requirements.txt || exit 1
fi

"$task_python" main.py --chapter lobby "$@"
result=$?
if [ "$result" -ne 0 ]; then
    read -r -p "The lobby could not start. Press Return to close. "
fi
exit "$result"

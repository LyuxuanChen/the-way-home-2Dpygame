#!/bin/bash
task_directory="$(cd -- "$(dirname -- "$0")" && pwd)" || exit 1
bash "$task_directory/Launch Lobby.command" --chapter ruins "$@"

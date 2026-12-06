#!/bin/bash
task_directory="$(cd -- "$(dirname -- "$0")" && pwd)" || exit 1
bash "$task_directory/Launch Story Samples.command" --sequence prologue --review "$@"

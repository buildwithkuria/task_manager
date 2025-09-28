# Task Manager CLI (Python)

A beginner-friendly command-line task manager. Add, list, complete, and delete tasks stored in a JSON file.

## Requirements
- Python 3.9+ (add to PATH on Windows during install)

## Install
1. Clone or download this folder.
2. Ensure Python is installed: python --version

## Usage
From the project directory:

`ash
python .\task.py add "Buy groceries"
python .\task.py add "Finish report" --due 2025-09-30 --tags work urgent
python .\task.py list
python .\task.py done 1
python .\task.py delete 1
`

Outputs look like:
`
1. [] Buy groceries
2. [] Finish report (due 2025-09-30) [tags: work, urgent]
`

## Files
- 	ask.py: CLI implementation
- 	asks.json: Data storage (auto-created)

## Notes
- 	asks.json is written atomically to avoid corruption.
- Use quoted strings for multi-word task titles.

## Roadmap
- list --pending / list --done filters
- Tag filtering: list --tag work
- CSV export: export --csv tasks.csv

## License
MIT

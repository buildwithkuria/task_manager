#!/usr/bin/env python3
import argparse
import json
import sys
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Tuple

APP_DIR = Path(__file__).resolve().parent
TASKS_FILE = APP_DIR / 'tasks.json'


@dataclass
class Task:
    title: str
    done: bool = False
    created_at: str = datetime.utcnow().isoformat(timespec='seconds') + 'Z'
    due: Optional[str] = None  # ISO 8601 string
    tags: Optional[List[str]] = None


def _ensure_storage() -> None:
    if not TASKS_FILE.exists():
        TASKS_FILE.write_text('[]', encoding='utf-8')


def _load_tasks() -> List[Task]:
    _ensure_storage()
    try:
        data = json.loads(TASKS_FILE.read_text(encoding='utf-8') or '[]')
        tasks: List[Task] = []
        for item in data:
            # Backward/forward tolerant mapping
            title = item.get('title') or item.get('name')
            if not isinstance(title, str):
                continue
            tasks.append(
                Task(
                    title=title,
                    done=bool(item.get('done', False)),
                    created_at=item.get('created_at') or datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                    due=item.get('due'),
                    tags=item.get('tags') if isinstance(item.get('tags'), list) else None,
                )
            )
        return tasks
    except json.JSONDecodeError:
        print('Error: tasks.json is corrupted. Creating a new empty list.', file=sys.stderr)
        TASKS_FILE.write_text('[]', encoding='utf-8')
        return []


def _save_tasks(tasks: List[Task]) -> None:
    # Write atomically: write to temp and replace
    temp_path = TASKS_FILE.with_suffix('.json.tmp')
    temp_path.write_text(json.dumps([asdict(t) for t in tasks], indent=2), encoding='utf-8')
    temp_path.replace(TASKS_FILE)


def add_task(title: str, due: Optional[str], tags: Optional[List[str]]) -> None:
    tasks = _load_tasks()
    tasks.append(Task(title=title, due=due, tags=tags))
    _save_tasks(tasks)
    print(f'Added: "{title}"')


def list_tasks(show_all: bool = True) -> None:
    tasks = _load_tasks()
    if not tasks:
        print('No tasks yet. Use: task.py add "Your task"')
        return
    for index, task in enumerate(tasks, start=1):
        status = '' if task.done else ''
        parts: List[str] = [f'{index}. [{status}] {task.title}']
        if task.due:
            parts.append(f'(due {task.due})')
        if task.tags:
            parts.append(f'[tags: {
.join(task.tags)}]')
        print(' '.join(parts))


def _validate_index(index: int, tasks_len: int) -> Tuple[bool, Optional[str]]:
    if index < 1:
        return False, 'Index must be >= 1.'
    if index > tasks_len:
        return False, f'Index {index} out of range. There are {tasks_len} task(s).'
    return True, None


def mark_done(index: int) -> None:
    tasks = _load_tasks()
    ok, err = _validate_index(index, len(tasks))
    if not ok:
        print(f'Error: {err}', file=sys.stderr)
        sys.exit(1)
    tasks[index - 1].done = True
    _save_tasks(tasks)
    print(f'Marked done: {index}')


def delete_task(index: int) -> None:
    tasks = _load_tasks()
    ok, err = _validate_index(index, len(tasks))
    if not ok:
        print(f'Error: {err}', file=sys.stderr)
        sys.exit(1)
    removed = tasks.pop(index - 1)
    _save_tasks(tasks)
    print(f'Deleted: "{removed.title}"')


def parse_args(argv: List[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog='task.py',
        description='Simple CLI Task Manager (JSON-backed)'
    )
    subparsers = parser.add_subparsers(dest='command', required=True)

    p_add = subparsers.add_parser('add', help='Add a new task')
    p_add.add_argument('title', type=str, help='Task title in quotes')
    p_add.add_argument('--due', type=str, default=None, help='Optional due date (e.g., 2025-09-30)')
    p_add.add_argument('--tags', type=str, nargs='*', default=None, help='Optional space-separated tags')

    subparsers.add_parser('list', help='List all tasks')

    p_done = subparsers.add_parser('done', help='Mark a task as completed')
    p_done.add_argument('index', type=int, help='Task number as shown in list')

    p_del = subparsers.add_parser('delete', help='Delete a task')
    p_del.add_argument('index', type=int, help='Task number as shown in list')

    return parser.parse_args(argv)


def main(argv: List[str]) -> None:
    args = parse_args(argv)
    if args.command == 'add':
        add_task(args.title, args.due, args.tags)
    elif args.command == 'list':
        list_tasks()
    elif args.command == 'done':
        mark_done(args.index)
    elif args.command == 'delete':
        delete_task(args.index)
    else:
        print('Unknown command', file=sys.stderr)
        sys.exit(2)


if __name__ == '__main__':
    main(sys.argv[1:])

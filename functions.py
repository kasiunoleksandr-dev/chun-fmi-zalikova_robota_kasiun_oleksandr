import json
import os
from datetime import datetime

FILEPATH = "data/todos.json"


def get_todos(filepath=FILEPATH):
    """Зчитує файл і повертає список тудушок

    :param filepath:
    :return: список словників
    """
    if not os.path.exists(filepath):
        return []
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def write_todos(todos_arg, filepath=FILEPATH):
    """Записує дані у файл

    :param todos_arg:
    :param filepath:
    """
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(todos_arg, f, ensure_ascii=False, indent=2)


def make_todo(text):
    """Створює новий словник завдання"""
    todos = get_todos()
    
    def get_id(t):
        if isinstance(t, dict):
            return t.get("id", 0)
        return 0
        
    new_id = max((get_id(t) for t in todos), default=0) + 1
    return {
        "id": new_id,
        "text": text,
        "done": False,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "deadline": None
    }
COMPLETED_PATH = "data/completed_todos.json"
DELETED_PATH = "data/deleted_todos.json"


COMPLETED_PATH = "data/completed_todos.json"
DELETED_PATH = "data/deleted_todos.json"


def get_completed_todos():
    if not os.path.exists(COMPLETED_PATH):
        write_completed_todos([])

    with open(COMPLETED_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def write_completed_todos(todos):
    with open(COMPLETED_PATH, "w", encoding="utf-8") as f:
        json.dump(todos, f, ensure_ascii=False, indent=2)


def get_deleted_todos():
    if not os.path.exists(DELETED_PATH):
        write_deleted_todos([])

    with open(DELETED_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def write_deleted_todos(todos):
    with open(DELETED_PATH, "w", encoding="utf-8") as f:
        json.dump(todos, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    print("hello")
    print(get_todos())
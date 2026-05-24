import os
import shutil
import time
import functions
import pathlib
import zipfile

os.makedirs("data", exist_ok=True)
todos_path = os.path.join("data", "todos.json")

if not os.path.exists(todos_path):
    with open(todos_path, "w", encoding="utf-8") as f:
        pass


def add_todo(text: str, deadline: str = ""):
    text = text.strip()

    if not text:
        raise ValueError("Порожня задача")

    todo = functions.make_todo(text)

    if deadline:
        todo["deadline"] = parse_deadline(deadline)
    else:
        todo["deadline"] = None

    todos = functions.get_todos()

    todos.append(todo)

    functions.write_todos(todos)



def show_todos():
    todos = functions.get_todos()
    result = []
    for index, item in enumerate(todos):
        if isinstance(item, dict):
            text = item.get("text", item.get("task", str(item)))
        else:
            text = item
        result.append(f"{index + 1} -- {str(text).strip()}")
    return result


def edit_todo(number: int, new_text: str, deadline: str = ""):
    if number < 1:
        raise IndexError("Неправильний номер")

    todos = functions.get_todos()

    if number > len(todos):
        raise IndexError("Такої задачі не існує")

    new_text = new_text.strip()
    if not new_text:
        raise ValueError("Порожня задача")

    if deadline:
        try:
            time.strptime(deadline, "%d-%m-%Y")
        except ValueError:
            raise ValueError("Неправильний формат дати")

    now = time.strftime("%Y-%m-%d %H:%M")

    todo = todos[number - 1]
    if isinstance(todo, dict):
        todo["text"] = new_text
        if deadline:
            todo["deadline"] = deadline
        todo["updated_at"] = now
    else:
        todos[number - 1] = {
            "text": new_text,
            "deadline": deadline if deadline else None,
            "updated_at": now
        }

    functions.write_todos(todos)


def complete_todo(number: int):
    todos = functions.get_todos()

    if number < 1 or number > len(todos):
        raise IndexError("Такої задачі не існує")

    completed_todo = todos.pop(number - 1)

    if isinstance(completed_todo, str):
        completed_todo = {
            "text": completed_todo.strip(),
            "done": True,
            "deadline": None,
            "completed_at": time.strftime("%Y-%m-%d %H:%M")
        }

    else:
        completed_todo["done"] = True
        completed_todo["completed_at"] = time.strftime("%Y-%m-%d %H:%M")

    completed = functions.get_completed_todos()
    completed.append(completed_todo)

    functions.write_completed_todos(completed)
    functions.write_todos(todos)

    return completed_todo

def count_todos():
    todos = functions.get_todos()
    return len(todos)


def clear_todos():
    functions.write_todos([])


def backup_todos():
    timestamp = time.strftime("%Y%m%d-%H%M%S")
    backup_path = os.path.join("data", f"todos-backup-{timestamp}.json")
    shutil.copy(todos_path, backup_path)
    return backup_path


def search_todos(keyword: str):
    keyword = keyword.strip().lower()
    if not keyword:
        raise ValueError("Порожнє ключове слово")

    todos = functions.get_todos()
    result = []

    for index, todo in enumerate(todos):
        if isinstance(todo, dict):
            todo_text = todo.get("text", todo.get("task", str(todo)))
        else:
            todo_text = todo
            
        if keyword in todo_text.lower():
            result.append(f"{index + 1} -- {todo_text.strip()}")

    return result


def delete_todo(number: int):
    todos = functions.get_todos()

    if number < 1 or number > len(todos):
        raise IndexError("Такої задачі не існує")

    deleted_todo = todos.pop(number - 1)

    if isinstance(deleted_todo, str):
        deleted_todo = {
            "text": deleted_todo.strip(),
            "deleted_at": time.strftime("%Y-%m-%d %H:%M")
        }
    else:
        deleted_todo["deleted_at"] = time.strftime("%Y-%m-%d %H:%M")

    deleted = functions.get_deleted_todos()
    deleted.append(deleted_todo)

    functions.write_deleted_todos(deleted)
    functions.write_todos(todos)

    return deleted_todo.get("text", "") if isinstance(deleted_todo, dict) else deleted_todo


def latest_todo():
    todos = functions.get_todos()
    if not todos:
        return None
    
    todo = todos[-1]
    if isinstance(todo, dict):
        return todo.get("text", todo.get("task", str(todo))).strip()
    return todo.strip()

def test_todo():
    todos = functions.get_todos()
    return f"TEST: зараз {len(todos)} задач"

def make_archive(name):
    name = name.strip()

    if not name:
        name = "todos-archive"

    timestamp = time.strftime("%Y%m%d-%H%M%S")
    zip_path = pathlib.Path("data", f"{name}-{timestamp}.zip")

    files = [
        "data/todos.json",
        "data/completed_todos.json",
        "data/deleted_todos.json",
    ]

    with zipfile.ZipFile(zip_path, "w") as archive:
        for file_path in files:
            if os.path.exists(file_path):
                archive.write(
                    file_path,
                    arcname=pathlib.Path(file_path).name
                )

    return zip_path

def parse_deadline(raw_deadline):
    raw_deadline = raw_deadline.strip()

    if not raw_deadline:
        return ""

    formats = ["%d-%m-%Y", "%Y-%m-%d", "%d.%m.%Y"]

    for date_format in formats:
        try:
            parsed = time.strptime(raw_deadline, date_format)
            return time.strftime("%d-%m-%Y", parsed)
        except ValueError:
            pass

    raise ValueError("Неправильний формат дати")
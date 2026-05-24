import os
import shutil
import time

import functions
from core import add_todo, edit_todo, complete_todo, delete_todo, backup_todos, parse_deadline, make_archive
from .view import format_todo_display, open_edit_modal, show_error, show_info, open_history_modal
from web.controler import get_all_todos



def refresh_todos(window):
    todos = functions.get_todos()
    window['todos'].update(values=[format_todo_display(t) for t in todos])


def get_selected_todo_index(values):
    selected = values['todos']

    if not selected:
        raise IndexError

    selected_text = selected[0]
    formatted_todos = [format_todo_display(t) for t in functions.get_todos()]

    return formatted_todos.index(selected_text)


def handle_add(window, values):
    text = values['todo_text'].strip()

    if not text:
        show_error('Введіть завдання')
        return

    deadline = values['deadline'].strip()

    try:
        add_todo(text, deadline)
    except ValueError as error:
        show_error(str(error))
        return

    window['todo_text'].update(value='')
    window['deadline'].update(value='')
    refresh_todos(window)


def handle_edit(window, values):
    try:
        idx = get_selected_todo_index(values)
    except (IndexError, ValueError):
        show_error('Оберіть завдання')
        return

    todos = functions.get_todos()
    current = todos[idx]

    if isinstance(current, str):
        current_text = current.strip()
        current_deadline = ''
    else:
        current_text = current.get('text', '')
        current_deadline = current.get('deadline') or ''

    result = open_edit_modal(current_text, current_deadline)

    if result is None:
        return

    new_text = result['text']
    new_deadline = result['deadline']

    if not new_text:
        show_error('Введіть текст завдання')
        return

    try:
        edit_todo(idx + 1, new_text, new_deadline)
    except ValueError as error:
        show_error(str(error))
        return

    window['todo_text'].update(value='')
    window['deadline'].update(value='')
    refresh_todos(window)


def handle_complete(window, values):
    try:
        idx = get_selected_todo_index(values)
        complete_todo(idx + 1)
    except (IndexError, ValueError):
        show_error('Оберіть для початку завдання')
        return

    window['todo_text'].update(value='')
    window['deadline'].update(value='')
    refresh_todos(window)


def handle_delete(window, values):
    try:
        idx = get_selected_todo_index(values)
        deleted = delete_todo(idx + 1)
    except (IndexError, ValueError):
        show_error('Оберіть завдання')
        return

    show_info(f'Завдання "{deleted}" видалено.')
    window['todo_text'].update(value='')
    window['deadline'].update(value='')
    refresh_todos(window)


def handle_select_todo(window, values):
    try:
        idx = get_selected_todo_index(values)
        todo = functions.get_todos()[idx]

        if isinstance(todo, str):
            window['todo_text'].update(value=todo.strip())
            window['deadline'].update(value='')
        else:
            window['todo_text'].update(value=todo.get('text', ''))
            window['deadline'].update(value=todo.get('deadline') or '')

    except (IndexError, ValueError):
        pass


def handle_search(window, values):
    keyword = values['search_input'].strip().lower()

    if not keyword:
        show_error('Введіть слово для пошуку')
        return

    results = []

    for todo in functions.get_todos():
        todo_text = format_todo_display(todo).lower()

        if keyword in todo_text:
            results.append(format_todo_display(todo))

    if not results:
        show_info(f'Нічого не знайдено за запитом "{keyword}"')
        return

    window['todos'].update(values=results)


def handle_search_reset(window, values):
    window['search_input'].update(value='')
    refresh_todos(window)


def handle_backup(window, values):
    os.makedirs('data', exist_ok=True)
    timestamp = time.strftime('%Y%m%d-%H%M%S')
    backup_path = os.path.join('data', f'todos-backup-{timestamp}.json')
    shutil.copy('data/todos.json', backup_path)
    show_info(f'Резервну копію створено:\n{backup_path}')

def handle_show_completed(window, values):
    completed = functions.get_completed_todos()
    open_history_modal("Виконані завдання", completed)


def handle_show_deleted(window, values):
    deleted = functions.get_deleted_todos()
    open_history_modal("Видалені завдання", deleted)
def handle_compress(window, values):
    from gui.view import open_compress_modal

    archive_name = open_compress_modal()

    if archive_name:
        path = make_archive(archive_name)
        show_info(f"Архів створено:\n{path}")


def handle_pdf(window, values):
    """Generate a PDF with todos list and QR-code."""
    try:
        import printer
        import webbrowser
        path = printer.print_todos_to_pdf(functions.get_todos())
        abs_path = os.path.abspath(path)
        webbrowser.open(f"file://{abs_path}")
        show_info(f"PDF створено:\n{abs_path}")
    except Exception as e:
        show_error(f"Помилка створення PDF:\n{e}")


GUI_COMMANDS = {
    'add': handle_add,
    'edit': handle_edit,
    'complete': handle_complete,
    'delete': handle_delete,
    'todos': handle_select_todo,
    'search': handle_search,
    'search_reset': handle_search_reset,
    'backup': handle_backup,
    'show_completed': handle_show_completed,
    'show_deleted': handle_show_deleted,
    'compress': handle_compress,
    'pdf': handle_pdf,
}


def gui_dispatch(event, window, values):
    handler = GUI_COMMANDS.get(event)

    if handler:
        handler(window, values)
    

def remove_todo(index):
    todos = get_all_todos()
    if 0 < index <= len(todos):
        todo_to_remove = todos[index - 1]
        
        with open("deleted_todos.txt", "a", encoding="utf-8") as file:
            file.write(todo_to_remove + "\n")
            
        todos.pop(index - 1)
        
        with open("todos.txt", "w", encoding="utf-8") as file:
            for todo in todos:
                file.write(todo + "\n")

def get_deleted():
    if not os.path.exists("deleted_todos.txt"):
        return []
    with open("deleted_todos.txt", "r", encoding="utf-8") as file:
        return [line.strip() for line in file.readlines() if line.strip()]
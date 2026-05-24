import sys
import os
import ast

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core import (
    show_todos, complete_todo, edit_todo, add_todo, 
    clear_todos, backup_todos, make_archive, search_todos, delete_todo
)
import functions 
import time
import printer

def generate_pdf():
    """Generate PDF of current todos and return a file URL string."""
    path = printer.print_todos_to_pdf(functions.get_todos())
    abs_path = os.path.abspath(path)
    return f"file://{abs_path}"

def clear_all_active_todos():
    todos = functions.get_todos()
    if not todos:
        return False
    deleted = functions.get_deleted_todos()
    now = time.strftime("%Y-%m-%d %H:%M")
    for t in todos:
        if isinstance(t, dict):
            t["deleted_at"] = now
            deleted.append(t)
        else:
            deleted.append({"text": str(t).strip(), "deleted_at": now})
    
    functions.write_deleted_todos(deleted)
    functions.write_todos([])
    return True

def _get_file_path(filename):
    if os.path.exists(filename):
        return os.path.abspath(filename)
    parent_path = os.path.join("..", filename)
    if os.path.exists(parent_path):
        return os.path.abspath(parent_path)
    try:
        f_path = os.path.join(os.path.dirname(os.path.abspath(functions.__file__)), filename)
        if os.path.exists(f_path):
            return os.path.abspath(f_path)
    except:
        pass
    return os.path.abspath(filename)

def _extract_text(item):
    if isinstance(item, dict):
        d = item
    elif isinstance(item, str):
        item_str = item.strip()
        if item_str.startswith("{") and item_str.endswith("}"):
            try:
                d = ast.literal_eval(item_str)
            except:
                return item_str
        else:
            return item_str
    else:
        return str(item).strip()
    
    for key in ['task', 'todo', 'text', 'title', 'задача']:
        if key in d:
            return str(d[key]).strip()
    for v in d.values():
        if isinstance(v, str) and v not in ['completed', 'deleted', 'active', 'True', 'False']:
            return v.strip()
    return str(list(d.values())[0]) if d else str(item)

def create_todo(text, deadline=None): 
    task_text = text.strip()
    if not task_text: 
        return False
    if deadline and deadline.strip():
        task_text += f" (Дедлайн: {deadline.strip()})"
    try:
        add_todo(task_text)
        return True
    except:
        return False

def update_todo(number, text): 
    todos = get_all_todos()
    if not todos or number < 1 or number > len(todos):
        return False  
    if not text.strip():
        return False  
    try:
        edit_todo(number, text.strip())
        return True
    except:
        return False

def finish_todo(number): 
    todos = get_all_todos()
    if not todos or number < 1 or number > len(todos):
        return False  
    try:
        complete_todo(number)
        return True
    except:
        return False

def remove_todo(number): 
    todos = get_all_todos()
    if not todos or number < 1 or number > len(todos):
        return False  
    try:
        delete_todo(number)
        return True
    except:
        return False

def get_all_todos(): 
    try:
        todos = show_todos()
        return todos if todos else []
    except:
        return []

def get_completed(): 
    try:
        return functions.get_completed_todos()
    except:
        return []

def get_deleted():
    try:
        return functions.get_deleted_todos()
    except:
        return []

def restore_completed(index):
    completed = get_completed()
    if not completed or index < 1 or index > len(completed):
        return False  
        
    try:
        item_to_restore = completed.pop(index - 1)
        task_text = _extract_text(item_to_restore)
        
        if task_text:
            add_todo(task_text)
            
        functions.write_completed_todos(completed)
        return True
    except:
        return False

def restore_deleted(index):
    deleted = get_deleted()
    if not deleted or index < 1 or index > len(deleted):
        return False  
        
    try:
        item_to_restore = deleted.pop(index - 1)
        task_text = _extract_text(item_to_restore)
        
        if task_text:
            add_todo(task_text)
            
        functions.write_deleted_todos(deleted)
        return True
    except:
        return False

def delete_permanently_completed(index):
    completed = get_completed()
    if not completed or index < 1 or index > len(completed):
        return False  
    try:
        completed.pop(index - 1)
        functions.write_completed_todos(completed)
        return True
    except:
        return False

def delete_permanently_deleted(index):
    deleted = get_deleted()
    if not deleted or index < 1 or index > len(deleted):
        return False  
    try:
        deleted.pop(index - 1)
        functions.write_deleted_todos(deleted)
        return True
    except:
        return False
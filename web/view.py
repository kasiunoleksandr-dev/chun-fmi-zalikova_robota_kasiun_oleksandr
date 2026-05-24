import streamlit as st
import pandas as pd
import ast
import os
import sys

# Add project root to path so printer module can be found
_project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from web.controler import (
    get_all_todos, create_todo, update_todo, finish_todo, 
    remove_todo, get_completed, get_deleted, 
    restore_completed, restore_deleted,
    delete_permanently_completed, delete_permanently_deleted,
    backup_todos, make_archive, clear_all_active_todos
)

@st.dialog("Очистити все")
def clear_all_dialog():
    st.write("Ви дійсно бажаєте видалити ВСІ активні задачі? Вони будуть переміщені в архів видалених.")
    col1, col2 = st.columns(2)
    if col1.button("Так, очистити", key="btn_clear_yes"):
        clear_all_active_todos()
        st.rerun()
    if col2.button("Я передумав", key="btn_clear_no"):
        st.rerun()

@st.dialog("Підтвердження виконання")
def complete_dialog(i):
    st.write(f"Ви дійсно хочете відмітити цю задачу як виконану?")
    col1, col2 = st.columns(2)
    if col1.button("Так, виконати", key=f"btn_comp_yes_{i}"):
        if finish_todo(i):
            st.rerun()
        else:
            st.error("Помилка виконання.")
    if col2.button("Я передумав", key=f"btn_comp_no_{i}"):
        st.rerun()

@st.dialog("Підтвердження видалення")
def delete_dialog(i):
    st.write(f"Ви дійсно хочете видалити цю задачу?")
    col1, col2 = st.columns(2)
    if col1.button("Так, видалити", key=f"btn_del_yes_{i}"):
        if remove_todo(i):
            st.rerun()
        else:
            st.error("Помилка видалення.")
    if col2.button("Я передумав", key=f"btn_del_no_{i}"):
        st.rerun()

def _get_clean_text(item):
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

def render_app():
    import os
    img_path = os.path.join(os.path.dirname(__file__), "..", "minion.png")
    if os.path.exists(img_path):
        st.sidebar.image(img_path, width="stretch")
    else:
        st.sidebar.title("📌 Навігація")
    
    if "current_page" not in st.session_state:
        st.session_state.current_page = "📋 Активні задачі"

    def on_page_change():
        st.session_state.current_page = st.session_state.navigation_radio

    page = st.sidebar.radio(
        "Оберіть сторінку:", 
        ["📋 Активні задачі", "📊 Статистика", "🗄️ Архів задач", "🖨️ Друк PDF"],
        key="navigation_radio",
        index=["📋 Активні задачі", "📊 Статистика", "🗄️ Архів задач", "🖨️ Друк PDF"].index(st.session_state.current_page),
        on_change=on_page_change
    )
    
    st.sidebar.write("---")
    st.sidebar.subheader("🛠 Інструменти")
    if st.sidebar.button("💾 Створити бекап JSON"):
        path = backup_todos()
        st.sidebar.success(f"Бекап створено: {path}")
        
    if st.sidebar.button("📦 Створити ZIP архів"):
        path = make_archive("todos_archive")
        st.sidebar.success(f"Архів створено: {path}")
        
    if st.sidebar.button("🗑️ Очистити всі активні задачі"):
        clear_all_dialog()
    
    if st.sidebar.button("🖨️ Створити PDF"):
        try:
            import printer
            import functions
            path = printer.print_todos_to_pdf(functions.get_todos())
            abs_path = os.path.abspath(path)
            st.sidebar.success(f"PDF створено: {abs_path}")
        except Exception as e:
            st.sidebar.error(f"Помилка: {e}")

    if st.session_state.current_page == "📋 Активні задачі":
        st.title("📋 Мої Активні Задачі")

        with st.form(key="add_form", clear_on_submit=True):
            new_todo = st.text_input("Нова задача:")
            deadline = st.text_input("Дедлайн (необов'язково):")
            submit_btn = st.form_submit_button("Додати")
            
            if submit_btn:
                if not new_todo or not new_todo.strip():
                    st.error("⚠️ Помилка! Не можна створити порожнє завдання. Напишіть текст.")
                else:
                    if create_todo(new_todo, deadline):
                        st.success("✅ Задачу успішно додано!")
                        st.rerun()
                    else:
                        st.error("❌ Не вдалося зберегти задачу. Спробуйте ще раз.")

        search_query = st.text_input("🔍 Пошук задач:", placeholder="Введіть текст для пошуку...")
        st.write("---")
        
        todos = get_all_todos()
        if todos:
            if search_query:
                filtered_todos = [(i, t) for i, t in enumerate(todos, 1) if search_query.lower() in _get_clean_text(t).lower()]
            else:
                filtered_todos = [(i, t) for i, t in enumerate(todos, 1)]
                
            if not filtered_todos and search_query:
                st.info("За вашим запитом нічого не знайдено.")
            elif filtered_todos:
                for i, todo in filtered_todos:
                    if f"edit_mode_{i}" not in st.session_state:
                        st.session_state[f"edit_mode_{i}"] = False

                clean_text = _get_clean_text(todo)

                col1, col2, col3, col4 = st.columns([0.55, 0.15, 0.15, 0.15])
                with col1:
                    st.write(f"**{i}.** {clean_text}")
                with col2:
                    if st.button("✔️", key=f"finish_{i}", help="Виконати"):
                        complete_dialog(i)
                with col3:
                    if st.button("✏️", key=f"edit_btn_{i}", help="Редагувати"):
                        st.session_state[f"edit_mode_{i}"] = not st.session_state[f"edit_mode_{i}"]
                        st.rerun()
                with col4:
                    if st.button("❌", key=f"delete_{i}", help="Видалити"):
                        delete_dialog(i)

                if st.session_state[f"edit_mode_{i}"]:
                    with st.form(key=f"edit_form_{i}"):
                        updated_input = st.text_input("Редагування тексту задачи:", value=clean_text)
                        col_save, col_cancel = st.columns([0.2, 0.8])
                        with col_save:
                            save_click = st.form_submit_button("💾 Зберегти")
                            
                        if save_click:
                            if not updated_input.strip():
                                st.error("⚠️ Захист від дурня: не можна залишати задачу порожньою!")
                            else:
                                if update_todo(i, updated_input):
                                    st.session_state[f"edit_mode_{i}"] = False
                                    st.rerun()
                                else:
                                    st.error("❌ Помилка оновлення.")
        else:
            st.info("Немає активних задач. Час відпочити! ☕")

    elif st.session_state.current_page == "📊 Статистика":
        st.title("📊 Статистика продуктивності")
        
        todos = get_all_todos()
        completed_tasks = get_completed()
        deleted_tasks = get_deleted()
        
        active_count = len(todos) if todos else 0
        comp_count = len(completed_tasks) if completed_tasks else 0
        del_count = len(deleted_tasks) if deleted_tasks else 0
        
        col_m1, col_m2, col_m3 = st.columns(3)
        col_m1.metric("Активні", active_count)
        col_m2.metric("Виконані", comp_count)
        col_m3.metric("Видалені", del_count)
        
        st.write("---")

        chart_data = pd.DataFrame({
            "Статус": ["Активні", "Виконані", "Видалені"],
            "Кількість": [active_count, comp_count, del_count]
        })
        st.bar_chart(chart_data, x="Статус", y="Кількість", color="#FF5733")

    elif st.session_state.current_page == "🗄️ Архів задач":
        st.title("🗄️ Архів збережених задач")
        
        completed_tasks = get_completed()
        deleted_tasks = get_deleted()
        
        col_arch1, col_arch2 = st.columns(2)
        
        with col_arch1:
            st.subheader("✅ Виконані")
            if completed_tasks:
                for idx, task in enumerate(completed_tasks, 1):
                    task_text = _get_clean_text(task)
                    
                    if f"confirm_del_comp_{idx}" not in st.session_state:
                        st.session_state[f"confirm_del_comp_{idx}"] = False
                    
                    c_text, c_res, c_del = st.columns([0.55, 0.3, 0.15])
                    with c_text:
                        st.write(f"{idx}. {task_text}")
                    with c_res:
                        if st.button("Відновити", key=f"res_comp_{idx}"):
                            if restore_completed(idx):
                                st.rerun()
                            else:
                                st.error("⚠️ Помилка відновлення.")
                    with c_del:
                        if st.button("❌", key=f"del_comp_{idx}", help="Видалити назавжди"):
                            st.session_state[f"confirm_del_comp_{idx}"] = True
                            st.rerun()
                            
                    if st.session_state[f"confirm_del_comp_{idx}"]:
                        st.warning(f"❓ Ви справді хочете видалити задачу №{idx} НАЗАВЖДИ?")
                        cb1, cb2 = st.columns([0.5, 0.5])
                        with cb1:
                            if st.button("👍 Так", key=f"yes_del_comp_{idx}"):
                                if delete_permanently_completed(idx):
                                    st.session_state[f"confirm_del_comp_{idx}"] = False
                                    st.rerun()
                                else:
                                    st.error("❌ Не вдалося видалити.")
                        with cb2:
                            if st.button("👎 Ні", key=f"no_del_comp_{idx}"):
                                st.session_state[f"confirm_del_comp_{idx}"] = False
                                st.rerun()
            else:
                st.caption("Порожньо")

        with col_arch2:
            st.subheader("🗑️ Видалені")
            if deleted_tasks:
                for idx, task in enumerate(deleted_tasks, 1):
                    task_text = _get_clean_text(task)
                    
                    if f"confirm_del_del_{idx}" not in st.session_state:
                        st.session_state[f"confirm_del_del_{idx}"] = False
                    
                    c_text, c_res, c_del = st.columns([0.55, 0.3, 0.15])
                    with c_text:
                        st.write(f"{idx}. {task_text}")
                    with c_res:
                        if st.button("Відновити", key=f"res_del_{idx}"):
                            if restore_deleted(idx):
                                st.rerun()
                            else:
                                st.error("⚠️ Помилка відновлення.")
                    with c_del:
                        if st.button("❌", key=f"del_del_{idx}", help="Видалити назавжди"):
                            st.session_state[f"confirm_del_del_{idx}"] = True
                            st.rerun()
                            
                    if st.session_state[f"confirm_del_del_{idx}"]:
                        st.warning(f"❓ Ви справді хочете видалити задачу №{idx} НАЗАВЖДИ?")
                        cb1, cb2 = st.columns([0.5, 0.5])
                        with cb1:
                            if st.button("👍 Так", key=f"yes_del_del_{idx}"):
                                if delete_permanently_deleted(idx):
                                    st.session_state[f"confirm_del_del_{idx}"] = False
                                    st.rerun()
                                else:
                                    st.error("❌ Не вдалося видалити.")
                        with cb2:
                            if st.button("👎 Ні", key=f"no_del_del_{idx}"):
                                st.session_state[f"confirm_del_del_{idx}"] = False
                                st.rerun()
            else:
                st.caption("Порожньо")

    elif st.session_state.current_page == "🖨️ Друк PDF":
        st.title("🖨️ Друк PDF")
        st.write("Генерація PDF-документу зі списком всіх завдань, їх статусом та QR-кодом.")
        st.write("---")

        try:
            import printer
            import functions
            todos = functions.get_todos()
        except ImportError as e:
            st.error(f"Не вдалося імпортувати модулі: {e}")
            todos = []

        if todos:
            st.subheader("📋 Поточні завдання ({} шт.)".format(len(todos)))
            for idx, t in enumerate(todos, 1):
                text = _get_clean_text(t)
                done = t.get('done', False) if isinstance(t, dict) else False
                status = "✅" if done else "⏳"
                st.write(f"{status} **{idx}.** {text}")
        else:
            st.info("Немає завдань для друку.")

        st.write("---")

        col1, col2 = st.columns([0.3, 0.7])
        with col1:
            if st.button("📄 Створити PDF", type="primary", width="stretch"):
                try:
                    path = printer.print_todos_to_pdf(todos)
                    abs_path = os.path.abspath(path)
                    st.session_state['last_pdf_path'] = abs_path
                    st.rerun()
                except Exception as e:
                    st.error(f"Помилка створення PDF: {e}")

        if 'last_pdf_path' in st.session_state:
            abs_path = st.session_state['last_pdf_path']
            st.success(f"✅ PDF успішно створено!")
            st.code(abs_path, language=None)
            
            # Offer download
            try:
                with open(abs_path, 'rb') as f:
                    pdf_bytes = f.read()
                st.download_button(
                    label="⬇️ Завантажити PDF",
                    data=pdf_bytes,
                    file_name=os.path.basename(abs_path),
                    mime="application/pdf"
                )
            except FileNotFoundError:
                st.warning("Файл не знайдено. Створіть PDF знову.")
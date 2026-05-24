import FreeSimpleGUI as sg


def format_todo_display(todo):
    """Форматує тудушку для відображення у Listbox."""
    if isinstance(todo, str):
        return todo.strip()

    status = "✓" if todo["done"] else "○"
    deadline = f" / {todo['deadline']}" if todo.get("deadline") else ""
    return f"{status}  {todo['text']}{deadline}"


def build_main_layout(todos):
    """Будує головний layout вікна."""
    sg.theme("LightBlue3")

    todo_items = [format_todo_display(t) for t in todos]

    layout = [

        [sg.Push(),
         sg.Text("GUI APP", font=("Helvetica", 20, "bold")),
         sg.Push()],

        [sg.Push(),
         sg.Text("", key="clock", font=("Helvetica", 13)),
         sg.Push()],

        [
            sg.Text("🔍 Пошук:", font=("Helvetica", 12, "bold")),

            sg.Input(
                "",
                key="search_input",
                size=(28, 1),
                font=("Helvetica", 12),
                enable_events=True
            ),

            sg.Button(
                "Шукати",
                key="search",
                font=("Helvetica", 11, "bold"),
                button_color=("white", "#1976D2"),
                size=(10, 1)
            ),

            sg.Button(
                "✕",
                key="search_reset",
                font=("Helvetica", 11, "bold"),
                button_color=("white", "#757575"),
                size=(4, 1)
            ),
        ],

        [
            sg.Listbox(
                values=todo_items,
                key="todos",
                size=(60, 13),
                font=("Helvetica", 13),
                enable_events=True,
                select_mode=sg.LISTBOX_SELECT_MODE_SINGLE,
            ),
        ],

        [
            sg.Text("📝 Завдання:", font=("Helvetica", 12, "bold")),

            sg.Input(
                "",
                key="todo_text",
                size=(40, 1),
                font=("Helvetica", 12)
            ),
        ],

        [
            sg.Text("📅 Дедлайн:", font=("Helvetica", 12, "bold")),

            sg.Input(
                "",
                key="deadline",
                size=(20, 1),
                font=("Helvetica", 12),
                tooltip="YYYY-MM-DD або DD.MM.YYYY"
            ),

            sg.Text(
                "(необов'язково)",
                font=("Helvetica", 10),
                text_color="gray"
            ),
        ],

        [
            sg.Push(),

            sg.Button(
                "➕ Додати",
                key="add",
                font=("Helvetica", 12, "bold"),
                button_color=("white", "#1976D2"),
                size=(14, 1)
            ),

            sg.Button(
                "🖨️ PDF",
                key="pdf",
                font=("Helvetica", 12, "bold"),
                button_color=("white", "#6A1B9A"),
                size=(14, 1)
            ),

            sg.Button(
                "✏️ Редагувати",
                key="edit",
                font=("Helvetica", 12, "bold"),
                button_color=("white", "#455A64"),
                size=(16, 1)
            ),

            sg.Push(),
        ],

        [
            sg.Push(),

            sg.Button(
                "✅ Виконати",
                key="complete",
                font=("Helvetica", 12, "bold"),
                button_color=("white", "#388E3C"),
                size=(14, 1)
            ),

            sg.Button(
                "🗑 Видалити",
                key="delete",
                font=("Helvetica", 12, "bold"),
                button_color=("white", "#D32F2F"),
                size=(16, 1)
            ),

            sg.Push(),
        ],

        [
    sg.Push(),

    sg.Button("📜 Виконані", key="show_completed",
              font=("Helvetica", 11, "bold"),
              button_color=("white", "#00897B"),
              size=(13, 1)),

    sg.Button("🗑 Історія", key="show_deleted",
              font=("Helvetica", 11, "bold"),
              button_color=("white", "#C62828"),
              size=(13, 1)),

    sg.Button("💾 Backup", key="backup",
              font=("Helvetica", 11, "bold"),
              button_color=("white", "#6A1B9A"),
              size=(13, 1)),

    sg.Button("🚪 Вихід", key="exit",
              font=("Helvetica", 11, "bold"),
              button_color=("white", "#424242"),
              size=(13, 1)),

    sg.Push(),
],
    ]

    return layout


def show_error(message):
    sg.popup_error(message, title="Помилка", font=("Helvetica", 13))


def show_info(message):
    sg.popup(message, title="Інформація", font=("Helvetica", 13))


def open_edit_modal(current_text, current_deadline):
    """Модальне вікно для редагування завдання."""
    sg.theme("LightBlue3")

    modal_layout = [

        [sg.Text("Новий текст завдання:", font=("Helvetica", 13))],

        [sg.Input(
            current_text,
            key="new_text",
            size=(40, 1),
            font=("Helvetica", 13)
        )],

        [sg.Text(
            f"Дедлайн (поточний: {current_deadline or 'немає'}):",
            font=("Helvetica", 13)
        )],

        [sg.Input(
            current_deadline or "",
            key="new_deadline",
            size=(20, 1),
            font=("Helvetica", 13),
            tooltip="YYYY-MM-DD або DD.MM.YYYY"
        )],

        [
            sg.Push(),

            sg.Button(
                "Зберегти",
                key="save",
                font=("Helvetica", 12, "bold"),
                button_color=("white", "#1565C0"),
                size=(12, 1)
            ),

            sg.Button(
                "Скасувати",
                key="cancel",
                font=("Helvetica", 12, "bold"),
                size=(12, 1)
            ),

            sg.Push(),
        ],
    ]

    modal = sg.Window(
        "Редагувати завдання",
        modal_layout,
        modal=True,
        finalize=True
    )

    modal["new_text"].Widget.select_range(0, "end")

    while True:
        event, values = modal.read()

        if event == "save":
            result = {
                "text": values["new_text"].strip(),
                "deadline": values["new_deadline"].strip(),
            }

            modal.close()
            return result

        if event in ("cancel", sg.WIN_CLOSED):
            modal.close()
            return None

def open_history_modal(title, todos):
    sg.theme("LightBlue3")

    items = [format_todo_display(todo) for todo in todos]

    layout = [
        [sg.Text(title, font=("Helvetica", 16, "bold"))],

        [sg.Listbox(
            values=items,
            size=(70, 15),
            font=("Helvetica", 12)
        )],

        [
            sg.Push(),
            sg.Button(
                "Закрити",
                key="close",
                font=("Helvetica", 11, "bold"),
                size=(12, 1)
            ),
            sg.Push(),
        ]
    ]

    window = sg.Window(
        title,
        layout,
        modal=True
    )

    while True:
        event, values = window.read()

        if event in ("close", sg.WIN_CLOSED):
            window.close()
            return
        
        
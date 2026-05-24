import os
import json
import time
from pathlib import Path

# PDF generation libraries
from fpdf import FPDF
import qrcode
from io import BytesIO

# Ensure the data directory exists
DATA_DIR = Path('data')
DATA_DIR.mkdir(exist_ok=True)

# Path to a bundled DejaVuSans font that supports Cyrillic
_FONT_DIR = Path(__file__).parent / 'fonts'


def _load_todos() -> list:
    """Load todos from the JSON file used by the core functions.
    The core functions store todos in 'data/todos.json'.
    """
    todos_path = DATA_DIR / 'todos.json'
    if not todos_path.exists():
        return []
    with open(todos_path, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def _format_todo(item) -> str:
    """Return a human-readable string for a single todo.
    Handles both the plain-string format and the dict format used by the rest of the app.
    """
    if isinstance(item, str):
        return item.strip()
    # dict format - may contain keys: text, deadline, done, etc.
    text = item.get('text', item.get('task', str(item)))
    deadline = item.get('deadline')
    
    if item.get('deleted_at'):
        status = '[Видалено]'
    elif item.get('done') or item.get('completed_at'):
        status = '[Виконано]'
    else:
        status = '[В процесі]'
        
    if deadline:
        return f"{status} {text} (до {deadline})"
    return f"{status} {text}"


def _create_qr_code(url: str) -> BytesIO:
    """Generate a QR-code image for *url* and return it as a BytesIO object.
    The image is returned in PNG format suitable for insertion into FPDF.
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=6,
        border=2,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color='black', back_color='white')
    buf = BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    return buf


def _register_unicode_font(pdf: FPDF):
    """Try to register a Unicode font that supports Cyrillic.
    Falls back to Helvetica if no TTF font can be found.
    """
    # Try bundled font first
    candidates = []
    if _FONT_DIR.exists():
        candidates += list(_FONT_DIR.glob('*.ttf'))

    # Common system font paths on Windows
    win_fonts = Path(os.environ.get('WINDIR', r'C:\Windows')) / 'Fonts'
    for name in ('DejaVuSans.ttf', 'arial.ttf', 'times.ttf', 'calibri.ttf'):
        p = win_fonts / name
        if p.exists():
            candidates.append(p)

    for font_path in candidates:
        try:
            pdf.add_font('UniFont', '', str(font_path), uni=True)
            return 'UniFont'
        except Exception:
            continue

    # Fallback - Helvetica (no Cyrillic but won't crash with fpdf2)
    return 'Helvetica'


class TodoPDF(FPDF):
    def __init__(self, orientation='P', unit='mm', format='A4'):
        super().__init__(orientation, unit, format)
        self.set_auto_page_break(auto=True, margin=15)
        self._uni_font = _register_unicode_font(self)

    def header(self):
        self.set_font(self._uni_font, '', 16)
        self.cell(0, 10, 'Список завдань', ln=True, align='C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font(self._uni_font, '', 9)
        self.cell(0, 10, f'Сторінка {self.page_no()}', align='C')

    def add_section(self, title: str, todos: list):
        if not todos:
            return
        self.set_font(self._uni_font, '', 14)
        self.cell(0, 10, title, ln=True)
        self.set_font(self._uni_font, '', 12)
        for idx, item in enumerate(todos, start=1):
            line = f"{idx}. {_format_todo(item)}"
            # Replace chars that basic fonts can't render
            safe_line = line.encode('latin-1', errors='replace').decode('latin-1')
            try:
                self.multi_cell(0, 8, line)
            except UnicodeEncodeError:
                self.multi_cell(0, 8, safe_line)
        self.ln(5)

    def add_qr(self, url: str):
        buf = _create_qr_code(url)
        # Save QR to a temp file because some fpdf versions need a file path
        import tempfile
        tmp = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
        tmp.write(buf.getvalue())
        tmp.close()
        try:
            self.image(tmp.name, x=self.w - 45, y=20, w=35, h=35)
        finally:
            os.unlink(tmp.name)


def print_todos_to_pdf(todos: list | None = None, output_path: str | None = None) -> str:
    """Generate a PDF file with the current todo list and a QR-code.

    Parameters
    ----------
    todos: list | None
        If ``None`` the function will load the todos from ``data/todos.json``.
    output_path: str | None
        Destination file. If omitted a timestamped file ``todos-YYYYMMDD-HHMMSS.pdf``
        is created inside the ``data`` directory.

    Returns
    -------
    str
        Absolute path to the generated PDF file.
    """
    # Fetch all types of tasks
    import functions
    active_todos = todos if todos is not None else functions.get_todos()
    try:
        completed_todos = functions.get_completed_todos()
        deleted_todos = functions.get_deleted_todos()
    except Exception:
        completed_todos = []
        deleted_todos = []

    # Prepare output filename
    timestamp = time.strftime('%Y%m%d-%H%M%S')
    if output_path is None:
        output_path = DATA_DIR / f'todos-{timestamp}.pdf'
    else:
        output_path = Path(output_path)

    pdf = TodoPDF()
    pdf.add_page()

    total_tasks = len(active_todos) + len(completed_todos) + len(deleted_todos)

    # Metadata
    pdf.set_font(pdf._uni_font, '', 10)
    pdf.cell(0, 6, f'Дата: {time.strftime("%d.%m.%Y  %H:%M:%S")}', ln=True)
    pdf.cell(0, 6, f'Загальна кількість завдань: {total_tasks}', ln=True)
    pdf.ln(4)

    # Todo items sections
    pdf.add_section('Активні завдання:', active_todos)
    pdf.add_section('Виконані завдання:', completed_todos)
    pdf.add_section('Видалені завдання:', deleted_todos)

    # QR-code pointing to something else
    pdf.add_qr('Всі задачі під контролем! (Успіхів у програмуванні)')

    pdf.output(str(output_path))
    return str(Path(output_path).resolve())


# When the module is executed directly, generate a PDF for the current data.
if __name__ == '__main__':
    print('Generating PDF...')
    result = print_todos_to_pdf()
    print(f'PDF created: {result}')

# -*- coding: utf-8 -*-
import os
import sys

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

import typer
import core
import functions
import printer

app = typer.Typer()

@app.command()
def add(text: str, deadline: str = ""):
    """Додати нову задачу."""
    core.add_todo(text, deadline)
    typer.echo("Задачу додано")

@app.command()
def show():
    """Показати всі задачі."""
    rows = core.show_todos()
    for row in rows:
        typer.echo(row)

@app.command()
def edit(number: int, text: str, deadline: str = ""):
    """Редагувати задачу."""
    core.edit_todo(number, text, deadline)
    typer.echo("Задачу змінено")

@app.command()
def complete(number: int):
    """Відмітити задачу як виконану."""
    typer.echo(core.complete_todo(number))

@app.command()
def count():
    """Порахувати задачі."""
    typer.echo(core.count_todos())

@app.command()
def clear():
    """Очистити список задач."""
    core.clear_todos()
    typer.echo("Список очищено")

@app.command()
def backup():
    """Створити резервну копію."""
    typer.echo(core.backup_todos())

@app.command()
def search(keyword: str):
    """Знайти задачі за ключовим словом."""
    rows = core.search_todos(keyword)
    for row in rows:
        typer.echo(row)

@app.command()
def delete(number: int):
    """Видалити задачу."""
    typer.echo(core.delete_todo(number))

@app.command()
def latest():
    """Показати останню задачу."""
    typer.echo(core.latest_todo())

@app.command(name="print")
def pdf_print():
    """Створити PDF зі списком задач та QR-кодом."""
    import webbrowser
    path = printer.print_todos_to_pdf(functions.get_todos())
    abs_path = os.path.abspath(path)
    typer.echo(f"PDF створено: file://{abs_path}")
    webbrowser.open(f"file://{abs_path}")

if __name__ == "__main__":
    app()
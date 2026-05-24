import click
import functions
import printer
import core

@click.group()
def app():
    pass

@app.command()
@click.argument("text")
@click.option("--deadline", default="")
def add(text, deadline):
    core.add_todo(text, deadline)
    click.echo("Задачу додано")

@app.command()
def show():
    rows = core.show_todos()
    for row in rows:
        click.echo(row)

@app.command()
@click.argument("number", type=int)
@click.argument("text")
@click.option("--deadline", default="")
def edit(number, text, deadline):
    core.edit_todo(number, text, deadline)
    click.echo("Задачу змінено")

@app.command()
@click.argument("number", type=int)
def complete(number):
    click.echo(core.complete_todo(number))

@app.command()
def count():
    click.echo(core.count_todos())

@app.command()
def clear():
    core.clear_todos()
    click.echo("Список очищено")
@app.command()
def test():
    click.echo(core.test_todo())

@app.command()
def backup():
    click.echo(core.backup_todos())

@app.command()
@click.argument("keyword")
def search(keyword):
    rows = core.search_todos(keyword)
    for row in rows:
        click.echo(row)

@app.command()
@click.argument("number", type=int)
def delete(number):
    click.echo(core.delete_todo(number))

@app.command()
def latest():
    click.echo(core.latest_todo())

@app.command()
def print():
    import os
    import webbrowser
    path = printer.print_todos_to_pdf(functions.get_todos())
    abs_path = os.path.abspath(path)
    click.echo(f"PDF створено: file://{abs_path}")
    webbrowser.open(f"file://{abs_path}")

if __name__ == "__main__":
    app()
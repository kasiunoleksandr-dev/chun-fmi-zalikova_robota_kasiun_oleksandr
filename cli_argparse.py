# -*- coding: utf-8 -*-
import sys
import os
import argparse
# Ensure stdout uses UTF‑8 for Ukrainian text
if sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
import core
import functions
print("ARGPARSE NEW VERSION")
parser = argparse.ArgumentParser()
subparsers = parser.add_subparsers(dest="command")

add_parser = subparsers.add_parser("add")
add_parser.add_argument("text")
add_parser.add_argument("--deadline", default="")

subparsers.add_parser("show")

edit_parser = subparsers.add_parser("edit")
edit_parser.add_argument("number", type=int)
edit_parser.add_argument("text")
edit_parser.add_argument("--deadline", default="")

complete_parser = subparsers.add_parser("complete")
complete_parser.add_argument("number", type=int)

subparsers.add_parser("count")
subparsers.add_parser("clear")
subparsers.add_parser("backup")

search_parser = subparsers.add_parser("search")
search_parser.add_argument("keyword")

delete_parser = subparsers.add_parser("delete")
delete_parser.add_argument("number", type=int)

subparsers.add_parser("latest")
subparsers.add_parser("test")
print_parser = subparsers.add_parser("print")
args = parser.parse_args()


try:
    if args.command == "add":
        core.add_todo(args.text, args.deadline)
        print("Задачу додано")
    elif args.command == "show":
        rows = core.show_todos()
        for row in rows:
            print(row)
    elif args.command == "edit":
        core.edit_todo(args.number, args.text, args.deadline)
        print("Задачу змінено")
    elif args.command == "complete":
        print(core.complete_todo(args.number))
    elif args.command == "count":
        print(core.count_todos())
    elif args.command == "clear":
        core.clear_todos()
        print("Список очищено")
    elif args.command == "backup":
        print(core.backup_todos())
    elif args.command == "print":
        from printer import print_todos_to_pdf
        import webbrowser
        path = print_todos_to_pdf(functions.get_todos())
        abs_path = os.path.abspath(path)
        print(f"PDF створено: file://{abs_path}")
        webbrowser.open(f"file://{abs_path}")
    elif args.command == "search":
        rows = core.search_todos(args.keyword)
        for row in rows:
            print(row)
    elif args.command == "delete":
        print(core.delete_todo(args.number))
    elif args.command == "latest":
        print(core.latest_todo())
    elif args.command == "test":
        print(core.test_todo())
    else:
        parser.print_help()
except Exception as e:
    print(f"Помилка: {e}")

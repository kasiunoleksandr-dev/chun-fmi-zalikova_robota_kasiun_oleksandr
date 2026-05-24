import os
import core
import functions
import printer


def run():
    while True:
        command = input(
            "Type add, show, edit, complete, count, clear, backup, search, delete, latest, print or exit, test: "
        ).strip()

        if not command:
            print("Ви нічого не ввели")
            continue

        try:
            if command.startswith("add "):
                text = command[4:]
                deadline = input("Введи дедлайн (дд-мм-рррр) або Enter: ").strip()
                core.add_todo(text, deadline)
                print("Задачу додано")

            elif command == "show":
                rows = core.show_todos()
                if not rows:
                    print("Список задач пустий")
                else:
                    for row in rows:
                        print(row)

            elif command.startswith("edit "):
                number = int(command[5:])
                new_text = input("Нова задача: ").strip()
                deadline = input("Новий дедлайн (дд-мм-рррр) або Enter: ").strip()
                core.edit_todo(number, new_text, deadline)
                print("Задачу змінено")

            elif command.startswith("complete "):
                number = int(command[9:])
                completed = core.complete_todo(number)
                print(f'Виконано: "{completed}"')

            elif command == "count":
                print(f"Кількість задач: {core.count_todos()}")

            elif command == "clear":
                core.clear_todos()
                print("Список очищено")

            elif command == "backup":
                path = core.backup_todos()
                print(f"Backup створено: {path}")

            elif command.startswith("search "):
                keyword = command[7:]
                rows = core.search_todos(keyword)
                if not rows:
                    print("Нічого не знайдено")
                else:
                    for row in rows:
                        print(row)

            elif command.startswith("delete "):
                number = int(command[7:])
                deleted = core.delete_todo(number)
                print(f'Видалено: "{deleted}"')

            elif command == "latest":
                item = core.latest_todo()
                if item is None:
                    print("Список задач пустий")
                else:
                    print(item)

            elif command == "exit":
                print("Babay!")
                break
            elif command == "test":
                print(core.test_todo())

            elif command == "print":
                path = printer.print_todos_to_pdf(functions.get_todos())
                abs_path = os.path.abspath(path)
                print(f"PDF створено: {abs_path}")

            else:
                print("Невідома команда")
    

        except ValueError as e:
            print(f"Помилка: {e}")
        except IndexError as e:
            print(f"Помилка: {e}")
if __name__ == "__main__":
   run()
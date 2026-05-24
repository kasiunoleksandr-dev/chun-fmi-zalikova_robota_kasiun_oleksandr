import time 
import FreeSimpleGUI as sg

import functions as functions
from .controller import gui_dispatch
from .view import build_main_layout


def main():
    todos = functions.get_todos()
    layout = build_main_layout(todos)
    window = sg.Window('TaskHub — Менеджер завдань', layout, font=('Helvetica', 16))

    while True:
        event, values = window.read(timeout=200)

        if event in ('exit', sg.WIN_CLOSED):
            break

        gui_dispatch(event, window, values)

        window['clock'].update(value=time.strftime("%d.%m.%Y %H:%M:%S"))

    window.close()
    print('Babay!')


if __name__ == '__main__':
    main()

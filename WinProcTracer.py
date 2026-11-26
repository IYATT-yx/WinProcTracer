'''
file: WinProcTracer.py
description: WinProcTracer 窗口进程追溯器
author: IYATT-yx
copyright:  Copyright (c) 2026 IYATT-yx.
            Licensed under the MIT License. See LICENSE file in the project root for full license information.
'''
import tkinter as tk
import os

from inspectorUi import WindowInspectorApp
from buildtime import buildTime

resPath = os.path.dirname(__file__)
iconPath = os.path.join(resPath, 'icon.ico')

def main():
    root = tk.Tk()
    WindowInspectorApp(root)
    root.title(f'WinProcTracer 窗口进程追溯器 By IYATT-yx {buildTime}')
    root.geometry('920x520')
    root.iconbitmap(iconPath)
    root.mainloop()

if __name__ == '__main__':
    main()
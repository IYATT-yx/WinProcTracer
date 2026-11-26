'''
file: inspectorUi.py
description: 交互页面
author: IYATT-yx
copyright:  Copyright (c) 2026 IYATT-yx.
            Licensed under the MIT License. See LICENSE file in the project root for full license information.
'''
import tkinter as tk
from tkinter import ttk
from win32Helper import (
    getCurrentProcessId,
    getCursorPos,
    getParentWindowChain,
    getProcessPath,
    getRootWindow,
    getWindowDetails,
    getWindowFromPoint,
)

class WindowInspectorApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.selfPid = getCurrentProcessId()
        self.topmostVar = tk.BooleanVar(value=True)
        self.lastSnapshotKey = None
        self.root.attributes('-topmost', self.topmostVar.get())
        self.buildUi()
        self.refreshInfo()

    def buildUi(self):
        topBar = ttk.Frame(self.root, padding=(10, 8))
        topBar.pack(fill=tk.X)
        topmostCheck = ttk.Checkbutton(
            topBar,
            text='窗口置顶',
            variable=self.topmostVar,
            command=self.toggleTopmost,
        )
        topmostCheck.pack(side=tk.LEFT, padx=(0, 12))
        copyBtn = ttk.Button(
            topBar,
            text='复制全部',
            command=self.copyAllRows,
        )
        copyBtn.pack(side=tk.LEFT)
        self.coordLabel = ttk.Label(topBar, text='鼠标坐标: (-, -)')
        self.coordLabel.pack(side=tk.RIGHT)
        summaryFrame = ttk.LabelFrame(self.root, text='当前精确窗口进程', padding=(10, 6))
        summaryFrame.pack(fill=tk.X, padx=10, pady=(0, 8))
        self.procLabel = ttk.Label(summaryFrame, text='PID: - | 进程路径: -', anchor=tk.W)
        self.procLabel.pack(fill=tk.X)
        tableFrame = ttk.Frame(self.root, padding=(10, 0, 10, 10))
        tableFrame.pack(fill=tk.BOTH, expand=True)
        columns = ('level', 'hwnd', 'className', 'text', 'ctrlId', 'pid')
        self.tree = ttk.Treeview(tableFrame, columns=columns, show='headings', selectmode='browse')
        headers = {
            'level': ('层级', 90),
            'hwnd': ('HWND', 105),
            'className': ('Class', 200),
            'text': ('Text', 330),
            'ctrlId': ('CtrlID', 75),
            'pid': ('PID', 80),
        }
        for col, (title, width) in headers.items():
            self.tree.heading(col, text=title)
            self.tree.column(col, width=width, anchor=tk.W)
        yScroll = ttk.Scrollbar(tableFrame, orient=tk.VERTICAL, command=self.tree.yview)
        xScroll = ttk.Scrollbar(tableFrame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=yScroll.set, xscrollcommand=xScroll.set)
        self.tree.grid(row=0, column=0, sticky='nsew')
        yScroll.grid(row=0, column=1, sticky='ns')
        xScroll.grid(row=1, column=0, sticky='ew')
        tableFrame.rowconfigure(0, weight=1)
        tableFrame.columnconfigure(0, weight=1)

    def toggleTopmost(self):
        self.root.attributes('-topmost', self.topmostVar.get())

    def formatRow(self, values: tuple) -> str:
        level, hwnd, className, text, ctrlId, pid = values
        return (
            f'[{level}] HWND: {hwnd} | Class: {className} | '
            f'Text: {text!r} | CtrlID: {ctrlId} | PID: {pid}'
        )

    def copyAllRows(self):
        items = self.tree.get_children()
        if not items:
            return
        lines = [self.formatRow(self.tree.item(item, 'values')) for item in items]
        self.root.clipboard_clear()
        self.root.clipboard_append('\n'.join(lines))

    def isSelfTarget(self, hwnd: int, pid: int) -> bool:
        if pid == self.selfPid:
            return True
        selfRootHwnd = getRootWindow(int(self.root.winfo_id()))
        targetRootHwnd = getRootWindow(hwnd)
        return bool(selfRootHwnd and targetRootHwnd == selfRootHwnd)

    def renderRows(self, rows: list, procText: str):
        snapshotKey = (procText, tuple(rows))
        if snapshotKey == self.lastSnapshotKey:
            return
        self.lastSnapshotKey = snapshotKey
        self.procLabel.config(text=procText)
        self.tree.delete(*self.tree.get_children())
        for row in rows:
            self.tree.insert('', tk.END, values=row)

    def refreshInfo(self):
        pt = getCursorPos()
        if pt:
            self.coordLabel.config(text=f'鼠标坐标: ({pt.x}, {pt.y})')
            hwnd = getWindowFromPoint(pt)
            if hwnd:
                info = getWindowDetails(hwnd)
                if not self.isSelfTarget(hwnd, info['pid']):
                    processPath = getProcessPath(info['pid'])
                    parentWindows = getParentWindowChain(hwnd)
                    rows = [
                        (
                            '当前(精确)',
                            f'0x{info['hwnd']:x}',
                            info['className'],
                            info['text'],
                            info['ctrlId'],
                            info['pid'],
                        )
                    ]
                    for idx, winItem in enumerate(parentWindows, start=1):
                        rows.append(
                            (
                                f'父级[{idx}]',
                                f'0x{winItem['hwnd']:x}',
                                winItem['className'],
                                winItem['text'],
                                winItem['ctrlId'],
                                winItem['pid'],
                            )
                        )
                    procText = f'PID: {info['pid']} | 进程路径: {processPath}'
                    self.renderRows(rows, procText)
        self.root.after(1000, self.refreshInfo)

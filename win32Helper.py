'''
file: win32Helper.py
description: Windows 窗口与进程信息查询辅助模块
author: IYATT-yx
copyright:  Copyright (c) 2026 IYATT-yx.
            Licensed under the MIT License. See LICENSE file in the project root for full license information.
'''
import ctypes
from ctypes import wintypes

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
psapi = ctypes.windll.psapi

maxPath = 260
processQueryInformation = 0x0400
processVmRead = 0x0010
processQueryLimitedInformation = 0x1000
gaRoot = 2

user32.GetCursorPos.argtypes = [ctypes.POINTER(wintypes.POINT)]
user32.GetCursorPos.restype = wintypes.BOOL

user32.WindowFromPoint.argtypes = [wintypes.POINT]
user32.WindowFromPoint.restype = wintypes.HWND

user32.GetParent.argtypes = [wintypes.HWND]
user32.GetParent.restype = wintypes.HWND

user32.GetAncestor.argtypes = [wintypes.HWND, wintypes.UINT]
user32.GetAncestor.restype = wintypes.HWND

user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.GetClassNameW.restype = ctypes.c_int

user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.GetWindowTextW.restype = ctypes.c_int if hasattr(ctypes.c_int, 'restype') else ctypes.c_int

user32.GetDlgCtrlID.argtypes = [wintypes.HWND]
user32.GetDlgCtrlID.restype = ctypes.c_int

user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, wintypes.LPDWORD]
user32.GetWindowThreadProcessId.restype = wintypes.DWORD

kernel32.GetCurrentProcessId.argtypes = []
kernel32.GetCurrentProcessId.restype = wintypes.DWORD

kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel32.OpenProcess.restype = wintypes.HANDLE

kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
kernel32.CloseHandle.restype = wintypes.BOOL

psapi.GetModuleFileNameExW.argtypes = [
    wintypes.HANDLE,
    wintypes.HMODULE,
    wintypes.LPWSTR,
    wintypes.DWORD,
]
psapi.GetModuleFileNameExW.restype = wintypes.DWORD

kernel32.QueryFullProcessImageNameW.argtypes = [
    wintypes.HANDLE,
    wintypes.DWORD,
    wintypes.LPWSTR,
    ctypes.POINTER(wintypes.DWORD),
]
kernel32.QueryFullProcessImageNameW.restype = wintypes.BOOL


def getCurrentProcessId() -> int:
    return kernel32.GetCurrentProcessId()

def getCursorPos() -> wintypes.POINT | None:
    pt = wintypes.POINT()
    if user32.GetCursorPos(ctypes.byref(pt)):
        return pt
    return None

def getWindowFromPoint(pt: wintypes.POINT) -> int:
    return user32.WindowFromPoint(pt)

def getRootWindow(hwnd: int) -> int:
    return user32.GetAncestor(hwnd, gaRoot)

def getProcessPath(pid: int) -> str:
    if pid <= 0:
        return '无效 PID'
    hProcess = kernel32.OpenProcess(
        processQueryInformation | processVmRead, False, pid
    )
    if hProcess:
        try:
            buf = ctypes.create_unicode_buffer(maxPath)
            if psapi.GetModuleFileNameExW(hProcess, None, buf, maxPath) != 0:
                return buf.value
            return '无法获取完整路径'
        finally:
            kernel32.CloseHandle(hProcess)
    hProcess = kernel32.OpenProcess(processQueryLimitedInformation, False, pid)
    if hProcess:
        try:
            buf = ctypes.create_unicode_buffer(maxPath)
            size = wintypes.DWORD(maxPath)
            if kernel32.QueryFullProcessImageNameW(hProcess, 0, buf, ctypes.byref(size)) != 0:
                return buf.value
            return '拒绝访问'
        finally:
            kernel32.CloseHandle(hProcess)
    return '拒绝访问'

def getWindowDetails(hwnd: int) -> dict:
    classBuf = ctypes.create_unicode_buffer(256)
    user32.GetClassNameW(hwnd, classBuf, 256)
    textBuf = ctypes.create_unicode_buffer(256)
    user32.GetWindowTextW(hwnd, textBuf, 256)
    ctrlId = user32.GetDlgCtrlID(hwnd)
    pid = wintypes.DWORD(0)
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return {
        'hwnd': hwnd,
        'className': classBuf.value,
        'text': textBuf.value,
        'ctrlId': ctrlId,
        'pid': pid.value,
    }

def getParentWindowChain(startHwnd: int) -> list:
    chain = []
    visited = {startHwnd}
    currentHwnd = startHwnd
    while True:
        nextHwnd = user32.GetParent(currentHwnd)
        if not nextHwnd or nextHwnd in visited:
            rootHwnd = user32.GetAncestor(currentHwnd, gaRoot)
            if rootHwnd and rootHwnd != currentHwnd and rootHwnd not in visited:
                nextHwnd = rootHwnd
            else:
                break
        visited.add(nextHwnd)
        chain.append(getWindowDetails(nextHwnd))
        currentHwnd = nextHwnd
    return chain
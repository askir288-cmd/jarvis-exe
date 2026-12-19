import ctypes
from ctypes import wintypes

class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", wintypes.DWORD),
        ("dwMemoryLoad", wintypes.DWORD),
        ("ullTotalPhys", ctypes.c_uint64),
        ("ullAvailPhys", ctypes.c_uint64),
        ("ullTotalPageFile", ctypes.c_uint64),
        ("ullAvailPageFile", ctypes.c_uint64),
        ("ullTotalVirtual", ctypes.c_uint64),
        ("ullAvailVirtual", ctypes.c_uint64),
        ("sullAvailExtendedVirtual", ctypes.c_uint64),
    ]

class FILETIME(ctypes.Structure):
    _fields_ = [("dwLowDateTime", wintypes.DWORD), ("dwHighDateTime", wintypes.DWORD)]

def _ft_to_int(ft):
    return (ft.dwHighDateTime << 32) + ft.dwLowDateTime

_prev_idle = 0
_prev_kernel = 0
_prev_user = 0

def get_cpu_usage() -> int:
    global _prev_idle, _prev_kernel, _prev_user
    idle, kernel, user = FILETIME(), FILETIME(), FILETIME()
    ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user))
    
    idle_val = _ft_to_int(idle)
    kernel_val = _ft_to_int(kernel)
    user_val = _ft_to_int(user)

    diff_idle = idle_val - _prev_idle
    diff_total = (kernel_val - _prev_kernel) + (user_val - _prev_user)

    _prev_idle, _prev_kernel, _prev_user = idle_val, kernel_val, user_val

    if diff_total == 0:
        return 0
    return max(0, min(100, int(100 * (diff_total - diff_idle) / diff_total)))

def get_ram_usage() -> int:
    mem = MEMORYSTATUSEX()
    mem.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
    return int(mem.dwMemoryLoad)

def get_active_window_title() -> str:
    hwnd = ctypes.windll.user32.GetForegroundWindow()
    length = ctypes.windll.user32.GetWindowTextLengthW(hwnd)
    if length == 0:
        return ""
    buff = ctypes.create_unicode_buffer(length + 1)
    ctypes.windll.user32.GetWindowTextW(hwnd, buff, length + 1)
    return buff.value.lower()

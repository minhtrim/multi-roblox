import sys
import os
import csv
import time
import struct
import threading
import subprocess
import tkinter as tk
from tkinter import messagebox, scrolledtext

if sys.platform != "win32":
    raise SystemExit("Ứng dụng này chỉ hỗ trợ hệ điều hành Windows.")

import ctypes
from ctypes import wintypes

# Bật DPI Awareness để tọa độ cửa sổ & chuột chính xác trên laptop scale 125%/150%
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

# ================= Windows API Setup =================
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
user32 = ctypes.WinDLL("user32", use_last_error=True)
ntdll = ctypes.WinDLL("ntdll")
shell32 = ctypes.WinDLL("shell32")

# --- Kernel32 & Ntdll (Multi-Roblox) ---
CreateMutexW = kernel32.CreateMutexW
CreateMutexW.argtypes = [wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR]
CreateMutexW.restype = wintypes.HANDLE

CloseHandle = kernel32.CloseHandle
CloseHandle.argtypes = [wintypes.HANDLE]
CloseHandle.restype = wintypes.BOOL

OpenProcess = kernel32.OpenProcess
OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
OpenProcess.restype = wintypes.HANDLE

GetCurrentProcess = kernel32.GetCurrentProcess
GetCurrentProcess.argtypes = []
GetCurrentProcess.restype = wintypes.HANDLE

GetCurrentThreadId = kernel32.GetCurrentThreadId
GetCurrentThreadId.argtypes = []
GetCurrentThreadId.restype = wintypes.DWORD

DuplicateHandle = kernel32.DuplicateHandle
DuplicateHandle.argtypes = [
    wintypes.HANDLE,
    wintypes.HANDLE,
    wintypes.HANDLE,
    ctypes.POINTER(wintypes.HANDLE),
    wintypes.DWORD,
    wintypes.BOOL,
    wintypes.DWORD,
]
DuplicateHandle.restype = wintypes.BOOL

NtQuerySystemInformation = ntdll.NtQuerySystemInformation
NtQuerySystemInformation.argtypes = [
    wintypes.ULONG,
    wintypes.LPVOID,
    wintypes.ULONG,
    ctypes.POINTER(wintypes.ULONG),
]
NtQuerySystemInformation.restype = wintypes.ULONG

NtQueryObject = ntdll.NtQueryObject
NtQueryObject.argtypes = [
    wintypes.HANDLE,
    wintypes.ULONG,
    wintypes.LPVOID,
    wintypes.ULONG,
    ctypes.POINTER(wintypes.ULONG),
]
NtQueryObject.restype = wintypes.ULONG

# --- User32 (Window Enum, Focus & SendInput cho Anti-AFK) ---
WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

user32.EnumWindows.argtypes = [WNDENUMPROC, wintypes.LPARAM]
user32.EnumWindows.restype = wintypes.BOOL

user32.IsWindowVisible.argtypes = [wintypes.HWND]
user32.IsWindowVisible.restype = wintypes.BOOL

user32.IsIconic.argtypes = [wintypes.HWND]
user32.IsIconic.restype = wintypes.BOOL

user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
user32.ShowWindow.restype = wintypes.BOOL

user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.GetWindowTextW.restype = ctypes.c_int

user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
user32.GetWindowThreadProcessId.restype = wintypes.DWORD

user32.GetForegroundWindow.argtypes = []
user32.GetForegroundWindow.restype = wintypes.HWND

user32.SetForegroundWindow.argtypes = [wintypes.HWND]
user32.SetForegroundWindow.restype = wintypes.BOOL

user32.BringWindowToTop.argtypes = [wintypes.HWND]
user32.BringWindowToTop.restype = wintypes.BOOL

user32.AttachThreadInput.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.BOOL]
user32.AttachThreadInput.restype = wintypes.BOOL

user32.GetClientRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.GetClientRect.restype = wintypes.BOOL

user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.GetWindowRect.restype = wintypes.BOOL

user32.ClientToScreen.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.POINT)]
user32.ClientToScreen.restype = wintypes.BOOL

user32.GetCursorPos.argtypes = [ctypes.POINTER(wintypes.POINT)]
user32.GetCursorPos.restype = wintypes.BOOL

user32.SetCursorPos.argtypes = [ctypes.c_int, ctypes.c_int]
user32.SetCursorPos.restype = wintypes.BOOL


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    ]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD),
    ]


class _INPUT_UNION(ctypes.Union):
    _fields_ = [
        ("mi", MOUSEINPUT),
        ("ki", KEYBDINPUT),
        ("hi", HARDWAREINPUT),
    ]


class INPUT(ctypes.Structure):
    _anonymous_ = ("u",)
    _fields_ = [
        ("type", wintypes.DWORD),
        ("u", _INPUT_UNION),
    ]


user32.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
user32.SendInput.restype = wintypes.UINT

# Constants
ERROR_ALREADY_EXISTS = 183
CREATE_NO_WINDOW = 0x08000000
PROCESS_DUP_HANDLE = 0x0040
DUPLICATE_CLOSE_SOURCE = 0x00000001
SystemExtendedHandleInformation = 64
ObjectNameInformation = 1
ObjectTypeInformation = 2
STATUS_SUCCESS = 0x00000000
STATUS_INFO_LENGTH_MISMATCH = 0xC0000004

SW_SHOW = 5
SW_MINIMIZE = 6
SW_RESTORE = 9

INPUT_MOUSE = 0
INPUT_KEYBOARD = 1
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
MOUSEEVENTF_RIGHTDOWN = 0x0008
MOUSEEVENTF_RIGHTUP = 0x0010
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_SCANCODE = 0x0008
SCANCODE_SPACE = 0x39

LOCK_NAMES = [
    "ROBLOX_singletonMutex",
    "ROBLOX_singletonEvent",
]

TARGET_KEYWORDS = (
    "roblox_singletonevent",
    "roblox_singletonmutex",
)


class UNICODE_STRING(ctypes.Structure):
    _fields_ = [
        ("Length", wintypes.USHORT),
        ("MaximumLength", wintypes.USHORT),
        ("Buffer", ctypes.c_void_p),
    ]


def is_admin() -> bool:
    try:
        return bool(shell32.IsUserAnAdmin())
    except Exception:
        return False


def get_roblox_pids() -> set[int]:
    pids = set()
    try:
        output = subprocess.check_output(
            ["tasklist", "/FI", "IMAGENAME eq RobloxPlayerBeta.exe", "/FO", "CSV", "/NH"],
            creationflags=CREATE_NO_WINDOW,
            text=True,
            stderr=subprocess.DEVNULL,
        )
        for row in csv.reader(output.splitlines()):
            if len(row) >= 2 and row[0].strip().lower() == "robloxplayerbeta.exe":
                try:
                    pids.add(int(row[1].strip()))
                except ValueError:
                    pass
    except Exception:
        pass
    return pids


def get_roblox_windows() -> list[tuple[int, int]]:
    """Trả về danh sách (hwnd, pid) của các cửa sổ game Roblox đang mở."""
    pids = get_roblox_pids()
    if not pids:
        return []

    found: list[tuple[int, int]] = []
    title_buf = ctypes.create_unicode_buffer(256)

    @WNDENUMPROC
    def _cb(hwnd, lparam):
        if not user32.IsWindowVisible(hwnd):
            return True
        pid = wintypes.DWORD(0)
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if pid.value in pids:
            user32.GetWindowTextW(hwnd, title_buf, 256)
            title = title_buf.value.strip()
            rect = wintypes.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(rect))
            w = rect.right - rect.left
            h = rect.bottom - rect.top
            if title and (user32.IsIconic(hwnd) or (w > 150 and h > 150)):
                found.append((hwnd, pid.value))
        return True

    user32.EnumWindows(_cb, 0)
    return found


def focus_window(hwnd: int) -> bool:
    """Đưa cửa sổ lên trên cùng để Roblox nhận tín hiệu phần cứng."""
    if user32.IsIconic(hwnd):
        user32.ShowWindow(hwnd, SW_RESTORE)
        time.sleep(0.18)

    fg_hwnd = user32.GetForegroundWindow()
    if fg_hwnd == hwnd:
        return True

    cur_tid = GetCurrentThreadId()
    fg_tid = user32.GetWindowThreadProcessId(fg_hwnd, None) if fg_hwnd else 0
    target_tid = user32.GetWindowThreadProcessId(hwnd, None)

    attached_fg = False
    attached_target = False
    try:
        if fg_tid and fg_tid != cur_tid:
            attached_fg = bool(user32.AttachThreadInput(cur_tid, fg_tid, True))
        if target_tid and target_tid != cur_tid and target_tid != fg_tid:
            attached_target = bool(user32.AttachThreadInput(cur_tid, target_tid, True))

        user32.BringWindowToTop(hwnd)
        user32.ShowWindow(hwnd, SW_SHOW)
        user32.SetForegroundWindow(hwnd)
    finally:
        if attached_target:
            user32.AttachThreadInput(cur_tid, target_tid, False)
        if attached_fg:
            user32.AttachThreadInput(cur_tid, fg_tid, False)

    time.sleep(0.12)
    return user32.GetForegroundWindow() == hwnd


def send_anti_afk_input(hwnd: int, mode: str) -> None:
    """Gửi thao tác Anti-AFK (chuột phải / chuột trái / Space) vào cửa sổ Roblox."""
    if mode == "space":
        down = INPUT(type=INPUT_KEYBOARD, ki=KEYBDINPUT(wVk=0, wScan=SCANCODE_SPACE, dwFlags=KEYEVENTF_SCANCODE))
        up = INPUT(
            type=INPUT_KEYBOARD,
            ki=KEYBDINPUT(wVk=0, wScan=SCANCODE_SPACE, dwFlags=KEYEVENTF_SCANCODE | KEYEVENTF_KEYUP),
        )
        user32.SendInput(1, ctypes.byref(down), ctypes.sizeof(INPUT))
        time.sleep(0.08)
        user32.SendInput(1, ctypes.byref(up), ctypes.sizeof(INPUT))
        return

    # Chế độ click chuột giữa vùng hiển thị game
    rect = wintypes.RECT()
    if not user32.GetClientRect(hwnd, ctypes.byref(rect)) or rect.right < 20 or rect.bottom < 20:
        return
    pt = wintypes.POINT(rect.right // 2, rect.bottom // 2)
    user32.ClientToScreen(hwnd, ctypes.byref(pt))

    orig_pos = wintypes.POINT()
    user32.GetCursorPos(ctypes.byref(orig_pos))

    user32.SetCursorPos(pt.x, pt.y)
    time.sleep(0.05)

    down_flag = MOUSEEVENTF_RIGHTDOWN if mode == "right_click" else MOUSEEVENTF_LEFTDOWN
    up_flag = MOUSEEVENTF_RIGHTUP if mode == "right_click" else MOUSEEVENTF_LEFTUP

    down = INPUT(type=INPUT_MOUSE, mi=MOUSEINPUT(dwFlags=down_flag))
    up = INPUT(type=INPUT_MOUSE, mi=MOUSEINPUT(dwFlags=up_flag))
    user32.SendInput(1, ctypes.byref(down), ctypes.sizeof(INPUT))
    time.sleep(0.06)
    user32.SendInput(1, ctypes.byref(up), ctypes.sizeof(INPUT))
    time.sleep(0.04)

    user32.SetCursorPos(orig_pos.x, orig_pos.y)


def _read_unicode_string(buf) -> str:
    us = UNICODE_STRING.from_buffer(buf)
    if us.Buffer and us.Length > 0:
        try:
            return ctypes.wstring_at(us.Buffer, us.Length // 2)
        except Exception:
            return ""
    return ""


def close_roblox_singleton_handles(target_pids: set[int]) -> tuple[list[tuple[int, str]], list[int]]:
    closed = []
    denied_pids = []
    if not target_pids:
        return closed, denied_pids

    buf_size = 1024 * 1024
    buf = None
    for _ in range(8):
        buf = ctypes.create_string_buffer(buf_size)
        ret_len = wintypes.ULONG(0)
        status = NtQuerySystemInformation(
            SystemExtendedHandleInformation,
            buf,
            buf_size,
            ctypes.byref(ret_len),
        )
        if status == STATUS_SUCCESS:
            break
        elif status == STATUS_INFO_LENGTH_MISMATCH:
            buf_size = max(buf_size * 2, ret_len.value + 65536)
        else:
            return closed, denied_pids
    else:
        return closed, denied_pids

    is_64bit = ctypes.sizeof(ctypes.c_void_p) == 8
    ptr_size = 8 if is_64bit else 4
    header_offset = ptr_size * 2
    entry_fmt = "=QQQLHHLL" if is_64bit else "=LLLLHHLL"
    entry_size = struct.calcsize(entry_fmt)

    num_handles = ctypes.c_size_t.from_buffer(buf, 0).value
    max_possible = (len(buf) - header_offset) // entry_size
    num_handles = min(num_handles, max_possible)

    handles_by_pid: dict[int, list[int]] = {}
    view = memoryview(buf)[header_offset : header_offset + num_handles * entry_size]
    for entry in struct.iter_unpack(entry_fmt, view):
        pid = entry[1]
        if pid in target_pids:
            handles_by_pid.setdefault(pid, []).append(entry[2])

    curr_proc = GetCurrentProcess()
    type_buf = ctypes.create_string_buffer(1024)
    name_buf = ctypes.create_string_buffer(2048)

    for pid, handle_vals in handles_by_pid.items():
        h_proc = OpenProcess(PROCESS_DUP_HANDLE, False, pid)
        if not h_proc:
            denied_pids.append(pid)
            continue
        try:
            for h_val in handle_vals:
                dup = wintypes.HANDLE()
                if not DuplicateHandle(h_proc, wintypes.HANDLE(h_val), curr_proc, ctypes.byref(dup), 0, False, 0):
                    continue
                is_target = False
                obj_name = ""
                try:
                    if NtQueryObject(dup, ObjectTypeInformation, type_buf, len(type_buf), None) == STATUS_SUCCESS:
                        type_name = _read_unicode_string(type_buf)
                        if type_name in ("Event", "Mutant"):
                            if NtQueryObject(dup, ObjectNameInformation, name_buf, len(name_buf), None) == STATUS_SUCCESS:
                                obj_name = _read_unicode_string(name_buf)
                                lower_name = obj_name.lower()
                                if any(kw in lower_name for kw in TARGET_KEYWORDS):
                                    is_target = True
                finally:
                    CloseHandle(dup)

                if is_target:
                    tmp = wintypes.HANDLE()
                    if DuplicateHandle(
                        h_proc,
                        wintypes.HANDLE(h_val),
                        curr_proc,
                        ctypes.byref(tmp),
                        0,
                        False,
                        DUPLICATE_CLOSE_SOURCE,
                    ):
                        if tmp.value:
                            CloseHandle(tmp)
                        closed.append((pid, obj_name))
        finally:
            CloseHandle(h_proc)

    return closed, denied_pids


# ================= GUI Application =================
class MultipleRobloxApp:
    ACTION_OPTIONS = {
        "Click chuột phải (An toàn nhất)": "right_click",
        "Click chuột trái (Giữa màn hình)": "left_click",
        "Nhảy - Phím Space (Tránh dùng khi ngồi ghế)": "space",
    }

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Multiple Roblox v3 (Multi + Anti-AFK)")
        self.root.geometry("500x700")
        self.root.minsize(480, 650)
        self.root.configure(bg="#181825")

        self.active = False
        self.handles = []
        self.stop_event = threading.Event()
        self.worker_thread = None
        self._logged_denied: set[int] = set()

        # Trạng thái Anti-AFK
        self.afk_active = False
        self.afk_stop_event = threading.Event()
        self.afk_thread = None
        self.afk_lock = threading.Lock()

        self._build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self._poll_count_loop()

    def _build_ui(self):
        tk.Label(
            self.root,
            text="MULTIPLE ROBLOX v3",
            font=("Segoe UI", 16, "bold"),
            fg="#cdd6f4",
            bg="#181825",
        ).pack(pady=(14, 2))

        admin_status = "Quyền: Administrator (Tốt)" if is_admin() else "Quyền: Thường (Nên chạy Admin)"
        admin_color = "#a6e3a1" if is_admin() else "#f9e2af"
        tk.Label(
            self.root,
            text=admin_status,
            font=("Segoe UI", 9, "bold"),
            fg=admin_color,
            bg="#181825",
        ).pack(pady=(0, 8))

        # Card trạng thái Multi-Roblox
        card = tk.Frame(self.root, bg="#24273a", highlightthickness=1, highlightbackground="#363a4f")
        card.pack(fill="x", padx=20, pady=4)

        self.status_label = tk.Label(
            card,
            text="● Multi-Roblox: CHƯA KÍCH HOẠT",
            font=("Segoe UI", 10, "bold"),
            fg="#f38ba8",
            bg="#24273a",
        )
        self.status_label.pack(pady=(10, 2))

        self.count_label = tk.Label(
            card,
            text="Số cửa sổ Roblox đang chạy: 0",
            font=("Segoe UI", 9),
            fg="#cad3f5",
            bg="#24273a",
        )
        self.count_label.pack(pady=(0, 10))

        # Nút Bật/Tắt Multi-Roblox
        self.toggle_btn = tk.Button(
            self.root,
            text="BẬT CHẾ ĐỘ MULTI-ROBLOX",
            font=("Segoe UI", 10, "bold"),
            fg="#11111b",
            bg="#a6e3a1",
            activebackground="#94e2d5",
            relief="flat",
            cursor="hand2",
            height=2,
            command=self.toggle_multi,
        )
        self.toggle_btn.pack(fill="x", padx=20, pady=(8, 6))

        btn_row = tk.Frame(self.root, bg="#181825")
        btn_row.pack(fill="x", padx=20, pady=(0, 6))

        tk.Button(
            btn_row,
            text="Mở khóa Handle ngay",
            font=("Segoe UI", 9, "bold"),
            fg="#11111b",
            bg="#89b4fa",
            relief="flat",
            cursor="hand2",
            command=self.scan_now,
        ).pack(side="left", fill="x", expand=True, padx=(0, 4))

        tk.Button(
            btn_row,
            text="Đóng hết Roblox",
            font=("Segoe UI", 9, "bold"),
            fg="#cdd6f4",
            bg="#313244",
            relief="flat",
            cursor="hand2",
            command=self.kill_roblox,
        ).pack(side="left", fill="x", expand=True, padx=(4, 0))

        if not is_admin():
            tk.Button(
                self.root,
                text="Khởi động lại với quyền Administrator",
                font=("Segoe UI", 9, "bold"),
                fg="#11111b",
                bg="#f9e2af",
                relief="flat",
                cursor="hand2",
                command=self.restart_as_admin,
            ).pack(fill="x", padx=20, pady=(0, 6))

        # ================= Cụm Anti-AFK Đa Cửa Sổ =================
        afk_card = tk.Frame(self.root, bg="#24273a", highlightthickness=1, highlightbackground="#363a4f")
        afk_card.pack(fill="x", padx=20, pady=(6, 6))

        self.afk_status_label = tk.Label(
            afk_card,
            text="● Anti-AFK (Tất cả acc): ĐANG TẮT",
            font=("Segoe UI", 10, "bold"),
            fg="#f38ba8",
            bg="#24273a",
        )
        self.afk_status_label.pack(pady=(10, 6))

        cfg_row1 = tk.Frame(afk_card, bg="#24273a")
        cfg_row1.pack(fill="x", padx=12, pady=3)
        tk.Label(cfg_row1, text="Chu kỳ lặp (phút):", font=("Segoe UI", 9), fg="#cad3f5", bg="#24273a").pack(
            side="left"
        )
        self.interval_var = tk.StringVar(value="10")
        tk.Spinbox(
            cfg_row1,
            from_=1,
            to=18,
            width=5,
            textvariable=self.interval_var,
            font=("Segoe UI", 9, "bold"),
            bg="#181825",
            fg="#cdd6f4",
            buttonbackground="#313244",
            relief="flat",
        ).pack(side="left", padx=8)
        tk.Label(cfg_row1, text="(Khuyên dùng: 10 - 15 phút)", font=("Segoe UI", 8), fg="#a6adc8", bg="#24273a").pack(
            side="left"
        )

        cfg_row2 = tk.Frame(afk_card, bg="#24273a")
        cfg_row2.pack(fill="x", padx=12, pady=(4, 8))
        tk.Label(cfg_row2, text="Thao tác:", font=("Segoe UI", 9), fg="#cad3f5", bg="#24273a").pack(side="left")
        self.action_var = tk.StringVar(value="Click chuột phải (An toàn nhất)")
        action_menu = tk.OptionMenu(cfg_row2, self.action_var, *self.ACTION_OPTIONS.keys())
        action_menu.config(
            font=("Segoe UI", 9),
            bg="#313244",
            fg="#cdd6f4",
            activebackground="#45475a",
            activeforeground="#ffffff",
            highlightthickness=0,
            relief="flat",
        )
        action_menu["menu"].config(bg="#313244", fg="#cdd6f4")
        action_menu.pack(side="left", padx=8, fill="x", expand=True)

        afk_btn_row = tk.Frame(afk_card, bg="#24273a")
        afk_btn_row.pack(fill="x", padx=12, pady=(0, 10))

        self.afk_toggle_btn = tk.Button(
            afk_btn_row,
            text="BẬT ANTI-AFK",
            font=("Segoe UI", 9, "bold"),
            fg="#11111b",
            bg="#cba6f7",
            activebackground="#b4befe",
            relief="flat",
            cursor="hand2",
            command=self.toggle_afk,
        )
        self.afk_toggle_btn.pack(side="left", fill="x", expand=True, padx=(0, 4))

        tk.Button(
            afk_btn_row,
            text="Test Anti-AFK ngay",
            font=("Segoe UI", 9, "bold"),
            fg="#cdd6f4",
            bg="#313244",
            relief="flat",
            cursor="hand2",
            command=self.test_afk_now,
        ).pack(side="left", fill="x", expand=True, padx=(4, 0))

        # Nhật ký (Log)
        tk.Label(
            self.root,
            text="Nhật ký hoạt động (Log):",
            font=("Segoe UI", 9, "bold"),
            fg="#a6adc8",
            bg="#181825",
        ).pack(anchor="w", padx=20, pady=(4, 2))

        self.log_box = scrolledtext.ScrolledText(
            self.root,
            height=9,
            font=("Consolas", 9),
            bg="#11111b",
            fg="#cdd6f4",
            relief="flat",
            state="disabled",
        )
        self.log_box.pack(fill="both", expand=True, padx=20, pady=(0, 14))
        self.log("Sẵn sàng. Bật Multi-Roblox để mở 2 acc, sau đó bật Anti-AFK để giữ cả 2 không bị văng.")

    def log(self, msg: str):
        ts = time.strftime("%H:%M:%S")
        line = f"[{ts}] {msg}\n"

        def _append():
            self.log_box.config(state="normal")
            self.log_box.insert("end", line)
            self.log_box.see("end")
            self.log_box.config(state="disabled")

        self.root.after(0, _append)

    def restart_as_admin(self):
        params = "" if getattr(sys, "frozen", False) else f'"{os.path.abspath(__file__)}"'
        ret = shell32.ShellExecuteW(None, "runas", sys.executable, params, None, 1)
        if ret > 32:
            self._disable_afk()
            self._disable_multi()
            self.root.destroy()
        else:
            messagebox.showwarning("Bị hủy", "Không thể xin quyền Administrator.")

    def _poll_count_loop(self):
        pids = get_roblox_pids()
        self.count_label.config(text=f"Số cửa sổ Roblox đang chạy: {len(pids)}")
        self.root.after(2000, self._poll_count_loop)

    def kill_roblox(self):
        pids = get_roblox_pids()
        if not pids:
            self.log("Không có tiến trình Roblox nào đang chạy.")
            return
        subprocess.run(
            ["taskkill", "/F", "/IM", "RobloxPlayerBeta.exe"],
            creationflags=CREATE_NO_WINDOW,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        self._logged_denied.clear()
        self.log(f"Đã đóng {len(pids)} tiến trình RobloxPlayerBeta.exe.")

    def scan_now(self):
        threading.Thread(target=self._run_single_scan, args=(True,), daemon=True).start()

    def _run_single_scan(self, verbose: bool = False):
        pids = get_roblox_pids()
        if not pids:
            if verbose:
                self.log("Quét thủ công: Chưa thấy cửa sổ Roblox nào đang mở.")
            return

        closed, denied = close_roblox_singleton_handles(pids)
        for pid, name in closed:
            short_name = name.split("\\")[-1]
            self.log(f"ĐÃ ĐÓNG HANDLE [{short_name}] trong PID {pid}")

        for pid in denied:
            if pid not in self._logged_denied or verbose:
                self._logged_denied.add(pid)
                self.log(f"LỖI Access Denied với PID {pid}. Hãy chạy quyền Administrator!")

        if verbose and not closed and not denied:
            self.log(f"Đã quét {len(pids)} cửa sổ Roblox: Không còn handle khóa nào.")

    def _background_watcher(self):
        while not self.stop_event.is_set():
            self._run_single_scan(verbose=False)
            self.stop_event.wait(1.5)

    def toggle_multi(self):
        if not self.active:
            self._enable_multi()
        else:
            self._disable_multi()

    def _enable_multi(self):
        created = []
        for name in LOCK_NAMES:
            h = CreateMutexW(None, True, name)
            err = ctypes.get_last_error()
            if not h:
                self.log(f"Lỗi không tạo được Mutex {name} (Mã {err}).")
                continue
            created.append(h)
            if err == ERROR_ALREADY_EXISTS:
                self.log(f"Khóa {name} đã tồn tại -> Auto Handle Closer sẽ tự xử lý.")
            else:
                self.log(f"Đã chiếm khóa hệ thống: {name}")

        self.handles = created
        self.active = True
        self.stop_event.clear()
        self._logged_denied.clear()

        self.worker_thread = threading.Thread(target=self._background_watcher, daemon=True)
        self.worker_thread.start()

        self.status_label.config(text="● Multi-Roblox: ĐANG BẢO VỆ (2 LỚP)", fg="#a6e3a1")
        self.toggle_btn.config(text="TẮT CHẾ ĐỘ MULTI-ROBLOX", bg="#f38ba8")
        self.log("Multi-Roblox đã BẬT.")

    def _disable_multi(self):
        self.stop_event.set()
        for h in self.handles:
            CloseHandle(h)
        self.handles.clear()
        self.active = False
        self.status_label.config(text="● Multi-Roblox: CHƯA KÍCH HOẠT", fg="#f38ba8")
        self.toggle_btn.config(text="BẬT CHẾ ĐỘ MULTI-ROBLOX", bg="#a6e3a1")
        self.log("Multi-Roblox đã TẮT.")

    # ================= Logic Anti-AFK =================
    def _get_interval_seconds(self) -> int:
        try:
            mins = int(self.interval_var.get())
            mins = max(1, min(18, mins))
        except ValueError:
            mins = 10
            self.interval_var.set("10")
        return mins * 60

    def _run_anti_afk_cycle(self):
        if not self.afk_lock.acquire(blocking=False):
            return
        try:
            windows = get_roblox_windows()
            if not windows:
                self.log("Anti-AFK: Không tìm thấy cửa sổ Roblox nào đang mở.")
                return

            mode_label = self.action_var.get()
            mode = self.ACTION_OPTIONS.get(mode_label, "right_click")
            prev_fg = user32.GetForegroundWindow()
            touched = 0

            for hwnd, pid in windows:
                was_minimized = bool(user32.IsIconic(hwnd))
                if focus_window(hwnd):
                    send_anti_afk_input(hwnd, mode)
                    touched += 1
                    time.sleep(0.1)
                else:
                    self.log(f"Anti-AFK: Không thể focus cửa sổ PID {pid}.")

                if was_minimized:
                    user32.ShowWindow(hwnd, SW_MINIMIZE)

            # Trả focus lại cửa sổ bạn đang dùng trước đó
            if prev_fg and user32.IsWindowVisible(prev_fg) and not user32.IsIconic(prev_fg):
                focus_window(prev_fg)

            self.log(f"Anti-AFK xong: Đã giữ kết nối cho {touched}/{len(windows)} cửa sổ ({mode}).")
        finally:
            self.afk_lock.release()

    def test_afk_now(self):
        self.log("Đang chạy thử Anti-AFK cho tất cả cửa sổ Roblox...")
        threading.Thread(target=self._run_anti_afk_cycle, daemon=True).start()

    def _afk_loop(self):
        while not self.afk_stop_event.is_set():
            wait_sec = self._get_interval_seconds()
            if self.afk_stop_event.wait(wait_sec):
                break
            self._run_anti_afk_cycle()

    def toggle_afk(self):
        if not self.afk_active:
            self._enable_afk()
        else:
            self._disable_afk()

    def _enable_afk(self):
        mins = self._get_interval_seconds() // 60
        self.afk_active = True
        self.afk_stop_event.clear()
        self.afk_thread = threading.Thread(target=self._afk_loop, daemon=True)
        self.afk_thread.start()
        self.afk_status_label.config(text=f"● Anti-AFK: ĐANG CHẠY (Mỗi {mins} phút)", fg="#a6e3a1")
        self.afk_toggle_btn.config(text="TẮT ANTI-AFK", bg="#f38ba8")
        self.log(f"Đã BẬT Anti-AFK tự động (lặp mỗi {mins} phút cho mọi acc).")

    def _disable_afk(self):
        self.afk_stop_event.set()
        self.afk_active = False
        self.afk_status_label.config(text="● Anti-AFK (Tất cả acc): ĐANG TẮT", fg="#f38ba8")
        self.afk_toggle_btn.config(text="BẬT ANTI-AFK", bg="#cba6f7")
        self.log("Đã TẮT Anti-AFK.")

    def _on_close(self):
        self._disable_afk()
        self._disable_multi()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = MultipleRobloxApp(root)
    root.mainloop()

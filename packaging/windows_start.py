"""Start a Windows build the way Explorer does and report what opened.

`packaging/build.py smoke` runs this with pythonw.exe, so the parent of the build has no
console and no output of its own, as Explorer has none:

    pythonw packaging/windows_start.py EXECUTABLE WINDOW_TITLE REPORT.json

It waits for the program's window, gives a terminal window time to turn up beside it,
closes the program it started, and writes what it saw to REPORT.json. It decides nothing:
problems() does, and build.py prints it. Whatever it started ends when it does.
"""

import ctypes
import json
import subprocess
import sys
import time
import traceback
from pathlib import Path

# The first Windows that reads consoleAllocationPolicy, the manifest setting that gives a
# double-clicked build no console: Windows 11 24H2 and Windows Server 2025.
CONSOLE_POLICY_BUILD = 26100
# Windows Terminal's window, and the older console's.
TERMINAL_CLASSES = ("CASCADIA_HOSTING_WINDOW_CLASS", "ConsoleWindowClass")
# A single-file build unpacks itself and loads every artifact before its window opens.
WINDOW_LIMIT = 180
# Windows Terminal is a program of its own and can open after the window does.
SETTLE = 10
CLOSE_LIMIT = 30
# Everything above, with room for the Python that runs this to start.
TOTAL_LIMIT = WINDOW_LIMIT + SETTLE + CLOSE_LIMIT + 60


def terminals(windows: list[dict]) -> list[dict]:
    """The terminal windows opened for the program. A machine can open others of its own
    meanwhile: GitHub's windows-11-arm runner opened one for wsl.exe during this check."""
    return [window for window in windows if window["class"] in TERMINAL_CLASSES and window["ours"]]


def problems(report: dict) -> list[str]:
    """What is wrong with the start this report describes; empty when nothing is."""
    if report.get("error"):
        return [f"the check itself failed:\n{report['error']}"]
    found = []
    if report["parent_console"]:
        found.append("the check's own process had a console, so this was not a start from Explorer")
    if report["opened_after"] is None:
        ended = report["exit_code"]
        found.append(f"no window opened within {WINDOW_LIMIT} s" if ended is None
                     else f"no window opened: the program ended with exit code {ended}")
    elif not report["still_open"]:
        found.append("the window opened and then went away")
    if report["windows_build"] >= CONSOLE_POLICY_BUILD:
        if report["has_console"]:
            found.append("the program has a console, so a terminal window can open beside it")
        if terminals(report["windows"]):
            found.append("a terminal window opened")
    return found


class JobLimits(ctypes.Structure):
    """Windows' JOBOBJECT_EXTENDED_LIMIT_INFORMATION. Only the flags are used."""
    _fields_ = [("process_time", ctypes.c_int64), ("job_time", ctypes.c_int64),
                ("flags", ctypes.c_uint32), ("min_working_set", ctypes.c_size_t),
                ("max_working_set", ctypes.c_size_t), ("active_processes", ctypes.c_uint32),
                ("affinity", ctypes.c_size_t), ("priority", ctypes.c_uint32),
                ("scheduling", ctypes.c_uint32), ("io_counters", ctypes.c_uint64 * 6),
                ("process_memory", ctypes.c_size_t), ("job_memory", ctypes.c_size_t),
                ("peak_process_memory", ctypes.c_size_t), ("peak_job_memory", ctypes.c_size_t)]


class Desktop:
    """The few Windows calls the check needs."""

    def __init__(self):
        from ctypes import wintypes  # pylint: disable=import-outside-toplevel
        self.types = wintypes
        self.user32 = ctypes.WinDLL("user32", use_last_error=True)
        self.kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32, handle = self.kernel32, wintypes.HANDLE
        kernel32.CreateJobObjectW.restype = handle
        kernel32.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
        kernel32.AssignProcessToJobObject.argtypes = [handle, handle]
        kernel32.SetInformationJobObject.argtypes = [handle, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
        kernel32.GetCurrentProcess.restype = handle
        kernel32.IsProcessInJob.argtypes = [handle, handle, ctypes.POINTER(wintypes.BOOL)]
        kernel32.OpenProcess.restype = handle
        kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel32.CloseHandle.argtypes = [handle]
        kernel32.SetStdHandle.argtypes = [wintypes.DWORD, handle]
        kernel32.GetConsoleWindow.restype = wintypes.HWND
        self.enum_callback = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        self.user32.EnumWindows.argtypes = [self.enum_callback, wintypes.LPARAM]
        self.user32.IsWindowVisible.argtypes = [wintypes.HWND]
        self.user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
        self.user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
        self.user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        self.user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
        # This process joins a job before it starts anything. The program, and the copy of
        # itself a single-file build starts, are then in it from their first moment, so their
        # windows are told from others. The job's only handle is this process's, so when it
        # ends, however it ends, Windows ends them too.
        self.job = kernel32.CreateJobObjectW(None, None)
        limits = JobLimits(flags=0x2000)  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        if not (self.job
                and kernel32.SetInformationJobObject(self.job, 9, ctypes.byref(limits), ctypes.sizeof(limits))
                and kernel32.AssignProcessToJobObject(self.job, kernel32.GetCurrentProcess())):
            raise ctypes.WinError(ctypes.get_last_error())

    def build(self) -> int:
        return sys.getwindowsversion().build  # pylint: disable=no-member

    def forget_output(self) -> bool:
        """Drop any output handles this process was given, so it has none to pass on.
        Returns whether it has a console, which it must not."""
        for number in (-10, -11, -12):
            self.kernel32.SetStdHandle(ctypes.c_uint32(number).value, None)
        return bool(self.kernel32.GetConsoleWindow())

    def start(self, exe: str) -> subprocess.Popen:
        # A new console is what Explorer asks for. stdin, stdout and stderr are left out on
        # purpose: naming any of them, the null device included, gives the program output
        # handles that a double-click does not.
        return subprocess.Popen([exe], creationflags=subprocess.CREATE_NEW_CONSOLE)

    def is_ours(self, pid: int) -> bool:
        process = self.kernel32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not process:
            return False
        inside = self.types.BOOL()
        self.kernel32.IsProcessInJob(process, self.job, ctypes.byref(inside))
        self.kernel32.CloseHandle(process)
        return bool(inside.value)

    def is_for(self, exe: str, facts: dict) -> bool:
        """Whether a window is the program's, or a terminal opened for it. Windows Terminal is
        a process of its own, so its window is known by the title: the program it runs."""
        return self.is_ours(facts["pid"]) or (facts["class"] in TERMINAL_CLASSES
                                              and exe.lower() in facts["title"].lower())

    def windows(self) -> dict[int, dict]:
        """The windows on screen: handle to class, title and process."""
        found = {}

        def keep(window, _):
            if self.user32.IsWindowVisible(window):
                name, title = ctypes.create_unicode_buffer(256), ctypes.create_unicode_buffer(512)
                pid = self.types.DWORD()
                self.user32.GetClassNameW(window, name, 256)
                self.user32.GetWindowTextW(window, title, 512)
                self.user32.GetWindowThreadProcessId(window, ctypes.byref(pid))
                found[window] = {"class": name.value, "title": title.value, "pid": pid.value}
            return True

        self.user32.EnumWindows(self.enum_callback(keep), 0)
        return found

    def has_console(self, pid: int) -> bool:
        """Whether a process has a console, visible or not: only then can one be attached to."""
        if self.kernel32.AttachConsole(pid):
            self.kernel32.FreeConsole()
            return True
        return False

    def ask_to_close(self, window: int) -> None:
        self.user32.PostMessageW(window, 0x0010, 0, 0)  # WM_CLOSE


def watch(desktop: Desktop, exe: str, title: str) -> dict:
    """Start the program, watch what opens, and close it."""
    report = {"windows_build": desktop.build(), "opened_after": None,
              "still_open": False, "has_console": False, "exit_code": None, "windows": []}
    report["parent_console"] = desktop.forget_output()
    before, seen, mine = desktop.windows(), {}, None
    process = desktop.start(exe)
    started = time.monotonic()
    deadline = started + WINDOW_LIMIT
    while time.monotonic() < deadline:
        now = desktop.windows()
        for window, facts in now.items():
            if window not in before:
                known = seen.get(window, {}).get("ours", False)
                seen[window] = {**facts, "ours": known or desktop.is_for(exe, facts)}
        if mine is not None and mine not in now:
            # Not the finished window: the program shows its window, transparent, to measure
            # the screen, and hides it again while it loads (window_area.measure()).
            mine, report["opened_after"] = None, None
            deadline = started + WINDOW_LIMIT
        if mine is None:
            mine = next((window for window in now if window in seen and seen[window]["ours"]
                         and now[window]["class"] == "TkTopLevel" and now[window]["title"] == title), None)
            if mine is not None:
                report["opened_after"] = round(time.monotonic() - started, 1)
                deadline = time.monotonic() + SETTLE
            elif process.poll() is not None:
                # Look a little longer: a terminal can outlive what it was opened for.
                deadline = min(deadline, time.monotonic() + 1)
        time.sleep(0.2)
    report["exit_code"] = process.poll()
    report["windows"] = list(seen.values())
    if mine is not None:
        report["still_open"] = mine in desktop.windows()
        report["has_console"] = any(desktop.has_console(pid)
                                    for pid in {process.pid, seen[mine]["pid"]})
        desktop.ask_to_close(mine)
        try:
            # Closed this way, a single-file build removes what it unpacked.
            process.wait(CLOSE_LIMIT)
        except subprocess.TimeoutExpired:
            pass
    return report


def main(exe: str, title: str, report_file: str) -> int:
    try:
        report = watch(Desktop(), exe, title)
    except Exception:  # pylint: disable=broad-exception-caught
        # pythonw has nowhere to print a traceback, so it goes in the report.
        report = {"error": traceback.format_exc()}
    Path(report_file).write_text(json.dumps(report), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))

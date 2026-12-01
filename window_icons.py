"""Load the original Windows icon at the current monitor's pixel density."""
import sys


def install_window_icons(window, icon_path):
    if sys.platform != "win32":
        return
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.GetAncestor.argtypes = [wintypes.HWND, wintypes.UINT]
    user32.GetAncestor.restype = wintypes.HWND
    user32.GetDpiForWindow.argtypes = [wintypes.HWND]
    user32.GetDpiForWindow.restype = wintypes.UINT
    user32.LoadImageW.argtypes = [wintypes.HINSTANCE, wintypes.LPCWSTR,
                                wintypes.UINT, ctypes.c_int, ctypes.c_int, wintypes.UINT]
    user32.LoadImageW.restype = wintypes.HANDLE
    user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT,
                                  wintypes.WPARAM, wintypes.LPARAM]
    user32.SendMessageW.restype = ctypes.c_ssize_t
    user32.DestroyIcon.argtypes = [wintypes.HANDLE]
    handles = {}
    state = {"dpi": None, "pending": None}

    def apply():
        state["pending"] = None
        if not window.winfo_exists():
            return
        hwnd = user32.GetAncestor(window.winfo_id(), 2)
        dpi = user32.GetDpiForWindow(hwnd) or 96
        if dpi == state["dpi"]:
            return
        for kind, logical_size in ((0, 16), (1, 32)):
            size = round(logical_size * dpi / 96)
            if size not in handles:
                handles[size] = user32.LoadImageW(None, icon_path, 1, size, size, 0x10)
            if handles[size]:
                user32.SendMessageW(hwnd, 0x80, kind, handles[size])  # WM_SETICON
        state["dpi"] = dpi

    def schedule(event=None):
        if event is not None and event.widget is not window:
            return
        if state["pending"] is None:
            state["pending"] = window.after(150, apply)

    def cleanup(event):
        if event.widget is window:
            if state["pending"] is not None:
                window.after_cancel(state["pending"])
            for handle in handles.values():
                if handle:
                    user32.DestroyIcon(handle)

    window.bind("<Configure>", schedule, add="+")
    window.bind("<Destroy>", cleanup, add="+")
    schedule()

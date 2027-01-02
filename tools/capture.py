"""Launch a command on a private desktop, capture its top-level windows with PrintWindow, then kill it.

usage: capture.py <out dir> <seconds to wait> <exe> [args...]

The private desktop keeps the app off the user's screen. Optional environment variables:
  DESK_ALL=1              capture every window on the private desktop, not just the launched process's
                          (an installer whose wizard runs in a child process), and end those processes too
  DESK_RESIZE="x,y,w,h"   restore and move the biggest window before the first capture
  DESK_STDERR=<file>      the app's stdout and stderr go to this file (a failed assertion's message, say)
  DESK_STEPS="..."        semicolon-separated steps run after the first capture, against the biggest
                          window (coordinates are window pixels):
                            click:x,y   dclick:x,y   move:x,y   wait:seconds   snap:name
                            rect   (prints the biggest window's screen rectangle)
                            window:x,y   (later steps go to the top window holding screen point x,y
                                          instead of the biggest, for when a fullscreen video is bigger)
                            down:x,y   drag:dx,dy   up   (a left-button drag; drag offsets are screen
                                                       pixels from the down point, so they still land
                                                       right while the window moves under the pointer)
                            button:Caption   (clicks the child button with that text, & ignored)
                            key:name   (esc, enter, tab, delete, an arrow, a letter or a digit, posted to the
                                        biggest window; an open menu takes it from there, and a menu
                                        translates a letter into its access key)
                            chord:ctrl+o   (a key with ctrl, shift or alt held: the modifiers go into the
                                            window thread's key state, which GetKeyState reads, while the
                                            key is posted to the biggest window; letters, digits and the
                                            key: names work as the last part)
                            wheel:x,y,up|down   (a wheel notch to the deepest window under the point,
                                                 the way Windows routes it to the window under the pointer)
                            dialog:Title|text   (waits for a window whose title holds Title, puts text in
                                                 its first text box and clicks its default button; a file
                                                 dialog's name box and Open)
                            dpi:N   (sends WM_DPICHANGED with dpi N to the biggest window, as Windows does
                                     after a drag to a monitor with another scale; 240 is 250%. The suggested
                                     rectangle is the window's own, scaled)
                            noleave   (hooks the biggest window's thread so it never gets WM_MOUSELEAVE, which
                                       Windows sends after every posted move because the real pointer is
                                       elsewhere; without it hover states and tooltips vanish at once. Builds
                                       build/noleave.dll from tools/noleave.c with MSYS2's gcc the first time)
                          A step that finds no window ends the steps; the app and desktop are still closed.
                          A negative x or y in click, dclick, move and down counts from the right or bottom edge.
"""
import ctypes, os, subprocess, sys, time, uuid
from ctypes import wintypes
from pathlib import Path
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
user32 = ctypes.WinDLL('user32', use_last_error=True)
kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
gdi32 = ctypes.WinDLL('gdi32', use_last_error=True)

user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))

out_dir = Path(sys.argv[1]); out_dir.mkdir(parents=True, exist_ok=True)
wait_s = float(sys.argv[2])
exe = sys.argv[3]
args = sys.argv[4:]

GENERIC_ALL = 0x10000000
user32.CreateDesktopW.restype = wintypes.HANDLE
user32.CreateDesktopW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR, ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p]
name = 'vlcskin_' + uuid.uuid4().hex[:8]
hdesk = user32.CreateDesktopW(name, None, None, 0, GENERIC_ALL, None)
if not hdesk:
    sys.exit(f'CreateDesktop failed {ctypes.get_last_error()}')
user32.SetThreadDesktop.argtypes = [wintypes.HANDLE]
user32.GetThreadDesktop.argtypes = [wintypes.DWORD]
user32.GetThreadDesktop.restype = wintypes.HANDLE
home_desk = user32.GetThreadDesktop(kernel32.GetCurrentThreadId())  # CloseDesktop refuses a desktop a thread is on
if not user32.SetThreadDesktop(hdesk):
    sys.exit(f'SetThreadDesktop failed {ctypes.get_last_error()}')


class STARTUPINFOW(ctypes.Structure):
    _fields_ = [('cb', wintypes.DWORD), ('lpReserved', wintypes.LPWSTR), ('lpDesktop', wintypes.LPWSTR),
                ('lpTitle', wintypes.LPWSTR), ('dwX', wintypes.DWORD), ('dwY', wintypes.DWORD),
                ('dwXSize', wintypes.DWORD), ('dwYSize', wintypes.DWORD), ('dwXCountChars', wintypes.DWORD),
                ('dwYCountChars', wintypes.DWORD), ('dwFillAttribute', wintypes.DWORD), ('dwFlags', wintypes.DWORD),
                ('wShowWindow', wintypes.WORD), ('cbReserved2', wintypes.WORD), ('lpReserved2', ctypes.c_void_p),
                ('hStdInput', wintypes.HANDLE), ('hStdOutput', wintypes.HANDLE), ('hStdError', wintypes.HANDLE)]


class PROCESS_INFORMATION(ctypes.Structure):
    _fields_ = [('hProcess', wintypes.HANDLE), ('hThread', wintypes.HANDLE),
                ('dwProcessId', wintypes.DWORD), ('dwThreadId', wintypes.DWORD)]


def quote(a):
    return '"' + a.replace('"', '\\"') + '"' if (' ' in a or '"' in a or not a) else a


cmd = ' '.join(quote(a) for a in [exe] + args)
si = STARTUPINFOW(); si.cb = ctypes.sizeof(si); si.lpDesktop = 'WinSta0\\' + name
pi = PROCESS_INFORMATION()
BELOW_NORMAL = 0x00004000
kernel32.CreateProcessW.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, ctypes.c_void_p, ctypes.c_void_p, wintypes.BOOL,
                                    wintypes.DWORD, ctypes.c_void_p, wintypes.LPCWSTR, ctypes.POINTER(STARTUPINFOW),
                                    ctypes.POINTER(PROCESS_INFORMATION)]
buf = ctypes.create_unicode_buffer(cmd)
inherit = False
if os.environ.get('DESK_STDERR'):
    import msvcrt
    std_file = open(os.environ['DESK_STDERR'], 'wb')
    std_handle = msvcrt.get_osfhandle(std_file.fileno())
    kernel32.SetHandleInformation(wintypes.HANDLE(std_handle), 1, 1)  # HANDLE_FLAG_INHERIT
    si.dwFlags |= 0x100  # STARTF_USESTDHANDLES
    si.hStdOutput = si.hStdError = std_handle
    inherit = True  # Python opens its own handles non-inheritable, so the child gets only this one
if not kernel32.CreateProcessW(None, buf, None, None, inherit, BELOW_NORMAL, None, None, ctypes.byref(si),
                               ctypes.byref(pi)):
    sys.exit(f'CreateProcess failed {ctypes.get_last_error()}')
print('pid', pi.dwProcessId, 'desktop', name)
time.sleep(wait_s)

WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
user32.EnumDesktopWindows.argtypes = [wintypes.HANDLE, WNDENUMPROC, wintypes.LPARAM]
user32.EnumChildWindows.argtypes = [wintypes.HWND, WNDENUMPROC, wintypes.LPARAM]
user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
user32.IsWindowVisible.argtypes = [wintypes.HWND]
user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.PrintWindow.argtypes = [wintypes.HWND, wintypes.HDC, wintypes.UINT]
user32.GetWindowDC.argtypes = [wintypes.HWND]
user32.GetWindowDC.restype = wintypes.HDC
user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
gdi32.CreateCompatibleDC.argtypes = [wintypes.HDC]; gdi32.CreateCompatibleDC.restype = wintypes.HDC
gdi32.CreateCompatibleBitmap.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int]; gdi32.CreateCompatibleBitmap.restype = wintypes.HBITMAP
gdi32.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]; gdi32.SelectObject.restype = wintypes.HGDIOBJ
gdi32.GetBitmapBits.argtypes = [wintypes.HBITMAP, ctypes.c_long, ctypes.c_void_p]
gdi32.DeleteObject.argtypes = [wintypes.HGDIOBJ]
gdi32.DeleteDC.argtypes = [wintypes.HDC]
user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]

user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                                wintypes.UINT]
user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.RealChildWindowFromPoint.argtypes = [wintypes.HWND, wintypes.POINT]
user32.RealChildWindowFromPoint.restype = wintypes.HWND
user32.ClientToScreen.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.POINT)]
user32.GetDpiForWindow.argtypes = [wintypes.HWND]
user32.GetWindowDpiAwarenessContext.argtypes = [wintypes.HWND]
user32.GetWindowDpiAwarenessContext.restype = ctypes.c_void_p
user32.GetAwarenessFromDpiAwarenessContext.argtypes = [ctypes.c_void_p]


ALL = os.environ.get('DESK_ALL') == '1'
seen_pids = set()


def windows():
    found = []

    def cb(hwnd, _):
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if (ALL or pid.value == pi.dwProcessId) and user32.IsWindowVisible(hwnd):
            found.append(hwnd)
            seen_pids.add(pid.value)
        return True

    user32.EnumDesktopWindows(hdesk, WNDENUMPROC(cb), 0)
    return found


def rect(hwnd):
    r = wintypes.RECT(); user32.GetWindowRect(hwnd, ctypes.byref(r))
    return r.left, r.top, r.right - r.left, r.bottom - r.top


class StepFailed(Exception):
    pass


pinned = None  # a screen point set by the window: step


def biggest():
    found = windows()
    if not found:
        raise StepFailed('no window to send the step to')
    if pinned:
        px, py = pinned
        for hwnd in found:  # z-order, top first
            x, y, w, h = rect(hwnd)
            if x <= px < x + w and y <= py < y + h:
                return hwnd
        raise StepFailed(f'no window at {px},{py}')
    return max(found, key=lambda h: rect(h)[2] * rect(h)[3])


def snap(tag):
    shots = []
    for i, hwnd in enumerate(windows()):
        x, y, w, h = rect(hwnd)
        cls = ctypes.create_unicode_buffer(256); user32.GetClassNameW(hwnd, cls, 256)
        title = ctypes.create_unicode_buffer(256); user32.GetWindowTextW(hwnd, title, 256)
        if w <= 0 or h <= 0 or w > 8000 or h > 8000:
            continue
        wdc = user32.GetWindowDC(hwnd); mdc = gdi32.CreateCompatibleDC(wdc)
        bmp = gdi32.CreateCompatibleBitmap(wdc, w, h); old = gdi32.SelectObject(mdc, bmp)
        ok = user32.PrintWindow(hwnd, mdc, 2)
        data = ctypes.create_string_buffer(w * h * 4); gdi32.GetBitmapBits(bmp, w * h * 4, data)
        img = Image.frombuffer('RGBA', (w, h), data, 'raw', 'BGRA', 0, 1).convert('RGB')
        p = out_dir / f'{tag}win{i}.png'; img.save(p)
        shots.append((x, y, img))
        awareness = user32.GetAwarenessFromDpiAwarenessContext(user32.GetWindowDpiAwarenessContext(hwnd))
        print(f'window {i}: class={cls.value!r} title={title.value!r} rect=({x},{y},{w}x{h}) PrintWindow {ok} -> {p}'
              f' | dpi {user32.GetDpiForWindow(hwnd)} | awareness '
              f'{ {0: "unaware", 1: "system", 2: "per-monitor"}.get(awareness, awareness)}')
        gdi32.SelectObject(mdc, old); gdi32.DeleteObject(bmp); gdi32.DeleteDC(mdc); user32.ReleaseDC(hwnd, wdc)
    # the composite covers only windows on the monitors; skins2 parks some tooltips far off them (0,32728), and a
    # canvas reaching that far runs out of memory. Those still have their own window image above.
    vx, vy = user32.GetSystemMetrics(76), user32.GetSystemMetrics(77)  # SM_XVIRTUALSCREEN, SM_YVIRTUALSCREEN
    vw, vh = user32.GetSystemMetrics(78), user32.GetSystemMetrics(79)  # SM_CXVIRTUALSCREEN, SM_CYVIRTUALSCREEN
    on_screen = []
    for x, y, img in shots:
        if x < vx + vw and x + img.width > vx and y < vy + vh and y + img.height > vy:
            on_screen.append((x, y, img))
        else:
            print(f'window at {x},{y} ({img.width}x{img.height}) is off the monitors, left out of the composite')
    shots = on_screen
    if shots:
        x0 = min(s[0] for s in shots); y0 = min(s[1] for s in shots)
        x1 = max(s[0] + s[2].width for s in shots); y1 = max(s[1] + s[2].height for s in shots)
        canvas = Image.new('RGB', (x1 - x0 + 40, y1 - y0 + 40), (90, 90, 90))
        for (x, y, img) in sorted(shots, key=lambda s: s[2].width * s[2].height, reverse=True):
            canvas.paste(img, (x - x0 + 20, y - y0 + 20))
        canvas.save(out_dir / f'{tag}composite.png'); print('composite', canvas.size)


resize = os.environ.get('DESK_RESIZE')
if resize and windows():
    rx, ry, rw, rh = (int(v) for v in resize.split(','))
    big = biggest()
    user32.ShowWindow(big, 9)  # SW_RESTORE
    user32.SetWindowPos(big, None, rx, ry, rw, rh, 0x0004 | 0x0010)  # NOZORDER | NOACTIVATE
    time.sleep(2.0)
snap('')

WM_MOUSEMOVE, WM_LBUTTONDOWN, WM_LBUTTONUP, WM_LBUTTONDBLCLK, MK_LBUTTON = 0x0200, 0x0201, 0x0202, 0x0203, 0x0001
KEYS = {'esc': 0x1B, 'enter': 0x0D, 'tab': 0x09, 'delete': 0x2E, 'up': 0x26, 'down': 0x28, 'left': 0x25,
        'right': 0x27}
MODIFIERS = {'ctrl': (0x11, 0xA2), 'shift': (0x10, 0xA0), 'alt': (0x12, 0xA4)}  # generic and left virtual keys
user32.AttachThreadInput.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.BOOL]
user32.GetKeyboardState.argtypes = [ctypes.c_void_p]
user32.SetKeyboardState.argtypes = [ctypes.c_void_p]


def window_point(hwnd, arg):
    """'x,y' in window pixels, negative values counted from the right or bottom edge."""
    px, py = (int(v) for v in arg.split(','))
    _, _, w, h = rect(hwnd)
    return (px + w if px < 0 else px), (py + h if py < 0 else py)


def client_lparam(hwnd, sx, sy):
    left, top, _, _ = rect(hwnd)
    return ((sy - top) << 16) | ((sx - left) & 0xFFFF)


user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPCWSTR]
user32.SendMessageTimeoutW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM, wintypes.UINT,
                                       wintypes.UINT, ctypes.POINTER(ctypes.c_size_t)]
user32.GetDlgItem.argtypes = [wintypes.HWND, ctypes.c_int]
user32.GetDlgItem.restype = wintypes.HWND


NOLEAVE_SRC = Path(__file__).resolve().with_name('noleave.c')
NOLEAVE_DLL = NOLEAVE_SRC.parent.parent / 'build' / 'noleave.dll'
hooks = []  # kept so the hooks live as long as this process


def noleave(hwnd):
    """Hook the window's thread so it never handles WM_MOUSELEAVE (see tools/noleave.c)."""
    if not NOLEAVE_DLL.exists() or NOLEAVE_DLL.stat().st_mtime < NOLEAVE_SRC.stat().st_mtime:
        bin_dir = Path(os.environ.get('MSYS2_ROOT', r'C:\msys64')) / 'mingw64' / 'bin'
        NOLEAVE_DLL.parent.mkdir(exist_ok=True)
        env = dict(os.environ, PATH=f'{bin_dir};{os.environ.get("PATH", "")}')
        build = subprocess.run([str(bin_dir / 'gcc.exe'), '-shared', '-O2', '-s', '-o', str(NOLEAVE_DLL),
                                str(NOLEAVE_SRC)], env=env, capture_output=True, text=True)
        if build.returncode:
            raise StepFailed(f'gcc failed: {build.stderr.strip()}')
    dll = ctypes.WinDLL(str(NOLEAVE_DLL), use_last_error=True)
    dll.noleave_install.argtypes = [wintypes.DWORD]
    dll.noleave_install.restype = wintypes.HANDLE
    hook = dll.noleave_install(user32.GetWindowThreadProcessId(hwnd, None))
    if not hook:
        raise StepFailed(f'SetWindowsHookEx failed {ctypes.get_last_error()}')
    hooks.append(hook)


def titled(part, timeout=5.0):
    """The visible top-level window whose title holds part, waiting for it to open."""
    end = time.time() + timeout
    while True:
        for hwnd in windows():
            t = ctypes.create_unicode_buffer(256); user32.GetWindowTextW(hwnd, t, 256)
            if part in t.value:
                return hwnd
        if time.time() > end:
            raise StepFailed(f'no window titled like {part!r}')
        time.sleep(0.1)


def run_step(step):
    global drag, last_drag, pinned
    kind, _, arg = step.partition(':')
    if kind == 'window':
        pinned = tuple(int(v) for v in arg.split(','))
    elif kind == 'wait':
        time.sleep(float(arg))
    elif kind == 'snap':
        snap(arg + '_')
    elif kind == 'noleave':
        noleave(biggest())
    elif kind == 'dpi':
        dpi = int(arg)
        hwnd = biggest()
        x, y, w, h = rect(hwnd)
        old = user32.GetDpiForWindow(hwnd) or 96
        suggested = wintypes.RECT(x, y, x + w * dpi // old, y + h * dpi // old)
        result = ctypes.c_size_t()
        # sent, not posted: Windows only delivers WM_DPICHANGED's rectangle pointer through SendMessage
        if not user32.SendMessageTimeoutW(hwnd, 0x02E0, (dpi << 16) | dpi, ctypes.addressof(suggested),
                                          0x0002, 3000, ctypes.byref(result)):  # SMTO_ABORTIFHUNG
            raise StepFailed(f'WM_DPICHANGED not delivered ({ctypes.get_last_error()})')
        time.sleep(0.6)
    elif kind == 'rect':
        hwnd = biggest()
        cls = ctypes.create_unicode_buffer(256); user32.GetClassNameW(hwnd, cls, 256)
        title = ctypes.create_unicode_buffer(256); user32.GetWindowTextW(hwnd, title, 256)
        print('rect', rect(hwnd), f'hwnd={hwnd:#x} class={cls.value!r} title={title.value!r}')
        for other in windows():
            if other != hwnd and rect(other)[2] * rect(other)[3] >= rect(hwnd)[2] * rect(hwnd)[3]:
                print('  as big:', rect(other), f'hwnd={other:#x}')
    elif kind == 'down':
        hwnd = biggest()
        px, py = window_point(hwnd, arg)
        left, top, _, _ = rect(hwnd)
        drag = (hwnd, left + px, top + py)
        user32.PostMessageW(hwnd, WM_MOUSEMOVE, 0, (py << 16) | px)
        time.sleep(0.15)
        user32.PostMessageW(hwnd, WM_LBUTTONDOWN, MK_LBUTTON, (py << 16) | px)
        time.sleep(0.3)
    elif kind == 'drag':
        hwnd, sx, sy = drag
        dx, dy = (int(v) for v in arg.split(','))
        user32.PostMessageW(hwnd, WM_MOUSEMOVE, MK_LBUTTON, client_lparam(hwnd, sx + dx, sy + dy))
        last_drag = (sx + dx, sy + dy)
        time.sleep(0.4)
    elif kind == 'up':
        hwnd, sx, sy = drag
        ux, uy = last_drag or (sx, sy)
        user32.PostMessageW(hwnd, WM_LBUTTONUP, 0, client_lparam(hwnd, ux, uy))
        drag = last_drag = None
        time.sleep(0.6)
    elif kind == 'wheel':
        sx, sy, direction = arg.split(',')
        top = biggest()
        left, top_y, _, _ = rect(top)
        target = top
        while True:  # descend to the deepest child under the point, in client coordinates of each parent
            org = wintypes.POINT(0, 0); user32.ClientToScreen(target, ctypes.byref(org))
            pt = wintypes.POINT(left + int(sx) - org.x, top_y + int(sy) - org.y)
            child = user32.RealChildWindowFromPoint(target, pt)
            if not child or child == target:
                break
            target = child
        cls = ctypes.create_unicode_buffer(256); user32.GetClassNameW(target, cls, 256)
        delta = 120 if direction == 'up' else -120
        wparam = (delta & 0xFFFF) << 16
        lparam = (((top_y + int(sy)) & 0xFFFF) << 16) | ((left + int(sx)) & 0xFFFF)
        user32.PostMessageW(target, 0x020A, wparam, lparam)  # WM_MOUSEWHEEL, screen coordinates
        print(f'wheel {direction} at {sx},{sy} -> {cls.value!r}')
        time.sleep(0.4)
    elif kind == 'button':
        hits = []

        def child(hwnd, _):
            text = ctypes.create_unicode_buffer(256); user32.GetWindowTextW(hwnd, text, 256)
            if text.value.replace('&', '') == arg and user32.IsWindowVisible(hwnd):
                hits.append(hwnd)
            return True

        user32.EnumChildWindows(biggest(), WNDENUMPROC(child), 0)
        if not hits:
            raise StepFailed(f'no visible button {arg!r}')
        user32.PostMessageW(hits[0], 0x00F5, 0, 0)  # BM_CLICK
        time.sleep(1.0)
    elif kind == 'key':
        vk = KEYS.get(arg.lower()) or (ord(arg.upper()) if len(arg) == 1 and arg.isalnum() else None)
        if vk is None:
            raise StepFailed(f'unknown key {arg!r} (known: {", ".join(KEYS)}, a letter or a digit)')
        hwnd = biggest()
        user32.PostMessageW(hwnd, 0x0100, vk, 1)  # WM_KEYDOWN
        time.sleep(0.05)
        user32.PostMessageW(hwnd, 0x0101, vk, 0xC0000001)  # WM_KEYUP
        time.sleep(0.6)
    elif kind == 'chord':
        *mods, key = arg.lower().split('+')
        vk = KEYS.get(key) or (ord(key.upper()) if len(key) == 1 and key.isalnum() else None)
        if vk is None or not mods or any(m not in MODIFIERS for m in mods):
            raise StepFailed(f'bad chord {arg!r} (modifiers: {", ".join(MODIFIERS)}; key: a letter, digit or key: name)')
        hwnd = biggest()
        target = user32.GetWindowThreadProcessId(hwnd, None)
        me = kernel32.GetCurrentThreadId()
        if not user32.AttachThreadInput(me, target, True):  # the shared input state is what GetKeyState reads
            raise StepFailed(f'AttachThreadInput failed {ctypes.get_last_error()}')
        state = (ctypes.c_ubyte * 256)(); user32.GetKeyboardState(state)
        saved = bytes(state)
        for m in mods:
            for code in MODIFIERS[m]:
                state[code] = 0x80
        user32.SetKeyboardState(state)
        down, up = (0x0104, 0x0105) if 'alt' in mods else (0x0100, 0x0101)  # WM_SYS* when alt is held
        user32.PostMessageW(hwnd, down, vk, 1)
        time.sleep(0.4)  # the window thread reads the key state when it handles the message
        user32.PostMessageW(hwnd, up, vk, 0xC0000001)
        time.sleep(0.4)
        user32.SetKeyboardState((ctypes.c_ubyte * 256).from_buffer_copy(saved))
        user32.AttachThreadInput(me, target, False)
        time.sleep(0.6)
    elif kind == 'dialog':
        part, sep, text = arg.partition('|')
        if not sep:
            raise StepFailed(f'dialog step needs "Title|text", got {arg!r}')
        dlg = titled(part)
        edits = []

        def edit(hwnd, _):
            cls = ctypes.create_unicode_buffer(64); user32.GetClassNameW(hwnd, cls, 64)
            if cls.value == 'Edit' and user32.IsWindowVisible(hwnd):
                edits.append(hwnd)
            return True

        user32.EnumChildWindows(dlg, WNDENUMPROC(edit), 0)
        ok = user32.GetDlgItem(dlg, 1)  # IDOK, a file dialog's Open button
        if not edits or not ok:
            raise StepFailed(f'{part!r} has no text box or default button')
        user32.SendMessageW(edits[0], 0x000C, 0, text)  # WM_SETTEXT
        time.sleep(0.3)
        user32.PostMessageW(ok, 0x00F5, 0, 0)  # BM_CLICK
        time.sleep(1.0)
    elif kind in ('click', 'dclick', 'move'):
        hwnd = biggest()
        px, py = window_point(hwnd, arg)
        lp = (py << 16) | (px & 0xFFFF)
        user32.PostMessageW(hwnd, WM_MOUSEMOVE, 0, lp)
        time.sleep(0.15)
        if kind != 'move':
            user32.PostMessageW(hwnd, WM_LBUTTONDOWN, MK_LBUTTON, lp)
            time.sleep(0.08)
            user32.PostMessageW(hwnd, WM_LBUTTONUP, 0, lp)
        if kind == 'dclick':  # Windows only makes a double-click from real input, so post its second half
            time.sleep(0.08)
            user32.PostMessageW(hwnd, WM_LBUTTONDBLCLK, MK_LBUTTON, lp)
            time.sleep(0.08)
            user32.PostMessageW(hwnd, WM_LBUTTONUP, 0, lp)
        time.sleep(0.6)
    print('step', step)


drag = None  # (hwnd, screen x, screen y) of the button-down point
last_drag = None  # screen point of the latest drag step
try:
    for step in filter(None, (s.strip() for s in os.environ.get('DESK_STEPS', '').split(';'))):
        run_step(step)
except StepFailed as e:
    print('step failed:', e)  # the rest of the steps are skipped, the cleanup below still runs
finally:
    code = wintypes.DWORD()
    if kernel32.GetExitCodeProcess(pi.hProcess, ctypes.byref(code)) and code.value != 259:  # STILL_ACTIVE
        print(f'the app had already exited, code {code.value} (0x{code.value:08X})')
    kernel32.TerminateProcess(pi.hProcess, 0)
    kernel32.WaitForSingleObject(pi.hProcess, 10000)
    kernel32.CloseHandle(pi.hProcess); kernel32.CloseHandle(pi.hThread)
    kernel32.OpenProcess.restype = wintypes.HANDLE
    for pid in seen_pids - {pi.dwProcessId}:
        h = kernel32.OpenProcess(0x0001 | 0x00100000, False, pid)  # PROCESS_TERMINATE | SYNCHRONIZE
        if h:
            kernel32.TerminateProcess(h, 0); kernel32.WaitForSingleObject(h, 10000); kernel32.CloseHandle(h)
    user32.CloseDesktop.argtypes = [wintypes.HANDLE]
    time.sleep(0.5)
    user32.SetThreadDesktop(home_desk)
    print('closed desktop', bool(user32.CloseDesktop(hdesk)))

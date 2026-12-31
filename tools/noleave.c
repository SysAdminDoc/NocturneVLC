/* Hover hook for tools/capture.py's noleave step.
 *
 * Every WM_MOUSEMOVE that capture.py posts makes skins2 call TrackMouseEvent. The real pointer is on
 * another desktop, so Windows posts WM_MOUSELEAVE straight away and the skin hides any hover state or
 * tooltip before it shows. This message hook, set on the window's thread, turns those WM_MOUSELEAVE
 * messages into WM_NULL so hover behaves as it does under a pointer that stays put.
 *
 * Built by capture.py with MSYS2's mingw64 gcc: gcc -shared -O2 -o build/noleave.dll tools/noleave.c
 */
#include <windows.h>

static LRESULT CALLBACK on_message(int code, WPARAM wparam, LPARAM lparam)
{
    if (code == HC_ACTION) {
        MSG *msg = (MSG *)lparam;
        if (msg->message == WM_MOUSELEAVE)
            msg->message = WM_NULL;
    }
    return CallNextHookEx(NULL, code, wparam, lparam);
}

__declspec(dllexport) HHOOK noleave_install(DWORD thread_id)
{
    HMODULE self = NULL;
    if (!GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
                            (LPCWSTR)(void *)on_message, &self))
        return NULL;
    return SetWindowsHookExW(WH_GETMESSAGE, on_message, self, thread_id);
}

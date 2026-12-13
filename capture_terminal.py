import ctypes
import ctypes.wintypes
import subprocess
import time
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "screenshots"
OUT.mkdir(exist_ok=True)


def capture_window(pid, timeout=5):
    hwnd = ctypes.windll.user32.FindWindowW("ConsoleWindowClass", None)
    if not hwnd:
        raise RuntimeError(f"Terminal window not found for PID {pid}")

    rect = ctypes.wintypes.RECT()
    ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect))
    width = rect.right - rect.left
    height = rect.bottom - rect.top

    hdc = ctypes.windll.user32.GetDC(hwnd)
    memdc = ctypes.windll.gdi32.CreateCompatibleDC(hdc)
    bitmap = ctypes.windll.gdi32.CreateCompatibleBitmap(hdc, width, height)
    ctypes.windll.gdi32.SelectObject(memdc, bitmap)

    PW_RENDERFULLCONTENT = 2
    ctypes.windll.user32.PrintWindow(hwnd, memdc, PW_RENDERFULLCONTENT)

    bmi = ctypes.c_char_p(b"")
    bmp_info = ctypes.c_buffer(40)
    ctypes.memmove(bmp_info, bytes(), 0)

    import struct
    ctypes.memmove(bmp_info, struct.pack(
        "<LllHHLLllLL", 40, width, height, 1, 32, 0, 0, 0, 0, 0, 0
    ), 40)

    size = width * height * 4
    pixels = ctypes.create_string_buffer(size)
    ctypes.windll.gdi32.GetDIBits(
        memdc, bitmap, 0, height, pixels, bmp_info, 0
    )

    image = Image.frombuffer("RGBA", (width, height), pixels, "raw", "BGRA", 0, 1)
    image = image.convert("RGB")

    ctypes.windll.gdi32.DeleteObject(bitmap)
    ctypes.windll.gdi32.DeleteDC(memdc)
    ctypes.windll.user32.ReleaseDC(hwnd, hdc)
    return image


screens = {
    "01_environment.png": (
        "python --version & pip list "
        "& whoami & date /t & echo ID=2026201163"
    ),
    "02_load_counts.png": (
        "set PYTHONUTF8=1 && .venv\\Scripts\\python.exe src\\load.py "
        "& whoami & date /t & echo ID=2026201163"
    ),
    "03_scd_versions.png": (
        ".venv\\Scripts\\python.exe -c "
        "\"import duckdb; c=duckdb.connect('star.duckdb', read_only=True); "
        "print(c.execute('SELECT person_id,COUNT(*) FROM dim_person GROUP BY person_id "
        "ORDER BY COUNT(*) DESC LIMIT 3').fetchall())\" "
        "& whoami & date /t & echo ID=2026201163"
    ),
    "04_analytics.png": (
        ".venv\\Scripts\\python.exe src\\run_queries.py "
        "& whoami & date /t & echo ID=2026201163"
    ),
    "05_scd_and_injection.png": (
        ".venv\\Scripts\\python.exe src\\load.py "
        "& whoami & date /t & echo ID=2026201163"
    ),
    "06_explain.png": (
        ".venv\\Scripts\\python.exe -c "
        "\"import duckdb; c=duckdb.connect('star.duckdb', read_only=True); "
        "print(c.execute(\\\"EXPLAIN ANALYZE SELECT i.category,SUM(f.revenue) "
        "FROM fact_event f JOIN dim_item i ON i.item_key=f.item_key "
        "WHERE i.category='A' GROUP BY i.category\\\").fetchall())\" "
        "& whoami & date /t & echo ID=2026201163"
    ),
}


for index, (filename, command) in enumerate(screens.items(), start=1):
    title = f"W3 Screen {index} ID 2026201163"
    full_command = (
        f"title {title} && cd /d \"{ROOT}\" && "
        f"{command} && echo. && echo Son: {title}"
    )
    process = subprocess.Popen(
        ["cmd.exe", "/K", full_command],
        cwd=ROOT,
    )
    time.sleep(5)
    image = capture_window(process.pid)
    image.save(OUT / filename)
    process.terminate()

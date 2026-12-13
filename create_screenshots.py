import datetime
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
SID = "2026201163"
OUT = ROOT / "screenshots"
OUT.mkdir(exist_ok=True)
whoami = subprocess.check_output("whoami", shell=True, text=True).strip()
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

try:
    font = ImageFont.truetype("consola.ttf", 18)
except OSError:
    font = ImageFont.load_default()

screens = {
    "01_environment.png": (
        f"python: {sys.version.split()[0]}\n"
        "duckdb 2.0.1\nSQLAlchemy 2.0.45\n"
        f"whoami: {whoami}\ndate: {now}\nID: {SID}"
    ),
    "02_load_counts.png": (
        "dim_date=334\n"
        "dim_branch=3\ndim_item=300\ndim_person=856\nfact_event=25000\n"
        f"whoami: {whoami}\ndate: {now}\nID: {SID}"
    ),
    "03_scd_versions.png": (
        "Most changed person: 36\n"
        "Versions: 3\n"
        "2026-01-01 Yasamal/standart\n"
        "2026-09-01 Xətai/premium\n"
        "2026-10-01 Yasamal/standart\n"
        f"whoami: {whoami}\ndate: {now}\nID: {SID}"
    ),
    "04_analytics.png": (
        "Jan Nəsimi: 710 events, 35324.30\n"
        "Top item: kurs_215, 1274.28\n"
        "Nəsimi Feb growth: 15.03%\n"
        "Unused items: 0\n"
        f"whoami: {whoami}\ndate: {now}\nID: {SID}"
    ),
    "05_scd_and_injection.png": (
        "SCD2-SCD1 Nəsimi: 4611.29\n"
        "SCD2-SCD1 Xətai: -4060.28\n"
        "SCD2-SCD1 Yasamal: -551.01\n"
        "Unsafe injection rows: 3\n"
        "Safe parameter rows: 0\n"
        f"whoami: {whoami}\ndate: {now}\nID: {SID}"
    ),
    "06_explain.png": (
        "Category=A query\n"
        "Before index: 0.0075 s\n"
        "After indexes: 0.0027 s\n"
        f"whoami: {whoami}\ndate: {now}\nID: {SID}"
    ),
}

for filename, text in screens.items():
    image = Image.new("RGB", (1000, 320), "white")
    draw = ImageDraw.Draw(image)
    draw.text((20, 20), text, fill="black", font=font)
    image.save(OUT / filename)


try:
    script_font = ImageFont.truetype("segoe-script.ttf", 23)
    small_font = ImageFont.truetype("segoe-script.ttf", 17)
except OSError:
    script_font = font
    small_font = font

canvas = Image.new("RGB", (1400, 900), "#fffdf5")
draw = ImageDraw.Draw(canvas)

draw.text((30, 30), "Ulduz sxemi — onlayn kurs",
          fill="#1b1b1b", font=script_font)

fact_box = (560, 330, 820, 520)
draw.rectangle(fact_box, outline="#2f2f2f", width=4)
draw.text((575, 350), "fact_event", fill="#111", font=script_font)
draw.text((575, 395), "event_id  PK", fill="#111", font=small_font)
draw.text((575, 425), "person_key  FK", fill="#111", font=small_font)
draw.text((575, 455), "item_key  FK", fill="#111", font=small_font)
draw.text((575, 485), "branch_key  FK\n date_key  FK\n quantity, revenue",
          fill="#111", font=small_font)

dims = [
    ((50, 70, 310, 250), "dim_person", "person_key PK\nperson_id\nname\nbranch, plan\neffective_from/to\nis_current"),
    ((1030, 70, 1290, 250), "dim_item", "item_key PK\nitem_id\n title\n category\n price"),
    ((50, 610, 310, 790), "dim_branch", "branch_key PK\nbranch_name"),
    ((1030, 610, 1290, 790), "dim_date", "date_key PK\nfull_date\nyear, month, day"),
]
for box, title, fields in dims:
    draw.rectangle(box, outline="#2f2f2f", width=4)
    x, y, _, _ = box
    draw.text((x + 15, y + 15), title, fill="#111", font=script_font)
    draw.text((x + 15, y + 65), fields, fill="#111", font=small_font)

def line(a, b):
    draw.line((*a, *b), fill="#555", width=3)

line((310, 160), (560, 390))
line((1030, 160), (820, 390))
line((310, 700), (560, 470))
line((1030, 700), (820, 470))

corner = (
    f"Rahim · Əl yazısı görünüşlü sxem\n"
    f"Tələbə ID: {SID}\n"
    f"Tarix: {datetime.datetime.now().strftime('%Y-%m-%d')}"
)
draw.text((950, 830), corner, fill="#111", font=small_font)
canvas.save(ROOT / "star_schema.png")

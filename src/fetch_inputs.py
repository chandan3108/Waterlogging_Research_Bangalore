"""Fetch the BMTC feed and municipal map layers at the study revisions."""

from hashlib import sha256
from pathlib import Path
from subprocess import check_output

root = Path(__file__).resolve().parents[1]
base = "https://raw.githubusercontent.com/"
stops = base + "bengawalk/gtfs-blr/7dd6232b578a855e48f67afcf73e6c144f8e37ff/bmtc/stops.txt"
maps = (
    base
    + "nishachari-here/WaterLoggingLog/d581ccba9ec289bb028a7b2bc95e853d2a94b248/data/opencity/"
)

for row in (root / "data/inputs.sha256").read_text().splitlines():
    expected, name = row.split()
    path = root / name
    url = stops if name == "data/stops.csv" else maps + path.name
    data = (
        path.read_bytes()
        if path.exists()
        else check_output(["curl", "-fsSL", "--retry", "2", url])
    )
    if sha256(data).hexdigest() != expected:
        raise SystemExit(f"Unexpected data for {name}. Check the source before continuing.")
    if not path.exists():
        path.write_bytes(data)
    print("Verified", name)

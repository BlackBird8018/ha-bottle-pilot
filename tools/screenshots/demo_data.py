# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

"""Write demo data for the README screenshots: python3 -I demo_data.py <folder>."""

import json
import random
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "custom_components" / "bottle_pilot"))
from feeding import Feeding, summary  # noqa: E402

TZ = ZoneInfo("Europe/Berlin")
NOW = datetime(2026, 12, 20, 6, 40, tzinfo=TZ)


def feedings() -> list[Feeding]:
    """About a week of plausible feedings every three hours or so."""
    rng = random.Random(4)
    out: list[Feeding] = []
    t = NOW - timedelta(days=8)
    while t < NOW - timedelta(minutes=50):
        night = t.hour >= 22 or t.hour < 7
        ml = rng.choice([60, 70, 80] if night else [60, 70, 80, 90])
        breasts = rng.choice(["", "", "L", "R", "LR"])
        out.append(Feeding(f"f{len(out)}", t.astimezone(timezone.utc), breasts, ml))
        t += timedelta(minutes=rng.choice([170, 180, 190, 200, 215, 225]))
    return out


def snapshot(warmer: dict, fs: list[Feeding]) -> dict:
    """Same shape as BottlePilotCoordinator.snapshot()."""
    return {
        "entry_id": "demo",
        "nursing": True,
        "volumes": [30, 60, 90, 120],
        "volume": 90,
        "mode": "precise",
        "fridge": False,
        "warmer": warmer,
        "leftover": None,
        "learning": {"probes": 0},
        "suggestion": None,
        "log": [f.as_dict() for f in sorted(fs, key=lambda f: f.time, reverse=True)],
        "stats": summary(fs, NOW.astimezone(timezone.utc), TZ, True),
    }


def main(folder: Path) -> None:
    fs = feedings()
    heating = {
        "running": True, "phase": "heating", "power": 104.2, "plug_available": True,
        "ml": 90, "mode": "precise", "manual": False, "bottle": 29.4, "bath": 46.8,
        "progress": 0.46, "target": 37.5,
        "started": (NOW - timedelta(minutes=4)).isoformat(),
        "eta": (NOW + timedelta(minutes=5)).isoformat(), "ready_at": None, "done_at": None,
    }
    idle = {"running": False, "phase": "idle", "power": 0, "plug_available": True}
    data = {"now": NOW.isoformat(), "heating": snapshot(heating, fs), "idle": snapshot(idle, fs)}
    (folder / "data.json").write_text(json.dumps(data))


if __name__ == "__main__":
    main(Path(sys.argv[1]))

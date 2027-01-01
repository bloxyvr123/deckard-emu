"""Saved per-game settings shared by the local Linux and Windows launchers."""
import json
from pathlib import Path
import re
import sys

OPTIONS = Path("/home/stearlight/.config/stearlight/games.json")
PREFIXES = ("STEARLIGHT_", "DXVK_", "PROTON_")


def apply_options(environment, appid, path=OPTIONS):
    """Add defaults, then per-game values. Steam launch options take precedence."""
    try:
        saved = json.loads(path.read_text())
        merged = {**saved.get("default", {}), **saved.get(appid, {})}
    except FileNotFoundError:
        return
    except (OSError, ValueError, AttributeError, TypeError) as error:
        print(f"Stearlight: ignoring game settings: {error}", file=sys.stderr)
        return
    for name, value in merged.items():
        if name.startswith(PREFIXES) and isinstance(value, str):
            environment.setdefault(name, value)


def panel(environment, rate=60):
    """Return the 2D game panel's width, height and frame rate."""
    profile = environment.get("STEARLIGHT_QUEST_GAME_PROFILE", "1") != "0"
    width, height = (960, 540) if profile else (1280, 720)
    size = re.fullmatch(r"(\d{3,4})x(\d{3,4})", environment.get("STEARLIGHT_PANEL_SIZE", ""))
    if size and 320 <= int(size[1]) <= 1920 and 240 <= int(size[2]) <= 1200:
        width, height = int(size[1]), int(size[2])
    limit = environment.get("STEARLIGHT_PANEL_FPS", "")
    if limit.isdecimal() and 15 <= int(limit) <= 120:
        rate = int(limit)
    return width, height, rate

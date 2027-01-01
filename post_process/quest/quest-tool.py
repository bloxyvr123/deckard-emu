#!/usr/bin/env python3
"""Manage games on an installed Stearlight OS from a PC over ADB."""
import argparse
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys

PACKAGE = "net.stearlight.quest"
STEAM = "files/rootfs/opt/steam"
SETTINGS = "files/rootfs/home/stearlight/.config/stearlight/games.json"
LAUNCHERS = ("game_options.py", "proton-game-launcher.py", "fex-game-launcher.py")
SETTING = {"mode": "STEARLIGHT_GAME_MODE", "size": "STEARLIGHT_PANEL_SIZE", "fps": "STEARLIGHT_PANEL_FPS",
           "profile": "STEARLIGHT_QUEST_GAME_PROFILE"}
VALID = {"mode": r"auto|vr|flat", "size": r"\d{3,4}x\d{3,4}", "fps": r"\d{2,3}", "profile": r"0|1"}
HINTS = (
    ("Failed to initialize Wine helper buffer", "The game's anti-cheat cannot start on this headset. This is not fixable here."),
    ("protected online games may refuse", "The game includes anti-cheat software, which may block it."),
    ("OpenXR runtime missing", "SteamVR's OpenXR runtime was not found. Reinstall or update Stearlight."),
    ("must finish downloading", "Steam is still downloading the game's runtime. Wait, then launch again."),
    ("Steam ARM64 platform is not installed", "Steam is still downloading Proton's runtime. Wait, then launch again."),
    ("did not release", "Background audio was slow to stop. Restart Stearlight and retry."),
)


class Quest:
    def __init__(self, adb):
        self.adb = adb

    def app(self, *command, data=None):
        remote = shlex.join(("run-as", PACKAGE, *command))
        return subprocess.run([self.adb, "exec-out" if data is None else "shell", remote],
                              input=data, capture_output=True)

    def read(self, path):
        result = self.app("sh", "-c", 'test -f "$1" && cat "$1"', "sh", path)
        return result.stdout.decode("utf-8", "replace") if result.returncode == 0 and result.stdout else None

    def write(self, path, data):
        script = 'mkdir -p "${1%/*}" && cat > "$1.next" && mv "$1.next" "$1"'
        result = self.app("sh", "-c", script, "sh", path, data=data)
        saved = self.app("cat", path)
        if result.returncode or saved.stdout != data:
            raise SystemExit("Could not write to the headset: " + result.stderr.decode("utf-8", "replace").strip())

    def check(self):
        try:
            state = subprocess.run([self.adb, "get-state"], capture_output=True, text=True)
        except FileNotFoundError:
            raise SystemExit("adb was not found. Install Android platform-tools or pass --adb PATH.")
        if state.returncode:
            raise SystemExit("No headset found. Connect one Quest by USB and accept the prompt inside it.")
        # exec-out does not report the remote exit status; shell does.
        if self.app("ls", "files/rootfs/opt/quest", data=b"").returncode:
            raise SystemExit("Open Stearlight OS once on the headset and let it finish installing.")


def manifest_value(text, key):
    match = re.search(r'"' + key + r'"\s+"([^"]*)"', text or "")
    return match[1] if match else None


def games(quest):
    listing = quest.app("sh", "-c", f'cat {STEAM}/steamapps/appmanifest_*.acf').stdout.decode("utf-8", "replace")
    found = []
    for block in listing.split('"AppState"')[1:]:
        appid, name = manifest_value(block, "appid"), manifest_value(block, "name")
        if appid and name and not re.match(r"Proton |Steam Linux Runtime|Steamworks Common|FEX|Lepton|SteamVR", name):
            found.append((appid, name, int(manifest_value(block, "StateFlags") or 0) == 4))
    return sorted(found, key=lambda game: game[1].lower())


def diagnose(log, compatibility, appid):
    if log is None:
        lines = [line for line in (compatibility or "").splitlines() if appid in line]
        if any("lepton" in line.lower() for line in lines):
            return ["Steam chose the Android version, which Stearlight cannot run. "
                    "Select a Proton ARM64 version in the game's Properties > Compatibility."]
        return ["Proton never started this game since Stearlight opened. Linux games do not use this log. For a "
                "Windows game, select a Proton ARM64 version in Properties > Compatibility, then restart Stearlight."]
    return [hint for text, hint in HINTS if text in log] or ["No known problem found. Share the saved logs to investigate."]


def save_logs(quest, appid, output):
    output.mkdir(parents=True, exist_ok=True)
    sources = {"proton.log": f"files/tmp/quest-proton-{appid}.log", "proton-debug.log": f"files/tmp/steam-{appid}.log",
               "compat_log.txt": f"{STEAM}/logs/compat_log.txt", "gameprocess_log.txt": f"{STEAM}/logs/gameprocess_log.txt",
               "vrserver.txt": f"{STEAM}/logs/vrserver.txt", "headset-profile.txt": "files/state/headset-profile",
               "linux-backend.txt": "files/state/linux-backend"}
    contents = {name: quest.read(path) for name, path in sources.items()}
    for name, text in contents.items():
        if text is not None:
            (output / name).write_text(text[-2_000_000:], encoding="utf-8")
    return diagnose(contents["proton.log"], contents["compat_log.txt"], appid)


def settings(quest, appid, values):
    text = quest.read(SETTINGS)
    try:
        saved = json.loads(text) if text else {}
        if not isinstance(saved, dict):
            raise ValueError("expected an object")
    except ValueError as error:
        raise SystemExit(f"The saved game settings are damaged ({error}); nothing was changed.")
    game = saved.setdefault(appid, {})
    for value in values:
        name, separator, setting = value.partition("=")
        if name not in SETTING or not separator or (setting and not re.fullmatch(VALID[name], setting)):
            raise SystemExit(f"Invalid setting: {value}. Use mode=auto|vr|flat, size=1280x720, fps=60 or profile=0|1.")
        if setting:
            game[SETTING[name]] = setting
        else:
            game.pop(SETTING[name], None)
    if values:
        if not game:
            del saved[appid]
        quest.write(SETTINGS, (json.dumps(saved, indent=1) + "\n").encode())
    return game


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", default=os.environ.get("ADB", "adb"))
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("update", help="install this checkout's game launchers without rebuilding the APK")
    commands.add_parser("games", help="list installed games and their app IDs")
    logs = commands.add_parser("logs", help="save a game's logs and explain known problems")
    logs.add_argument("appid")
    logs.add_argument("--output", type=Path)
    option = commands.add_parser("set", help="show or change settings, e.g. set 1533390 mode=vr fps=72 size=")
    option.add_argument("appid", help="Steam app ID, or default for every game")
    option.add_argument("values", nargs="*")
    args = parser.parse_args()
    if not re.fullmatch(r"\d+" if args.command == "logs" else r"\d+|default", getattr(args, "appid", "0")):
        parser.error("use the number shown by the games command")
    sys.stdout.reconfigure(errors="replace")
    quest = Quest(args.adb)
    quest.check()
    if args.command == "update":
        source = Path(__file__).resolve().parents[2] / "packages/quest-runtime/linux"
        for name in LAUNCHERS:
            quest.write("files/rootfs/opt/quest/" + name, (source / name).read_bytes().replace(b"\r\n", b"\n"))
        print("Game launchers updated. Quit and reopen Stearlight OS. Reinstalling an APK restores its own launchers.")
    elif args.command == "games":
        for appid, name, ready in games(quest):
            print(f"{appid:>10}  {name}{'' if ready else '  (not fully installed)'}")
    elif args.command == "logs":
        output = args.output or Path("stearlight-logs-" + args.appid)
        for line in save_logs(quest, args.appid, output):
            print(line)
        print(f"Logs saved in {output}. They can include account names; review them before sharing.")
    else:
        for name, value in settings(quest, args.appid, args.values).items():
            print(f"{name}={value}")
        print("Settings apply the next time the game starts.")


if __name__ == "__main__":
    main()

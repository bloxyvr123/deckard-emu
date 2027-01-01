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
           "profile": "STEARLIGHT_QUEST_GAME_PROFILE", "debug": "STEARLIGHT_GAME_DEBUG"}
VALID = {"mode": r"auto|vr|flat", "size": r"\d{3,4}x\d{3,4}", "fps": r"\d{2,3}", "profile": r"0|1", "debug": r"0|1"}
HINTS = (
    ("Failed to initialize Wine helper buffer", "The game's anti-cheat cannot start on this headset. This is not fixable here."),
    ("protected online games may refuse", "The game includes anti-cheat software, which may block it."),
    ("OpenXR runtime missing", "SteamVR's OpenXR runtime was not found. Reinstall or update Stearlight."),
    ("must finish downloading", "Steam is still downloading the game's runtime. Wait, then launch again."),
    ("Steam ARM64 platform is not installed", "Steam is still downloading Proton's runtime. Wait, then launch again."),
    ("did not release", "Background audio was slow to stop. Restart Stearlight and retry."),
)
GAME_HINTS = (
    (r"XR_ERROR_RUNTIME_(UNAVAILABLE|FAILURE)|failed to (create|initialize) .*openxr|unable to start openxr",
     "The game loaded but could not connect to SteamVR through OpenXR."),
    (r"VRInitError|openvr.*(failed|error)|unable to (load|start) .*openvr", "The game loaded but could not connect to SteamVR through OpenVR."),
    (r"out of memory|could not allocate memory", "The game ran out of memory. Close other apps and retry after restarting the headset."),
    (r"crash!!!|stacktrace for native|caused an access violation", "The game loaded and then crashed. Send game.log to investigate."),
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


def launch_facts(quest, appid, log):
    """Collect what Steam installed and selected, without saving account data."""
    manifest = quest.read(f"{STEAM}/steamapps/appmanifest_{appid}.acf")
    folder = manifest_value(manifest, "installdir")
    installed = quest.app("sh", "-c", 'find "$1" -maxdepth 2 -type f 2>/dev/null', "sh",
                          f"{STEAM}/steamapps/common/{folder}").stdout.decode("utf-8", "replace").lower().split("\n") if folder else []
    # config.vdf also holds sign-in data. Keep only this game's tool name.
    mapping = (quest.read(f"{STEAM}/config/config.vdf") or "").partition('"CompatToolMapping"')[2]
    tool = re.search(r'"' + appid + r'"\s*\{[^}]*?"name"\s*"([^"]*)"', mapping)
    adapted = quest.app("sh", "-c", 'for f in "$1"/SteamLinuxRuntime*arm64/_v2-entry-point; do test -f "$f" || continue; '
                        'grep -q quest-proton-runtime-entry "$f" && echo yes || echo no; done', "sh",
                        f"{STEAM}/steamapps/common").stdout.decode().split()
    starts = re.findall(r"Stearlight: starting \d+ at (\d+)", log or "")
    player = quest.app("sh", "-c", 'f=$(ls -t "$1"/*/*/Player.log 2>/dev/null | head -n 1); test -n "$f" || exit 0; '
                       'stat -c %Y "$f"; tail -c 2000000 "$f"', "sh",
                       f"{STEAM}/steamapps/compatdata/{appid}/pfx/drive_c/users/steamuser/AppData/LocalLow"
                       ).stdout.decode("utf-8", "replace")
    stamp, _, text = player.partition("\n")
    current = bool(stamp.strip().isdecimal() and starts and int(stamp) >= int(starts[-1]))
    return {"installed": manifest is not None, "windows": any(name.endswith(".exe") for name in installed),
            "android": any(name.endswith(".apk") for name in installed), "tool": tool[1] if tool else None,
            "runtime_adapted": "no" not in adapted, "player": text if current else None}


def diagnose(log, facts):
    if not facts["installed"]:
        return ["This game is not installed on the headset."]
    if facts["android"] and not facts["windows"]:
        return ["Steam installed the Android version, which Stearlight cannot run. In Properties > Compatibility, "
                "select a Proton ARM64 version and let Steam download the Windows version."]
    if log is None:
        if not facts["windows"]:
            return ["No Windows program was found. Linux games do not use these logs; otherwise let Steam finish downloading."]
        if not facts["tool"]:
            return ["No Proton version is selected for this game. Choose a Proton ARM64 version in Properties > "
                    "Compatibility, then quit and reopen Stearlight."]
        if not facts["runtime_adapted"]:
            return ["Proton's runtime was installed but not yet adapted. Quit and reopen Stearlight, then launch again."]
        return [f"Steam is set to use {facts['tool']}, but it has not started since Stearlight opened. Launch the game, then run this again."]
    found = [hint for text, hint in HINTS if text in log]
    if facts["player"] is None:
        return found + ["Proton started, but the game itself left no Unity log. If this is a Unity game, it stopped "
                        "before loading. Run: set APPID debug=1, launch again, then collect logs."]
    found += [hint for pattern, hint in GAME_HINTS if re.search(pattern, facts["player"], re.I)]
    return found or ["The game started and no known problem was found. Share the saved logs to investigate."]


def save_logs(quest, appid, output):
    output.mkdir(parents=True, exist_ok=True)
    sources = {"proton.log": f"files/tmp/quest-proton-{appid}.log", "proton-debug.log": f"files/tmp/steam-{appid}.log",
               "compat_log.txt": f"{STEAM}/logs/compat_log.txt", "gameprocess_log.txt": f"{STEAM}/logs/gameprocess_log.txt",
               "vrserver.txt": f"{STEAM}/logs/vrserver.txt", "vrcompositor.txt": f"{STEAM}/logs/vrcompositor.txt",
               "headset-profile.txt": "files/state/headset-profile", "linux-backend.txt": "files/state/linux-backend"}
    contents = {name: quest.read(path) for name, path in sources.items()}
    facts = launch_facts(quest, appid, contents["proton.log"])
    contents["game.log"] = facts["player"]
    # Names and memory only: command lines can contain private values.
    contents["processes.txt"] = quest.app("ps", "-A", "-o", "PID,RSS,STAT,NAME").stdout.decode("utf-8", "replace")
    result = diagnose(contents["proton.log"], facts)
    contents["summary.txt"] = "\n".join([*(f"{key}: {value}" for key, value in facts.items() if key != "player"),
                                         f"game_log: {facts['player'] is not None}", *result]) + "\n"
    for name, text in contents.items():
        # Do not leave an older run's file beside a newer summary.
        (output / name).unlink(missing_ok=True)
        if text:
            (output / name).write_text(text[-2_000_000:], encoding="utf-8")
    return result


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
            raise SystemExit(f"Invalid setting: {value}. Use mode=auto|vr|flat, size=1280x720, fps=60, profile=0|1 or debug=0|1.")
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

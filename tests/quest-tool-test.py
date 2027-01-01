import importlib.util
import json
import os
from pathlib import Path
import shlex
import subprocess
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    "quest_tool", Path(__file__).resolve().parents[1] / "post_process/quest/quest-tool.py")
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)


class QuestToolTest(unittest.TestCase):
    """Run the real remote shell commands against a local app directory."""
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.root = Path(self.folder.name)
        real = subprocess.run
        def adb(command, **options):
            remote = shlex.split(command[2])
            self.assertEqual(remote[:2], ["run-as", tool.PACKAGE])
            return real(remote[2:], cwd=self.root, **options)
        mocked = patch.object(tool.subprocess, "run", side_effect=adb)
        mocked.start()
        self.addCleanup(mocked.stop)
        self.quest = tool.Quest("adb")

    def put(self, path, text):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)

    def test_settings_round_trip_and_preserve_other_games(self):
        self.put(tool.SETTINGS, json.dumps({"7": {"DXVK_HUD": "fps"}}))
        tool.settings(self.quest, "1", ["mode=flat", "fps=72"])
        tool.settings(self.quest, "1", ["fps="])
        self.assertEqual(json.loads((self.root / tool.SETTINGS).read_text()),
                         {"7": {"DXVK_HUD": "fps"}, "1": {"STEARLIGHT_GAME_MODE": "flat"}})
        before = (self.root / tool.SETTINGS).read_text()
        for value in ("mode=maybe", "size=big", "LD_PRELOAD=x", "fps"):
            with self.assertRaises(SystemExit):
                tool.settings(self.quest, "1", [value])
        self.assertEqual((self.root / tool.SETTINGS).read_text(), before)

    def test_damaged_settings_are_not_overwritten(self):
        self.put(tool.SETTINGS, "{")
        with self.assertRaises(SystemExit):
            tool.settings(self.quest, "1", ["fps=60"])
        self.assertEqual((self.root / tool.SETTINGS).read_text(), "{")

    def test_games_omit_steam_tools(self):
        for appid, name, flags in (("20", "Zelda Like", "4"), ("10", "Apple Game", "1026"), ("30", "Proton 11.0 (ARM64)", "4")):
            self.put(f"{tool.STEAM}/steamapps/appmanifest_{appid}.acf",
                     f'"AppState"\n{{\n\t"appid"\t\t"{appid}"\n\t"name"\t\t"{name}"\n\t"StateFlags"\t\t"{flags}"\n}}\n')
        self.assertEqual(tool.games(self.quest), [("10", "Apple Game", False), ("20", "Zelda Like", True)])

    def test_logs_explain_known_failures(self):
        output = self.root / "logs"
        game = f"{tool.STEAM}/steamapps/common/Some Game"
        logs = lambda: " ".join(tool.save_logs(self.quest, "5", output))
        self.assertIn("not installed", logs())
        self.put(f"{tool.STEAM}/steamapps/appmanifest_5.acf", '"AppState" { "appid" "5" "installdir" "Some Game" }')
        self.put(game + "/game.apk", "")
        self.assertIn("Android version", logs())
        self.put(game + "/Some Game.exe", "")
        self.assertIn("No Proton version is selected", logs())
        self.put(f"{tool.STEAM}/config/config.vdf",
                 '"token" "private" "CompatToolMapping" { "50" { "name" "other" } "5" { "name" "proton_11-arm64" } }')
        runtime = f"{tool.STEAM}/steamapps/common/SteamLinuxRuntime_4-arm64/_v2-entry-point"
        self.put(runtime, "original")
        self.assertIn("not yet adapted", logs())
        self.put(runtime, "# quest-proton-runtime-entry")
        self.assertIn("proton_11-arm64", logs())
        self.put("files/tmp/quest-proton-5.log", "Stearlight: starting 5 at 1000\n")
        player = f"{tool.STEAM}/steamapps/compatdata/5/pfx/drive_c/users/steamuser/AppData/LocalLow/Some Studio/Some Game/Player.log"
        self.put(player, "XR_ERROR_RUNTIME_UNAVAILABLE")
        os.utime(self.root / player, (999, 999))
        self.assertIn("no Unity log", logs())
        self.assertFalse((output / "game.log").exists())
        os.utime(self.root / player, (1001, 1001))
        self.assertIn("through OpenXR", logs())
        self.assertEqual((output / "game.log").read_text(), "XR_ERROR_RUNTIME_UNAVAILABLE")
        self.put("files/tmp/quest-proton-5.log", "Stearlight: starting 5 at 1000\nFailed to initialize Wine helper buffer\n")
        self.assertIn("anti-cheat", logs())
        self.assertNotIn("private", "".join(path.read_text() for path in output.iterdir()))


if __name__ == "__main__":
    unittest.main()

import importlib.util
import json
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
        self.put(f"{tool.STEAM}/logs/compat_log.txt", "AppID 5 uses lepton-stable\n")
        output = self.root / "logs"
        self.assertIn("Android version", tool.save_logs(self.quest, "5", output)[0])
        self.assertIn("Proton never started", tool.save_logs(self.quest, "6", output)[0])
        self.put("files/tmp/quest-proton-5.log", "Failed to initialize Wine helper buffer\n")
        self.assertIn("anti-cheat", tool.save_logs(self.quest, "5", output)[0])
        self.assertTrue((output / "proton.log").is_file())


if __name__ == "__main__":
    unittest.main()

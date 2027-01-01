import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "linux"))
import game_options


class GameOptionsTest(unittest.TestCase):
    def test_game_values_override_defaults_but_not_steam_launch_options(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "games.json"
            path.write_text(json.dumps({"default": {"STEARLIGHT_PANEL_FPS": "30", "STEARLIGHT_PANEL_SIZE": "800x600"},
                                        "1": {"STEARLIGHT_PANEL_FPS": "72", "LD_PRELOAD": "/bad.so", "DXVK_HUD": 1}}))
            environment = {"STEARLIGHT_PANEL_SIZE": "1280x720"}
            game_options.apply_options(environment, "1", path)
            self.assertEqual(environment, {"STEARLIGHT_PANEL_SIZE": "1280x720", "STEARLIGHT_PANEL_FPS": "72"})

    def test_missing_or_damaged_settings_do_not_stop_a_launch(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "games.json"
            for content in (None, "{", "[]", '{"1": 5}', '{"default": null}'):
                if content is not None:
                    path.write_text(content)
                environment = {}
                game_options.apply_options(environment, "1", path)
                self.assertEqual(environment, {})

    def test_panel_rejects_unusable_sizes_and_rates(self):
        self.assertEqual(game_options.panel({}), (960, 540, 60))
        self.assertEqual(game_options.panel({"STEARLIGHT_QUEST_GAME_PROFILE": "0"}, 30), (1280, 720, 30))
        self.assertEqual(game_options.panel({"STEARLIGHT_PANEL_SIZE": "1920x1080", "STEARLIGHT_PANEL_FPS": "72"}), (1920, 1080, 72))
        for size, rate in (("9999x9999", "0"), ("x", "-1"), ("100x100", "999")):
            self.assertEqual(game_options.panel({"STEARLIGHT_PANEL_SIZE": size, "STEARLIGHT_PANEL_FPS": rate}), (960, 540, 60))


if __name__ == "__main__":
    unittest.main()

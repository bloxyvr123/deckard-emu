import contextlib
import importlib.util
import io
from pathlib import Path
import unittest
from unittest.mock import patch
import urllib.error

spec = importlib.util.spec_from_file_location(
    "check_downloads", Path(__file__).resolve().parents[1] / "build_files/quest/check-downloads.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


class CheckDownloadsTest(unittest.TestCase):
    def run_check(self, responses):
        def respond(request, timeout):
            code = responses[request.full_url]
            if code == 200:
                return contextlib.nullcontext()
            raise OSError("offline") if code is None else urllib.error.HTTPError(request.full_url, code, "", {}, None)
        lock = '{"group": {"tool": {"url": "https://a/tool", "mirrors": ["https://b/tool"]}, "header": {"url": "https://a/h"}}}'
        output = io.StringIO()
        with patch.object(Path, "read_text", return_value=lock), patch.object(check.time, "sleep"), \
             patch.object(check.urllib.request, "urlopen", side_effect=respond), \
             contextlib.redirect_stdout(output), self.assertRaises(SystemExit) as result:
            check.main()
        return result.exception.code, output.getvalue()

    def test_only_downloads_gone_from_every_mirror_fail_the_build(self):
        self.assertFalse(self.run_check({"https://a/tool": 404, "https://b/tool": 200, "https://a/h": 200})[0])
        failed, output = self.run_check({"https://a/tool": 404, "https://b/tool": 410, "https://a/h": 404})
        self.assertTrue(failed)
        self.assertIn("group/tool is no longer available", output)
        self.assertIn("group/header is no longer available", output)

    def test_outages_do_not_fail_the_build(self):
        for code in (None, 403, 503):
            failed, output = self.run_check({"https://a/tool": 404, "https://b/tool": code, "https://a/h": 200})
            self.assertFalse(failed)
            self.assertIn("Could not confirm group/tool", output)


if __name__ == "__main__":
    unittest.main()

"""Offline checks. No Claude account or network required."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
HELPER = ROOT / "skills/claude-cross-review/scripts/review.py"
spec = importlib.util.spec_from_file_location("review", HELPER)
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)
DIFF = "diff --git a/a b/a\n+日本語　example\n".encode()


class ReviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.file = Path(temp.name) / "sample.patch"
        self.file.write_bytes(DIFF)
        self.digest = hashlib.sha256(DIFF).hexdigest()

    def test_preview_and_stale_digest(self):
        command = [sys.executable, "-I", "-S", str(HELPER), str(self.file)]
        preview = subprocess.check_output(command, env={})
        self.assertTrue(preview.endswith(DIFF))
        self.assertIn(self.digest.encode(), preview)
        self.file.write_bytes(DIFF + b"+extra")
        stale = subprocess.run(command + ["--send", self.digest], capture_output=True, env={})
        self.assertNotEqual(stale.returncode, 0)
        self.assertIn(b"digest mismatch", stale.stderr)

    def test_reject_before_request(self):
        for data in (b"", DIFF + b"\x00", DIFF + b"x"*100000, DIFF + b"\rhidden",
                     DIFF + "\u202e".encode(), DIFF + b"Binary files differ",
                     DIFF + b"Bearer " + b"x"*20, DIFF.replace(b"a/a", b"a/.env"),
                     DIFF.replace(b"a/a", b"a/.claude/settings.json")):
            with self.subTest(data_length=len(data)):
                self.file.write_bytes(data)
                with self.assertRaises(SystemExit):
                    review.inspect_patch(self.file)

    @patch.object(review.subprocess, "run")
    def test_tool_free_request(self, run):
        run.return_value.stdout = json.dumps(dict(subtype="success", is_error=False, result="ok"))
        self.assertEqual(review.request(DIFF), "ok")
        args = run.call_args.args[0]
        opts = run.call_args.kwargs
        self.assertEqual(opts["input"], DIFF)
        self.assertFalse(Path(opts["cwd"]).exists())
        self.assertTrue(opts["check"])
        self.assertGreater(opts["timeout"], 0)
        for flag in ["--no-session-persistence", "--strict-mcp-config", "--restricted",
                     "--disable-slash-commands", "-p"]:
            self.assertIn(flag, args)
        for flag, value in [("--tools", ""), ("--permission-mode", "dontAsk"),
                            ("--mcp-config", '{"mcpServers":{}}'), ("--output-format", "json")]:
            self.assertEqual(args[args.index(flag) + 1], value)

    @patch.object(review.subprocess, "run")
    def test_bad_replies(self, run):
        for change in [dict(is_error=True), dict(result=""), dict(subtype="error"),
                       dict(permission_denials=[1])]:
            reply = dict(subtype="success", is_error=False, result="partial")
            reply.update(change)
            run.return_value.stdout = json.dumps(reply)
            with self.assertRaises(ValueError):
                review.request(DIFF)

    def test_client_failure(self):
        argv = ["review", str(self.file), "--send", self.digest]
        for error in [FileNotFoundError(), subprocess.TimeoutExpired("claude", 300),
                      subprocess.CalledProcessError(1, "claude")]:
            with patch.object(sys, "argv", argv), patch.object(sys, "stderr"), \
                    patch.object(review.subprocess, "run", side_effect=error) as run:
                with self.assertRaises(SystemExit) as raised:
                    review.main()
                self.assertNotEqual(raised.exception.code, 0)
                run.assert_called_once()


if __name__ == "__main__":
    unittest.main()

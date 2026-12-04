import contextlib
import io
import unittest
from pathlib import Path

from wifi_fbt.cli import main


class CliTests(unittest.TestCase):
    def test_demo_dry_run(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            rc = main(['demo', '--seconds', '0.05', '--fps', '30'])
        self.assertEqual(rc, 0)
        self.assertIn('DRY-RUN', output.getvalue())
        self.assertIn('Done:', output.getvalue())

    def test_replay_dry_run(self):
        source = Path(__file__).resolve().parents[1] / 'examples/synthetic_observations.jsonl'
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            rc = main(['replay', str(source), '--seconds', '0.1', '--fps', '30'])
        self.assertEqual(rc, 0)
        self.assertIn('DRY-RUN', output.getvalue())

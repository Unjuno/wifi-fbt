import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from wifi_fbt.events import Observation, StateGate, load_observations


class EventTests(unittest.TestCase):
    def test_fixture_loads_as_timed_labels(self):
        source = Path(__file__).resolve().parents[1] / 'examples/synthetic_observations.jsonl'
        items = load_observations(source)
        self.assertEqual(len(items), 60)
        self.assertEqual(items[0].state, 'idle')
        self.assertEqual(items[10].state, 'walk')
        self.assertEqual(items[-1].state, 'idle')

    def test_reject_unordered_confidence_and_unknown_action(self):
        invalid = [
            [{"t": 0.1, "state": "walk", "confidence": 0.9},
             {"t": 0.0, "state": "idle", "confidence": 0.9}],
            [{"t": 0.0, "state": "walk", "confidence": 1.1}],
            [{"t": 0.0, "state": "run", "confidence": 0.9}],
        ]
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'bad.jsonl'
            for sequence in invalid:
                path.write_text('\n'.join(json.dumps(item) for item in sequence) + '\n',
                                encoding='utf-8')
                with self.assertRaises(ValueError):
                    load_observations(path)

    def test_debounce_then_stale_fallback(self):
        gate = StateGate()
        gate.observe(Observation(t=0.0, state='walk', confidence=0.99))
        self.assertEqual(gate.current(0.1), 'idle')
        gate.observe(Observation(t=0.2, state='walk', confidence=0.99))
        self.assertEqual(gate.current(0.2), 'walk')
        self.assertEqual(gate.current(0.8), 'idle')

    def test_low_confidence_does_not_trigger_motion(self):
        gate = StateGate()
        gate.observe(Observation(0.0, 'walk', 0.1))
        self.assertEqual(gate.current(0.3), 'idle')

    def test_out_of_order_observation(self):
        gate = StateGate()
        gate.observe(Observation(1.0, 'idle', 1.0))
        with self.assertRaises(ValueError):
            gate.observe(Observation(0.5, 'walk', 1.0))

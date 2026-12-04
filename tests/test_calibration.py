import math
import unittest

from wifi_fbt.calibration import Calibration
from wifi_fbt.motion import ProceduralMotion
from wifi_fbt.osc import Vector3


class CalibrationTests(unittest.TestCase):
    def test_identity(self):
        frame = ProceduralMotion().sample(0.0)
        self.assertEqual(Calibration().apply(frame), frame)

    def test_yaw_and_offset(self):
        frame = ProceduralMotion().sample(0.0)
        adjusted = Calibration(Vector3(1.0, 0.5, 2.0), 90.0).apply(frame)
        self.assertAlmostEqual(adjusted.hip.position.x, 1.0)
        self.assertAlmostEqual(adjusted.hip.position.y, frame.hip.position.y + 0.5)
        self.assertAlmostEqual(adjusted.hip.position.z, 2.0)
        self.assertAlmostEqual(adjusted.left_foot.position.z,
                               2.0 + abs(frame.left_foot.position.x))
        self.assertEqual(adjusted.hip.rotation.y, 90.0)

    def test_nonfinite_rejected(self):
        with self.assertRaises(ValueError):
            Calibration(Vector3(0.0, math.nan, 0.0))
        with self.assertRaises(ValueError):
            Calibration(yaw_degrees=math.inf)

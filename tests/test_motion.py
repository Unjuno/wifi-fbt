import math
import unittest

from wifi_fbt.motion import ProceduralMotion, scripted_motion


class MotionTests(unittest.TestCase):
    def test_static_pose_is_symmetric_and_above_floor(self):
        frame = ProceduralMotion().sample(0.0, 'idle')
        self.assertAlmostEqual(frame.hip.position.y, 1.70 * 0.53)
        self.assertEqual(frame.left_foot.position.x, -frame.right_foot.position.x)
        self.assertGreater(frame.left_foot.position.y, 0)
        self.assertGreater(frame.right_foot.position.y, 0)

    def test_walk_and_squat_target_different_positions(self):
        idle = ProceduralMotion().sample(0.0, 'idle')
        walking = ProceduralMotion().sample(0.2, 'walk')
        squatting = ProceduralMotion().sample(1.5, 'squat')
        self.assertGreater(walking.left_foot.position.y, idle.left_foot.position.y)
        self.assertLess(squatting.hip.position.y, idle.hip.position.y)
        self.assertGreaterEqual(walking.right_foot.position.y, 0)

    def test_transition_is_smooth(self):
        generator = ProceduralMotion()
        generator.sample(0.0, 'idle')
        first = generator.sample(0.01, 'squat')
        self.assertLess(abs(first.hip.position.y - 1.70 * 0.53), 0.02)

    def test_invalid_height_and_timestamp(self):
        for invalid in (math.nan, math.inf, 0.1, 2.5):
            with self.assertRaises(ValueError):
                ProceduralMotion(height_m=invalid)
        generator = ProceduralMotion()
        generator.sample(1.0)
        with self.assertRaises(ValueError):
            generator.sample(0.5)

    def test_scripted_cycle(self):
        self.assertEqual(scripted_motion(0), 'idle')
        self.assertEqual(scripted_motion(2), 'walk')
        self.assertEqual(scripted_motion(5), 'squat')
        self.assertEqual(scripted_motion(7), 'idle')

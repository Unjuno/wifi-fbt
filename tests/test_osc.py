import math
import socket
import struct
import unittest

from wifi_fbt.osc import (
    OscTrackerSender,
    TrackerFrame,
    TrackerPose,
    Vector3,
    encode_vector3,
)


class OscTests(unittest.TestCase):
    def test_osc_packet_structure_and_float32(self):
        packet = encode_vector3('/tracking/trackers/1/position', (1.25, -2.5, 3.0))
        self.assertEqual(len(packet) % 4, 0)
        self.assertIn(b',fff\x00', packet)
        self.assertTrue(packet.startswith(b'/tracking/trackers/1/position\x00'))
        self.assertEqual(struct.unpack('>fff', packet[-12:]), (1.25, -2.5, 3.0))

    def test_invalid_vectors_rejected(self):
        for values in ((1.0, 2.0), (1.0, 2.0, math.nan),
                       (1.0, 2.0, math.inf), (1.0, 2.0, 1e100)):
            with self.subTest(values=values), self.assertRaises(ValueError):
                encode_vector3('/a', values)
        with self.assertRaises(ValueError):
            encode_vector3('not/an/address', (1.0, 2.0, 3.0))

    def test_udp_sender_emits_six_tracker_datagrams(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as receiver:
            receiver.bind(('127.0.0.1', 0))
            receiver.settimeout(1.0)
            pos = Vector3(0.0, 1.0, 0.0)
            rot = Vector3(0.0, 0.0, 0.0)
            tracker = TrackerPose(pos, rot)
            with OscTrackerSender('127.0.0.1', receiver.getsockname()[1]) as sender:
                sender.send_frame(TrackerFrame(tracker, tracker, tracker))
            packets = [receiver.recvfrom(2048)[0] for _ in range(6)]
            self.assertEqual(len(packets), 6)
            for index in (1, 2, 3):
                for part in ('position', 'rotation'):
                    address = f'/tracking/trackers/{index}/{part}'.encode()
                    self.assertEqual(sum(p.startswith(address + b'\x00') for p in packets), 1)

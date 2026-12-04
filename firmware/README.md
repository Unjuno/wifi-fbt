# Wi-Fi hardware integration — not implemented yet

There is **no ESP32 firmware in this repository at this milestone**. The Python demo neither reads nor infers real Wi-Fi CSI. Do not describe it as Wi-Fi full-body tracking.

Candidate upstream: https://github.com/espressif/esp-csi

Initial hardware experiment (proposed, not tested):

1. Use two supported ESP32-S3 boards, one sender and one CSI receiver.
2. Pin a known compatible ESP-IDF + Espressif ESP-CSI revision before flashing.
3. Start at 2.4 GHz / 20 MHz and record board type, firmware git SHA, radio channel, packet rate, antenna placement, and receive timestamp source.
4. Export local, timestamped CSI captures to a future `capture` module; do not push raw household measurements to GitHub.
5. Build a motion classification model only after inspecting data quality and labeling performance.

Caution: commodity ESP32-S3 does **not** supply 5 GHz / 6 GHz CSI, and Wi-Fi channel occupancy/throughput is not a substitute for CSI. Room and person generalization are unproven. Obtain consent from all people in a space where sensing is performed.

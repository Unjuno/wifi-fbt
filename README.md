# WiFi-FBT

**Experimental Wi-Fi-conditioned body motion for VRChat (pre-alpha).**

このリポジトリは、Wi-Fi CSIから大まかな動作状態を推定し、HMD・コントローラーの情報と組み合わせて自然な全身アバター動作を生成するためのオープンソース研究開発です。

**現状:** 初回のソースコードは合成モーション・VRChat OSC送信・模擬分類イベント再生を提供します。実際のWi-Fi CSI収集、HMD入力、人物追跡は**まだ実装していません**。

## Quick start

Python 3.10+:

```sh
python -m pip install -e .
python -m wifi_fbt demo --seconds 7
python -m wifi_fbt replay examples/synthetic_observations.jsonl
python -m unittest discover -s tests -v
```

VRChatへ実際にOSC送信する場合のみ:

```sh
python -m wifi_fbt demo --send --seconds 15 --fps 30 --height 1.70 --host 127.0.0.1 --port 9000
```

標準ではdry-runでUDP送信は行いません。VRChatのOSC機能を有効化し、トラッカーの座標・スケール・身体への割り当てはキャリブレーションしてください。OSCプロトコル仕様: https://docs.vrchat.com/docs/osc-trackers

- `src/wifi_fbt/osc.py`: VRChat向けOSC 1.0/UDP送信
- `src/wifi_fbt/motion.py`: 合成の腰・両足モーション
- `src/wifi_fbt/events.py`: 将来のCSI動作分類に対応したJSONL入力
- `docs/ROADMAP.md`: 研究・実装計画
- `docs/EVALUATION.md`: A/B評価方針

**Important:** This is not yet a Wi-Fi full-body tracker. Synthetic demos are not evidence of real tracking performance.

License: Apache-2.0. See LICENSE.

## Manual tracking-space adjustment

`--offset-x`, `--offset-y`, `--offset-z` (metres) and `--yaw` (degrees) transform the synthetic world-space tracker poses **before** OSC transmission. Example: `python -m wifi_fbt demo --seconds 7 --yaw 90 --offset-x 0.2` (dry-run). This is **not automatic HMD/VRChat calibration**.

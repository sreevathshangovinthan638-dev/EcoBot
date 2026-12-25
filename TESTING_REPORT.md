# Software verification
Python 3.11.0 on Windows, Intel Core i7-1165G7, eight logical processors, 16 GB installed RAM, Intel Iris Xe and NVIDIA MX330. Torch 2.15.0+cpu reported CUDA unavailable. The setup script and pip check passed. Installed lap for tracking and pygame 2.6.1 for grid simulation.

## Executed
- Thirteen unittest cases passed in 17.283 seconds. Three use simulated camera input to test Q exit, repeated-frame inference, disconnect and unavailable capture. Quality, class mapping, confidence, missing responses, track deduplication, simulated decisions, SQLite checks, conversion, dynamic routing, battery and bin guards, and shortest path tests. See logs/verified.log.
- Isolated 100-image TACO subset, 302 annotations, no audit issues. 70/15/15 train/validation/test. No fitted weights or synthetic data used for splitting.
- YOLOv8n 3 epochs, 320 pixels, batch 4, CPU. Independent 15-image test using best.pt. Precision 0.119193, recall 0.306163, mean class F1 0.171533, mAP50 0.129002, mAP50-95 0.070984. See results/smoke_test/metrics.csv. No production performance claim.
- Local replay processed 15 real validation photos. Headless Pygame simulation with scripted targets completed 117 ticks per planner. Each sorted five and rejected one. Cumulative expansions A* 1415, Dijkstra 7596. The single layout does not establish a general speed advantage.
- Smoke inference on validation image 25 produced two retained candidates after class-independent suppression. One was virtually sorted and one rejected. Earlier development logs include a three-candidate run before suppression. Neither is a correctness metric.
- Six active notebooks executed with guarded training and camera switches disabled. Notebook 02 reads saved split summaries by default. Original empty notebooks preserved.

## Outstanding
Full source verification passed. Longer experiments and final comparison require approval. Live webcam and manual keyboard interaction have not been exercised. Full training and evaluation are separate from the smoke scores.


Full-data run verify3 completed in 671.94 seconds. Validation mAP50 11.29%. See reports/VERIFICATION.md for complete metrics and failure analysis.
Desktop update: all 15 tests passed in 28.536 seconds. Windows display driver and keyboard event handling verified via reports/check_window.py. SQLite session integrity passed.
Desktop suite: reports/check_studio.py tested page navigation, real inference, AI virtual collection, SQLite outcomes, unreadable image handling and simulated camera disconnect. reports/check_controls.py tested preferences, navigation, battery, bin controls, analytics filters and export. No live camera was used.
The three routing reference tests passed. Notebook 09 executed on the validation replay. The desktop audit view loaded successfully.

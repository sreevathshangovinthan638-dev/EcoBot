# YOLOv8n verification experiment
Run verify3 on the full deduplicated dataset, 25 Dec 2026. Python 3.11, Ultralytics 8.4.239, CPU, 320 pixels, batch 4, workers 0, seed 42, pretrained YOLOv8n, three epochs. Training used 1,049 photographs. Validation used 225 photos containing 739 boxes. The 225-image test set is reserved.

| Best checkpoint, validation | Value |
|---|---:|
| Precision | 16.34% |
| Recall | 23.16% |
| Mean per-class F1 | 19.12% |
| mAP50 | 11.29% |
| mAP50–95 | 7.37% |

Metrics use the validation routine's operating point. They are not measurements of the separate 0.75 collection rule. Final epoch logged values can differ slightly from a fresh evaluation of the saved checkpoint.

## Duration
The training call took 671.94 seconds (11 minutes 12 seconds). The epoch table reports 652.343 cumulative seconds. Extrapolating epoch time by ten gives 1 hour 49 minutes for 30 epochs at 320. Multiplying by (416/320) squared gives approximately 3 hours 4 minutes per 416-pixel run, or 6 hours 7 minutes for two. This approximation excludes setup and separate test evaluation. Thermal throttling, CPU load, augmentation and early stopping can change it substantially.

## Error analysis
Validation AP50 was approximately 22.2% for plastic, 5.25% for paper, 9.31% for cardboard, 13.9% for metal and 5.79% for other. The 0.75 gate accepted only two of 119 candidate boxes during a separate class-independent replay of 225 images. Image 43 had an accepted other prediction at roughly 0.861 confidence over the left plastic object. A virtual delivery therefore cannot be counted as a correct classification. Retain the conservative gate for simulation, then validate per-class thresholds against held-out validation labels before making reliability claims.

Inspect models/verify3/results.png, results/verify3/validation/BoxPR_curve.png, results/verify3/validation/confusion_matrix.png and results/verify3/metrics.csv.

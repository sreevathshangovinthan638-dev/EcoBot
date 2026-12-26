# EcoBot | Desktop demonstration and research results

**The desktop application is ready to demonstrate.** The camera and image detector use real model predictions. The robot, obstacles, battery and bins are simulated. Model training continues separately.

## One-click photo demo

Select **Home → Run AI demo**. EcoBot selects baseline_10 and runs inference on local validation photo 839. After four seconds it sends the predictions to the virtual robot. The end-to-end check confirmed one delivery and one rejection in SQLite at the default threshold. No webcam is used.

## Walk through one example

1. Open **Launch EcoBot.cmd** or run `python main.py`. Select **baseline_10** in the header.
2. In **Image detection**, choose **Example 839**. On this validation photo the model predicted metal at 91.5% and plastic at 39.9%.
3. Click **Simulate these detections** and **Start**. Only the metal prediction cleared the 75% threshold. Watch the robot follow its route to the labelled bin.
4. Check **Bins & battery** and **Collection history → AI simulation**. One simulated delivery and one rejection were recorded. A delivery confirms that the robot followed the decision. A separate annotation check is needed to establish whether the prediction was correct.

## Software verification

| Feature | Evidence |
| --- | --- |
| Dashboard | Eleven pages, a pausable five-stage guide and six illustrated tool descriptions. Navigation and controls tested at 950 × 585. |
| Photo detection | YOLOv8 Nano predictions on real TACO photos drive the virtual robot. |
| Camera | Real camera frames opened at 640 × 480. Lighting correction produced usable frames. The highest observed plastic score was 54.9%, below the normal routing threshold. |
| Optional live demo | The manual 45% mode requires two consistent detections. A simulated input verified automatic restoration to 75%. A live pickup has yet to be confirmed. |
| Route planning | A* and Dijkstra avoid obstacles, including a moving obstacle. The scripted world and AI collection are separate modes. |
| Storage and analysis | SQLite events, filtered CSV exports and nine notebooks support review. The desktop hides clock readings. Raw records retain timing for reproducibility. |
| Academic materials | Literature survey, LitterBot analysis, original research paper and project report are stored locally. |

## Measured results

**Planning.** In 30 paired simulated layouts, A* expanded 2,020.80 nodes on average and Dijkstra expanded 7,937.27. This is 74.54% less search work for A*. The robot used the same number of ticks in 29 pairs. Both planners delivered five items per scenario and rejected one.

**Dataset.** The audit covered 1,500 TACO images. Removing one duplicate left 1,049 training images, 225 validation images and 225 independent test images. Both configurations use the same split, 416-pixel input and batches of four.

| Validation snapshot | Precision | Recall | mAP50 | mAP50–95 |
| --- | ---: | ---: | ---: | ---: |
| Baseline, epoch 1 | 11.08% | 16.13% | 7.71% | 4.91% |
| Augmented, epoch 1 | 17.37% | 19.45% | 9.80% | 5.47% |
| Baseline, epoch 10 | 21.57% | 27.06% | 15.93% | 10.08% |

**Routing check.** Seven of 225 validation photos produced a prediction above 75% in the baseline replay. Centre matching found two material agreements, three disagreements and two ambiguous cases. See **Analytics → Baseline route audit** for the individual decisions. This diagnostic cannot replace detection metrics.

## Training and evaluation

The baseline uses no mosaic or rotation. The augmented run uses mosaic with probability 0.5 and rotation up to 8°. Its existing worker resumed at reduced CPU load after a cooling break. Scheduled rests limit workload but do not measure temperature. Use **Models & results** for the latest completed epochs.

Both runs completed ten epochs. Each epoch is one pass through the training set. We verified all ten training rows and both best.pt and last.pt in each archive (models/baseline_10 and models/improved_10).

We evaluated each run’s best checkpoint through epoch 10 on the same 225 validation images.

| Model | Precision | Recall | Macro F1 | mAP50 | mAP50–95 |
|---|---:|---:|---:|---:|---:|
| Baseline | 21.55% | 26.88% | 22.98% | 15.74% | 9.98% |
| Improved (augmented) | 18.65% | 22.18% | 19.65% | 13.54% | 8.28% |

**Interim choice — baseline.** It led by 1.70 percentage points on validation mAP50–95. Recall remains low for both runs. Local results are in results/interim/validation.csv, selection.json and comparison.png.

The baseline resumed and entered epoch 12. The augmented run will resume from epoch 10 after the baseline reaches 30. Final selection uses validation mAP50–95, then mAP50 and macro F1. The independent test set remains reserved until final selection.

## Academic submission

The local review package contains an 11-slide animated PowerPoint, a captioned recording of the real photo demo, architecture and data flow diagrams, UML class and activity diagrams, and 25 viva questions. The video uses photo 839. SQLite confirmed one virtual delivery and one rejection. The recorded planner screen uses one standard map. The research comparison covers 30 paired layouts.

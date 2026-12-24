# EcoBot paired detector experiments
Both use pretrained YOLOv8n on CPU at 416 pixels, batch 4, zero loader workers, 30 epochs, seed 42, no mixed precision, validation each epoch, horizontal flip probability 0.5 and Ultralytics automatic optimizer selection. The shared 1,499-image split contains 1,049 train, 225 validation and 225 test photos. File hashes in results/experiment/manifest.json cover actual resized photos, YOLO labels, split CSV, data.yaml and starting weights. The manifest was captured during the first baseline epoch. Data must match before continuation, before the second fit and before final evaluation.

| Setting | Baseline | Improved candidate |
|---|---|---|
| Mosaic probability | 0 | 0.5 during first 20 epochs, disabled for final 10 |
| Random rotation | 0 degrees | up to 8 degrees either direction |
| Output | models/baseline | models/improved |

Both changes are tested together. No single-factor attribution is possible. The name improved is an experimental label only. The baseline began with patience 8. It is resumed from epoch 1 with patience 0 to disable early stopping. This cannot cause an early stop in the first epoch. Resume may affect numerical repeatability and random number state. The improved run starts with patience 0. Actual resolved options are saved in each args.yaml and differences exported to results/experiment/config_differences.json.

## Selection and evaluation
Compare each best.pt using fresh validation on the same split. Rank by validation mAP50–95, then mAP50, then macro F1. Prefer baseline on an exact tie. Write selection.json before evaluating either checkpoint on test. Report both models' precision, recall, mean per-class F1, mAP50 and mAP50–95 on both partitions. These object detection metrics replace a single classification accuracy. Training curves and confusion matrices remain in the separate run directories. Test metrics are descriptive and never tune the choice.

## Resource and interruption handling
logs/resources.csv contains ten-second samples of process resident memory, available RAM, CPU utilization normalized across logical processors, and process elapsed seconds. Sampling started about a minute into epoch one. Three training artifacts are retained per run: last.pt, best.pt and periodic snapshots at save_period 5. A low-memory flag below 768 MiB available requests a halt at the next saved checkpoint. No checkpoint callback can guarantee recovery from abrupt loss of power. A slow CPU alone is not a failure. Inspect logs/controlled.err, logs/pause.request and available resources before resuming. Preserve logs and checkpoints. When capacity is restored, archive any pause flag and run the venv interpreter with -m src.full_run only if no worker is running. Completed runs have finished.txt. The runner records session timing and experiment progress in PROJECT_PROGRESS.md.

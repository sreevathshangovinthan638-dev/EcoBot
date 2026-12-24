# Comparison
[Almanzor et al.](https://doi.org/10.3389/frobt.2022.1064853) report LitterBot physical picking and binning with a soft gripper and TACO-based perception. This is the closest baseline for system design. No head-to-head performance comparison is available.

| Question | Published LitterBot | EcoBot |
|---|---|---|
| Perception | Detection and segmentation | YOLOv8n box pipeline awaiting benchmarks |
| Picking | Physical gripper experiments | Scripted arm states |
| Sorting | Waste and recycling | Five proposed material routes |
| Evidence | Hardware trials | Local simulation and software tests |

A fair comparison would use identical objects, lighting, initial poses, time limits and definitions of successful placement. Record dropped objects and rejected detections separately. No claim of superiority or novelty is supported.

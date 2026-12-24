# EcoBot – AI-Powered Waste Detection, Intelligent Segregation and Autonomous Robot Simulation with Real-Time Data Analytics

## Abstract
EcoBot studies how visual detection errors affect autonomous waste sorting in a software-only environment. YOLOv8n supplies predictions from real photographs. A Pygame robot maps predictions to virtual targets, plans around obstacles and records decisions locally. A three-epoch pilot yielded mAP50 of 0.129 on 15 held-out images. Scripted navigation completed five virtual deliveries per planner, independently of detector accuracy.

## Introduction and problem
Mixed litter requires classification and collection. A detected object can be misclassified, unreachable or assigned to a full compartment. Counting detections alone hides these failures. A reproducible local simulator lets researchers examine these stages separately.

## Research question and objectives
How do model confidence and dynamic obstructions affect virtual sorting decisions? Measure detector quality, test equivalent routes under two planning algorithms and distinguish rejected predictions from completed simulated deliveries. The work combines computer vision, robotics simulation and analytics.

## Existing work
LitterBot provides a relevant published example of TACO-based perception and sorting. The present study restricts its claims to software. See ../RESEARCH_REFERENCES.md for five papers and ../EXISTING_VS_PROPOSED.md for a scoped comparison. No novelty or physical performance claim is made.

## Method
See ../DATASET_DESCRIPTION.md for source provenance and limitations. TACO categories are reduced to five visual proxies. Quality assessment uses mean intensity and Laplacian variance. Bounding boxes become grid coordinates. A provisional 0.75 confidence gate filters predictions. Bin fill, remaining charge and obstacle position affect decisions. The environment displays current status and writes SQLite events. See ../PROJECT_WORKFLOW.md for algorithms.

## Experimental design
Use shared training and evaluation partitions for two equally budgeted runs. Change mosaic and rotation together. A future ablation would need separate runs to distinguish their effects. Keep the smoke subset out of the full test pool. Report precision, recall, mean class F1 and mAP. In simulation hold the starting map and target sequence fixed while switching planners. Compare path completion, rejections and total nodes expanded.

## Results and limitations
The pilot trained on 70 images and validated on 15. Independent test precision was 0.1192 and recall was 0.3062. The small sample and limited optimization preclude reliable deployment. Scripted trials yielded equal outcomes on one map with fewer expansions for A*. These are virtual operations. Model errors, arbitrary grid projection, class imbalance, uncalibrated confidence and track reassignment limit interpretation. Measured details are in ../TESTING_REPORT.md.

## Conclusion and future work
Local inference can drive the simulator and preserve an audit trail of decisions. A virtual delivery does not establish a correct material classification. Evaluate confidence calibration, near-duplicate grouping and randomized map trials before drawing broader conclusions. See ../requirements.txt and ../USER_GUIDE.md for reproduction.
## Full-data verification update
The later three-epoch experiment trained on 1049 unique photos and achieved 11.29% validation mAP50 on 225 images. The earlier pilot used a different sample. These scores cannot establish a change in performance. See VERIFICATION.md for classification errors, individual metrics and timing. The final independent test remains unused.

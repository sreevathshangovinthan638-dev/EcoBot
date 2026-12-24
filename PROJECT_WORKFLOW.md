# Software architecture
TACO manifest → image audit → pixel deduplication → material mapping → seeded split → normalized labels → YOLOv8n transfer learning → best validation checkpoint → independent test.

Local photo → quality filter → detector → class-independent overlap suppression → normalized centre → virtual grid → confidence decision → shortest path → virtual gripper → matching bin → SQLite → notebook.

Optional webcam mode uses ByteTrack to record one observation per session track. No camera is required for photo replay or Pygame.

## Algorithms
A* prioritizes distance travelled plus Manhattan distance. Dijkstra prioritizes only distance travelled. Unit-cost moves are horizontal or vertical. Paths are recomputed after the moving obstacle changes position. A blocked robot waits. Predicted centres are projected to a 18 by 13 simulation grid, with wall positions adjusted. These coordinates have no physical scale.

The initial 100-image development sample is excluded from the later independent test pool. Full experiments use 416 pixels, batch four, seed 42 and at most 30 epochs with patience eight. Both use the same data and optimizer selection. Only the improved configuration adds rotation and mosaic. Its name describes the experiment, not a guaranteed improvement. Evaluation uses the same test split and image size for both checkpoints.

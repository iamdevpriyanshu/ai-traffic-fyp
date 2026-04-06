# Architecture Diagrams

## End-to-End Flow

```mermaid
flowchart TD
  camNorth[NorthFeed] --> detector[VehicleDetector]
  camSouth[SouthFeed] --> detector
  camEast[EastFeed] --> detector
  camWest[WestFeed] --> detector
  detector --> density[DensityEstimator]
  density --> scheduler[DensityScheduler]
  scheduler --> stateMachine[SignalStateMachine]
  stateMachine --> gpio[GPIOController]
  stateMachine --> logs[LogsAndMetrics]
```

## Phase State Machine

```mermaid
flowchart LR
  pick[PickNextDirection] --> green[GreenStage]
  green --> yellow[YellowStage]
  yellow --> allRed[AllRedStage]
  allRed --> pick
```

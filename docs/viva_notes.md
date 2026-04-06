# Viva Notes

## Why pretrained model?
- The deadline is under 1 month, so pretrained detector gives reliable deployment quickly.
- It avoids long training cycles while still providing strong practical performance.

## How dynamic timing works
- Count detected vehicle types per direction.
- Convert counts to weighted density score.
- Normalize density and compute:
  - `green_i = clamp(minGreen, maxGreen, base + k * normalized_density_i)`
- Apply fairness boost if any direction is waiting too long.

## Safety logic
- The scheduler only chooses one active direction at a time.
- State machine enforces:
  - Green -> Yellow -> All-red -> Next direction Green
- This prevents conflicting green signals.

## Automation objective
- Human does not manually assign phase timing.
- AI detection and scheduler decide timing continuously.
- Human role is only start/stop supervision.

## Research comparison answer
- Baseline: fixed-time round-robin cycle.
- Proposed: density-driven dynamic cycle.
- Compare average wait proxy and throughput proxy under same arrivals.

## Known limitations and future work
- Current prototype handles one intersection only.
- No V2X communication yet.
- Future extension: network-level multi-intersection coordination and max-pressure control.

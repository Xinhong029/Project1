# Scenario Assumptions

This project uses cache simulation to compare how different environments use memory locality. The numbers below are reasonable portfolio-level estimates, not procurement advice or exact facility sizing.

## 1. Personal Home Gaming PC

Estimated resources:

- 1 desktop CPU with roughly 8-16 cores.
- 32 GB system RAM.
- 16-96 MB last-level CPU cache depending on CPU class.
- 1 gaming GPU.
- Roughly 500-750 W peak system power.

How cache is used:

Games often reuse the same data every frame: player state, entity lists, animation data, transforms, physics data, visibility results, and draw-call metadata. CPU cache matters because stable frame time depends on repeatedly accessing these hot data structures with low latency. Compact arrays and sequential access usually behave better than scattered pointer-heavy objects.

Simulation mapping:

- Hot entity and transform arrays model frame updates.
- Scattered texture/material table reads model draw preparation and asset lookups.
- The simulator uses a larger last-level-cache-like configuration.

## 2. 100 Bitcoin ASIC Miners

Estimated resources:

- 100 SHA-256 ASIC miners.
- Using Bitmain S21 XP-class air-cooled units as the reference point: around 270 TH/s and 3,645 W per miner.
- Total estimate: about 27 PH/s and 365 kW miner wall power before cooling, networking, pumps/fans, power distribution losses, and facility overhead.

How cache is used:

Bitcoin ASICs do the hashing in dedicated hardware pipelines. The main hashing path is not a normal CPU cache workload. Cache is more relevant for controller-side work: pool messages, miner status polling, fan and temperature telemetry, error logs, restart decisions, and dashboard aggregation.

Simulation mapping:

- Regular reads model polling 100 miners.
- Occasional writes model hardware-error log records.
- Pool job metadata reads model controller firmware and management software.

## 3. Small AI Company GPU Compute

Estimated resources:

- 4 data-center GPUs such as NVIDIA L40S-class cards.
- 48 GB GPU memory per card, or about 192 GB aggregate GPU memory.
- 864 GB/s memory bandwidth per card, or about 3.5 TB/s aggregate GPU memory bandwidth.
- 350 W GPU power per card, or about 1.4 kW GPU power before CPU, storage, networking, and cooling overhead.

How cache is used:

AI systems rely on moving tensor data efficiently. GPU caches, shared memory, VRAM bandwidth, and CPU-side data loaders all matter. The best case is batched and coalesced access to tiles of tensor data; the hard case is random embedding/table lookup, poor batching, or CPU input pipelines that cannot feed GPUs fast enough.

Simulation mapping:

- Tiled reads model weights and activations.
- Writes model activation/output buffers.
- Random reads model embedding lookup and sparse feature access.

## Sources Used For Estimates

- AMD lists the Ryzen 7 7800X3D with 96 MB L3 cache, a useful reference point for cache-heavy gaming CPUs: https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-7-7800x3d.html
- Bitmain lists the Antminer S21 XP at 270 TH/s and 3,645 W typical wall power: https://support.bitmain.com/hc/en-us/articles/35383015643673-S21-XP-Specifications
- NVIDIA lists the L40S with 48 GB GDDR6 ECC, 864 GB/s memory bandwidth, and 350 W maximum power: https://www.nvidia.com/en-us/data-center/l40s/

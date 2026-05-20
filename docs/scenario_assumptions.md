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

## 2. HPC Supercomputer Scientific Simulation

Estimated resources:

- A Frontier-like node has 1 AMD EPYC CPU and 4 AMD Instinct MI250X accelerators.
- Each MI250X has 2 GPU dies, giving 8 GPU dies per node.
- Each GPU die has 64 GB high-bandwidth memory, or 512 GB HBM per node.
- Frontier-class systems scale this across thousands of nodes and more than 37,000 GPUs.

How cache is used:

Supercomputer workloads are often large scientific simulations: climate grids, fluid dynamics, molecular dynamics, finite-difference solvers, sparse linear algebra, and multi-physics codes. Cache is not about keeping the whole dataset nearby. The dataset is far too large. Cache helps when each node repeatedly works on a local subdomain, reuses neighboring cells, and exchanges boundary regions with other nodes.

Simulation mapping:

- Repeated grid reads model a stencil update.
- Neighbor-cell accesses model spatial locality.
- Output-grid writes model each timestep's updated values.
- Halo-buffer writes model boundary data prepared for communication with other nodes.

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
- ORNL describes Frontier as an HPE Cray EX supercomputer with AMD Instinct MI250X GPUs and HPE Slingshot interconnect: https://www.olcf.ornl.gov/olcf-resources/compute-systems/frontier/
- OLCF Frontier documentation states that each MI250X contains 2 GPUs and each GPU has 64 GB HBM2 with 1.6 TB/s peak bandwidth: https://docs.olcf.ornl.gov/systems/frontier_user_guide.html
- NVIDIA lists the L40S with 48 GB GDDR6 ECC, 864 GB/s memory bandwidth, and 350 W maximum power: https://www.nvidia.com/en-us/data-center/l40s/

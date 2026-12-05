# GPU, two-direction growth and template-free candidates

This tutorial prepares a run; no scientific simulation is submitted
automatically.

## Step 1: install and select an example
Install the Input Builder following the root README. Select an
already validated graphite AB seed and MACE GPU input:

    grown-input validate examples/paper/graphite_ab/gpu2000/builder_XZ_MACE_GPU2000.json
    grown-input generate examples/paper/graphite_ab/gpu2000/builder_XZ_MACE_GPU2000.json

These commands check cell geometry, candidate-site setup and generate
run.sh, job.pbs and validated_input.json. They do NOT start a model
or submit any PBS job. Check queue, memory, backend installation,
CUDA driver and Python environment before running bash run.sh locally
or qsub job.pbs on a GPU compute node.

The example uses backend=mace, backend_device=cuda, pbs_gpus=1,
site_mode=template, growth_axis=xz, 32 extra columns and a MAXIMUM
of 2000 ACCEPTED carbon events. XY and YZ versions are alongside it.
The user-friendly Builder JSON is not bitwise equivalent to the
original source job: read the run_original_GPU2000_XZ.sh for exact
historical calculation parameters.

## Step 2: optional independent domain sizes
A new parameter is:

    "template_extend_ncols_by_axis": {"x": 96, "z": 16}

Equivalent engine flags are --template-extend-ncols-x 96 and
--template-extend-ncols-z 16. Inactive axes cannot be configured.
If missing, the legacy common --template-extend-ncols value applies
to each active axis. The extended candidate domain is STILL FINITE;
new lateral length requires a fresh scientifically controlled run.
It does not automatically add sites as the front reaches its boundary.

## Step 3: without a prescribed future lattice
Use site_mode=random, which generates random trial positions relative
to the current surface, using a specified surface_grid, normal height
limits and potential-based scoring. Example:

    grown-input validate examples/paper/graphite_ab/gpu2000/builder_random_MACE_GPU20.json
    grown-input generate examples/paper/graphite_ab/gpu2000/builder_random_MACE_GPU20.json

The actual recorded GPU pilot grew graphite C256 to C276 in 20 accepted
Z events, saving 21 ASE frames. This proves the software can generate
candidates without future-lattice sites; it does not prove that the
crystal lattice spontaneously emerges, or that experimental nucleation
kinetics are predicted. Existing atom positions and energies still matter.

## What the 2026 two-front data show
- Pure AB XY: X783, Y1217 (2000 total).
- Pure AB XZ: X112, Z1888 (2000 total).
- Pure AB YZ: Y409, Z1591 (2000 total).
- Mixed B5Fe5/XZ: X1084, Z916 (2000 total).
- Mixed B6Fe6/XZ: X1047, Z953 (2000 total).
- A separate B-only ten-adatom test failed its MACE geometry preflight
  with minimum B-C = 1.303 angstrom below the prescribed 1.40 gate;
  it had ZERO deposited events.

The XZ lateral candidate template ends near X=49.35 angstrom.
Axis counts classify accepted sites; they are not front velocities.
A later X-labelled deposition may fill an unoccupied internal site.
The B/Fe data show sensitivity of this model to surface chemistry,
NOT a calibrated experimentally proven suppression mechanism.
Fe magnetism and potential transferability have not been validated.

## Simple numerical diagnostics (no model downloads)
    python tools/analyze_growth.py path/to/growth_log.csv --window 250
    python tools/analyze_growth.py path/to/growth_log.csv --traj path/to/growth.traj

The optional fixed-cutoff carbon coordination is not a full
crystallinity, six-ring or interface-energetics validation.

## Data and versioning
The research source that produced GPU2000 had SHA256:
55e8fa9479729b3304064c7169316f334aa367ce7ca6895cf87a5e7622b6470e
and is preserved in original GitHub commit 97a9b4f0d28f7c95.
The optional modifications in 0.2 CHANGE the engine file checksum.
For strict reproduction use the original commit, original seed and
commands, MACE checkpoint and hardware/software settings.
The repository intentionally contains only lightweight scientific
inputs. Full trajectories and model checkpoints are archived separately.

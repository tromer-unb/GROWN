# Authentic graphite AB GPU and template-free examples

Friendly Builder JSON configurations for new users:
- builder_XY_MACE_GPU2000.json, builder_XZ_MACE_GPU2000.json,
  builder_YZ_MACE_GPU2000.json: original C256 seed, competing fronts,
  2,000 accepted carbon additions at most, MACE small, CUDA and one PBS GPU.
- builder_random_MACE_GPU20.json: no future crystal-template sites,
  randomized candidates in a surface grid, 20-event demonstration.

From the repository root:

    grown-input validate examples/paper/graphite_ab/gpu2000/builder_XZ_MACE_GPU2000.json
    grown-input generate examples/paper/graphite_ab/gpu2000/builder_XZ_MACE_GPU2000.json

The JSON files are user-friendly starting configurations, NOT bit-for-bit
replications of the earlier GPU jobs; the exact archived source commands
run_original_*.sh include the specialized historical settings. Inspect
environment, queue, model checkpoint and resulting scripts before execution.
A generated PBS file may require site-specific changes. Generating inputs
does not launch a calculator or a job.

The two B/Fe-modified completed cases include corrected, GPU-relaxed
EXTXYZ starting structures, placement metadata, preoptimization reports,
and original exact command scripts. A prior CIF nonperiodic wrapping
issue was fixed by using EXTXYZ. These are constrained adsorbate models,
not liquid-iron metallurgy or validated magnetic Fe chemistry.

Verified 2,000-event direction counts: pristine XY X783 Y1217;
XZ X112 Z1888; YZ Y409 Z1591; B5Fe5 XZ X1084 Z916;
B6Fe6 XZ X1047 Z953. The no-template pilot finished Z20/20.
A B10-only pilot failed the geometry preflight and had zero C events.
These totals are algorithmic site-selection labels, not experimental
growth velocity, and no causal Fe/B-specific Z inhibition is claimed.

The finite XZ lateral template ends near X=49.35 angstrom; a later
X-labeled event may fill an unoccupied internal site without extending
the outward front. The optional per-axis extension is a NEW feature;
the original scripts and their SHA256 refer to the unmodified historical
engine. Results may change with larger domains and must be reevaluated.

Quick analysis, using only standard Python:
    python tools/analyze_growth.py path/to/growth_log.csv --window 250

The repository intentionally excludes large ASE/XYZ trajectories, ML
checkpoints and proprietary research data. Versioned scientific companion
archives hold full 2,001-frame trajectories and geometry audits.

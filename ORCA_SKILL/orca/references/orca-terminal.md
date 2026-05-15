# ORCA Terminal Workflow

Documentation baseline:
- ORCA 6.1 manual: https://www.faccts.de/docs/orca/6.1/manual/
- ORCA 6.1 tutorials: https://www.faccts.de/docs/orca/6.1/tutorials/
- Parallel runs: https://www.faccts.de/docs/orca/6.1/manual/contents/essentialelements/parallel.html
- Running ORCA: https://www.faccts.de/docs/orca/6.1/manual/contents/quickstartguide/running.html

## Preflight

1. Locate ORCA:
   - Windows: `where.exe orca`
   - Linux/macOS: `command -v orca`
2. Prefer the full executable path for parallel calculations.
3. If version output is not obvious from `orca --version`, run a tiny known-good input and read the ORCA header in the `.out`.
4. Check input paths before running: `.xyz`, `.gbw`, `.hess`, NEB product/TS guess, ORCAFF parameter files, custom solvent files.

## Running

Windows PowerShell:

```powershell
orca job.inp > job.out
```

Linux/macOS:

```bash
/full/path/to/orca job.inp > job.out 2>&1
```

ORCA writes stdout/stderr; redirect output to a file. Watch running jobs with `Get-Content job.out -Wait` on PowerShell or `tail -f job.out` on Unix.

## Parallel Runs

Request parallelism in the input, then call the regular ORCA driver. Do not start the ORCA driver with `mpirun`.

Simple input:

```orca
! B3LYP def2-SVP PAL4
```

General input:

```orca
%pal
  nprocs 16
end
```

For parallel jobs, prefer:

```bash
/full/path/to/orca job.inp > job.out 2>&1
```

## Memory

`%maxcore` is in MB per process, not total memory. Keep:

```text
maxcore * nprocs <= about 0.75 * available_RAM_MB
```

Example for 8 processes and about 64 GB RAM:

```orca
%pal nprocs 8 end
%maxcore 6000
```

If ORCA reports `Please increase MaxCore`, increase `%maxcore`, reduce `nprocs`, or choose a less memory-intensive method/basis.

## Files to Expect

- `.out`: redirected output log.
- `.gbw`: binary wavefunction/orbital/restart file.
- `.hess`: Hessian from frequency jobs.
- `.xyz`: optimized structures or generated structures.
- `.tmp`: temporary files; ORCA usually deletes them after normal termination.
- NEB-TS: `basename_initial_path_trj.xyz`, `basename_MEP_trj.xyz`, `basename_NEB-TS_converged.xyz`.
- SOLVATOR: `basename.solvator.xyz` and intermediate solvent-build files.
- DOCKER: `orca.docker.xyz`, `*.docker.*.optimized.xyz`, and related structure bundles.

## Output Checks

Always report:

- Normal termination: look for `ORCA TERMINATED NORMALLY`.
- SCF convergence: look for SCF convergence markers and failed convergence messages.
- Geometry convergence: look for optimization convergence summaries.
- Frequencies: count imaginary modes; minima normally require zero nontrivial imaginary modes, TS checks normally require one.
- Final energy: collect `FINAL SINGLE POINT ENERGY` and relevant correlated/perturbative energies.
- Warnings/errors: surface `ERROR`, `aborting`, `Please increase MaxCore`, missing files, parser errors, and module-specific failure messages.

## Common Debug Paths

- Unknown simple keyword: check ORCA version and spelling; some features require ORCA 6.1+.
- Missing `end`: verify every `%block` closes with `end`.
- Windows EOF/non-ASCII issue: save input as plain ASCII/UTF-8 without smart quotes.
- SCF fails: try `SlowConv`, `VerySlowConv`, `TightSCF` only after normal settings, level shift/damping, better initial guess, `MOREAD`, or simpler method for preoptimization.
- Geometry fails: preoptimize with xTB/r2SCAN-3c/PBEh-3c, add constraints, calculate initial Hessian, or reduce step size.
- Basis linear dependence: remove excessive diffuse functions, use tighter grids carefully, or change basis.
- `no orbitals found` with `MOREAD`: verify basename/path and that the `.gbw` belongs to the same molecule/basis/electron count.
- NEB-TS fails early: verify reactant/product atom ordering and that both are encounter complexes, not separate unrelated structures.
- ORCA_ESD fails: verify ground-state geometry matches the GS Hessian and that Hessian files are from compatible methods/geometries.

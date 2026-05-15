---
name: orca
description: Create, edit, run, debug, and interpret ORCA quantum chemistry calculations. Use when Codex works with ORCA .inp/.out/.gbw/.hess/.xyz files; terminal execution; Hybrid-DFT, DFT, ab initio, RIJCOSX, DLPNO-CCSD(T), NEB-TS, QM/MM, ONIOM, CRYSTAL-QMMM, TD-DFT, EOM-CCSD, STEOM-CCSD, CASSCF, NEVPT2, CASPT2, excited-state dynamics/ORCA_ESD, SOLVATOR, GOAT, DOCKER, VCD, or the ORCA Python Interface (OPI).
---

# ORCA

Use this skill to prepare ORCA inputs, run calculations when ORCA is installed, parse outputs, and debug failures. Treat ORCA 6.1 and OPI 2.0 as the default documentation baseline, but check the local ORCA version before relying on newer features.

## Workflow

1. Identify the task type: input drafting, local run, output parsing, failed-job debugging, OPI automation, or method selection.
2. Gather the minimum chemistry facts: structure file or coordinates, total charge, multiplicity, method/basis, solvent/model, job type, nprocs, memory, and whether the job is exploratory or production.
3. Load only the needed reference:
   - `references/orca-terminal.md` for terminal execution, `%pal`, `%maxcore`, job files, and diagnostics.
   - `references/orca-input-patterns.md` for DFT, DLPNO, NEB-TS, multiscale, TD-DFT, EOM/STEOM, CASSCF/NEVPT2/CASPT2, ORCA_ESD, GOAT, SOLVATOR, DOCKER, and VCD input patterns.
   - `references/orca-opi.md` for OPI installation, input generation, execution, and parsing.
4. Prefer existing `.xyz`, `.inp`, `.gbw`, and `.hess` files in the working directory over invented coordinates or state data.
5. For expensive jobs, produce the `.inp` and a run command first; run the calculation only when ORCA is available and the user asked for execution or the job is clearly small.

## Input Rules

- Always make charge and multiplicity explicit.
- Use `%pal nprocs N end` for general parallel settings; `PAL4`-style shortcuts are acceptable for simple examples.
- Set `%maxcore` in MB per process and keep `maxcore * nprocs` comfortably below physical RAM.
- Use `* xyzfile charge mult file.xyz` when a structure file exists.
- Add `RIJCOSX` and an auxiliary Coulomb/J basis for hybrid DFT or methods that benefit from it when appropriate.
- Do not silently choose an active space for CASSCF/NEVPT2/CASPT2. If the user did not provide it, propose a plausible active space and say it must be validated by orbital inspection.
- For NEB-TS, require reactant and product geometries with matching atom order.
- For ORCA_ESD, require consistent ground/excited-state Hessians and matching geometry; warn if they are missing.
- For QM/MM, ONIOM, and CRYSTAL-QMMM, require region definitions and force-field or QM2 settings before finalizing a production input.

## Tools

- Use `scripts/orca_make_input.py` to instantiate a template with a geometry file, charge, multiplicity, nprocs, and maxcore.
- Use `scripts/orca_run.py --dry-run` before launching a job; use it without `--dry-run` only when execution is intended.
- Use `scripts/orca_summarize.py` to summarize `.out` files and flag termination, energies, SCF status, imaginary frequencies, and common errors.
- Use templates in `assets/templates/` as starting points, then adjust method-specific blocks for the molecule and question.

## Validation

Before calling a generated ORCA input ready:

1. Check there is exactly one coordinate section or one `* xyzfile` line.
2. Check all `%...` blocks are closed with `end`.
3. Check auxiliary bases are consistent with RI/RIJCOSX/DLPNO usage.
4. Check restart references (`MOREAD`, `.gbw`, `.hess`, NEB product file, ORCA_ESD Hessians) point to existing files when running locally.
5. If parsing output, report whether ORCA terminated normally and whether the electronic/geometry/frequency part actually converged.

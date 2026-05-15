---
name: mesmer
description: Create, edit, validate, run, and interpret MESMER XML inputs and outputs for gas-phase master-equation/RRKM kinetics. Use when Codex works with MESMER, Mesmer.exe, MESMER XML GUI/MXG files, .xml inputs, pressure-dependent rate coefficients, energy grained master equation models, wells, transition states, sinks, reactants, bath gases, energy transfer, RRKM, ILT, tunnelling, sensitivity analysis, parameter fitting, Chebyshev/PLOG representations, or MESMER examples/QA workflows.
---

# MESMER

Use this skill for MESMER 7.x usage: XML input drafting, terminal runs, validation, and output triage. The local reference installation is `C:\Mesmer-7.1`; prefer its examples, schemas, and manual when available.

## Workflow

1. Identify the task: build XML, repair XML, run MESMER, summarize output, compare to examples, or extract rate coefficients.
2. Gather chemistry data before final XML: species/well/TS/product identities, ZPE or enthalpy convention, vibrational frequencies, rotational constants, symmetry numbers, spin multiplicities, molecular weights, Lennard-Jones parameters, energy-transfer model, bath gas, pressure/temperature grid, and reaction connectivity.
3. Load only the needed reference:
   - `references/mesmer-terminal.md` for command-line usage, local paths, QA, and run diagnostics.
   - `references/mesmer-xml.md` for XML structure, required sections, roles, units, and common blocks.
4. Prefer adapting an existing `C:\Mesmer-7.1\examples\...\*.xml` file that resembles the target chemistry.
5. Do not invent missing quantum chemistry or kinetic parameters. Mark gaps as TODOs or ask for the missing values.

## Input Rules

- Keep MESMER inputs as XML with root `<me:mesmer>` and namespaces matching local examples.
- Use `moleculeList`, `reactionList`, `me:conditions`, optional `me:modelParameters`, and `me:control`.
- Ensure every `<molecule ref="...">` in reactions points to a defined molecule `id`.
- Choose roles intentionally: `modelled` for wells/species included in the master equation, `sink` for loss/product channels, `transitionState` for barriers, `excessReactant`/`deficientReactant` for bimolecular source reactions.
- State energy units explicitly (`cm-1`, `kJ/mol`, etc.) and keep one consistent zero convention across the PES.
- Validate XML well-formedness and unresolved placeholders before running.
- For production kinetics, require frequencies and rotational constants for wells and transition states; do not use skeletal placeholder values.

## Tools

- Use `scripts/mesmer_make_input.py` to instantiate XML templates from `assets/templates/`.
- Use `scripts/mesmer_validate_xml.py` before running to catch malformed XML, unresolved placeholders, missing top-level sections, and broken molecule references.
- Use `scripts/mesmer_run.py --dry-run` before launching; run without `--dry-run` when execution is intended.
- Use `scripts/mesmer_summarize.py` to scan MESMER stdout/log/XML for errors, warnings, rate/coefficient lines, and generated files.

## Local Execution

On this machine, MESMER is currently found at:

```text
C:\Mesmer-7.1\Mesmer.exe
```

Typical run:

```powershell
cd C:\path\to\case
C:\Mesmer-7.1\Mesmer.exe input.xml > input.stdout.txt
```

Before running expensive or fitted models, copy the case into a working directory because MESMER can emit additional files near the input.

## Validation Checklist

Before calling an input ready:

1. XML parses without errors.
2. No `{{PLACEHOLDER}}` tokens remain.
3. All referenced molecules exist.
4. `me:conditions` has a bath gas and at least one `me:PTpair`.
5. Every RRKM reaction has a transition-state molecule.
6. Bimolecular ILT/source reactions have clear excess/deficient reactants and concentration where needed.
7. `me:modelParameters` grain size and energy range are appropriate for the intended accuracy.
8. Output is checked for normal completion, warnings, generated rate coefficients, and unit conventions.

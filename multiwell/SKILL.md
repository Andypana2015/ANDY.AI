---
name: multiwell
description: Create, validate, run, debug, and interpret MultiWell 2023 master-equation kinetics and related Densum workflows. Use when Codex works with MultiWell, Densum, multiwell.dat, densum.batch, .vibs, .dens, .crp, multiwell.out, multiwell.sum, multiwell.rate, multiwell.flux, RRKM/master-equation pressure-dependent kinetics, stochastic branching, canonical k(infinity), wells/transition states/products, ORCA/Gaussian-to-MultiWell preparation, or MACR-like gas-phase reaction networks.
---

# MultiWell

## Core Workflow

1. Define the kinetic model before writing files:
   - wells, product channels, entrance/exit channels, transition states, bath gas, temperature, pressure, and initial molecule.
   - keep a species/reaction ledger with source output files, energies, frequencies, rotational data, symmetry, and imaginary frequencies.
   - do not invent missing TS, well, product, Lennard-Jones, or energy-transfer data; mark assumptions in metadata.

2. Use the local installation by default:
   - manual: `C:\Users\ANDREI\Desktop\MCM(YORK)\Multiwell 2023\MultiWell-User-Manual-2023 (1).pdf`
   - executables: `C:\Users\ANDREI\Desktop\MCM(YORK)\Multiwell 2023\multiwell-2023-windows\bin`
   - for command syntax and file format details, read `references/manual-quick-reference.md`.

3. Build the model in a dedicated run directory:
   - keep `multiwell.dat` in the run directory.
   - keep separable species/TS vibrational inputs in `vibs\*.vibs`.
   - run Densum to create `*.dens`; copy or keep them where MultiWell expects them, commonly `DensData\*.dens` in existing local projects.
   - keep `multiwell.out`, `multiwell.sum`, `multiwell.rate`, `multiwell.flux`, `multiwell.array`, and `multiwell.dist` together with the input that generated them.

4. Generate Densum data first:
   - create one `.vibs` file per well and per TS used by a `SUM` reaction.
   - create `densum.batch` in the same folder as the `.vibs` files.
   - run from the `vibs` folder:

```powershell
& "C:\Users\ANDREI\Desktop\MCM(YORK)\Multiwell 2023\multiwell-2023-windows\bin\densum.exe" -batch
```

5. Build and audit `multiwell.dat`:
   - line 3 unit order is exact: pressure, energy, rotational units.
   - accepted pressure units include `ATM`, `BAR`, `MCC`; do not use `TOR`.
   - use one consistent energy zero. For reaction barriers, use `E0 = max(0, H_TS - H_reactant_well)` in the chosen energy units.
   - for reversible isomerizations, one `REV` reaction line is normally enough; MultiWell calculates the reverse rate from thermochemistry/detailed balance.
   - for product sinks, use `NOREV` unless a physically modelled reverse channel is required.

6. Run MultiWell from the run directory:

```powershell
& "C:\Users\ANDREI\Desktop\MCM(YORK)\Multiwell 2023\multiwell-2023-windows\bin\multiwell.exe"
```

7. Interpret outputs cautiously:
   - `multiwell.flux` and `multiwell.rate` contain canonical `k(inf)`, `A(inf)`, `E(inf)`, warnings, and flux data.
   - `multiwell.sum` is the compact summary and final population/branching view.
   - `multiwell.out` is the general output and should be checked for fatal input errors and warning counters.
   - stochastic results depend on the number of trials and seed; rerun/increase trials when small channels matter.

## Scripts

Use these helpers before trusting a run:

```powershell
python C:\Users\ANDREI\.codex\skills\multiwell\scripts\audit_multiwell_dat.py path\to\multiwell.dat
python C:\Users\ANDREI\.codex\skills\multiwell\scripts\parse_multiwell_output.py path\to\multiwell.flux --dat path\to\multiwell.dat
```

`audit_multiwell_dat.py` checks units, counts, wells/products/reactions, keyword groups, nonnegative E0 values, and missing density files.

`parse_multiwell_output.py` extracts the canonical rate table into CSV-like output, including labels, mapped species names when `--dat` is supplied, `E0(kcal)`, `k(inf)`, `A(inf)`, `E(inf)kcal`, and warning codes.

## Validation Checklist

Before giving results to the user:

- Confirm every well and TS came from a normal-terminated quantum-chemistry/frequency job.
- Confirm minima have no final imaginary frequency and TSs have exactly one relevant imaginary frequency.
- Confirm `.vibs` files omit the TS imaginary mode when constructing TS sums of states.
- Confirm `E0` values match the reaction ledger and energy unit in `multiwell.dat`.
- Confirm all `SUM` channels have matching density/sum files for the referenced TS names.
- Confirm bath gas parameters, collider mass, sigma, epsilon, and energy-transfer model are stated as assumptions or sourced.
- Report whether rates are high-pressure canonical `k(inf)`, stochastic finite-pressure branching, or effective bimolecular rates derived by multiplying by an external capture rate.

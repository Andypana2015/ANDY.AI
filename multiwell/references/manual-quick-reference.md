# MultiWell Manual Quick Reference

Source guide: `C:\Users\ANDREI\Desktop\MCM(YORK)\Multiwell 2023\MultiWell-User-Manual-2023 (1).pdf`.

Local executables: `C:\Users\ANDREI\Desktop\MCM(YORK)\Multiwell 2023\multiwell-2023-windows\bin`.

## Tool Chain

- `mominert.exe`: moments of inertia and rotational constants from coordinates.
- `gaussian2multi.exe`: generate MultiWell-style data from Gaussian output when applicable.
- `densum.exe`: separable sums and densities of states from `.vibs` files.
- `bdens.exe`, `paradensum.exe`, `sctst.exe`, `parsctst.exe`: non-separable vibration and SCTST related workflows.
- `ktools.exe`: J-resolved and related kinetic utility calculations.
- `thermo.exe`: thermodynamic calculations from molecular data.
- `multiwell.exe`: stochastic master-equation simulation and rate/flux output.

## Recommended Run Directory

Keep each model in its own directory:

```text
model-name/
  multiwell.dat
  multiwell.out
  multiwell.sum
  multiwell.rate
  multiwell.flux
  multiwell.array
  multiwell.dist
  vibs/
    densum.batch
    WELL.vibs
    TS.vibs
  DensData/
    WELL.dens
    TS.dens
  metadata/
    species_ledger.csv
    reaction_ledger.csv
```

This avoids mixing outputs from different runs and preserves reproducibility.

## Densum Batch Mode

All `.vibs` files listed in `densum.batch` must be in the same directory, and each filename must include the `.vibs` extension.

Format:

```text
Egrain1, Imax1, Isize, Emax2
name1.vibs
name2.vibs
name3.vibs
```

Example:

```text
100.0, 400, 1000, 60000.0
WVDW.vibs
BETA1.vibs
TS_B1.vibs
```

Run from the directory containing `densum.batch`:

```powershell
& "C:\Users\ANDREI\Desktop\MCM(YORK)\Multiwell 2023\multiwell-2023-windows\bin\densum.exe" -batch
```

Check that Densum finishes for every file and that the output density files are available to MultiWell. Existing local MACR runs use `DensData\*.dens`.

## multiwell.dat Skeleton

The compact line structure used by local MACR-style runs is:

```text
title
Egrain1 Imax1 Isize Emax2 random_seed
'ATM' 'KCAL' 'CM-1'
Temp Tvib
Np
P1 P2 ...
NWells NProds
well_index 'WELL_NAME' energy rotor_param ext_sym qel opt_isom
...
product_index 'PRODUCT_NAME' energy
...
collider_sigma collider_epsilon collider_mass molecule_mass
well_index sigma epsilon exp_down_model deltaEdown ...
'LJ'
...
NReactions
reactant_index product_index 'TS_NAME' ts_rotor ext_sym qel opt_isom A E0 'REV|NOREV' 'FAST|SLOW' 'NOTUN|TUN' 'NOCENT|CENT1|CENT2|CENTX' 'SUM|CRP|...'
...
NTrials 'TIME' final_time 'THERMAL' initial_well e_shift_flag e_shift
```

Manual reminders:

- Line 3 unit order is exact: pressure units, energy units, rotational units.
- Pressure units include `ATM`, `BAR`, `MCC`; `TOR` is not accepted in MultiWell 2023.
- Energy units include `CM-1`, `KCAL`, `KJOU`.
- Rotational units include `AMUA`, `GMCM`, `CM-1`, `MHZ`, `GHZ`.
- Always provide one keyword from each reaction keyword group.
- `REV` asks MultiWell to calculate the reverse channel; `NOREV` suppresses it.
- `FAST` neglects IVR limitations; `SLOW` includes IVR limitations and needs extra parameters.
- `NOTUN` ignores tunneling; `TUN` uses an Eckart tunneling treatment and needs extra parameters.
- `NOCENT` skips centrifugal correction; `CENT1`, `CENT2`, and `CENTX` are specialized options.
- `SUM` means the rate source is a sums-of-states/density file. `CRP` means cumulative reaction probability data. Check the manual for less common source keywords.

## Output Files

- `multiwell.out`: general output, canonical rate table, warnings, and simulation trace.
- `multiwell.sum`: output summary and compact population/branching data.
- `multiwell.array`: input and metadata arrays.
- `multiwell.rate`: reaction flux coefficients.
- `multiwell.flux`: reactive fluxes and canonical rate table.
- `multiwell.dist`: energy distributions.

Canonical rate table fields to inspect:

- reaction labels such as `01-->05`.
- `TS_Name`.
- `Eo(kcal)` and other unit variants.
- `k(inf)`, the canonical high-pressure rate.
- `A(inf)` and `E(inf)`.
- `WARNING!!!`; nonzero values require interpretation before reporting.
- source code values: `1` for sums-of-states file, `2` for k(E), `3` for CRP, negative values for reverse reaction handling.

## Chemistry QA

- Treat separated reactants, wells, TSs, and products as separate species with an explicit energy zero.
- For wells and TSs from ORCA/Gaussian, prefer enthalpy at the chosen temperature when the model was built that way; be consistent.
- For a TS line, use `E0 = max(0, E_TS - E_reactant_well)`.
- For reverse barriers, calculate from the product well energy or let `REV` handle the reverse if it is the same elementary isomerization.
- For a sink product, the product energy still matters for thermodynamics and detailed balance checks, but a `NOREV` sink does not produce a reverse channel.
- For a bimolecular entrance capture that is external to MultiWell, report MultiWell branching separately from effective bimolecular rates.
- When converting to Kintecus, distinguish `E0`, `E(inf)`, and fitted Arrhenius `Ea`; they are not automatically the same quantity.

## Common Failure Modes

- Missing final blank line can break FORTRAN reads; preserve a trailing newline.
- Mismatched `NWells`, `NProds`, or `NReactions` counts shift every subsequent parse.
- `TOR` pressure units fail in MultiWell 2023; use `ATM`, `BAR`, or `MCC`.
- Product/well numbering errors silently map rates to the wrong channel.
- TS `.dens` filename must match the TS name in the reaction line for `SUM` channels.
- Including the TS imaginary frequency in a `.vibs` file corrupts the density/sum of states.
- Tiny stochastic branches need more trials; do not overinterpret a zero count from too few trials.

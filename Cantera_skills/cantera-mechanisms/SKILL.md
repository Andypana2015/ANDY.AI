---
name: cantera-mechanisms
description: Create, edit, convert, validate, and use chemical reaction mechanisms for Cantera with Python. Use when Codex works on Cantera YAML mechanisms, Chemkin-to-Cantera conversion, gas-phase or surface kinetics files, species/reaction YAML entries, ct.Solution Python workflows, reactor smoke tests, rate constant sanity checks, or mechanism debugging for Cantera.
---

# Cantera Mechanisms

## Overview

Build Cantera mechanisms as explicit YAML files plus Python validation/simulation code. Prefer reproducible inputs, source-traceable thermo/rate data, and executable checks over hand-waved mechanism edits.

## Workflow

1. Define the target: phase type, Cantera version, species set, pressure/temperature range, rate law families, and whether the output should be a standalone YAML mechanism, a converted Chemkin mechanism, or a Python driver around an existing mechanism.
2. Require sources for kinetic, thermodynamic, and transport data. Do not invent NASA polynomials, transport parameters, or rate constants; if placeholders are unavoidable, label them clearly and keep them out of production-ready outputs.
3. Prefer Cantera YAML for mechanisms. Use Python for generation, validation, simulation, filtering, or reporting, but keep the mechanism portable as `.yaml` unless the user explicitly asks for a Python-only construction.
4. Convert legacy inputs with official Cantera tools when possible: `python -m cantera.ck2yaml --input=chem.inp --thermo=therm.dat --transport=tran.dat` for gas mechanisms, adding `--surface=surf.inp` for surface chemistry.
5. Validate by loading the mechanism with `ct.Solution(...)`, checking species/reaction counts, evaluating rates at representative states, and running a minimal reactor or equilibrium smoke test when relevant.
6. Report assumptions, data gaps, Cantera version sensitivity, and the exact files/commands used.

## Authoring Rules

- Start from a known working Cantera YAML file or converted Chemkin file when editing a real mechanism.
- Use `units:` in YAML whenever rate data are not in Cantera defaults; make rate pre-exponential units explicit for non-elementary orders.
- Keep phase names stable and pass them explicitly in Python (`ct.Solution("mech.yaml", "gas")`) when a file has multiple phases.
- Treat duplicate reactions, third-body efficiencies, falloff/PLOG/Chebyshev data, and surface sticking coefficients as high-risk edits requiring extra validation.
- Check atom balance, declared species, missing thermo, pressure-dependent ranges, duplicate reaction flags, temperature validity of thermo fits, and finite rates at the intended operating states.
- For reduced mechanisms, compare ignition delay, major species profiles, or target observables against the parent mechanism over the requested conditions.

## Python Pattern

Use this base pattern for validation scripts and examples:

```python
import cantera as ct

gas = ct.Solution("mechanism.yaml", "gas")
gas.TPX = 1000.0, ct.one_atm, "H2:2, O2:1, N2:3.76"

print(gas.n_species, gas.n_reactions)
print(gas.reaction_equations()[:5])
print(gas.net_production_rates)
```

For reactor smoke tests, keep the first test small and deterministic: set the initial state, create one `IdealGasReactor` or `IdealGasConstPressureReactor`, advance a short physical time, and confirm finite temperature, pressure, composition, and rates.

## Resources

- Use `scripts/validate_cantera_mechanism.py` to load a mechanism, print a compact summary, evaluate finite rates, and flag duplicate-equation risks.
- Read `references/cantera-yaml-patterns.md` when writing or debugging YAML structure, reaction entries, conversion commands, or Python loading snippets.

# Cantera YAML and Python Patterns

Use these notes for mechanism construction and debugging. They are based on the official stable Cantera documentation for YAML input files, mechanism creation, reactions, and Chemkin conversion.

Official references:
- https://cantera.org/stable/userguide/input-tutorial.html
- https://cantera.org/stable/userguide/creating-mechanisms.html
- https://cantera.org/stable/yaml/reactions.html
- https://cantera.org/stable/userguide/ck2yaml-tutorial.html

## Minimal YAML Structure

```yaml
description: |-
  Short source-traceable description of the mechanism.
generator: manual
cantera-version: 3.2.0
units: {length: cm, time: s, quantity: mol, activation-energy: cal/mol}

phases:
- name: gas
  thermo: ideal-gas
  elements: [H, O, N]
  species: [H2, O2, H2O, H, O, OH, N2]
  kinetics: gas
  transport: mixture-averaged
  reactions: all
  state: {T: 1000.0 K, P: 1 atm}

species:
- name: H2
  composition: {H: 2}
  thermo:
    model: NASA7
    temperature-ranges: [200.0, 1000.0, 3500.0]
    data:
    - [2.34433112, 7.98052075e-03, -1.94781510e-05, 2.01572094e-08, -7.37611761e-12,
       -917.935173, 0.683010238]
    - [3.33727920, -4.94024731e-05, 4.99456778e-07, -1.79566394e-10, 2.00255376e-14,
       -950.158922, -3.20502331]

reactions:
- equation: H2 + O <=> H + OH
  rate-constant: {A: 3.87e+04 cm^3/mol/s, b: 2.7, Ea: 6260 cal/mol}
```

## Importing Species From Existing Files

Use source mappings when borrowing vetted species definitions from another Cantera YAML file:

```yaml
phases:
- name: gas
  thermo: ideal-gas
  species:
  - gri30.yaml/species: [H2, O2, H2O, CH4, CO, CO2, N2]
  kinetics: gas
  reactions: all
```

## Common Reaction Entries

Elementary:

```yaml
- equation: CO + OH <=> CO2 + H
  rate-constant: {A: 4.76e+07 cm^3/mol/s, b: 1.228, Ea: 70 cal/mol}
```

Three-body:

```yaml
- equation: 2 O + M <=> O2 + M
  type: three-body
  rate-constant: {A: 1.2e+17 cm^6/mol^2/s, b: -1.0, Ea: 0.0}
  efficiencies: {H2: 2.4, H2O: 15.4, AR: 0.83}
```

Duplicate reactions:

```yaml
- equation: HO2 + HO2 <=> H2O2 + O2
  duplicate: true
  rate-constant: {A: 1.30e+11 cm^3/mol/s, b: 0.0, Ea: -1630 cal/mol}
- equation: HO2 + HO2 <=> H2O2 + O2
  duplicate: true
  rate-constant: {A: 4.20e+14 cm^3/mol/s, b: 0.0, Ea: 12000 cal/mol}
```

For falloff, chemically activated, PLOG, Chebyshev, sticking, electrochemical, or plasma reactions, check the official reaction reference for the exact required fields before writing the entry.

## Chemkin Conversion

Gas mechanism:

```bash
python -m cantera.ck2yaml --input=chem.inp --thermo=therm.dat --transport=tran.dat
```

Surface plus gas mechanism:

```bash
python -m cantera.ck2yaml --input=gas.inp --thermo=therm.dat --surface=surf.inp
```

Use `--permissive` only after recording the parser warnings and confirming that ignored issues are scientifically acceptable.

## Python Loading and Smoke Test

```python
import cantera as ct

gas = ct.Solution("mechanism.yaml", "gas")
gas.TPX = 1000.0, ct.one_atm, "CH4:1, O2:2, N2:7.52"

reactor = ct.IdealGasConstPressureReactor(gas)
network = ct.ReactorNet([reactor])
network.advance(1e-4)

assert reactor.T > 0
assert all(value >= 0 for value in reactor.thermo.X)
```

## Review Checklist

- YAML loads with the intended phase name.
- Every phase has the expected species, thermo model, kinetics model, and reactions.
- Units are explicit and consistent with published rate data.
- Species thermo and transport come from traceable sources.
- Third-body efficiencies do not double-count explicit third bodies.
- Duplicate reactions are intentionally marked.
- Rates, net rates of progress, and net production rates are finite at representative states.
- Reduced mechanisms are compared against the parent mechanism for the user's target observables.

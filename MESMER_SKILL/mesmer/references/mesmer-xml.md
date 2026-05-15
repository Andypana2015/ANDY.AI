# MESMER XML Patterns

Use MESMER 7.1 local examples and schemas as the source of truth:

```text
C:\Mesmer-7.1\examples
C:\Mesmer-7.1\schemas\mesmer.xsd
C:\Mesmer-7.1\schemas\CMLforMesmer.xsd
```

## Root

Use the same namespaces as local examples:

```xml
<?xml version="1.0" encoding="utf-8"?>
<me:mesmer xmlns="http://www.xml-cml.org/schema"
           xmlns:me="http://www.chem.leeds.ac.uk/mesmer"
           xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  ...
</me:mesmer>
```

## Minimal Sections

```xml
<me:title>Title</me:title>
<moleculeList>...</moleculeList>
<reactionList>...</reactionList>
<me:conditions>...</me:conditions>
<me:control>...</me:control>
```

`me:modelParameters` is optional but commonly needed for production master-equation work:

```xml
<me:modelParameters>
  <me:grainSize units="cm-1">100</me:grainSize>
  <me:energyAboveTheTopHill>50</me:energyAboveTheTopHill>
</me:modelParameters>
```

## Molecule Block

Well/modelled species:

```xml
<molecule id="WELL_A">
  <propertyList>
    <property dictRef="me:ZPE">
      <scalar units="cm-1">0.0</scalar>
    </property>
    <property dictRef="me:rotConsts">
      <array units="cm-1"> 1.0 0.5 0.3 </array>
    </property>
    <property dictRef="me:symmetryNumber">
      <scalar>1</scalar>
    </property>
    <property dictRef="me:vibFreqs">
      <array units="cm-1"> 500 750 1000 </array>
    </property>
    <property dictRef="me:MW">
      <scalar>30.0</scalar>
    </property>
    <property dictRef="me:spinMultiplicity">
      <scalar>1</scalar>
    </property>
    <property dictRef="me:sigma">
      <scalar>3.8</scalar>
    </property>
    <property dictRef="me:epsilon">
      <scalar>150.0</scalar>
    </property>
  </propertyList>
  <me:energyTransferModel xsi:type="me:ExponentialDown">
    <me:deltaEDown units="cm-1">200</me:deltaEDown>
  </me:energyTransferModel>
  <me:DOSCMethod xsi:type="me:QMRotors"/>
</molecule>
```

Transition states use the same molecule data pattern, but are referenced with `me:type="transitionState"` inside reactions.

## RRKM Isomerization or Dissociation

```xml
<reaction id="R1">
  <reactant>
    <molecule ref="WELL_A" me:type="modelled"/>
  </reactant>
  <product>
    <molecule ref="WELL_B" me:type="modelled"/>
  </product>
  <me:MCRCMethod name="RRKM"/>
  <me:transitionState>
    <molecule ref="TS_A_B" me:type="transitionState"/>
  </me:transitionState>
</reaction>
```

Use `me:type="sink"` for irreversible loss/product channels that should not be modelled as wells.

## Bimolecular ILT / Association Source

Pattern from `H2Ominimal.xml`:

```xml
<reaction id="R1" reversible="true">
  <reactant>
    <molecule ref="A" role="excessReactant"/>
  </reactant>
  <reactant>
    <molecule ref="B" role="deficientReactant"/>
  </reactant>
  <product>
    <molecule ref="AB" role="modelled"/>
  </product>
  <me:MCRCMethod xsi:type="me:MesmerILT">
    <me:preExponential units="cm3molecule-1s-1">1.0e-10</me:preExponential>
    <me:activationEnergy units="kJ/mol">0.0</me:activationEnergy>
    <me:nInfinity>0.0</me:nInfinity>
  </me:MCRCMethod>
  <me:excessReactantConc>1.0e14</me:excessReactantConc>
</reaction>
```

Use this when the high-pressure-limit capture/association rate is represented analytically rather than with an explicit TS.

## Conditions

```xml
<me:conditions>
  <me:bathGas>N2</me:bathGas>
  <me:PTs>
    <me:PTpair units="Torr" P="760" T="298.15"/>
    <me:PTpair units="Torr" P="760" T="350"/>
  </me:PTs>
</me:conditions>
```

Use pressure units seen in examples: `Torr`, `mbar`, etc. Keep the grid explicit for reproducibility.

## Control

Simple:

```xml
<me:control>
  <me:diagramEnergyOffset>0</me:diagramEnergyOffset>
</me:control>
```

Diagnostic production run:

```xml
<me:control>
  <me:calcMethod name="simpleCalc"/>
  <me:testDOS/>
  <me:testMicroRates/>
  <me:printSpeciesProfile/>
  <me:printSinkFluxes/>
</me:control>
```

## Quality Rules

- IDs should be stable ASCII identifiers without spaces when creating new files.
- Keep molecular data blocks complete for wells and TSs.
- For transition states, omit the imaginary frequency from `me:vibFreqs`; MESMER examples list real modes for TS molecule data.
- Use exact values from quantum chemistry extraction, not rounded placeholder values, for production.
- Add comments only for TODOs or provenance; keep runnable XML clean.

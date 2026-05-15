# MESMER Terminal Workflow

Documentation baseline:
- Local install: `C:\Mesmer-7.1`
- Local manual: `C:\Mesmer-7.1\Documentation\MESMER manual.pdf`
- Local examples: `C:\Mesmer-7.1\examples`
- Local QA: `C:\Mesmer-7.1\MesmerQA`
- SourceForge latest checked: MESMER 7.1, dated 2024-12-03, https://sourceforge.net/projects/mesmer/files/mesmer/7.1/

MESMER is a command-line program for energy-grained master equation/RRKM kinetics for dissociation, isomerization, and association processes on multi-well PESs.

## Locate MESMER

Windows:

```powershell
where.exe mesmer
where.exe Mesmer.exe
```

Known local executable:

```powershell
C:\Mesmer-7.1\Mesmer.exe
```

## Run a Job

Run in the folder containing the XML file:

```powershell
cd C:\path\to\case
C:\Mesmer-7.1\Mesmer.exe input.xml > input.stdout.txt
```

The SourceForge ReadMe describes the standard command as:

```text
mesmer infile.xml
```

Use a full executable path when PATH is ambiguous.

## QA and Examples

Check installation:

```powershell
cd C:\Mesmer-7.1\MesmerQA
.\QA.bat
```

Use examples as templates:

```text
C:\Mesmer-7.1\examples\H2Ominimal\H2Ominimal.xml
C:\Mesmer-7.1\examples\cis_to_trans_But-2-ene\cis_to_trans_But-2-ene.xml
C:\Mesmer-7.1\examples\AcetylO2\Acetyl_O2_associationEx.xml
C:\Mesmer-7.1\examples\AnalyticalRepresentation\Plog.xml
C:\Mesmer-7.1\examples\AnalyticalRepresentation\Chebyshev.xml
C:\Mesmer-7.1\examples\SensitivityAnalysis\ipropyl_SA.xml
C:\Mesmer-7.1\examples\Tunnelling\Acetyl_O2_associationEx1.xml
```

Choose a similar example before creating XML from scratch.

## Expected Inputs

MESMER input is XML. A practical model normally needs:

- Molecules/wells/TSs/products in `moleculeList`
- Reaction network in `reactionList`
- Conditions in `me:conditions`
- Optional `me:modelParameters` for grain size and energy range
- Optional `me:control` for print/debug/fit settings

Common quantum chemistry-derived data:

- ZPE or enthalpy convention for every PES feature
- Rotational constants
- Vibrational frequencies
- Symmetry number
- Molecular weight
- Spin multiplicity
- Lennard-Jones `sigma` and `epsilon` for collisional energy transfer
- Energy-transfer model, commonly `me:ExponentialDown`

## Output Triage

After a run, report:

- Whether the executable returned code 0.
- New/modified files in the working directory.
- Any lines containing `error`, `warning`, `failed`, `invalid`, `schema`, `rate coefficient`, `eigenvalue`, `phenomenological`, or `Chebyshev`.
- Whether output XML was produced or the input XML was rewritten/augmented.
- Units of reported rate coefficients.

## Common Failures

- XML not well-formed: parse before running.
- Namespace mismatch: copy root namespace declarations from local examples.
- Broken molecule reference: every `ref` must match a molecule `id`.
- Missing TS for RRKM: add `<me:transitionState>` with a defined TS molecule.
- Inconsistent energy convention: do not mix arbitrary ZPE with enthalpy conventions without documenting offsets.
- Missing bath gas properties: ensure the bath gas molecule exists and has collisional parameters when required.
- Placeholder values left in XML: search for `{{` and `TODO`.

# Codex Plugins and Created Skills Manifest

Generated on: 2026-05-15
Machine user: `ANDREI`

This file lists the Codex plugins available in the session and the local skills/assets created during the session so they can be documented or uploaded to GitHub.

## Enabled Codex Plugins

These plugins were available in the Codex session. They were not installed by the assistant during this session; they were already enabled by the environment.

| Plugin | Purpose |
| --- | --- |
| Browser | In-app browser automation for local targets such as `localhost`, `127.0.0.1`, and file URLs. |
| GitHub | Repository, issue, pull request, CI, and publishing workflows through GitHub connector/CLI support. |
| Gmail | Gmail inbox/search/thread triage, summaries, action extraction, and draft workflows. |

## Built-In / System Skills Available

These were already available before the custom work:

- `imagegen`
- `openai-docs`
- `plugin-creator`
- `skill-creator`
- `skill-installer`
- `browser-use:browser`
- `github:github`
- `github:gh-address-comments`
- `github:gh-fix-ci`
- `github:yeet`
- `gmail:gmail`
- `gmail:gmail-inbox-triage`

## Skills Created During This Session

### ORCA Skill

Installed skill path:

```text
C:\Users\ANDREI\.codex\skills\orca
```

Desktop copy:

```text
C:\Users\ANDREI\Desktop\ORCA_SKILL
```

Purpose:

- Create, edit, run, debug, and parse ORCA quantum chemistry calculations.
- Focus areas: DFT, Hybrid-DFT, ab initio, RIJCOSX, DLPNO-CCSD(T), NEB-TS, QM/MM, ONIOM, CRYSTAL-QMMM, TD-DFT, EOM-CCSD, STEOM-CCSD, CASSCF, NEVPT2, CASPT2, ORCA_ESD, SOLVATOR, GOAT, DOCKER, VCD, and ORCA Python Interface.

Main files:

```text
ORCA_SKILL/
  helpers/
    orca_make_input.py
    orca_run.py
    orca_summarize.py
  orca/
    SKILL.md
    agents/openai.yaml
    references/orca-input-patterns.md
    references/orca-opi.md
    references/orca-terminal.md
    scripts/orca_make_input.py
    scripts/orca_run.py
    scripts/orca_summarize.py
    assets/templates/casscf-nevpt2-caspt2.inp
    assets/templates/crystal-qmmm.inp
    assets/templates/dft-opt-freq.inp
    assets/templates/dlpno-ccsdt.inp
    assets/templates/docker.inp
    assets/templates/eom-steom.inp
    assets/templates/esd-absorption.inp
    assets/templates/goat.inp
    assets/templates/hybrid-rijcosx-sp.inp
    assets/templates/neb-ts.inp
    assets/templates/qmmm-oniom.inp
    assets/templates/solvator.inp
    assets/templates/tddft.inp
    assets/templates/vcd.inp
```

Local ORCA detected:

```text
D:\ORCA\orca.exe
```

Validation performed:

- Codex skill validation passed.
- All ORCA templates rendered.
- `orca_run.py` dry-run tested.
- Real ORCA smoke test completed with `HF STO-3G` water single point.

### MESMER Skill

Installed skill path:

```text
C:\Users\ANDREI\.codex\skills\mesmer
```

Desktop copy:

```text
C:\Users\ANDREI\Desktop\MESMER_SKILL
```

Purpose:

- Create, edit, validate, run, and interpret MESMER XML inputs/outputs for gas-phase RRKM/master-equation kinetics.
- Focus areas: MESMER XML, MESMER XML GUI/MXG-compatible skeletons, energy-grained master equation models, wells, transition states, sinks, bath gases, energy transfer, ILT, RRKM, pressure-dependent rate coefficients, Chebyshev/PLOG-style outputs, QA/example workflows.

Main files:

```text
MESMER_SKILL/
  helpers/
    mesmer_make_input.py
    mesmer_validate_xml.py
    mesmer_run.py
    mesmer_summarize.py
  mesmer/
    SKILL.md
    agents/openai.yaml
    references/mesmer-terminal.md
    references/mesmer-xml.md
    scripts/mesmer_make_input.py
    scripts/mesmer_validate_xml.py
    scripts/mesmer_run.py
    scripts/mesmer_summarize.py
    assets/templates/minimal-ilt.xml
    assets/templates/rrkm-two-well.xml
```

Local MESMER detected:

```text
C:\Mesmer-7.1\Mesmer.exe
```

Validation performed:

- Codex skill validation passed.
- MESMER XML templates rendered and passed lightweight XML validation.
- Real MESMER 7.1 smoke test ran against local `H2Ominimal.xml`.
- MESMER produced `mesmer_out.xml`, `mesmer.log`, and `mesmer.test`.

## External Documentation Used

ORCA:

- https://www.faccts.de/docs/orca/6.1/manual/
- https://www.faccts.de/docs/orca/6.1/tutorials/
- https://www.faccts.de/docs/opi/2.0/docs/

MESMER:

- https://sourceforge.net/projects/mesmer/files/mesmer/7.1/
- Local installation: `C:\Mesmer-7.1`

## Suggested GitHub Layout

For a clean repository, use this structure:

```text
codex-chemistry-skills/
  README.md
  ORCA_SKILL/
    helpers/
    orca/
  MESMER_SKILL/
    helpers/
    mesmer/
  CODEX_PLUGINS_AND_SKILLS_MANIFEST.md
```

Notes:

- Do not upload large proprietary/commercial binaries such as `Mesmer.exe`, ORCA binaries, installers, or PDFs unless licensing permits it.
- The custom skill folders and helper scripts are text files and are suitable for GitHub.
- If publishing publicly, review paths containing your Windows username and remove private project data.

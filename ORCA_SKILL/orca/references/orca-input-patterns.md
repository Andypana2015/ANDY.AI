# ORCA Input Patterns

Use these as starting points, not blind final answers. Replace placeholders, check charge/multiplicity, and adapt the method to the molecule and scientific question.

Key official references:
- General input: https://www.faccts.de/docs/orca/6.1/tutorials/first_steps/input_output.html
- DFT and RI: https://www.faccts.de/docs/orca/6.1/manual/contents/modelchemistries/dft.html
- NEB-TS: https://www.faccts.de/docs/orca/6.1/tutorials/react/nebts.html
- Multiscale/QM-MM/ONIOM/Crystal-QMMM: https://www.faccts.de/docs/orca/6.1/manual/contents/multiscalesimulations/qmmm-general.html
- TD-DFT: https://www.faccts.de/docs/orca/6.1/manual/contents/spectroscopyproperties/tddft.html
- EOM-CCSD: https://www.faccts.de/docs/orca/6.1/manual/contents/spectroscopyproperties/eom.html
- STEOM-DLPNO-CCSD: https://www.faccts.de/docs/orca/6.1/manual/contents/spectroscopyproperties/dlpno-steom.html
- CASSCF/NEVPT2/CASPT2: https://www.faccts.de/docs/orca/6.1/manual/contents/modelchemistries/CASSCF.html
- ORCA_ESD: https://www.faccts.de/docs/orca/6.1/manual/contents/spectroscopyproperties/esd.html
- SOLVATOR/GOAT/DOCKER/VCD tutorials are in the ORCA 6.1 tutorial set.

## Skeleton

```orca
! METHOD BASIS JOBTYPE

%pal nprocs 8 end
%maxcore 4000

* xyzfile 0 1 molecule.xyz
```

ORCA input is case-insensitive. Keep generated inputs ASCII, use straight quotes, and close `%` blocks with `end`.

## DFT and Hybrid DFT

Geometry optimization plus frequencies:

```orca
! B3LYP D4 def2-TZVP def2/J RIJCOSX TightSCF Grid5 FinalGrid6 Opt Freq

%pal nprocs 8 end
%maxcore 4000

* xyzfile 0 1 molecule.xyz
```

Production single point on optimized geometry:

```orca
! wB97M-V def2-TZVPP def2/J RIJCOSX TightSCF Grid5 FinalGrid6

%pal nprocs 8 end
%maxcore 4000

* xyzfile 0 1 opt.xyz
```

Implicit solvent:

```orca
! r2SCAN-3c CPCM(water) Opt Freq
* xyzfile 0 1 molecule.xyz
```

Use `RIJCOSX` for hybrid DFT unless there is a reason not to. Add `def2/J` or `AutoAux` if no reliable auxiliary basis is chosen.

## Ab Initio and Wavefunction Jobs

HF:

```orca
! RHF def2-TZVP TightSCF
* xyzfile 0 1 molecule.xyz
```

MP2:

```orca
! MP2 def2-TZVP def2-TZVP/C TightSCF
%pal nprocs 8 end
%maxcore 4000
* xyzfile 0 1 molecule.xyz
```

Canonical CCSD(T), small systems only:

```orca
! CCSD(T) cc-pVTZ TightSCF
%pal nprocs 8 end
%maxcore 6000
* xyzfile 0 1 molecule.xyz
```

For large systems, prefer DLPNO methods.

## DLPNO-CCSD(T)

Good default single point after a DFT geometry:

```orca
! DLPNO-CCSD(T) def2-TZVPP def2-TZVPP/C def2/J RIJCOSX TightSCF TightPNO

%pal nprocs 16 end
%maxcore 5000

%mdci
  MaxIter 100
end

* xyzfile 0 1 opt.xyz
```

Exploratory/faster:

```orca
! DLPNO-CCSD(T) def2-TZVP AutoAux TightSCF NormalPNO
* xyzfile 0 1 opt.xyz
```

Use `TightPNO` for production energetics. Use `AutoAux` only when a named auxiliary basis is not available or when drafting a portable first input.

## NEB-TS

Requirements:
- Reactant and product must have identical atom order.
- Reactant and product should be full encounter complexes.
- Preoptimize both endpoints at the same level or use `%neb PreOpt true end`.

Basic:

```orca
! PBEh-3c NEB-TS FREQ

%neb
  NEB_END_XYZFILE "product.xyz"
end

* xyzfile 0 1 reactant.xyz
```

With a TS guess:

```orca
! r2SCAN-3c NEB-TS FREQ PAL8

%neb
  NEB_END_XYZFILE "product.xyz"
  NEB_TS_XYZFILE  "guessTS.xyz"
end

%geom
  Calc_Hess true
end

* xyzfile 0 1 reactant.xyz
```

Variants: `FAST-NEB-TS`, `LOOSE-NEB-TS`, `TIGHT-NEB-TS`, `ZOOM-NEB-TS`. Use `FAST` for screening and `TIGHT`/`ZOOM` for difficult paths.

Excited-state NEB-TS with TD-DFT:

```orca
! B3LYP def2-SVP RIJCOSX def2/J NEB-TS

%neb
  NEB_END_XYZFILE "product.xyz"
end

%tddft
  NRoots 3
  IRoot 1
end

* xyzfile 0 1 reactant.xyz
```

## QM/MM and ONIOM

Additive QM/MM needs force-field parameters:

```orca
! QMMM B3LYP D4 def2-SVP def2/J RIJCOSX Opt

%qmmm
  QMAtoms {0 1 2 27 28} end
  ORCAFFFilename "system.ORCAFF.prms"
end

* xyzfile 0 1 system.xyz
```

QM/XTB two-layer ONIOM:

```orca
! QM/XTB B3LYP D4 def2-SVP def2/J RIJCOSX Opt

%qmmm
  QMCoreAtoms {7 12} end
  ActiveCoreAtoms {7 12} end
end

* xyzfile 0 1 system.xyz
```

QM/QM2 two-layer ONIOM with custom lower method:

```orca
! QM/QM2 wB97X-D3 def2-TZVP

%qmmm
  QM2CustomMethod "PBE D3BJ def2-SVP"
  QMAtoms {2:3} {6:13} end
end

* xyzfile 0 1 system.xyz
```

For production multiscale inputs, confirm atom indexing and region definitions from the current ORCA manual and the user's structure. Do not guess QM atoms silently.

## CRYSTAL-QMMM

Molecular crystal example:

```orca
! MOL-CRYSTAL-QMMM
! PBE def2-SVP Opt NumFreq

%qmmm
  NUnitCellAtoms 13
  QMAtoms {221:233} end
  ActiveAtoms {221:233} end
end

* xyzfile 0 1 supercell.xyz
```

Reusing converged charges:

```orca
! IONIC-CRYSTAL-QMMM
! PBE0 def2-SVP RIJCOSX def2/J

%qmmm
  Conv_Charges false
  ORCAFFFilename "firstjob.convCharges.ORCAFF.prms"
  QMAtoms {100:130} end
  ActiveAtoms {100:130} end
end

* xyzfile 0 1 crystal_cluster.xyz
```

Use `orca_crystalprep` when preparing supercells and embedded clusters.

## TD-DFT

Vertical excitations:

```orca
! B3LYP D4 def2-TZVP def2/J RIJCOSX TightSCF

%tddft
  NRoots 10
end

* xyzfile 0 1 opt.xyz
```

Excited-state optimization:

```orca
! B3LYP D4 def2-TZVP def2/J RIJCOSX TightSCF Opt

%tddft
  NRoots 10
  IRoot 1
end

* xyzfile 0 1 opt.xyz
```

Spin-flip TDA pattern:

```orca
! UKS BHANDHLYP def2-SVP TightSCF

%tddft
  SF true
  NRoots 3
  IRoot 2
end

* xyzfile 0 3 triplet_reference.xyz
```

## EOM-CCSD and STEOM-CCSD

EOM-CCSD:

```orca
! RHF EOM-CCSD cc-pVDZ TightSCF

%mdci
  NRoots 9
end

* xyzfile 0 1 molecule.xyz
```

IP-EOM-CCSD:

```orca
! IP-EOM-CCSD cc-pVDZ TightSCF

%mdci
  DoAlpha true
  NRoots 7
end

* xyzfile 0 3 radical_or_triplet_ref.xyz
```

STEOM-CCSD with TD-DFT guess:

```orca
! RHF BHANDHLYP STEOM-CCSD TZVP

%mdci
  NRoots 10
  TDDFTGuess true
end

%tddft
  NRoots 10
end

* xyzfile 0 1 molecule.xyz
```

STEOM-DLPNO-CCSD:

```orca
! STEOM-DLPNO-CCSD def2-TZVP def2-TZVP/C def2/J TightSCF

%mdci
  NRoots 6
  DoRootWise true
  OThresh 0.005
  VThresh 0.005
  TCutPNOSingles 1e-11
  NDAV 400
  DoStoreSTEOM true
  DoSimpleDens false
  AddL2Term true
  DTol 1e-5
end

* xyzfile 0 1 molecule.xyz
```

DLPNO-STEOM-CCSD is not for open-shell UHF references in the ORCA 6.1 documentation. For large molecules, use explicit auxiliary bases or `AutoAux`.

## CASSCF, NEVPT2, CASPT2

Never hide active-space uncertainty. State `nel`, `norb`, multiplicities, and root averaging explicitly.

State-averaged CASSCF:

```orca
! CASSCF def2-SVP TightSCF

%casscf
  nel 6
  norb 6
  mult 1
  nroots 3
end

* xyzfile 0 1 molecule.xyz
```

SC-NEVPT2:

```orca
! NEVPT2 def2-SVP TightSCF

%casscf
  nel 6
  norb 6
  mult 1
  nroots 3
  PTMethod SC_NEVPT2
end

* xyzfile 0 1 molecule.xyz
```

FIC-NEVPT2 with RI:

```orca
! FIC-NEVPT2 def2-TZVP def2-TZVP/C TightSCF

%casscf
  nel 6
  norb 6
  mult 1
  nroots 3
  TrafoStep RI
  PTMethod FIC_NEVPT2
  PTSettings
    PrintLevel 1
    D4Step efficient
  end
end

* xyzfile 0 1 molecule.xyz
```

CASPT2:

```orca
! CASPT2 def2-SVP TightSCF

%casscf
  nel 6
  norb 6
  mult 1
  nroots 3
end

* xyzfile 0 1 molecule.xyz
```

For transition metals or diradicals, ask for or generate an orbital-inspection workflow before finalizing the active space.

## ORCA_ESD and Excited-State Dynamics

Adiabatic Hessian absorption workflow:

1. Ground-state `Opt Freq` to produce `GS.hess` and optimized geometry.
2. Excited-state `Opt Freq` with `%tddft IRoot ...` to produce `ES.hess`.
3. ESD using the GS geometry and both Hessians.

ESD absorption:

```orca
! B3LYP def2-SVP TightSCF ESD(ABS)

%tddft
  NRoots 5
  IRoot 1
end

%esd
  GSHessian "GS.hess"
  ESHessian "S1.hess"
  DoHT true
end

* xyzfile 0 1 GS_opt.xyz
```

Notes:
- The geometry in the final ESD input must match the GS Hessian geometry.
- `DoHT true` is important for symmetry-forbidden or weak transitions.
- With CASSCF/NEVPT2 ESD, ORCA root counting differs: ground state is `IRoot 1`, first excited state is `IRoot 2`.

## SOLVATOR

SOLVATOR in ORCA 6.1 is for GFN-xTB/GFN-FF style workflows and uses `%solvator`.

```orca
! GFN2-XTB ALPB(water)

%solvator
  NSolv 10
end

* xyzfile 0 1 solute.xyz
```

For more accurate placement, combine with DOCKER settings:

```orca
! GFN2-XTB ALPB(water) NORMALDOCK

%solvator
  NSolv 20
end

%docker
  PrintLevel normal
end

* xyzfile 0 1 solute.xyz
```

## GOAT

Fast conformer search:

```orca
! GOAT GFN2-XTB PAL8

* xyzfile 0 1 molecule.xyz
```

GOAT can use any ORCA method capable of optimizations, but xTB/composite methods are usually the practical first pass.

## DOCKER

Dock a guest to a host:

```orca
! DOCKER(GFN2-XTB)

%docker
  Guest "guest.xyz"
end

* xyzfile 0 1 host.xyz
```

For larger host-guest screening:

```orca
! XTBFF

%docker
  Guest "guest.xyz"
end

* xyzfile 0 1 host.xyz
```

Inspect `orca.docker.xyz` and all optimized candidate bundles before using the complex for production DFT/DLPNO.

## VCD

VCD requires analytic frequency treatment; do not use `NumFreq`.

```orca
! Freq B3LYP D4 def2-TZVPP CPCM(chloroform)

%freq
  DoVCD true
end

* xyzfile 0 1 opt_same_level.xyz
```

Use geometries optimized at the same level as the VCD frequency job. For comparison with experiment, consider GOAT conformer ensembles and Boltzmann weighting.

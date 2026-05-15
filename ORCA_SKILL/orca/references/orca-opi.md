# ORCA Python Interface (OPI)

Documentation baseline:
- OPI 2.0 docs: https://www.faccts.de/docs/opi/2.0/docs/
- OPI first example: https://www.faccts.de/docs/opi/2.0/docs/contents/notebooks/how_to_opi.html
- OPI install: https://www.faccts.de/docs/opi/2.0/docs/contents/install.html
- ORCA 6.1 OPI tutorial: https://www.faccts.de/docs/orca/6.1/tutorials/workflows/opi.html

OPI is the ORCA Python Interface. In ORCA 6.1 it is presented as an open-source Python library for creating ORCA input and parsing ORCA output.

## Installation

Prefer a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
pip install orca-pi
```

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install orca-pi
```

OPI requires ORCA installed separately. OPI can find ORCA and MPI either from PATH variables or from a config file.

Config file path on Unix-like systems:

```text
$XDG_CONFIG_HOME/opi/config.toml
```

Example:

```toml
ORCA_PATH = "/path/to/orca/"
MPI_PATH = "/usr"
```

`ORCA_PATH` and `MPI_PATH` should be base folders that contain `bin/` and `lib/`.

## Basic OPI Pattern

Use this shape when the user asks for automation or Python-driven calculations:

```python
from pathlib import Path
import shutil

from opi.core import Calculator
from opi.output.core import Output
from opi.input.simple_keywords import Dft, Task
from opi.input.structures.structure import Structure

working_dir = Path("opi_run")
shutil.rmtree(working_dir, ignore_errors=True)
working_dir.mkdir()

structure = Structure.from_xyz("molecule.xyz")

calc = Calculator(basename="single_point", working_dir=working_dir)
calc.structure = structure
calc.input.add_simple_keywords(Dft.R2SCAN_3C, Task.SP)
calc.input.ncores = 4

calc.write_input()
calc.run()

output: Output = calc.get_output()
if not output.terminated_normally():
    raise RuntimeError("ORCA did not terminate normally")

output.parse()
if not output.results_properties.geometries[0].single_point_data.converged:
    raise RuntimeError("SCF did not converge")

energy = output.results_properties.geometries[0].single_point_data.finalenergy
print(energy)
```

## Practical Rules

- If OPI is not installed, do not block input generation; create `.inp` with normal ORCA syntax and mention that OPI execution needs `pip install orca-pi`.
- Use OPI for repeated workflows, sweeps, parsing, and data extraction.
- Use normal `.inp` files for one-off advanced inputs when an OPI block API is uncertain.
- For advanced modules, inspect OPI's available blocks/simple keywords before assuming an enum name. OPI 2.0 exposes modules such as `opi.input.blocks.block_casscf`, `block_tddft`, `block_mdci`, `block_neb`, `block_qmmm`, `block_goat`, `block_solvator`, and `block_docker`.
- Preserve a written `.inp` in the run directory even when using OPI; it is the most useful debugging artifact.

## Fallback Template from Python

If the exact OPI class names are uncertain, generate the ORCA input as text in Python and run through `subprocess`:

```python
from pathlib import Path
import subprocess

inp = Path("job.inp")
inp.write_text("""\
! B3LYP D4 def2-SVP def2/J RIJCOSX TightSCF Opt
%pal nprocs 4 end
%maxcore 3000
* xyzfile 0 1 molecule.xyz
""")

with Path("job.out").open("w") as out:
    subprocess.run(["orca", str(inp)], stdout=out, stderr=subprocess.STDOUT, check=True)
```

Prefer OPI's `Calculator` when available because it can parse results in structured form. Prefer the text fallback when you need an advanced ORCA feature before confirming the corresponding OPI API.

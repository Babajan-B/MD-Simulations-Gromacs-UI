# FastGROMACS Quick Start Guide

Get up and running with FastGROMACS in just a few minutes!

## Prerequisites

- Python 3.8 or higher
- GROMACS 2020 or higher
- Conda or Mamba (recommended)

## Installation

### Step 1: Install GROMACS

**Option A: Using Conda (Easiest)**
```bash
conda install -c conda-forge -c bioconda gromacs
```

**Option B: From Source (for GPU support)**
See the [GROMACS installation guide](https://manual.gromacs.org/documentation/current/install-guide/index.html)

### Step 2: Create Environment

```bash
# Clone or download the repository
cd FastGROMACS

# Create conda environment
mamba env create -f environment.yml

# Or if you don't have mamba
conda env create -f environment.yml

# Activate environment
conda activate fastgromacs
```

### Step 3: Install FastGROMACS

```bash
pip install .

# Or for development
pip install -e ".[dev]"
```

### Step 4: Verify Installation

```bash
# Check GROMACS
gmx --version

# Check FastGROMACS
fastgmx --version
```

## Your First Simulation

### Option 1: Simple Command Line

```bash
# Run a simulation from a PDB file
fastgmx simulate -s your_protein.pdb

# With analysis
fastgmx simulate -s your_protein.pdb --analyze --plots
```

### Option 2: With Configuration

Create `config.yml`:
```yaml
project: MyFirstSimulation

defaults:
  forcefield: amber99sb-ildn
  water: tip3p
  temperature: 300

stages:
  - name: minimize
    steps: 50000
  - name: nvt
    steps: 50000
    ensemble: NVT
  - name: npt
    steps: 50000
    ensemble: NPT
  - name: production
    steps: 5000000
    ensemble: NPT

systems:
  - id: protein
    pdb: your_protein.pdb
```

Run:
```bash
fastgmx simulate -s config.yml --analyze
```

### Option 3: Python API

Create `run_simulation.py`:
```python
from fastgromacs import FastGROMACS

# Simple simulation
gmx = FastGROMACS(system="your_protein.pdb")
gmx.simulate(analyze=True, make_plots=True)

# Get results
results = gmx.get_results()
print(results)
```

Run:
```bash
python run_simulation.py
```

## Understanding the Output

After running, you'll find:

```
output/
└── YourProject/
    ├── fastgromacs.log          # Main log
    ├── inputs/                   # Input files
    │   └── config.yml
    └── protein/
        ├── inputs/               # Prepared system
        ├── minimize/             # Energy minimization
        ├── nvt/                  # NVT equilibration
        ├── npt/                  # NPT equilibration
        ├── production/           # Production run
        └── analysis/             # Analysis results
            ├── rmsd.xvg
            ├── rmsf.xvg
            └── plots/
```

## Common Use Cases

### Temperature Sweep

```yaml
systems:
  - id: protein
    pdb: protein.pdb
    sweep:
      temperature: [280, 300, 320, 340]
```

### Multiple Systems

```yaml
systems:
  - id: protein1
    pdb: protein1.pdb
  - id: protein2
    pdb: protein2.pdb
  - id: protein3
    pdb: protein3.pdb
```

### GPU Acceleration

```yaml
defaults:
  gpu: true
  gpu_id: 0
  nprocs: 8
```

### Custom Force Field

```yaml
defaults:
  forcefield: charmm27
  water: tip3p
  box_type: dodecahedron
  box_distance: 1.2
```

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check out [examples/](examples/) for more configuration examples
- See [CONTRIBUTING.md](CONTRIBUTING.md) if you want to contribute
- Report issues on [GitHub Issues](https://github.com/yourusername/FastGROMACS/issues)

## Common Issues

### GROMACS not found
```bash
which gmx
# If not found, install GROMACS or add to PATH
```

### Simulation crashes
- Check your input PDB structure
- Increase minimization steps
- Try different force field
- Check logs in output/*/fastgromacs.log

### GPU not being used
```bash
# Check GROMACS GPU support
gmx --version | grep -i cuda

# Check GPU availability
nvidia-smi
```

## Getting Help

- **Documentation**: See README.md
- **Examples**: Check examples/ directory
- **Issues**: GitHub Issues
- **Discussions**: GitHub Discussions

Happy simulating! 🚀

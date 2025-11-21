# FastGROMACS - Project Summary

## Overview

FastGROMACS is a comprehensive Python package that automates GROMACS molecular dynamics simulations. Similar to FastMDSimulation but specifically focused on GROMACS workflows, it provides both a command-line interface and Python API for running automated MD simulations from PDB input to production runs with built-in analysis.

## Key Features

✅ **Fully Automated Pipeline**
- PDB → pdb2gmx → solvate → ions → minimize → NVT → NPT → production MD
- Minimal user input required
- Sensible defaults for quick runs

✅ **Multiple Force Fields & Water Models**
- AMBER, CHARMM, GROMOS, OPLS-AA
- TIP3P, TIP4P, SPC, SPC/E and more

✅ **Flexible Configuration**
- YAML-based configuration
- Python dictionary support
- Per-system parameter overrides
- Temperature sweeps

✅ **Built-in Analysis**
- RMSD, RMSF, Radius of Gyration
- Energy analysis
- Automatic visualization with matplotlib
- XVG file parsing

✅ **Performance Optimized**
- GPU acceleration support
- MPI support for parallel runs
- Efficient file handling

✅ **User-Friendly**
- Simple CLI: `fastgmx simulate -s protein.pdb`
- Python API for custom workflows
- Comprehensive documentation
- Example configurations

## Project Structure

```
FastGROMACS/
├── README.md                    # Comprehensive documentation
├── QUICKSTART.md                # Quick start guide
├── LICENSE                      # MIT License
├── CHANGELOG.md                 # Version history
├── CONTRIBUTING.md              # Contribution guidelines
├── setup.py                     # Package installation
├── environment.yml              # Conda environment
├── MANIFEST.in                  # Package data
├── .gitignore                   # Git ignore rules
│
├── fastgromacs/                 # Main package
│   ├── __init__.py             # Package initialization
│   │
│   ├── core/                    # Core functionality
│   │   ├── __init__.py
│   │   ├── config.py           # Configuration management
│   │   ├── fastgromacs.py      # Main FastGROMACS class
│   │   ├── gromacs_wrapper.py  # GROMACS command wrappers
│   │   └── mdp_generator.py    # MDP file generation
│   │
│   ├── cli/                     # Command-line interface
│   │   ├── __init__.py
│   │   └── main.py             # CLI entry point
│   │
│   ├── analysis/                # Analysis tools
│   │   ├── __init__.py
│   │   └── analyzer.py         # Result analysis
│   │
│   └── utils/                   # Utility functions
│       └── __init__.py
│
├── examples/                    # Example files
│   ├── basic_config.yml        # Basic configuration
│   ├── advanced_config.yml     # Advanced configuration
│   └── python_api_example.py   # Python API examples
│
├── tests/                       # Test suite
│   └── test_fastgromacs.py     # Basic tests
│
└── docs/                        # Documentation (expandable)
```

## Core Components

### 1. Configuration System (`config.py`)
- YAML and dictionary-based configuration
- Default parameters with override capability
- Validation of configuration
- Support for multiple systems and stages

### 2. GROMACS Wrapper (`gromacs_wrapper.py`)
- Python wrapper for GROMACS commands
- Methods for: pdb2gmx, editconf, solvate, genion, grompp, mdrun
- Analysis methods: energy, rms, rmsf, gyrate
- Error handling and logging

### 3. MDP Generator (`mdp_generator.py`)
- Automatic generation of MDP files
- Templates for: minimization, NVT, NPT
- Customizable parameters
- Sensible defaults

### 4. Main Class (`fastgromacs.py`)
- Orchestrates the entire pipeline
- System preparation
- Stage execution
- Metadata tracking
- Results management

### 5. CLI Interface (`cli/main.py`)
- User-friendly command-line tool
- Commands: simulate, analyze
- Argument parsing and validation
- Progress logging

### 6. Analysis Tools (`analysis/analyzer.py`)
- XVG file parsing
- Statistical analysis (mean, std, min, max)
- Automatic plot generation
- Results summary

## Usage Examples

### Command Line
```bash
# Simple simulation
fastgmx simulate -s protein.pdb

# With configuration
fastgmx simulate -s protein.pdb -c config.yml

# With analysis
fastgmx simulate -s protein.pdb --analyze --plots

# Multiple systems
fastgmx simulate -s systems.yml

# Dry run
fastgmx simulate -s protein.pdb --dry-run
```

### Python API
```python
from fastgromacs import FastGROMACS

# Basic usage
gmx = FastGROMACS(system="protein.pdb")
gmx.simulate()

# With configuration
gmx = FastGROMACS(
    system="protein.pdb",
    config="config.yml"
)
gmx.simulate(analyze=True, make_plots=True)

# With dictionary config
config = {
    'project': 'MyProject',
    'defaults': {'temperature': 310},
    'stages': [...],
    'systems': [...]
}
gmx = FastGROMACS(config=config)
gmx.simulate()

# Get results
results = gmx.get_results()
```

## Configuration System

### Basic Configuration
```yaml
project: MyProtein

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
  - id: protein1
    pdb: protein1.pdb
```

### Advanced Features
- Temperature sweeps
- Per-system parameter overrides
- Multiple force fields
- Custom box geometries
- GPU acceleration
- MPI support

## Analysis Capabilities

### Automatic Analysis
- RMSD (Root Mean Square Deviation)
- RMSF (Root Mean Square Fluctuation)
- Radius of Gyration
- Energy components (Potential, Kinetic, Total)
- Temperature and Pressure
- Density

### Visualization
- Automatic plot generation
- Publication-quality figures
- Time series analysis
- Statistical summaries

## Output Structure

```
output/
└── ProjectName/
    ├── fastgromacs.log          # Main log file
    ├── inputs/                   # Input files
    │   └── config.yml
    └── system_id/
        ├── inputs/               # Prepared system files
        │   ├── protein_processed.gro
        │   ├── topol.top
        │   └── *.mdp
        ├── minimize/             # Energy minimization
        │   ├── em.gro
        │   ├── em.edr
        │   └── em.log
        ├── nvt/                  # NVT equilibration
        │   ├── nvt.gro
        │   ├── nvt.xtc
        │   └── nvt.edr
        ├── npt/                  # NPT equilibration
        │   ├── npt.gro
        │   ├── npt.xtc
        │   └── npt.edr
        ├── production/           # Production run
        │   ├── md.gro
        │   ├── md.xtc
        │   └── md.edr
        ├── analysis/             # Analysis results
        │   ├── rmsd.xvg
        │   ├── rmsf.xvg
        │   ├── gyrate.xvg
        │   └── plots/
        │       ├── rmsd.png
        │       ├── rmsf.png
        │       └── gyrate.png
        └── meta.json             # Metadata
```

## Design Philosophy

1. **Simplicity**: Minimal user input required
2. **Flexibility**: Extensive customization options
3. **Reproducibility**: Complete provenance tracking
4. **Automation**: End-to-end pipeline automation
5. **User-Friendly**: Clear documentation and examples
6. **Extensibility**: Easy to add new features

## Comparison with FastMDSimulation

| Feature | FastGROMACS | FastMDSimulation |
|---------|-------------|------------------|
| Engine | GROMACS only | OpenMM (multiple engines) |
| Focus | GROMACS workflows | Multi-engine support |
| Configuration | YAML | YAML |
| CLI | ✅ | ✅ |
| Python API | ✅ | ✅ |
| Analysis | Built-in | FastMDAnalysis integration |
| Force Fields | GROMACS native | OpenMM force fields |

## Installation

```bash
# Clone repository
git clone https://github.com/yourusername/FastGROMACS.git
cd FastGROMACS

# Create environment
mamba env create -f environment.yml
conda activate fastgromacs

# Install package
pip install .

# Verify
fastgmx --version
```

## Dependencies

### Required
- Python ≥ 3.8
- GROMACS ≥ 2020
- PyYAML ≥ 5.4
- NumPy ≥ 1.20
- Matplotlib ≥ 3.3
- SciPy ≥ 1.6

### Optional
- pytest (testing)
- black (code formatting)
- flake8 (linting)
- mypy (type checking)

## Future Enhancements

- [ ] Free energy calculations
- [ ] Umbrella sampling workflows
- [ ] Replica exchange (REST2)
- [ ] Automated force field parameterization
- [ ] Molecular docking integration
- [ ] Web interface
- [ ] Machine learning analysis
- [ ] Enhanced membrane protein support
- [ ] Coarse-grained simulations

## License

MIT License - See LICENSE file for details

## Citation

```bibtex
@software{fastgromacs2024,
  author = {Your Name},
  title = {FastGROMACS: Automated GROMACS Molecular Dynamics Simulation Pipeline},
  year = {2024},
  url = {https://github.com/yourusername/FastGROMACS},
  version = {0.1.0}
}
```

## Support

- 📧 Email: your.email@example.com
- 🐛 Issues: [GitHub Issues](https://github.com/yourusername/FastGROMACS/issues)
- 💬 Discussions: [GitHub Discussions](https://github.com/yourusername/FastGROMACS/discussions)

## Acknowledgments

Built with:
- GROMACS molecular dynamics engine
- NumPy/SciPy for numerical computations
- Matplotlib for visualization
- PyYAML for configuration management

---

**Made with ❤️ for the molecular dynamics community**

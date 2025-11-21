# MDSimulations GromacsUI

**Automated GROMACS Molecular Dynamics Simulation Pipeline**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

MDSimulations GromacsUI automates the entire GROMACS molecular dynamics simulation workflow from PDB input to production runs with built-in analysis.

## ✨ Features

- **Fully Automated Pipeline**: PDB → pdb2gmx → solvate → ions → minimize → NVT → NPT → production MD
- **Multiple Force Fields**: AMBER, CHARMM, GROMOS, OPLS-AA and more
- **Flexible Water Models**: TIP3P, TIP4P, SPC, SPC/E
- **Simple CLI**: Quick simulations with sensible defaults
- **Python API**: Full programmatic control for custom workflows
- **YAML Configuration**: Human-readable parameter specification
- **Built-in Analysis**: Automated RMSD, RMSF, Rg, energy, and visualization
- **HPC Ready**: Supports MPI and GPU acceleration
- **Batch Processing**: Run multiple systems simultaneously

## 🚀 Quick Start

```bash
# Clone the repository
git clone https://github.com/Babajan-B/MD-Simulations-Gromacs-UI.git
cd MD-Simulations-Gromacs-UI

# Create conda environment
mamba env create -f environment.yml
conda activate fastgromacs

# Install
pip install .

# Run a quick simulation
fastgmx simulate -s protein.pdb
```

## �️ Local UI

MDSimulations GromacsUI now includes a modern web interface for local execution.

### Prerequisites
- Node.js 16+
- Python 3.8+
- GROMACS 2020+

### Running the UI

1. **Install dependencies**:
   ```bash
   pip install .
   cd ui && npm install && cd ..
   ```

2. **Start the application**:
   ```bash
   ./start_ui.sh
   ```

3. **Open your browser**:
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000/docs

## �📦 Installation

### Prerequisites

- Python 3.8+
- GROMACS 2020+ (installed separately)
- Conda/Mamba (recommended)

### Detailed Installation

We recommend using `mamba` for faster package installation:

```bash
# Create environment
mamba env create -f environment.yml

# Activate environment
conda activate fastgromacs

# Install MDSimulations GromacsUI
pip install .

# Verify GROMACS is available
gmx --version
```

### Installing GROMACS

If you don't have GROMACS installed:

**Via Conda (easiest):**
```bash
conda install -c conda-forge -c bioconda gromacs
```

**From Source (for GPU support):**
```bash
# See: https://manual.gromacs.org/documentation/current/install-guide/index.html
wget https://ftp.gromacs.org/gromacs/gromacs-2024.tar.gz
tar xfz gromacs-2024.tar.gz
cd gromacs-2024
mkdir build && cd build
cmake .. -DGMX_BUILD_OWN_FFTW=ON -DGMX_GPU=CUDA
make -j8
sudo make install
source /usr/local/gromacs/bin/GMXRC
```

## 🎯 Usage

### Command Line Interface

**Simple simulation from PDB:**
```bash
fastgmx simulate -s protein.pdb
```

**With custom configuration:**
```bash
fastgmx simulate -s protein.pdb -c config.yml
```

**Multiple systems:**
```bash
fastgmx simulate -s systems.yml
```

**With analysis:**
```bash
fastgmx simulate -s protein.pdb --analyze
```

### Python API

**Basic usage:**
```python
from fastgromacs import FastGROMACS

# Simple simulation
gmx = FastGROMACS(system="protein.pdb")
gmx.simulate()
```

**Advanced usage:**
```python
from fastgromacs import FastGROMACS

# With custom configuration
gmx = FastGROMACS(
    system="protein.pdb",
    config="config.yml"
)

# Run with analysis
gmx.simulate(analyze=True, make_plots=True)

# Access results
results = gmx.get_results()
print(results['final_energy'])
```

## ⚙️ Configuration

### Basic Configuration

Create a `config.yml` file:

```yaml
project: MyProtein

defaults:
  forcefield: amber99sb-ildn
  water: tip3p
  box_type: cubic
  box_distance: 1.0  # nm
  temperature: 300   # K
  pressure: 1.0      # bar
  
stages:
  - name: minimize
    steps: 50000
    
  - name: nvt
    steps: 50000      # 100 ps
    ensemble: NVT
    
  - name: npt
    steps: 50000      # 100 ps
    ensemble: NPT
    
  - name: production
    steps: 5000000    # 10 ns
    ensemble: NPT

systems:
  - id: protein1
    pdb: protein1.pdb
```

### Advanced Configuration

```yaml
project: ComplexSimulation

defaults:
  # Force field settings
  forcefield: charmm27
  water: tip3p
  
  # Box settings
  box_type: dodecahedron  # cubic | dodecahedron | octahedron
  box_distance: 1.2       # nm from protein to box edge
  
  # Solvation
  neutralize: true
  ionic_strength: 0.15    # M (NaCl)
  positive_ion: NA
  negative_ion: CL
  
  # Simulation parameters
  temperature: 300
  pressure: 1.0
  dt: 0.002              # ps
  
  # Constraints
  constraints: h-bonds    # none | h-bonds | all-bonds
  
  # Cutoffs
  rvdw: 1.0              # nm
  rcoulomb: 1.0          # nm
  
  # PME settings
  pme: true
  fourierspacing: 0.12   # nm
  
  # Temperature coupling
  tcoupl: V-rescale
  tau_t: 0.1             # ps
  
  # Pressure coupling
  pcoupl: Parrinello-Rahman
  tau_p: 2.0             # ps
  compressibility: 4.5e-5
  
  # Output
  nstxout: 5000          # save coordinates every
  nstvout: 5000          # save velocities every
  nstfout: 0             # save forces every (0 = never)
  nstenergy: 1000        # save energies every
  nstlog: 1000           # log every
  
  # Performance
  nprocs: 8              # number of CPU cores
  gpu: true              # use GPU if available
  gpu_id: 0
  
stages:
  - name: minimize
    integrator: steep
    steps: 50000
    emtol: 1000.0        # kJ/mol/nm
    emstep: 0.01         # nm
    
  - name: nvt
    steps: 50000
    ensemble: NVT
    gen_vel: true        # generate velocities
    gen_temp: 300
    
  - name: npt
    steps: 50000
    ensemble: NPT
    continuation: true
    
  - name: production
    steps: 5000000
    ensemble: NPT
    continuation: true

systems:
  - id: protein1
    pdb: protein1.pdb
    
  - id: protein2
    pdb: protein2.pdb
    # System-specific overrides
    temperature: 310
    
  # Temperature sweep
  - id: protein3
    pdb: protein3.pdb
    sweep:
      temperature: [280, 300, 320, 340]
```

### Available Force Fields

- **AMBER**: amber94, amber96, amber99, amber99sb, amber99sb-ildn, amber03, amberGS
- **CHARMM**: charmm27
- **GROMOS**: gromos43a1, gromos43a2, gromos45a3, gromos53a5, gromos53a6, gromos54a7
- **OPLS**: oplsaa

### Available Water Models

- tip3p (default)
- tip4p
- tip5p
- spc
- spce
- tip4pew

## 📁 Output Structure

After simulation, you'll get:

```
output/
└── ProjectName/
    ├── fastgromacs.log          # Main log file
    ├── inputs/                   # Input files for provenance
    │   ├── config.yml
    │   └── protein.pdb
    └── protein1/
        ├── inputs/               # Prepared system files
        │   ├── protein_processed.gro
        │   ├── topol.top
        │   ├── posre.itp
        │   └── ions.mdp
        ├── minimize/
        │   ├── em.gro
        │   ├── em.edr
        │   └── em.log
        ├── nvt/
        │   ├── nvt.gro
        │   ├── nvt.xtc
        │   ├── nvt.edr
        │   └── nvt.log
        ├── npt/
        │   ├── npt.gro
        │   ├── npt.xtc
        │   ├── npt.edr
        │   └── npt.log
        ├── production/
        │   ├── md.gro
        │   ├── md.xtc
        │   ├── md.edr
        │   └── md.log
        ├── analysis/             # If --analyze is used
        │   ├── rmsd.xvg
        │   ├── rmsf.xvg
        │   ├── gyrate.xvg
        │   ├── energy.xvg
        │   └── plots/
        │       ├── rmsd.png
        │       ├── rmsf.png
        │       └── energy.png
        └── meta.json
```

## 🔬 Analysis

MDSimulations GromacsUI includes built-in analysis tools:

```bash
# Analyze after simulation
fastgmx analyze -d output/MyProject/protein1

# Or enable during simulation
fastgmx simulate -s protein.pdb --analyze
```

**Available analyses:**
- RMSD (Root Mean Square Deviation)
- RMSF (Root Mean Square Fluctuation)
- Rg (Radius of Gyration)
- Energy (Potential, Kinetic, Total)
- Temperature
- Pressure
- Density
- H-bonds
- Secondary structure (DSSP)

## 🎨 Examples

### Example 1: Quick Protein Simulation

```bash
fastgmx simulate -s 1ubq.pdb
```

### Example 2: Membrane Protein

```yaml
# membrane.yml
project: MembraneProtein

defaults:
  forcefield: charmm36
  water: tip3p
  membrane: true
  lipid_type: POPC
  temperature: 310

stages:
  - name: minimize
    steps: 50000
  - name: nvt
    steps: 100000
  - name: npt
    steps: 100000
  - name: production
    steps: 10000000  # 20 ns

systems:
  - id: gpcr
    pdb: gpcr.pdb
```

### Example 3: Ligand-Protein Complex

```python
from fastgromacs import FastGROMACS

gmx = FastGROMACS(
    system="complex.pdb",
    config={
        'forcefield': 'amber99sb-ildn',
        'water': 'tip3p',
        'ligand_topology': 'ligand.itp',
        'stages': [
            {'name': 'minimize', 'steps': 50000},
            {'name': 'nvt', 'steps': 50000},
            {'name': 'npt', 'steps': 50000},
            {'name': 'production', 'steps': 5000000}
        ]
    }
)
gmx.simulate(analyze=True)
```

## 🚨 Troubleshooting

### GROMACS not found
```bash
# Make sure GROMACS is in your PATH
which gmx
# Or source GMXRC
source /usr/local/gromacs/bin/GMXRC
```

### Simulation crashes during minimization
- Check your input structure for issues
- Try increasing `emtol` or decreasing `emstep`
- Use `gmx check -f protein.pdb` to validate structure

### GPU not being used
```bash
# Check available GPU
nvidia-smi
# Verify GROMACS was compiled with GPU support
gmx --version | grep -i cuda
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📚 Citation

If you use FastGROMACS in your research, please cite:

```bibtex
@software{mdsimulations_gromacsui2024,
  author = {Your Name},
  title = {MDSimulations GromacsUI: Automated GROMACS Molecular Dynamics Simulation Pipeline},
  year = {2024},
  url = {https://github.com/Babajan-B/MD-Simulations-Gromacs-UI},
  version = {0.1.0}
}
```

## 🙏 Acknowledgments

MDSimulations GromacsUI builds upon:
- **GROMACS**: The molecular dynamics engine
- **NumPy/SciPy**: Numerical computations
- **Matplotlib**: Visualization
- **PyYAML**: Configuration management
- **Rich**: Beautiful console output

## 📞 Support

- 📧 Email: your.email@example.com
- 🐛 Issues: [GitHub Issues](https://github.com/Babajan-B/MD-Simulations-Gromacs-UI/issues)
- 💬 Discussions: [GitHub Discussions](https://github.com/Babajan-B/MD-Simulations-Gromacs-UI/discussions)

## 🗺️ Roadmap

- [ ] Support for free energy calculations
- [ ] Umbrella sampling workflows
- [ ] REST2 replica exchange
- [ ] Automated force field parameter generation for ligands
- [ ] Integration with molecular docking tools
- [ ] Web interface for job submission
- [ ] Machine learning-based analysis

---

**Made with ❤️ for the molecular dynamics community**

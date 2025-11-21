# Changelog

All notable changes to FastGROMACS will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned Features
- Free energy calculations support
- Umbrella sampling workflows
- REST2 replica exchange
- Automated force field parameterization for ligands
- Integration with molecular docking tools
- Web interface for job submission
- Machine learning-based analysis

## [0.1.0] - 2024-11-20

### Added
- Initial release of FastGROMACS
- Automated GROMACS simulation pipeline
- Support for multiple force fields (AMBER, CHARMM, GROMOS, OPLS)
- Multiple water models (TIP3P, TIP4P, SPC, SPC/E)
- Command-line interface (fastgmx)
- Python API for programmatic access
- YAML-based configuration system
- Built-in analysis tools (RMSD, RMSF, Rg, energy)
- Automatic plot generation
- Support for temperature sweeps
- GPU acceleration support
- MPI support for parallel simulations
- Batch processing of multiple systems
- Comprehensive documentation and examples

### Features
- **System Preparation**
  - Automatic PDB to GROMACS conversion
  - Box definition with multiple geometries
  - Solvation with customizable water models
  - Ion addition and neutralization

- **Simulation Stages**
  - Energy minimization
  - NVT equilibration
  - NPT equilibration
  - Production runs

- **Analysis**
  - RMSD calculation and plotting
  - RMSF calculation and plotting
  - Radius of gyration
  - Energy analysis
  - Automatic visualization

- **Configuration**
  - Flexible YAML configuration
  - Per-system parameter overrides
  - Temperature sweep support
  - Sensible defaults for quick runs

- **Performance**
  - GPU acceleration
  - MPI support
  - Efficient file handling
  - Provenance tracking

### Documentation
- Comprehensive README with examples
- API documentation
- Configuration guide
- Troubleshooting guide
- Contributing guidelines

[Unreleased]: https://github.com/yourusername/FastGROMACS/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/yourusername/FastGROMACS/releases/tag/v0.1.0

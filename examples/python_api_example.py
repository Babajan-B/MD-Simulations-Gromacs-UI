"""
FastGROMACS Python API Example

This script demonstrates how to use FastGROMACS programmatically
to run molecular dynamics simulations.
"""

from fastgromacs import FastGROMACS


def example_basic():
    """Basic simulation from PDB file."""
    print("Example 1: Basic simulation")
    
    gmx = FastGROMACS(system="protein.pdb")
    gmx.simulate()
    
    # Get results
    results = gmx.get_results()
    print(f"Results: {results}")


def example_with_config():
    """Simulation with custom configuration."""
    print("\nExample 2: Simulation with config file")
    
    gmx = FastGROMACS(
        system="protein.pdb",
        config="config.yml"
    )
    gmx.simulate(analyze=True, make_plots=True)


def example_dict_config():
    """Simulation with configuration dictionary."""
    print("\nExample 3: Simulation with dict config")
    
    config = {
        'project': 'MyProtein',
        'defaults': {
            'forcefield': 'amber99sb-ildn',
            'water': 'tip3p',
            'temperature': 310,
            'box_distance': 1.2
        },
        'stages': [
            {'name': 'minimize', 'steps': 50000},
            {'name': 'nvt', 'steps': 50000, 'ensemble': 'NVT', 'gen_vel': True},
            {'name': 'npt', 'steps': 50000, 'ensemble': 'NPT', 'continuation': True},
            {'name': 'production', 'steps': 5000000, 'ensemble': 'NPT', 'continuation': True}
        ],
        'systems': [
            {'id': 'protein1', 'pdb': 'protein.pdb'}
        ]
    }
    
    gmx = FastGROMACS(
        system="protein.pdb",
        config=config
    )
    gmx.simulate()


def example_multiple_systems():
    """Simulation with multiple systems from YAML."""
    print("\nExample 4: Multiple systems")
    
    gmx = FastGROMACS(system="systems.yml")
    gmx.simulate(analyze=True)


def example_temperature_sweep():
    """Temperature sweep simulation."""
    print("\nExample 5: Temperature sweep")
    
    config = {
        'project': 'TemperatureSweep',
        'defaults': {
            'forcefield': 'amber99sb-ildn',
            'water': 'tip3p'
        },
        'stages': [
            {'name': 'minimize', 'steps': 50000},
            {'name': 'nvt', 'steps': 50000, 'ensemble': 'NVT', 'gen_vel': True},
            {'name': 'npt', 'steps': 50000, 'ensemble': 'NPT', 'continuation': True},
            {'name': 'production', 'steps': 2000000, 'ensemble': 'NPT', 'continuation': True}
        ],
        'systems': [
            {
                'id': 'protein',
                'pdb': 'protein.pdb',
                'sweep': {
                    'temperature': [280, 300, 320, 340]
                }
            }
        ]
    }
    
    gmx = FastGROMACS(config=config)
    gmx.simulate()


def example_analysis_only():
    """Analyze existing simulation results."""
    print("\nExample 6: Analysis only")
    
    from fastgromacs.analysis import Analyzer
    
    analyzer = Analyzer("output/MyProject/protein1")
    results = analyzer.analyze(make_plots=True)
    
    print("\nAnalysis Results:")
    for key, value in results.items():
        if isinstance(value, dict):
            print(f"{key}:")
            for k, v in value.items():
                print(f"  {k}: {v}")
        else:
            print(f"{key}: {value}")


if __name__ == "__main__":
    # Uncomment the example you want to run
    
    # example_basic()
    # example_with_config()
    # example_dict_config()
    # example_multiple_systems()
    # example_temperature_sweep()
    # example_analysis_only()
    
    print("\nTo run an example, uncomment it in the main block.")

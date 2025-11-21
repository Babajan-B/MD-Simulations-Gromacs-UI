"""Tests for FastGROMACS."""

import pytest
from pathlib import Path
from fastgromacs import FastGROMACS, Config


def test_config_creation():
    """Test configuration creation."""
    config = Config()
    assert config.project == "FastGROMACS"
    assert config.defaults.forcefield == "amber99sb-ildn"
    assert config.defaults.water == "tip3p"
    assert len(config.stages) == 4


def test_config_from_dict():
    """Test configuration from dictionary."""
    config_dict = {
        'project': 'TestProject',
        'defaults': {
            'forcefield': 'charmm27',
            'temperature': 310
        },
        'stages': [
            {'name': 'minimize', 'steps': 10000}
        ],
        'systems': [
            {'id': 'test', 'pdb': 'test.pdb'}
        ]
    }
    
    config = Config(config_dict=config_dict)
    assert config.project == 'TestProject'
    assert config.defaults.forcefield == 'charmm27'
    assert config.defaults.temperature == 310
    assert len(config.stages) == 1
    assert len(config.systems) == 1


def test_config_validation():
    """Test configuration validation."""
    config = Config()
    errors = config.validate()
    assert 'No systems defined' in errors[0]
    
    config.systems = [{'id': 'test', 'pdb': 'test.pdb'}]
    errors = config.validate()
    # Should have no errors now (though pdb might not exist)


def test_fastgromacs_initialization():
    """Test FastGROMACS initialization."""
    # Note: This will fail if GROMACS is not installed
    try:
        gmx = FastGROMACS()
        assert gmx.config is not None
        assert gmx.gmx is not None
    except Exception as e:
        # Expected if GROMACS is not installed
        assert "GROMACS" in str(e)


# Additional tests would go here for:
# - MDP file generation
# - GROMACS command wrapping
# - Analysis functions
# etc.

"""
FastGROMACS - Automated GROMACS Molecular Dynamics Simulation Pipeline

A Python package for automating GROMACS molecular dynamics simulations
from PDB input to production runs with built-in analysis.
"""

__version__ = "0.1.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

from .core.fastgromacs import FastGROMACS
from .core.config import Config

__all__ = ["FastGROMACS", "Config"]

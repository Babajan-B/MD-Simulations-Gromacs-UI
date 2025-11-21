"""Configuration management for FastGROMACS."""

import yaml
from pathlib import Path
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field


@dataclass
class StageConfig:
    """Configuration for a single simulation stage."""
    name: str
    steps: int
    ensemble: Optional[str] = None
    integrator: Optional[str] = None
    emtol: Optional[float] = None
    emstep: Optional[float] = None
    gen_vel: bool = False
    gen_temp: Optional[float] = None
    continuation: bool = False
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'StageConfig':
        """Create StageConfig from dictionary."""
        return cls(**data)


@dataclass
class SystemConfig:
    """Configuration for a single system to simulate."""
    id: str
    pdb: Optional[str] = None
    gro: Optional[str] = None
    top: Optional[str] = None
    sweep: Optional[Dict[str, List]] = None
    temperature: Optional[float] = None
    pressure: Optional[float] = None
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SystemConfig':
        """Create SystemConfig from dictionary."""
        return cls(**data)


@dataclass
class DefaultConfig:
    """Default simulation parameters."""
    # Force field
    forcefield: str = "amber99sb-ildn"
    water: str = "tip3p"
    
    # Box
    box_type: str = "cubic"
    box_distance: float = 1.0
    
    # Solvation
    neutralize: bool = True
    ionic_strength: float = 0.15
    positive_ion: str = "NA"
    negative_ion: str = "CL"
    
    # Simulation parameters
    temperature: float = 300.0
    pressure: float = 1.0
    dt: float = 0.002
    
    # Constraints
    constraints: str = "h-bonds"
    
    # Cutoffs
    rvdw: float = 1.0
    rcoulomb: float = 1.0
    
    # PME
    pme: bool = True
    fourierspacing: float = 0.12
    
    # Temperature coupling
    tcoupl: str = "V-rescale"
    tau_t: float = 0.1
    
    # Pressure coupling
    pcoupl: str = "Parrinello-Rahman"
    tau_p: float = 2.0
    compressibility: float = 4.5e-5
    
    # Output
    nstxout: int = 5000
    nstvout: int = 5000
    nstfout: int = 0
    nstenergy: int = 1000
    nstlog: int = 1000
    
    # Performance
    nprocs: int = 1
    gpu: bool = False
    gpu_id: int = 0
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DefaultConfig':
        """Create DefaultConfig from dictionary."""
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


class Config:
    """Main configuration class for FastGROMACS."""
    
    def __init__(
        self,
        config_file: Optional[str] = None,
        config_dict: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize configuration.
        
        Args:
            config_file: Path to YAML configuration file
            config_dict: Configuration dictionary
        """
        self.project: str = "FastGROMACS"
        self.defaults: DefaultConfig = DefaultConfig()
        self.stages: List[StageConfig] = self._default_stages()
        self.systems: List[SystemConfig] = []
        
        if config_file:
            self.load_from_file(config_file)
        elif config_dict:
            self.load_from_dict(config_dict)
    
    def _default_stages(self) -> List[StageConfig]:
        """Create default simulation stages."""
        return [
            StageConfig(name="minimize", steps=50000, integrator="steep"),
            StageConfig(name="nvt", steps=50000, ensemble="NVT", gen_vel=True),
            StageConfig(name="npt", steps=50000, ensemble="NPT", continuation=True),
            StageConfig(name="production", steps=5000000, ensemble="NPT", continuation=True),
        ]
    
    def load_from_file(self, config_file: str) -> None:
        """Load configuration from YAML file."""
        config_path = Path(config_file)
        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_file}")
        
        with open(config_path, 'r') as f:
            data = yaml.safe_load(f)
        
        self.load_from_dict(data)
    
    def load_from_dict(self, data: Dict[str, Any]) -> None:
        """Load configuration from dictionary."""
        self.project = data.get('project', self.project)
        
        if 'defaults' in data:
            self.defaults = DefaultConfig.from_dict(data['defaults'])
        
        if 'stages' in data:
            self.stages = [StageConfig.from_dict(s) for s in data['stages']]
        
        if 'systems' in data:
            self.systems = [SystemConfig.from_dict(s) for s in data['systems']]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary."""
        return {
            'project': self.project,
            'defaults': self.defaults.__dict__,
            'stages': [s.__dict__ for s in self.stages],
            'systems': [s.__dict__ for s in self.systems]
        }
    
    def save(self, output_file: str) -> None:
        """Save configuration to YAML file."""
        with open(output_file, 'w') as f:
            yaml.dump(self.to_dict(), f, default_flow_style=False, sort_keys=False)
    
    def validate(self) -> List[str]:
        """
        Validate configuration.
        
        Returns:
            List of validation errors (empty if valid)
        """
        errors = []
        
        if not self.systems:
            errors.append("No systems defined in configuration")
        
        for system in self.systems:
            if not system.pdb and not (system.gro and system.top):
                errors.append(f"System {system.id}: Must provide either pdb or (gro + top)")
        
        if not self.stages:
            errors.append("No simulation stages defined")
        
        return errors

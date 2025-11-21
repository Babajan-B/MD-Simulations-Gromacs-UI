"""Main FastGROMACS class for running automated GROMACS simulations."""

import logging
import json
from pathlib import Path
from typing import Optional, Dict, Any, List
from datetime import datetime
import shutil

from .config import Config, SystemConfig, StageConfig
from .gromacs_wrapper import GromacsWrapper
from .mdp_generator import MDPGenerator

logger = logging.getLogger(__name__)


class FastGROMACS:
    """Main class for automated GROMACS molecular dynamics simulations."""
    
    def __init__(
        self,
        system: Optional[str] = None,
        config: Optional[str] = None,
        output_dir: str = "output",
        gmx_bin: str = "gmx"
    ):
        """
        Initialize FastGROMACS.
        
        Args:
            system: System input file (PDB or YAML)
            config: Configuration file (YAML) or dict
            output_dir: Output directory
            gmx_bin: GROMACS executable path
        """
        self.output_dir = Path(output_dir)
        self.gmx = GromacsWrapper(gmx_bin=gmx_bin)
        self.mdp_gen = MDPGenerator()
        
        # Load configuration
        if isinstance(config, dict):
            self.config = Config(config_dict=config)
        elif config and Path(config).exists():
            self.config = Config(config_file=config)
        else:
            self.config = Config()
        
        # Handle system input
        if system:
            self._process_system_input(system)
        
        # Setup logging
        self._setup_logging()
    
    def _process_system_input(self, system: str) -> None:
        """Process system input (PDB or YAML)."""
        system_path = Path(system)
        
        if not system_path.exists():
            raise FileNotFoundError(f"System file not found: {system}")
        
        if system_path.suffix.lower() in ['.yml', '.yaml']:
            # Load systems from YAML
            self.config.load_from_file(str(system_path))
        elif system_path.suffix.lower() == '.pdb':
            # Single PDB input
            system_id = system_path.stem
            self.config.systems = [
                SystemConfig(id=system_id, pdb=str(system_path))
            ]
        else:
            raise ValueError(f"Unsupported system file format: {system_path.suffix}")
    
    def _setup_logging(self) -> None:
        """Setup logging configuration."""
        log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        # Ensure log directory exists
        log_dir = self.output_dir / f"{self.config.project}"
        log_dir.mkdir(parents=True, exist_ok=True)

        logging.basicConfig(
            level=logging.INFO,
            format=log_format,
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler(
                    log_dir / "fastgromacs.log"
                )
            ]
        )
    
    def simulate(
        self,
        analyze: bool = False,
        make_plots: bool = False,
        dry_run: bool = False
    ) -> None:
        """
        Run simulations for all systems.
        
        Args:
            analyze: Run analysis after simulation
            make_plots: Generate plots (requires analyze=True)
            dry_run: Print what would be done without running
        """
        # Validate configuration
        errors = self.config.validate()
        if errors:
            raise ValueError(f"Configuration errors:\n" + "\n".join(errors))
        
        logger.info(f"Starting FastGROMACS - Project: {self.config.project}")
        logger.info(f"Systems to simulate: {len(self.config.systems)}")
        
        # Create output directory
        project_dir = self.output_dir / self.config.project
        project_dir.mkdir(parents=True, exist_ok=True)
        
        # Save configuration
        inputs_dir = project_dir / "inputs"
        inputs_dir.mkdir(exist_ok=True)
        self.config.save(str(inputs_dir / "config.yml"))
        
        # Process each system
        for system in self.config.systems:
            self._simulate_system(system, project_dir, dry_run)
        
        logger.info("All simulations complete!")
    
    def _simulate_system(
        self,
        system: SystemConfig,
        project_dir: Path,
        dry_run: bool = False
    ) -> None:
        """Simulate a single system."""
        logger.info(f"\n{'='*60}")
        logger.info(f"Simulating system: {system.id}")
        logger.info(f"{'='*60}")
        
        # Handle temperature sweeps
        if system.sweep and 'temperature' in system.sweep:
            for temp in system.sweep['temperature']:
                temp_system = SystemConfig(**system.__dict__)
                temp_system.temperature = temp
                temp_system.id = f"{system.id}_T{int(temp)}"
                self._run_single_simulation(temp_system, project_dir, dry_run)
        else:
            self._run_single_simulation(system, project_dir, dry_run)
    
    def _run_single_simulation(
        self,
        system: SystemConfig,
        project_dir: Path,
        dry_run: bool = False
    ) -> None:
        """Run simulation for a single system (no sweeps)."""
        system_dir = project_dir / system.id
        system_dir.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories
        inputs_dir = system_dir / "inputs"
        inputs_dir.mkdir(exist_ok=True)
        
        if dry_run:
            logger.info(f"[DRY RUN] Would simulate {system.id}")
            return
        
        try:
            # Step 1: Prepare system
            logger.info("Step 1: Preparing system")
            gro_file, top_file = self._prepare_system(system, inputs_dir)
            
            # Step 2: Define box
            logger.info("Step 2: Defining simulation box")
            box_gro = inputs_dir / f"{system.id}_box.gro"
            self.gmx.editconf(
                input_file=str(gro_file),
                output_file=str(box_gro),
                box_type=self.config.defaults.box_type,
                distance=self.config.defaults.box_distance
            )
            
            # Step 3: Solvate
            logger.info("Step 3: Solvating system")
            solv_gro = inputs_dir / f"{system.id}_solv.gro"
            self.gmx.solvate(
                input_file=str(box_gro),
                output_file=str(solv_gro),
                topology=str(top_file)
            )
            
            # Step 4: Add ions
            logger.info("Step 4: Adding ions")
            ions_mdp = inputs_dir / "ions.mdp"
            self.mdp_gen.generate_ions_mdp(str(ions_mdp))
            
            ions_gro = inputs_dir / f"{system.id}_ions.gro"
            self.gmx.genion(
                input_file=str(solv_gro),
                output_file=str(ions_gro),
                topology=str(top_file),
                mdp_file=str(ions_mdp),
                positive_ion=self.config.defaults.positive_ion,
                negative_ion=self.config.defaults.negative_ion,
                neutralize=self.config.defaults.neutralize,
                concentration=self.config.defaults.ionic_strength
            )
            
            # Step 5: Run simulation stages
            logger.info("Step 5: Running simulation stages")
            prev_gro = ions_gro
            
            for stage in self.config.stages:
                prev_gro = self._run_stage(
                    stage, system, system_dir, prev_gro, top_file
                )
            
            # Save metadata
            self._save_metadata(system, system_dir)
            
            logger.info(f"✓ Simulation complete: {system.id}")
            
        except Exception as e:
            logger.error(f"✗ Simulation failed for {system.id}: {e}")
            raise
    
    def _prepare_system(
        self,
        system: SystemConfig,
        inputs_dir: Path
    ) -> tuple[Path, Path]:
        """
        Prepare system files.
        
        Returns:
            (gro_file, topology_file)
        """
        if system.pdb:
            # Convert PDB to GROMACS format
            pdb_path = Path(system.pdb)
            if not pdb_path.exists():
                raise FileNotFoundError(f"PDB file not found: {system.pdb}")
            
            # Copy PDB to inputs
            input_pdb = inputs_dir / pdb_path.name
            shutil.copy(pdb_path, input_pdb)
            
            # Run pdb2gmx
            gro_file = inputs_dir / f"{system.id}_processed.gro"
            top_file = inputs_dir / "topol.top"
            
            self.gmx.pdb2gmx(
                input_pdb=str(input_pdb),
                output_gro=str(gro_file),
                output_top=str(top_file),
                forcefield=self.config.defaults.forcefield,
                water=self.config.defaults.water
            )
            
            return gro_file, top_file
            
        elif system.gro and system.top:
            # Use existing GROMACS files
            gro_path = Path(system.gro)
            top_path = Path(system.top)
            
            if not gro_path.exists():
                raise FileNotFoundError(f"GRO file not found: {system.gro}")
            if not top_path.exists():
                raise FileNotFoundError(f"TOP file not found: {system.top}")
            
            # Copy files
            gro_file = inputs_dir / gro_path.name
            top_file = inputs_dir / top_path.name
            
            shutil.copy(gro_path, gro_file)
            shutil.copy(top_path, top_file)
            
            return gro_file, top_file
        
        else:
            raise ValueError("System must have either 'pdb' or ('gro' + 'top')")
    
    def _run_stage(
        self,
        stage: StageConfig,
        system: SystemConfig,
        system_dir: Path,
        input_gro: Path,
        topology: Path
    ) -> Path:
        """
        Run a single simulation stage.
        
        Returns:
            Output GRO file for next stage
        """
        logger.info(f"  Running stage: {stage.name}")
        
        stage_dir = system_dir / stage.name
        stage_dir.mkdir(exist_ok=True)
        
        # Get temperature (system override or default)
        temperature = system.temperature or self.config.defaults.temperature
        pressure = system.pressure or self.config.defaults.pressure
        
        # Generate MDP file
        mdp_file = stage_dir / f"{stage.name}.mdp"
        
        if stage.name == "minimize":
            self.mdp_gen.generate_minimization_mdp(
                output_file=str(mdp_file),
                steps=stage.steps,
                emtol=stage.emtol or 1000.0,
                emstep=stage.emstep or 0.01
            )
        elif stage.ensemble == "NVT":
            self.mdp_gen.generate_nvt_mdp(
                output_file=str(mdp_file),
                steps=stage.steps,
                dt=self.config.defaults.dt,
                temperature=temperature,
                gen_vel=stage.gen_vel,
                tau_t=self.config.defaults.tau_t,
                constraints=self.config.defaults.constraints
            )
        elif stage.ensemble == "NPT":
            self.mdp_gen.generate_npt_mdp(
                output_file=str(mdp_file),
                steps=stage.steps,
                dt=self.config.defaults.dt,
                temperature=temperature,
                pressure=pressure,
                continuation=stage.continuation,
                tau_t=self.config.defaults.tau_t,
                tau_p=self.config.defaults.tau_p,
                compressibility=self.config.defaults.compressibility,
                constraints=self.config.defaults.constraints,
                nstxout=self.config.defaults.nstxout,
                nstvout=self.config.defaults.nstvout,
                nstenergy=self.config.defaults.nstenergy,
                nstlog=self.config.defaults.nstlog
            )
        
        # Run grompp
        tpr_file = stage_dir / f"{stage.name}.tpr"
        self.gmx.grompp(
            mdp_file=str(mdp_file),
            structure_file=str(input_gro),
            topology_file=str(topology),
            output_file=str(tpr_file),
            maxwarn=1
        )
        
        # Run mdrun
        self.gmx.mdrun(
            input_file=str(tpr_file),
            output_prefix=str(stage_dir / stage.name),
            nprocs=self.config.defaults.nprocs,
            gpu=self.config.defaults.gpu,
            gpu_id=self.config.defaults.gpu_id
        )
        
        # Return output GRO for next stage
        output_gro = stage_dir / f"{stage.name}.gro"
        return output_gro
    
    def _save_metadata(self, system: SystemConfig, system_dir: Path) -> None:
        """Save simulation metadata."""
        metadata = {
            'system_id': system.id,
            'start_time': datetime.now().isoformat(),
            'config': self.config.to_dict(),
            'gromacs_version': 'unknown'  # Could be extracted from gmx --version
        }
        
        with open(system_dir / "meta.json", 'w') as f:
            json.dump(metadata, f, indent=2)
    
    def get_results(self, system_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get simulation results.
        
        Args:
            system_id: System ID (None = all systems)
        
        Returns:
            Dictionary of results
        """
        results = {}
        project_dir = self.output_dir / self.config.project
        
        if system_id:
            system_dirs = [project_dir / system_id]
        else:
            system_dirs = [d for d in project_dir.iterdir() if d.is_dir() and d.name != "inputs"]
        
        for system_dir in system_dirs:
            if not system_dir.exists():
                continue
            
            system_results = {
                'system_id': system_dir.name,
                'stages': {}
            }
            
            for stage_dir in system_dir.iterdir():
                if stage_dir.is_dir() and stage_dir.name != "inputs":
                    system_results['stages'][stage_dir.name] = {
                        'output_dir': str(stage_dir),
                        'files': [f.name for f in stage_dir.glob('*')]
                    }
            
            results[system_dir.name] = system_results
        
        return results

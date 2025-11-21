"""GROMACS command wrappers for FastGROMACS."""

import subprocess
import shutil
from pathlib import Path
from typing import List, Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class GromacsError(Exception):
    """Exception raised for GROMACS command failures."""
    pass


class GromacsWrapper:
    """Wrapper class for GROMACS commands."""
    
    def __init__(self, gmx_bin: str = "gmx"):
        """
        Initialize GROMACS wrapper.
        
        Args:
            gmx_bin: Path to GROMACS executable (default: "gmx")
        """
        self.gmx_bin = gmx_bin
        self._check_gromacs()
    
    def _check_gromacs(self) -> None:
        """Check if GROMACS is available."""
        if not shutil.which(self.gmx_bin):
            raise GromacsError(
                f"GROMACS executable '{self.gmx_bin}' not found. "
                "Please install GROMACS or add it to PATH."
            )
        logger.info(f"Found GROMACS: {self.gmx_bin}")
    
    def _run_command(
        self,
        cmd: List[str],
        stdin: Optional[str] = None,
        capture_output: bool = True
    ) -> subprocess.CompletedProcess:
        """
        Run a GROMACS command.
        
        Args:
            cmd: Command and arguments as list
            stdin: Standard input string
            capture_output: Whether to capture stdout/stderr
        
        Returns:
            CompletedProcess object
        
        Raises:
            GromacsError: If command fails
        """
        logger.debug(f"Running: {' '.join(cmd)}")
        
        try:
            result = subprocess.run(
                cmd,
                input=stdin.encode() if stdin else None,
                capture_output=capture_output,
                text=True if capture_output else False,
                check=True
            )
            return result
        except subprocess.CalledProcessError as e:
            error_msg = f"GROMACS command failed: {' '.join(cmd)}"
            if e.stderr:
                error_msg += f"\nError: {e.stderr}"
            logger.error(error_msg)
            raise GromacsError(error_msg) from e
    
    def pdb2gmx(
        self,
        input_pdb: str,
        output_gro: str,
        output_top: str,
        forcefield: str = "amber99sb-ildn",
        water: str = "tip3p",
        ignh: bool = True,
        missing: bool = True
    ) -> None:
        """
        Convert PDB to GROMACS format and generate topology.
        
        Args:
            input_pdb: Input PDB file
            output_gro: Output structure file
            output_top: Output topology file
            forcefield: Force field to use
            water: Water model
            ignh: Ignore hydrogens in input
            missing: Allow missing atoms in the structure
        """
        cmd = [
            self.gmx_bin, "pdb2gmx",
            "-f", input_pdb,
            "-o", output_gro,
            "-p", output_top,
            "-ff", forcefield,
            "-water", water
        ]
        
        if ignh:
            cmd.append("-ignh")
        
        if missing:
            cmd.append("-missing")
        
        logger.info(f"Running pdb2gmx on {input_pdb}")
        self._run_command(cmd)
        logger.info(f"Created {output_gro} and {output_top}")
    
    def editconf(
        self,
        input_file: str,
        output_file: str,
        box_type: str = "cubic",
        distance: float = 1.0,
        center: bool = True,
        maxwarn: int = 10
    ) -> None:
        """
        Define simulation box.
        
        Args:
            input_file: Input structure file
            output_file: Output structure file
            box_type: Box type (cubic, dodecahedron, octahedron)
            distance: Distance from solute to box edge (nm)
            center: Center the system in the box
            maxwarn: Maximum number of warnings to ignore
        """
        cmd = [
            self.gmx_bin, "editconf",
            "-f", input_file,
            "-o", output_file,
            "-bt", box_type,
            "-d", str(distance)
        ]
        
        if center:
            cmd.extend(["-c"])
        
        if maxwarn > 0:
            cmd.extend(["-maxwarn", str(maxwarn)])
        
        logger.info(f"Defining box: {box_type}, distance={distance} nm")
        self._run_command(cmd)
    
    def solvate(
        self,
        input_file: str,
        output_file: str,
        topology: str,
        solvent: str = "spc216"
    ) -> None:
        """
        Solvate the system.
        
        Args:
            input_file: Input structure file
            output_file: Output solvated structure
            topology: Topology file to update
            solvent: Solvent configuration
        """
        cmd = [
            self.gmx_bin, "solvate",
            "-cp", input_file,
            "-cs", solvent,
            "-o", output_file,
            "-p", topology
        ]
        
        logger.info("Solvating system")
        self._run_command(cmd)
    
    def genion(
        self,
        input_file: str,
        output_file: str,
        topology: str,
        mdp_file: str,
        positive_ion: str = "NA",
        negative_ion: str = "CL",
        neutralize: bool = True,
        concentration: float = 0.15
    ) -> None:
        """
        Add ions to the system.
        
        Args:
            input_file: Input structure file
            output_file: Output structure with ions
            topology: Topology file to update
            mdp_file: MDP file for grompp
            positive_ion: Positive ion type
            negative_ion: Negative ion type
            neutralize: Neutralize the system
            concentration: Ion concentration (M)
        """
        # First run grompp
        tpr_file = str(Path(output_file).with_suffix('.tpr'))
        self.grompp(
            mdp_file=mdp_file,
            structure_file=input_file,
            topology_file=topology,
            output_file=tpr_file
        )
        
        # Then run genion
        cmd = [
            self.gmx_bin, "genion",
            "-s", tpr_file,
            "-o", output_file,
            "-p", topology,
            "-pname", positive_ion,
            "-nname", negative_ion,
            "-conc", str(concentration)
        ]
        
        if neutralize:
            cmd.append("-neutral")
        
        logger.info(f"Adding ions (concentration={concentration} M)")
        # Select SOL (solvent) group - usually group 13 or "SOL"
        self._run_command(cmd, stdin="SOL\n")
    
    def grompp(
        self,
        mdp_file: str,
        structure_file: str,
        topology_file: str,
        output_file: str,
        index_file: Optional[str] = None,
        maxwarn: int = 0
    ) -> None:
        """
        Prepare simulation input (grompp).
        
        Args:
            mdp_file: MD parameters file
            structure_file: Structure file
            topology_file: Topology file
            output_file: Output TPR file
            index_file: Optional index file
            maxwarn: Maximum number of warnings to ignore
        """
        cmd = [
            self.gmx_bin, "grompp",
            "-f", mdp_file,
            "-c", structure_file,
            "-p", topology_file,
            "-o", output_file,
            "-maxwarn", str(maxwarn)
        ]
        
        if index_file:
            cmd.extend(["-n", index_file])
        
        logger.info(f"Preparing simulation input: {output_file}")
        self._run_command(cmd)
    
    def mdrun(
        self,
        input_file: str,
        output_prefix: str,
        nprocs: int = 1,
        gpu: bool = False,
        gpu_id: int = 0,
        deffnm: bool = True
    ) -> None:
        """
        Run molecular dynamics simulation.
        
        Args:
            input_file: Input TPR file
            output_prefix: Output file prefix
            nprocs: Number of processors
            gpu: Use GPU acceleration
            gpu_id: GPU device ID
            deffnm: Use default file names based on prefix
        """
        cmd = [self.gmx_bin, "mdrun"]
        
        if deffnm:
            cmd.extend(["-deffnm", output_prefix])
        else:
            cmd.extend(["-s", input_file])
        
        if nprocs > 1:
            cmd.extend(["-nt", str(nprocs)])
        
        if gpu:
            cmd.extend(["-nb", "gpu", "-gpu_id", str(gpu_id)])
        
        logger.info(f"Running MD simulation: {output_prefix}")
        self._run_command(cmd, capture_output=False)
    
    def energy(
        self,
        edr_file: str,
        output_file: str,
        terms: Optional[List[str]] = None
    ) -> None:
        """
        Extract energy components.
        
        Args:
            edr_file: Energy file (.edr)
            output_file: Output XVG file
            terms: Energy terms to extract
        """
        cmd = [
            self.gmx_bin, "energy",
            "-f", edr_file,
            "-o", output_file
        ]
        
        # Default: extract all terms
        stdin_input = "0\n"  # 0 = all terms
        if terms:
            stdin_input = "\n".join(terms) + "\n"
        
        logger.info(f"Extracting energy from {edr_file}")
        self._run_command(cmd, stdin=stdin_input)
    
    def rms(
        self,
        structure_file: str,
        trajectory_file: str,
        output_file: str,
        reference_file: Optional[str] = None,
        selection: str = "Backbone"
    ) -> None:
        """
        Calculate RMSD.
        
        Args:
            structure_file: Reference structure (TPR)
            trajectory_file: Trajectory file
            output_file: Output XVG file
            reference_file: Optional reference structure
            selection: Atom selection
        """
        cmd = [
            self.gmx_bin, "rms",
            "-s", structure_file,
            "-f", trajectory_file,
            "-o", output_file
        ]
        
        if reference_file:
            cmd.extend(["-r", reference_file])
        
        logger.info(f"Calculating RMSD")
        self._run_command(cmd, stdin=f"{selection}\n{selection}\n")
    
    def rmsf(
        self,
        structure_file: str,
        trajectory_file: str,
        output_file: str,
        selection: str = "Backbone"
    ) -> None:
        """
        Calculate RMSF.
        
        Args:
            structure_file: Reference structure (TPR)
            trajectory_file: Trajectory file
            output_file: Output XVG file
            selection: Atom selection
        """
        cmd = [
            self.gmx_bin, "rmsf",
            "-s", structure_file,
            "-f", trajectory_file,
            "-o", output_file
        ]
        
        logger.info(f"Calculating RMSF")
        self._run_command(cmd, stdin=f"{selection}\n")
    
    def gyrate(
        self,
        structure_file: str,
        trajectory_file: str,
        output_file: str,
        selection: str = "Protein"
    ) -> None:
        """
        Calculate radius of gyration.
        
        Args:
            structure_file: Reference structure (TPR)
            trajectory_file: Trajectory file
            output_file: Output XVG file
            selection: Atom selection
        """
        cmd = [
            self.gmx_bin, "gyrate",
            "-s", structure_file,
            "-f", trajectory_file,
            "-o", output_file
        ]
        
        logger.info(f"Calculating radius of gyration")
        self._run_command(cmd, stdin=f"{selection}\n")

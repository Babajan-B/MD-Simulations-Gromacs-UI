"""MDP file generation for GROMACS simulations."""

from typing import Dict, Any, Optional
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class MDPGenerator:
    """Generator for GROMACS MDP (molecular dynamics parameter) files."""
    
    @staticmethod
    def generate_minimization_mdp(
        output_file: str,
        steps: int = 50000,
        emtol: float = 1000.0,
        emstep: float = 0.01,
        **kwargs
    ) -> None:
        """
        Generate MDP file for energy minimization.
        
        Args:
            output_file: Output MDP file path
            steps: Maximum number of steps
            emtol: Energy tolerance (kJ/mol/nm)
            emstep: Initial step size (nm)
            **kwargs: Additional MDP parameters
        """
        mdp_content = f"""; Energy Minimization
integrator  = steep        ; Steepest descent
emtol       = {emtol}      ; Stop when max force < {emtol} kJ/mol/nm
emstep      = {emstep}     ; Initial step size (nm)
nsteps      = {steps}      ; Maximum number of steps

; Output control
nstlog      = 100
nstenergy   = 100

; Neighbor searching
cutoff-scheme = Verlet
ns_type       = grid
nstlist       = 10
rlist         = 1.0

; Electrostatics
coulombtype   = PME
rcoulomb      = 1.0

; Van der Waals
vdwtype       = Cut-off
rvdw          = 1.0

; PME
pme_order     = 4
fourierspacing = 0.12

; Constraints
constraints   = none
"""
        
        with open(output_file, 'w') as f:
            f.write(mdp_content)
        
        logger.info(f"Generated minimization MDP: {output_file}")
    
    @staticmethod
    def generate_nvt_mdp(
        output_file: str,
        steps: int = 50000,
        dt: float = 0.002,
        temperature: float = 300.0,
        gen_vel: bool = True,
        **kwargs
    ) -> None:
        """
        Generate MDP file for NVT equilibration.
        
        Args:
            output_file: Output MDP file path
            steps: Number of steps
            dt: Time step (ps)
            temperature: Temperature (K)
            gen_vel: Generate velocities
            **kwargs: Additional MDP parameters
        """
        tau_t = kwargs.get('tau_t', 0.1)
        constraints = kwargs.get('constraints', 'h-bonds')
        
        mdp_content = f"""; NVT Equilibration
integrator  = md           ; Leap-frog integrator
nsteps      = {steps}      ; {steps * dt} ps
dt          = {dt}         ; {dt} ps

; Output control
nstxout     = 500
nstvout     = 500
nstenergy   = 500
nstlog      = 500

; Bond parameters
continuation    = no
constraint_algorithm = lincs
constraints     = {constraints}
lincs_iter      = 1
lincs_order     = 4

; Neighbor searching
cutoff-scheme   = Verlet
ns_type         = grid
nstlist         = 10
rlist           = 1.0

; Electrostatics
coulombtype     = PME
rcoulomb        = 1.0

; Van der Waals
vdwtype         = Cut-off
rvdw            = 1.0

; PME
pme_order       = 4
fourierspacing  = 0.12

; Temperature coupling
tcoupl          = V-rescale
tc-grps         = System
tau_t           = {tau_t}
ref_t           = {temperature}

; Velocity generation
gen_vel         = {'yes' if gen_vel else 'no'}
{'gen_temp         = ' + str(temperature) if gen_vel else '; gen_temp not needed'}

; Periodic boundary conditions
pbc             = xyz
"""
        
        with open(output_file, 'w') as f:
            f.write(mdp_content)
        
        logger.info(f"Generated NVT MDP: {output_file}")
    
    @staticmethod
    def generate_npt_mdp(
        output_file: str,
        steps: int = 50000,
        dt: float = 0.002,
        temperature: float = 300.0,
        pressure: float = 1.0,
        continuation: bool = False,
        **kwargs
    ) -> None:
        """
        Generate MDP file for NPT equilibration or production.
        
        Args:
            output_file: Output MDP file path
            steps: Number of steps
            dt: Time step (ps)
            temperature: Temperature (K)
            pressure: Pressure (bar)
            continuation: Continuation from previous run
            **kwargs: Additional MDP parameters
        """
        tau_t = kwargs.get('tau_t', 0.1)
        tau_p = kwargs.get('tau_p', 2.0)
        compressibility = kwargs.get('compressibility', 4.5e-5)
        constraints = kwargs.get('constraints', 'h-bonds')
        nstxout = kwargs.get('nstxout', 5000)
        nstvout = kwargs.get('nstvout', 5000)
        nstenergy = kwargs.get('nstenergy', 1000)
        nstlog = kwargs.get('nstlog', 1000)
        
        mdp_content = f"""; NPT {'Production' if not continuation else 'Equilibration'}
integrator  = md           ; Leap-frog integrator
nsteps      = {steps}      ; {steps * dt} ps
dt          = {dt}         ; {dt} ps

; Output control
nstxout     = {nstxout}
nstvout     = {nstvout}
nstenergy   = {nstenergy}
nstlog      = {nstlog}
nstxout-compressed = {nstxout}

; Bond parameters
continuation    = {'yes' if continuation else 'no'}
constraint_algorithm = lincs
constraints     = {constraints}
lincs_iter      = 1
lincs_order     = 4

; Neighbor searching
cutoff-scheme   = Verlet
ns_type         = grid
nstlist         = 10
rlist           = 1.0

; Electrostatics
coulombtype     = PME
rcoulomb        = 1.0

; Van der Waals
vdwtype         = Cut-off
rvdw            = 1.0

; PME
pme_order       = 4
fourierspacing  = 0.12

; Temperature coupling
tcoupl          = V-rescale
tc-grps         = System
tau_t           = {tau_t}
ref_t           = {temperature}

; Pressure coupling
pcoupl          = Parrinello-Rahman
pcoupltype      = isotropic
tau_p           = {tau_p}
ref_p           = {pressure}
compressibility = {compressibility}

; Velocity generation
gen_vel         = no

; Periodic boundary conditions
pbc             = xyz
"""
        
        with open(output_file, 'w') as f:
            f.write(mdp_content)
        
        logger.info(f"Generated NPT MDP: {output_file}")
    
    @staticmethod
    def generate_ions_mdp(output_file: str) -> None:
        """
        Generate simple MDP file for ion addition (genion).
        
        Args:
            output_file: Output MDP file path
        """
        mdp_content = """; Parameters for genion
integrator  = steep
nsteps      = 0
"""
        
        with open(output_file, 'w') as f:
            f.write(mdp_content)
        
        logger.info(f"Generated ions MDP: {output_file}")

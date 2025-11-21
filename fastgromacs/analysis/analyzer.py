"""Analysis tools for GROMACS simulation results."""

import logging
from pathlib import Path
from typing import Dict, Any, Optional, List
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt

logger = logging.getLogger(__name__)


class Analyzer:
    """Analyzer for GROMACS simulation results."""
    
    def __init__(self, simulation_dir: str):
        """
        Initialize analyzer.
        
        Args:
            simulation_dir: Path to simulation directory
        """
        self.sim_dir = Path(simulation_dir)
        if not self.sim_dir.exists():
            raise FileNotFoundError(f"Simulation directory not found: {simulation_dir}")
        
        self.analysis_dir = self.sim_dir / "analysis"
        self.analysis_dir.mkdir(exist_ok=True)
    
    def analyze(self, make_plots: bool = True) -> Dict[str, Any]:
        """
        Run full analysis suite.
        
        Args:
            make_plots: Generate plots
        
        Returns:
            Dictionary of analysis results
        """
        logger.info("Starting analysis...")
        
        results = {}
        
        # Find trajectory and structure files
        prod_dir = self.sim_dir / "production"
        if prod_dir.exists():
            # Analyze production run
            results['rmsd'] = self._analyze_rmsd(prod_dir)
            results['rmsf'] = self._analyze_rmsf(prod_dir)
            results['gyrate'] = self._analyze_gyrate(prod_dir)
            results['energy'] = self._analyze_energy(prod_dir)
            
            if make_plots:
                self._make_plots(results)
        
        logger.info("Analysis complete!")
        return results
    
    def _analyze_rmsd(self, prod_dir: Path) -> Dict[str, Any]:
        """Analyze RMSD."""
        logger.info("Calculating RMSD...")
        
        xvg_file = self.analysis_dir / "rmsd.xvg"
        if xvg_file.exists():
            data = self._parse_xvg(xvg_file)
            return {
                'file': str(xvg_file),
                'mean': np.mean(data[:, 1]),
                'std': np.std(data[:, 1]),
                'min': np.min(data[:, 1]),
                'max': np.max(data[:, 1])
            }
        return {}
    
    def _analyze_rmsf(self, prod_dir: Path) -> Dict[str, Any]:
        """Analyze RMSF."""
        logger.info("Calculating RMSF...")
        
        xvg_file = self.analysis_dir / "rmsf.xvg"
        if xvg_file.exists():
            data = self._parse_xvg(xvg_file)
            return {
                'file': str(xvg_file),
                'mean': np.mean(data[:, 1]),
                'std': np.std(data[:, 1]),
                'min': np.min(data[:, 1]),
                'max': np.max(data[:, 1])
            }
        return {}
    
    def _analyze_gyrate(self, prod_dir: Path) -> Dict[str, Any]:
        """Analyze radius of gyration."""
        logger.info("Calculating radius of gyration...")
        
        xvg_file = self.analysis_dir / "gyrate.xvg"
        if xvg_file.exists():
            data = self._parse_xvg(xvg_file)
            return {
                'file': str(xvg_file),
                'mean': np.mean(data[:, 1]),
                'std': np.std(data[:, 1]),
                'min': np.min(data[:, 1]),
                'max': np.max(data[:, 1])
            }
        return {}
    
    def _analyze_energy(self, prod_dir: Path) -> Dict[str, Any]:
        """Analyze energy."""
        logger.info("Analyzing energy...")
        
        xvg_file = self.analysis_dir / "energy.xvg"
        if xvg_file.exists():
            data = self._parse_xvg(xvg_file)
            return {
                'file': str(xvg_file),
                'mean': np.mean(data[:, 1]),
                'std': np.std(data[:, 1]),
                'min': np.min(data[:, 1]),
                'max': np.max(data[:, 1])
            }
        return {}
    
    def _parse_xvg(self, xvg_file: Path) -> np.ndarray:
        """
        Parse GROMACS XVG file.
        
        Args:
            xvg_file: Path to XVG file
        
        Returns:
            Numpy array of data
        """
        data = []
        with open(xvg_file, 'r') as f:
            for line in f:
                if line.startswith('#') or line.startswith('@'):
                    continue
                values = line.strip().split()
                if len(values) >= 2:
                    try:
                        data.append([float(v) for v in values])
                    except ValueError:
                        continue
        
        return np.array(data)
    
    def _make_plots(self, results: Dict[str, Any]) -> None:
        """Generate plots from analysis results."""
        logger.info("Generating plots...")
        
        plots_dir = self.analysis_dir / "plots"
        plots_dir.mkdir(exist_ok=True)
        
        # RMSD plot
        if 'rmsd' in results and results['rmsd']:
            self._plot_metric(
                results['rmsd']['file'],
                plots_dir / "rmsd.png",
                "RMSD",
                "RMSD (nm)",
                "Backbone RMSD"
            )
        
        # RMSF plot
        if 'rmsf' in results and results['rmsf']:
            self._plot_metric(
                results['rmsf']['file'],
                plots_dir / "rmsf.png",
                "RMSF",
                "RMSF (nm)",
                "Backbone RMSF"
            )
        
        # Gyrate plot
        if 'gyrate' in results and results['gyrate']:
            self._plot_metric(
                results['gyrate']['file'],
                plots_dir / "gyrate.png",
                "Radius of Gyration",
                "Rg (nm)",
                "Radius of Gyration"
            )
        
        # Energy plot
        if 'energy' in results and results['energy']:
            self._plot_metric(
                results['energy']['file'],
                plots_dir / "energy.png",
                "Energy",
                "Energy (kJ/mol)",
                "Potential Energy"
            )
        
        logger.info(f"Plots saved to: {plots_dir}")
    
    def _plot_metric(
        self,
        xvg_file: str,
        output_file: Path,
        title: str,
        ylabel: str,
        label: str
    ) -> None:
        """
        Plot a metric from XVG file.
        
        Args:
            xvg_file: XVG data file
            output_file: Output plot file
            title: Plot title
            ylabel: Y-axis label
            label: Data label
        """
        try:
            data = self._parse_xvg(Path(xvg_file))
            
            plt.figure(figsize=(10, 6))
            plt.plot(data[:, 0], data[:, 1], label=label, linewidth=1.5)
            plt.xlabel("Time (ps)")
            plt.ylabel(ylabel)
            plt.title(title)
            plt.legend()
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            plt.savefig(output_file, dpi=300)
            plt.close()
            
            logger.info(f"  Created: {output_file.name}")
        
        except Exception as e:
            logger.warning(f"  Failed to create plot {output_file.name}: {e}")

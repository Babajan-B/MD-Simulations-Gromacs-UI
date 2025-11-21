"""Command-line interface for FastGROMACS."""

import argparse
import sys
import logging
from pathlib import Path

from ..core.fastgromacs import FastGROMACS
from .. import __version__


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="FastGROMACS - Automated GROMACS Molecular Dynamics Simulation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Simple simulation from PDB
  fastgmx simulate -s protein.pdb
  
  # With custom configuration
  fastgmx simulate -s protein.pdb -c config.yml
  
  # Multiple systems
  fastgmx simulate -s systems.yml
  
  # With analysis
  fastgmx simulate -s protein.pdb --analyze
  
  # Dry run (show what would be done)
  fastgmx simulate -s protein.pdb --dry-run

For more information, visit: https://github.com/yourusername/FastGROMACS
        """
    )
    
    parser.add_argument(
        '--version',
        action='version',
        version=f'FastGROMACS {__version__}'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Simulate command
    simulate_parser = subparsers.add_parser(
        'simulate',
        help='Run molecular dynamics simulation',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    simulate_parser.add_argument(
        '-s', '--system',
        required=True,
        help='System input file (PDB or YAML)'
    )
    
    simulate_parser.add_argument(
        '-c', '--config',
        help='Configuration file (YAML)'
    )
    
    simulate_parser.add_argument(
        '-o', '--output',
        default='output',
        help='Output directory (default: output)'
    )
    
    simulate_parser.add_argument(
        '--gmx',
        default='gmx',
        help='GROMACS executable (default: gmx)'
    )
    
    simulate_parser.add_argument(
        '--analyze',
        action='store_true',
        help='Run analysis after simulation'
    )
    
    simulate_parser.add_argument(
        '--plots',
        action='store_true',
        help='Generate plots (requires --analyze)'
    )
    
    simulate_parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Print what would be done without running'
    )
    
    simulate_parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Verbose output'
    )
    
    # Analyze command
    analyze_parser = subparsers.add_parser(
        'analyze',
        help='Analyze simulation results'
    )
    
    analyze_parser.add_argument(
        '-d', '--directory',
        required=True,
        help='Simulation directory to analyze'
    )
    
    analyze_parser.add_argument(
        '--plots',
        action='store_true',
        help='Generate plots'
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Setup logging
    log_level = logging.DEBUG if hasattr(args, 'verbose') and args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # Execute command
    try:
        if args.command == 'simulate':
            run_simulate(args)
        elif args.command == 'analyze':
            run_analyze(args)
        else:
            parser.print_help()
            sys.exit(1)
    
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(1)
    except Exception as e:
        logging.error(f"Error: {e}")
        if hasattr(args, 'verbose') and args.verbose:
            raise
        sys.exit(1)


def run_simulate(args):
    """Run simulation command."""
    logging.info(f"FastGROMACS v{__version__}")
    logging.info(f"System: {args.system}")
    
    # Check if system file exists
    if not Path(args.system).exists():
        raise FileNotFoundError(f"System file not found: {args.system}")
    
    # Check config if provided
    if args.config and not Path(args.config).exists():
        raise FileNotFoundError(f"Config file not found: {args.config}")
    
    # Create FastGROMACS instance
    gmx = FastGROMACS(
        system=args.system,
        config=args.config,
        output_dir=args.output,
        gmx_bin=args.gmx
    )
    
    # Run simulation
    gmx.simulate(
        analyze=args.analyze,
        make_plots=args.plots,
        dry_run=args.dry_run
    )
    
    if not args.dry_run:
        logging.info("\n✓ Simulation complete!")
        logging.info(f"Results saved to: {args.output}")


def run_analyze(args):
    """Run analysis command."""
    from ..analysis.analyzer import Analyzer
    
    logging.info(f"Analyzing: {args.directory}")
    
    analyzer = Analyzer(args.directory)
    results = analyzer.analyze(make_plots=args.plots)
    
    logging.info("Analysis complete!")
    print(results)


if __name__ == '__main__':
    main()

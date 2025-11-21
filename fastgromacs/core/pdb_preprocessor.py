"""PDB file preprocessing and cleaning for GROMACS compatibility."""

import logging
from pathlib import Path
from typing import List, Set, Optional

logger = logging.getLogger(__name__)


class PDBPreprocessor:
    """Preprocess PDB files for GROMACS compatibility."""
    
    def __init__(self):
        """Initialize PDB preprocessor."""
        self.removed_hetatm = []
        self.removed_water = []
        self.warnings = []
    
    def clean_pdb(
        self,
        input_pdb: str,
        output_pdb: str,
        remove_hetatm: bool = True,
        remove_water: bool = True,
        keep_chains: Optional[List[str]] = None,
        fix_residue_numbers: bool = True
    ) -> dict:
        """
        Clean and preprocess a PDB file for GROMACS.
        
        Args:
            input_pdb: Path to input PDB file
            output_pdb: Path to output cleaned PDB file
            remove_hetatm: Remove HETATM records (ligands, ions, etc.)
            remove_water: Remove water molecules
            keep_chains: List of chain IDs to keep (None = keep all)
            fix_residue_numbers: Renumber residues sequentially
            
        Returns:
            Dictionary with preprocessing statistics
        """
        logger.info(f"Preprocessing PDB file: {input_pdb}")
        
        stats = {
            "total_atoms": 0,
            "kept_atoms": 0,
            "removed_hetatm": 0,
            "removed_water": 0,
            "removed_other": 0,
            "chains_found": set(),
            "chains_kept": set(),
            "warnings": []
        }
        
        output_lines = []
        current_residue = 0
        last_residue_num = None
        
        with open(input_pdb, 'r') as f:
            for line in f:
                # Keep header records
                if line.startswith(('HEADER', 'TITLE', 'COMPND', 'SOURCE', 'KEYWDS', 
                                   'EXPDTA', 'AUTHOR', 'REVDAT', 'REMARK')):
                    output_lines.append(line)
                    continue
                
                # Keep CRYST1 (crystallographic info)
                if line.startswith('CRYST1'):
                    output_lines.append(line)
                    continue
                
                # Process ATOM records
                if line.startswith('ATOM'):
                    stats["total_atoms"] += 1
                    
                    # Extract chain ID
                    chain_id = line[21:22].strip()
                    stats["chains_found"].add(chain_id)
                    
                    # Filter by chain if specified
                    if keep_chains and chain_id not in keep_chains:
                        stats["removed_other"] += 1
                        continue
                    
                    # Extract residue info
                    residue_name = line[17:20].strip()
                    residue_num = int(line[22:26].strip())
                    
                    # Skip water
                    if remove_water and residue_name in ('HOH', 'WAT', 'TIP3', 'SOL'):
                        stats["removed_water"] += 1
                        continue
                    
                    # Renumber residues if requested
                    if fix_residue_numbers:
                        if residue_num != last_residue_num:
                            current_residue += 1
                            last_residue_num = residue_num
                        
                        # Replace residue number
                        line = line[:22] + f"{current_residue:4d}" + line[26:]
                    
                    output_lines.append(line)
                    stats["kept_atoms"] += 1
                    stats["chains_kept"].add(chain_id)
                
                # Handle HETATM records
                elif line.startswith('HETATM'):
                    stats["total_atoms"] += 1
                    
                    residue_name = line[17:20].strip()
                    
                    # Skip water
                    if remove_water and residue_name in ('HOH', 'WAT', 'TIP3', 'SOL'):
                        stats["removed_water"] += 1
                        continue
                    
                    # Skip other HETATM if requested
                    if remove_hetatm:
                        stats["removed_hetatm"] += 1
                        self.removed_hetatm.append(residue_name)
                        continue
                    
                    # Keep HETATM
                    output_lines.append(line)
                    stats["kept_atoms"] += 1
                
                # Keep MODEL/ENDMDL for NMR structures (use first model)
                elif line.startswith('MODEL'):
                    model_num = int(line[10:14].strip())
                    if model_num == 1:
                        continue  # Skip MODEL 1 line but keep atoms
                    else:
                        break  # Stop reading after first model
                
                elif line.startswith('ENDMDL'):
                    break  # Stop after first model
                
                # Keep END record
                elif line.startswith('END'):
                    output_lines.append(line)
        
        # Add END if not present
        if not output_lines[-1].startswith('END'):
            output_lines.append('END\n')
        
        # Write cleaned PDB
        with open(output_pdb, 'w') as f:
            f.writelines(output_lines)
        
        # Generate warnings
        if stats["removed_hetatm"] > 0:
            unique_hetatm = set(self.removed_hetatm)
            stats["warnings"].append(
                f"Removed {stats['removed_hetatm']} HETATM atoms "
                f"({', '.join(sorted(unique_hetatm))})"
            )
        
        if stats["removed_water"] > 0:
            stats["warnings"].append(f"Removed {stats['removed_water']} water molecules")
        
        if stats["kept_atoms"] == 0:
            stats["warnings"].append("WARNING: No atoms kept after preprocessing!")
        
        # Convert sets to lists for JSON serialization
        stats["chains_found"] = sorted(list(stats["chains_found"]))
        stats["chains_kept"] = sorted(list(stats["chains_kept"]))
        
        logger.info(
            f"PDB preprocessing complete: {stats['kept_atoms']}/{stats['total_atoms']} atoms kept"
        )
        
        for warning in stats["warnings"]:
            logger.warning(warning)
        
        return stats
    
    def validate_pdb(self, pdb_file: str) -> dict:
        """
        Validate a PDB file for common issues.
        
        Args:
            pdb_file: Path to PDB file
            
        Returns:
            Dictionary with validation results
        """
        issues = {
            "missing_atoms": [],
            "long_bonds": [],
            "duplicate_atoms": [],
            "empty_occupancy": 0,
            "valid": True
        }
        
        atom_coords = {}
        
        with open(pdb_file, 'r') as f:
            for line in f:
                if line.startswith(('ATOM', 'HETATM')):
                    occupancy = float(line[54:60].strip())
                    if occupancy == 0:
                        issues["empty_occupancy"] += 1
                    
                    # Check for duplicate atoms
                    atom_id = line[12:16].strip() + line[22:26].strip()
                    if atom_id in atom_coords:
                        issues["duplicate_atoms"].append(atom_id)
                    else:
                        atom_coords[atom_id] = line
        
        if issues["empty_occupancy"] > 0 or issues["duplicate_atoms"]:
            issues["valid"] = False
        
        return issues


def preprocess_pdb_file(
    input_path: str,
    output_path: str,
    **kwargs
) -> dict:
    """
    Convenience function to preprocess a PDB file.
    
    Args:
        input_path: Input PDB file path
        output_path: Output PDB file path
        **kwargs: Additional arguments for clean_pdb
        
    Returns:
        Preprocessing statistics
    """
    preprocessor = PDBPreprocessor()
    return preprocessor.clean_pdb(input_path, output_path, **kwargs)

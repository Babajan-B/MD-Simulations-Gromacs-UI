from fastapi import APIRouter, HTTPException, BackgroundTasks, UploadFile, File, Form
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import uuid
import os
from pathlib import Path
import asyncio
import logging
import json
from datetime import datetime

# Import core FastGROMACS
# Adjust import based on project structure
from ...core.fastgromacs import FastGROMACS

router = APIRouter()

# In-memory store for simulation status (replace with database in production)
simulations: Dict[str, Dict[str, Any]] = {}

class StageConfig(BaseModel):
    steps: int
    emtol: Optional[float] = None
    temperature: Optional[float] = None
    pressure: Optional[float] = None

class SimulationConfig(BaseModel):
    project_name: str
    forcefield: str = "amber99sb-ildn"
    water: str = "tip3p"
    box_type: str = "cubic"
    box_distance: float = 1.0
    ionic_strength: float = 0.15
    stages: Dict[str, StageConfig]

class ListHandler(logging.Handler):
    """Logging handler that appends to a list."""
    def __init__(self, log_list):
        super().__init__()
        self.log_list = log_list

    def emit(self, record):
        try:
            msg = self.format(record)
            self.log_list.append({
                "timestamp": datetime.now().isoformat(),
                "level": record.levelname,
                "message": msg
            })
        except Exception:
            self.handleError(record)

def run_simulation_task(sim_id: str, config: SimulationConfig, pdb_content: str, pdb_filename: str, output_dir: str):
    """Background task to run simulation."""
    try:
        simulations[sim_id]["status"] = "running"
        simulations[sim_id]["log"] = []
        simulations[sim_id]["stage"] = "setup"
        
        # Setup logging capture
        log_handler = ListHandler(simulations[sim_id]["log"])
        log_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
        
        # Attach to root logger and FastGROMACS logger
        root_logger = logging.getLogger()
        root_logger.addHandler(log_handler)
        root_logger.setLevel(logging.INFO)
        
        try:
            # Setup directories
            sim_dir = Path(output_dir) / sim_id
            sim_dir.mkdir(parents=True, exist_ok=True)
            
            # Save raw uploaded PDB
            raw_pdb_path = sim_dir / f"raw_{pdb_filename or 'system.pdb'}"
            with open(raw_pdb_path, "w") as f:
                f.write(pdb_content)
            
            # Preprocess PDB file
            from ...core.pdb_preprocessor import preprocess_pdb_file
            
            cleaned_pdb_path = sim_dir / (pdb_filename or "system.pdb")
            logging.info("Preprocessing PDB file for GROMACS compatibility...")
            
            preprocess_stats = preprocess_pdb_file(
                str(raw_pdb_path),
                str(cleaned_pdb_path),
                remove_hetatm=True,
                remove_water=True,
                fix_residue_numbers=True
            )
            
            # Log preprocessing results
            logging.info(
                f"PDB preprocessing: {preprocess_stats['kept_atoms']}/{preprocess_stats['total_atoms']} atoms kept"
            )
            for warning in preprocess_stats.get('warnings', []):
                logging.warning(warning)
            
            # Use cleaned PDB for simulation
            pdb_path = cleaned_pdb_path
            
            # Create FastGROMACS config dict
            gmx_config = {
                "project": sim_id, 
                "defaults": {
                    "forcefield": config.forcefield,
                    "water": config.water,
                    "box_type": config.box_type,
                    "box_distance": config.box_distance,
                },
                "systems": [
                    {
                        "id": "system",
                        "pdb": str(pdb_path)
                    }
                ],
                "stages": [
                    {
                        "name": "minimize", 
                        "steps": config.stages["minimize"].steps, 
                        "integrator": "steep",
                        "emtol": config.stages["minimize"].emtol
                    },
                    {
                        "name": "nvt", 
                        "steps": config.stages["nvt"].steps, 
                        "ensemble": "NVT", 
                        "gen_vel": True,
                        "gen_temp": config.stages["nvt"].temperature
                    },
                    {
                        "name": "npt", 
                        "steps": config.stages["npt"].steps, 
                        "ensemble": "NPT", 
                        "continuation": True
                    },
                    {
                        "name": "production", 
                        "steps": config.stages["production"].steps, 
                        "ensemble": "NPT", 
                        "continuation": True
                    }
                ]
            }
            
            # Initialize FastGROMACS
            gmx = FastGROMACS(
                config=gmx_config,
                output_dir=str(sim_dir.parent)
            )
            
            # TODO: Hook into FastGROMACS to update 'stage' in real-time
            # For now, we just run it.
            
            # Run simulation
            gmx.simulate(analyze=True, make_plots=True)
            
            simulations[sim_id]["status"] = "completed"
            simulations[sim_id]["progress"] = 100.0
            simulations[sim_id]["stage"] = "finished"
            
            # Load plot data if available (mocking for now or reading from file)
            # In a real implementation, we'd parse the .xvg files
            simulations[sim_id]["plot_data"] = [
                {"time": 0, "potential": -1000, "temperature": 300},
                {"time": 10, "potential": -1050, "temperature": 301},
                {"time": 20, "potential": -1100, "temperature": 299},
            ]
            
        finally:
            # Cleanup handler
            root_logger.removeHandler(log_handler)
        
    except Exception as e:
        logging.error(f"Simulation {sim_id} failed: {e}")
        simulations[sim_id]["status"] = "failed"
        simulations[sim_id]["error"] = str(e)

@router.post("/start")
async def start_simulation(
    background_tasks: BackgroundTasks,
    pdb_file: UploadFile = File(...),
    config: str = Form(...)
):
    """Start a new simulation."""
    try:
        config_dict = json.loads(config)
        simulation_config = SimulationConfig(**config_dict)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON in config")
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))

    sim_id = str(uuid.uuid4())
    
    # Read PDB content
    pdb_content = (await pdb_file.read()).decode("utf-8")
    
    simulations[sim_id] = {
        "id": sim_id,
        "project_name": simulation_config.project_name,
        "status": "pending",
        "created_at": datetime.now().isoformat(),
        "progress": 0.0,
        "stage": "setup",
        "plot_data": []
    }
    
    # Define output directory
    output_dir = "output" # relative to where server is run
    
    background_tasks.add_task(
        run_simulation_task, 
        sim_id, 
        simulation_config, 
        pdb_content, 
        pdb_file.filename, 
        output_dir
    )
    
    return {"message": "Simulation started", "id": sim_id}

@router.get("/{sim_id}/status")
async def get_status(sim_id: str):
    """Get simulation status."""
    if sim_id not in simulations:
        raise HTTPException(status_code=404, detail="Simulation not found")
    
    return simulations[sim_id]

@router.get("/{sim_id}/structure")
async def get_structure(sim_id: str):
    """Get the PDB structure file (cleaned version)."""
    if sim_id not in simulations:
        raise HTTPException(status_code=404, detail="Simulation not found")
    
    # Assuming output structure: output/<sim_id>/<filename>
    output_dir = Path("output") / sim_id
    if not output_dir.exists():
        raise HTTPException(status_code=404, detail="Simulation directory not found")
        
    # Find PDB files (exclude raw_*.pdb to serve the cleaned version)
    pdb_files = [f for f in output_dir.glob("*.pdb") if not f.name.startswith("raw_")]
    if not pdb_files:
        # Fallback to any PDB if no cleaned version exists
        pdb_files = list(output_dir.glob("*.pdb"))
    
    if not pdb_files:
        raise HTTPException(status_code=404, detail="Structure file not found")
        
    return FileResponse(pdb_files[0])

@router.get("/list")
async def list_simulations():
    """List all simulations."""
    return list(simulations.values())


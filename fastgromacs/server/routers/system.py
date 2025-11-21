from fastapi import APIRouter
import shutil
import subprocess
from typing import Dict, Any

router = APIRouter()

@router.get("/info")
async def get_system_info() -> Dict[str, Any]:
    """Get system information (GROMACS, GPU)."""
    
    # Check GROMACS
    gmx_path = shutil.which("gmx")
    gmx_version = "Unknown"
    if gmx_path:
        try:
            result = subprocess.run(
                [gmx_path, "--version"], 
                capture_output=True, 
                text=True,
                timeout=5
            )
            # Parse version from output (simplified)
            for line in result.stdout.splitlines():
                if "GROMACS version" in line:
                    gmx_version = line.split()[-1]
                    break
        except Exception as e:
            print(f"Error checking GROMACS: {e}")

    # Check GPU (NVIDIA)
    gpu_info = []
    if shutil.which("nvidia-smi"):
        try:
            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=index,name,memory.total", "--format=csv,noheader"],
                capture_output=True,
                text=True,
                timeout=5
            )
            for line in result.stdout.strip().splitlines():
                parts = line.split(", ")
                if len(parts) == 3:
                    gpu_info.append({
                        "index": int(parts[0]),
                        "name": parts[1],
                        "memory": parts[2]
                    })
        except Exception as e:
            print(f"Error checking GPU: {e}")

    return {
        "gromacs": {
            "available": bool(gmx_path),
            "path": gmx_path,
            "version": gmx_version
        },
        "gpu": {
            "available": len(gpu_info) > 0,
            "devices": gpu_info
        }
    }

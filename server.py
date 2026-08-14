#!/usr/bin/env python3
"""MCP server for managing OrcaSlicer process profiles."""
import json
import os
from pathlib import Path
from mcp.server.fastmcp import FastMCP

PROFILES_DIR = Path(os.environ.get(
    "ORCA_PROFILES_DIR",
    Path.home() / ".config/OrcaSlicer/user/default/process"
))

# Known base profiles available in OrcaSlicer
BASE_PROFILES = [
    "0.20mm Standard @MyKlipper",
    "0.20mm Detail @MyKlipper",
    "0.28mm Standard @MyKlipper",
    "0.16mm Optimal @MyKlipper",
]

mcp = FastMCP("orca-slicer-profiles")


@mcp.tool()
def list_profiles() -> str:
    """List all user process profiles in OrcaSlicer."""
    if not PROFILES_DIR.exists():
        return f"Profiles directory not found: {PROFILES_DIR}"
    profiles = sorted(p.stem for p in PROFILES_DIR.glob("*.json"))
    return "\n".join(profiles) if profiles else "No profiles found."


@mcp.tool()
def get_profile(name: str) -> str:
    """Read an existing OrcaSlicer process profile by name."""
    path = PROFILES_DIR / f"{name}.json"
    if not path.exists():
        return f"Profile '{name}' not found."
    return path.read_text()


@mcp.tool()
def create_profile(
    name: str,
    inherits: str = "0.20mm Standard @MyKlipper",
    layer_height: float = 0.2,
    initial_layer_height: float = 0.25,
    wall_loops: int = 2,
    bottom_shell_layers: int = 3,
    top_shell_layers: int = 3,
    sparse_infill_density: int = 15,
    enable_support: bool = False,
    spiral_mode: bool = False,
    gap_closing_radius: float = 0.05,
    brim_type: str = "no_brim",
    brim_width: float = 5.0,
    outer_wall_speed: float | None = None,
    inner_wall_speed: float | None = None,
    support_top_z_distance: float = 0.2,
    support_object_xy_distance: float = 0.35,
    extra: dict | None = None,
) -> str:
    """
    Create or overwrite an OrcaSlicer process profile.

    Parameters mirror OrcaSlicer JSON keys. Use `extra` dict for any
    additional key/value pairs not covered by the named parameters.

    Returns the path of the written profile.
    """
    PROFILES_DIR.mkdir(parents=True, exist_ok=True)

    data: dict = {
        "from": "User",
        "inherits": inherits,
        "name": name,
        "print_settings_id": name,
        "version": "2.3.1.10",
        "layer_height": str(layer_height),
        "initial_layer_print_height": str(initial_layer_height),
        "wall_loops": str(wall_loops),
        "bottom_shell_layers": str(bottom_shell_layers),
        "top_shell_layers": str(top_shell_layers),
        "sparse_infill_density": str(sparse_infill_density),
        "enable_support": "1" if enable_support else "0",
        "spiral_mode": "1" if spiral_mode else "0",
        "gap_closing_radius": str(gap_closing_radius),
        "brim_type": brim_type,
        "brim_width": str(brim_width),
        "support_top_z_distance": str(support_top_z_distance),
        "support_object_xy_distance": str(support_object_xy_distance),
    }

    if spiral_mode:
        # Vase mode overrides
        data.update({
            "wall_loops": "1",
            "top_shell_layers": "0",
            "sparse_infill_density": "0",
            "enable_support": "0",
            "gap_closing_radius": "0",
            "detect_thin_wall": "0",
        })

    if outer_wall_speed is not None:
        data["outer_wall_speed"] = str(outer_wall_speed)
    if inner_wall_speed is not None:
        data["inner_wall_speed"] = str(inner_wall_speed)

    if extra:
        data.update({k: str(v) for k, v in extra.items()})

    path = PROFILES_DIR / f"{name}.json"
    path.write_text(json.dumps(data, indent=4))
    return f"Profile written: {path}"


@mcp.tool()
def delete_profile(name: str) -> str:
    """Delete a user process profile by name."""
    path = PROFILES_DIR / f"{name}.json"
    if not path.exists():
        return f"Profile '{name}' not found."
    path.unlink()
    return f"Deleted: {path}"


if __name__ == "__main__":
    mcp.run()

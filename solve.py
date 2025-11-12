import csv
import math
from pathlib import Path
import numpy as np

VOX = 100               # mm per voxel
T = 2                   # wall thickness = 200 mm
MAX_BRICKS = 10000

# Search ranges (square footprints)
NX_MIN, NX_MAX, NX_STEP = 40, 200, 4
NZ_MIN, NZ_MAX, NZ_STEP = 12, 48, 2

# Door
DOOR_WIDTH_VOX = 10     # 1.0 m
DOOR_HEIGHT_VOX = 20    # 2.0 m

CSV_PATH = "placement.csv"
HIDE_COLUMN = "hide"


# ---------- LOGIC ----------
def estimate_bricks_from_dimensions(Nx, Ny, Nz, t=T):
    total_vox = Nx * Ny * Nz
    ix, iy, iz = Nx - 2 * t, Ny - 2 * t, Nz - 2 * t
    if ix <= 0 or iy <= 0 or iz <= 0:
        return None
    shell_vox = total_vox - ix * iy * iz
    bricks_est = (shell_vox + 1) // 2
    internal_m3 = (ix * VOX / 1000) * (iy * VOX / 1000) * (iz * VOX / 1000)
    return bricks_est, ix, iy, iz, shell_vox, internal_m3


def make_shell_grid(Nx, Ny, Nz, t=T):
    grid = np.zeros((Nx, Ny, Nz), dtype=bool)
    for x in range(Nx):
        for y in range(Ny):
            for z in range(Nz):
                if (x < t or x >= Nx - t or
                    y < t or y >= Ny - t or
                    z < t or z >= Nz - t):
                    grid[x, y, z] = True
    return grid


def tile_greedy(grid):
    Nx, Ny, Nz = grid.shape
    covered = np.zeros_like(grid, bool)
    placements = []

    for z in range(Nz):
        offset = z % 2  # staggering pattern
        for y in range(Ny):
            x = offset
            while x < Nx:
                if x + 1 < Nx and grid[x, y, z] and grid[x + 1, y, z] and not covered[x, y, z] and not covered[x + 1, y, z]:
                    covered[x, y, z] = covered[x + 1, y, z] = True
                    placements.append((x, y, z, 'X'))
                    x += 2
                elif y + 1 < Ny and grid[x, y, z] and grid[x, y + 1, z] and not covered[x, y, z] and not covered[x, y + 1, z]:
                    covered[x, y, z] = covered[x, y + 1, z] = True
                    placements.append((x, y, z, 'Y'))
                    x += 1
                else:
                    x += 1

    # Fill vertical (Z) if needed
    for z in range(Nz - 1):
        for y in range(Ny):
            for x in range(Nx):
                if grid[x, y, z] and not covered[x, y, z]:
                    if z + 1 < Nz and grid[x, y, z + 1] and not covered[x, y, z + 1]:
                        covered[x, y, z] = covered[x, y, z + 1] = True
                        placements.append((x, y, z, 'Z'))
    return placements


def build_and_export():
    best = None
    for Nx in range(NX_MIN, NX_MAX + 1, NX_STEP):
        Ny = Nx
        for Nz in range(NZ_MIN, NZ_MAX + 1, NZ_STEP):
            res = estimate_bricks_from_dimensions(Nx, Ny, Nz)
            if not res:
                continue
            bricks_est, ix, iy, iz, shell_vox, internal_m3 = res
            if bricks_est > MAX_BRICKS:
                continue
            if not best or internal_m3 > best["internal_m3"]:
                best = dict(Nx=Nx, Ny=Ny, Nz=Nz, ix=ix, iy=iy, iz=iz,
                            bricks=bricks_est, internal_m3=internal_m3)

    if not best:
        print("❌ No feasible configuration found.")
        return

    print(f"✅ Best candidate: Nx=Ny={best['Nx']}, Nz={best['Nz']}")
    print(f"→ ~{best['bricks']} bricks, {best['internal_m3']:.2f} m³ internal volume")

    grid = make_shell_grid(best["Nx"], best["Ny"], best["Nz"])
    placements = tile_greedy(grid)
    print(f"Bricks placed: {len(placements)}")

    # Create hide mask
    hide = [1] * len(placements)
    door_x1 = (best["Nx"] - DOOR_WIDTH_VOX) // 2
    door_x2 = door_x1 + DOOR_WIDTH_VOX - 1
    door_z2 = DOOR_HEIGHT_VOX - 1

    for i, (xv, yv, zv, ori) in enumerate(placements):
        vox = []
        if ori == 'X': vox = [(xv, yv, zv), (xv + 1, yv, zv)]
        elif ori == 'Y': vox = [(xv, yv, zv), (xv, yv + 1, zv)]
        else: vox = [(xv, yv, zv), (xv, yv, zv + 1)]
        for xx, yy, zz in vox:
            if yy < T and door_x1 <= xx <= door_x2 and zz <= door_z2:
                hide[i] = 0
                break

    Path(CSV_PATH).parent.mkdir(exist_ok=True)
    with open(CSV_PATH, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "x_mm", "y_mm", "z_mm", "orientation", HIDE_COLUMN])
        for i, (xv, yv, zv, ori) in enumerate(placements):
            w.writerow([i, xv * VOX, yv * VOX, zv * VOX, ori, hide[i]])

    print(f"📄 placement.csv written ({len(placements)} rows)")


if __name__ == "__main__":
    build_and_export()

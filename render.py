import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches

BRICK = (200, 100, 100)
COLORS = {"X": "red", "Y": "green", "Z": "blue"}
CSV_PATH = "placement.csv"
HIDE_COLUMN = "hide"
TOP_OUT = "top_view.png"
SIDE_OUT = "side_view.png"

def render_views():
    df = pd.read_csv(CSV_PATH)
    if HIDE_COLUMN not in df.columns:
        df[HIDE_COLUMN] = 1

    df = df[df[HIDE_COLUMN] != 0]
    if df.empty:
        print("⚠️ No visible bricks to render.")
        return

    x_max = df["x_mm"].max() + BRICK[0]
    y_max = df["y_mm"].max() + BRICK[1]
    z_max = df["z_mm"].max() + BRICK[2]

    # ---- Top View (X–Y)
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.set_aspect('equal')
    ax.set_title("Top View (X–Y)")
    ax.set_xlabel("X [mm]")
    ax.set_ylabel("Y [mm]")

    for _, r in df.iterrows():
        x, y, ori = r["x_mm"], r["y_mm"], r["orientation"]
        color = COLORS.get(ori, "gray")
        if ori == "X": w, h = BRICK[0], BRICK[1]
        elif ori == "Y": w, h = BRICK[1], BRICK[0]
        else: w, h = BRICK[1], BRICK[1]
        ax.add_patch(patches.Rectangle((x, y), w, h,
                                       facecolor=color,
                                       edgecolor='black',
                                       linewidth=0.2))

    ax.set_xlim(0, x_max)
    ax.set_ylim(0, y_max)
    ax.invert_yaxis()
    plt.tight_layout()
    plt.savefig(TOP_OUT, dpi=300)
    plt.close()

    # ---- Side View (X–Z)
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.set_aspect('equal')
    ax.set_title("Side View (X–Z)")
    ax.set_xlabel("X [mm]")
    ax.set_ylabel("Z [mm]")

    for _, r in df.iterrows():
        x, z, ori = r["x_mm"], r["z_mm"], r["orientation"]
        color = COLORS.get(ori, "gray")
        if ori == "X": w, h = BRICK[0], BRICK[2]
        elif ori == "Y": w, h = BRICK[1], BRICK[2]
        else: w, h = BRICK[1], BRICK[0]
        ax.add_patch(patches.Rectangle((x, z), w, h,
                                       facecolor=color,
                                       edgecolor='black',
                                       linewidth=0.2))

    ax.set_xlim(0, x_max)
    ax.set_ylim(0, z_max)
    plt.tight_layout()
    plt.savefig(SIDE_OUT, dpi=300)
    plt.close()

    print(f"🎨 Render complete:\n - {TOP_OUT}\n - {SIDE_OUT}")

if __name__ == "__main__":
    render_views()

# 🧱 3D Brick Structure Builder with Openings & Rendering

This project builds a **hollow cuboid brick structure** (≤ 10,000 bricks, 200 mm walls),  
optionally carves **doors and windows** from a CSV or natural-language prompt,  
and renders **top and side orthographic views**.

---

## 📁 Project Overview

### ✨ Key Capabilities
✅ Builds the **largest possible hollow cuboid** within a brick limit  
✅ Carves **doors/windows** based on geometric CSV input  
✅ Generates **openings.csv** automatically from **natural-language prompts** using **Google Gemini**  
✅ Produces **placement.csv** for brick positions and orientations  
✅ Renders **top and side orthographic views** as high-quality PNGs  
✅ Fully **CLI-based** and **modular** — every stage can be called separately or as one pipeline  

---

## 🧩 File Structure

```bash
project/
│
├── .env                     # Stores your Google Gemini API key
│
├── prompt_to_openings.py    # Converts natural language → openings.csv using Gemini API
├── solve.py                 # Builds structure, applies openings, and triggers rendering
├── render.py                # Renders top and side orthographic views from placement.csv
│
├── openings.csv             # Defines wall openings (auto-generated or manually edited)
├── placement.csv            # Contains each brick’s position, orientation, and visibility
│
├── top_view.png             # Rendered top view (X–Y)
└── side_view.png            # Rendered side view (X–Z)
```

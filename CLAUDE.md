# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python-based image compositor that creates visually appealing composite layouts from product images. The tool automatically analyzes product images and selects appropriate layouts (fan, stack, or grid) based on image aspect ratios.

## Development Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run the compositor (processes all .png files in directory except composite_output.png)
python run.py

# Test specific images
python -c "from product_compositor import create_composite_image; create_composite_image(['product_1.png', 'product_2.png'], 'test_output.png')"
```

## Architecture

### Core Modules

**product_compositor.py** - Main compositor library containing:
- `analyze_images()`: Classifies images as tall/wide/standard based on aspect ratios
- `create_composite_image()`: Orchestrates layout selection and composite generation
- Layout implementations: `layout_fan()`, `layout_stack()`, `layout_grid()`

**run.py** - Entry point script that:
- Discovers all .png files in current directory
- Filters out the output file to avoid reprocessing
- Validates image count (2-10 images required)
- Invokes the compositor

### Layout Selection Logic

The compositor automatically chooses layouts based on image analysis:

1. **Fan Layout** (≥60% tall images): Images rotated and fanned out from a bottom anchor point
   - Uses complex rotation mathematics with pivot point calculations (product_compositor.py:95-286)
   - Images overlap with center images in foreground
   - Applies horizontal spread for natural fan effect

2. **Stack Layout** (≥60% wide images): Images stacked with peek-through effect
   - Back-to-front rendering order
   - Configurable x_peek (60px) and y_peek (40px) offsets
   - All images scaled to consistent width (700px)

3. **Grid Layout** (mixed/standard): Adaptive grid based on image count
   - 2 images: 2x1 grid
   - 3-4 images: 2x2 grid
   - 5-6 images: 3x2 grid
   - 7-9 images: 3x3 grid
   - 10 images: 4x3 grid (with empty cells)

### Key Configuration

Located at top of product_compositor.py:
- `CANVAS_SIZE`: (1000, 1000) - Output image dimensions
- `TALL_THRESHOLD`: 1.2 - Aspect ratio threshold for tall classification
- `WIDE_THRESHOLD`: 0.8 - Aspect ratio threshold for wide classification

### Image Processing Details

- All images converted to RGBA for transparency support
- Uses `paste_with_alpha()` helper for proper alpha compositing
- Scaling uses LANCZOS resampling for quality
- Rotation uses BICUBIC resampling with expand=True for no clipping

### Fan Layout Mathematics

The fan layout (product_compositor.py:228-285) performs sophisticated rotation around the bottom-center pivot:
1. Calculates rotation around image center using transformation matrices
2. Accounts for PIL's expand=True coordinate shift
3. Maps original bottom-center point through rotation to new coordinates
4. Applies horizontal spread factor (0.5) for realistic fanning

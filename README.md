# Product Image Compositor

A powerful web application that automatically creates beautiful, professional composite layouts from product images. The tool intelligently analyzes your images and selects the best layout (fan, stack, or grid), then lets you fine-tune the result with an interactive editor.

![Version](https://img.shields.io/badge/version-2.0-blue)
![Python](https://img.shields.io/badge/python-3.7+-green)
![License](https://img.shields.io/badge/license-MIT-yellow)

---

## Features

### **Intelligent Auto-Layout**
- **Fan Layout**: Tall images fanned out from bottom-center with rotation
- **Stack Layout**: Wide images stacked with peek-through effect
- **Grid Layout**: Mixed or standard images arranged in adaptive grid
- **Mixed Layout**: Combines fan (tall) and stack (wide) for dramatic depth

### **Interactive Editor**
- Drag images to reposition
- Resize with corner handles
- Rotate with rotation handle
- Adjust layer order (bring forward/backward, to front/back)
- Real-time position, size, and rotation display
- Re-edit previously edited composites

### **Modern Web Interface**
- Drag & drop file upload
- Clipboard paste support (Ctrl/Cmd+V)
- Live image preview grid
- Session-based workflow
- Responsive design
- Professional beige/tan color scheme

---

## Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage Guide](#usage-guide)
  - [Uploading Images](#uploading-images)
  - [Creating Composites](#creating-composites)
  - [Editing Composites](#editing-composites)
  - [Downloading Results](#downloading-results)
- [Layout Types](#layout-types)
- [Technical Details](#technical-details)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)

---

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

### Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/image-productizer.git
   cd image-productizer
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

   This will install:
   - Flask (web framework)
   - Pillow (image processing)

3. **Verify installation:**
   ```bash
   python app.py
   ```

   You should see:
   ```
   * Running on http://127.0.0.1:5000
   ```

---

## Quick Start

1. **Start the application:**
   ```bash
   python app.py
   ```

2. **Open your browser:**
   Navigate to `http://localhost:5000`

3. **Upload images:**
   - Drag & drop 2-10 PNG images onto the upload area, OR
   - Click "Browse Files" to select images, OR
   - Copy an image and press Ctrl/Cmd+V to paste

4. **Create composite:**
   Click "Create Composite" when you have 2-10 images loaded

5. **Edit (optional):**
   Click "Edit Composite" to adjust the layout manually

6. **Download:**
   Click "Download Image" to save your composite as PNG

---

## Usage Guide

### Uploading Images

The application supports **three upload methods**:

#### 1. Drag & Drop
- Drag PNG files from your file explorer
- Drop them onto the upload area
- Visual feedback shows when dragging over the area
- Multiple files can be dropped at once

#### 2. File Browser
- Click "Browse Files" button
- Select one or multiple PNG files
- Hold Ctrl (Windows) or Cmd (Mac) for multiple selection

#### 3. Clipboard Paste
- Copy an image to clipboard (e.g., screenshot, image from browser)
- Click anywhere on the page
- Press Ctrl+V (Windows) or Cmd+V (Mac)
- Image will be added to your collection

#### Image Requirements
- **Format**: PNG only (RGBA transparency supported)
- **Quantity**: 2-10 images required
- **Size**: Maximum 16MB per file
- **Dimensions**: No restrictions, but typical product images work best

#### Managing Images
- **Preview**: All uploaded images appear in a grid
- **Remove**: Hover over any image and click the X button
- **Clear All**: Click "Clear All" to remove all images at once
- **Count Indicator**: Shows current count with validation:
  - Green: 2-10 images (valid)
  - Red: More than 10 images (invalid)
  - Gray: Less than 2 images (invalid)

---

### Creating Composites

Once you have 2-10 images uploaded, click **"Create Composite"**.

The application will:
1. Analyze each image's aspect ratio
2. Classify images as tall, wide, or standard
3. Choose the optimal layout based on image types
4. Generate a 1000×1000px composite
5. Display the result with options to edit or download

#### Automatic Layout Selection

The algorithm uses these rules:

| Image Composition | Layout Selected | Description |
|-------------------|----------------|-------------|
| ≥70% tall images | **Fan** | Images fanned from bottom-center with rotation |
| ≥70% wide images | **Stack** | Images stacked with peek-through effect |
| Mix of tall & wide (standard <50%) | **Mixed** | Tall images fanned in background, wide stacked in foreground |
| All other cases | **Grid** | Adaptive grid based on image count |

**Aspect Ratio Thresholds:**
- **Tall**: height/width > 1.2
- **Wide**: height/width < 0.8
- **Standard**: 0.8 ≤ height/width ≤ 1.2

---

### Editing Composites

After creating a composite, click **"Edit Composite"** to enter the interactive editor.

#### Editor Interface

```
┌─────────────────────────────────────────┐
│     Edit Your Composite                 │
├─────────────────────────────────────────┤
│  Instructions: Click to select...       │
├─────────────────────────────────────────┤
│                                         │
│         [Canvas Area]                   │
│         1000×1000px                     │
│                                         │
├─────────────────────────────────────────┤
│ [Bring Forward] [Send Backward] [...]  │
│ Position: (x, y) | Size: W×H | Rot: °  │
├─────────────────────────────────────────┤
│      [Done Editing]  [Cancel]           │
└─────────────────────────────────────────┘
```

#### Editing Operations

**Select an Image:**
- Click any image on the canvas
- Selected image shows blue bounding box with handles
- Info panel updates with current properties

**Move an Image:**
- Click and drag the image
- Position updates in real-time
- Snap to pixel precision

**Resize an Image:**
- Click and drag corner handles
- Maintains aspect ratio by default
- Hold Shift to resize freely (aspect ratio not maintained)
- Shows new dimensions in info panel

**Rotate an Image:**
- Click and drag the rotation handle (top-center)
- Rotates around the image's origin point
- Rotation angle shows in info panel
- Fan layout images maintain bottom-center anchor

**Change Layer Order:**
- **Bring Forward**: Move selected image one layer up
- **Send Backward**: Move selected image one layer down
- **Bring to Front**: Move selected image to top layer
- **Send to Back**: Move selected image to bottom layer

#### Info Panel

Displays real-time information about the selected image:
- **Position**: (x, y) coordinates of origin point
- **Size**: Width × Height (pre-rotation dimensions)
- **Rotation**: Angle in degrees

#### Finishing Editing

**Done Editing:**
- Click "Done Editing" to apply changes
- Composite is re-rendered with your adjustments
- Returns to result view with updated image
- Can click "Edit Composite" again to continue editing

**Cancel:**
- Click "Cancel" to discard changes
- Returns to result view with original composite
- No changes are saved

#### Re-Editing

After editing a composite:
- Clicking "Edit Composite" again loads your edited version
- Not the original auto-generated composite
- Can make additional adjustments
- Each edit updates the composite progressively

---

### Downloading Results

Click **"Download Image"** to save your composite.

- **Format**: PNG with transparency
- **Filename**: `composite_output.png`
- **Size**: 1000×1000px
- **Quality**: High-quality with LANCZOS resampling
- **Location**: Downloads to your browser's default download folder

---

## Layout Types

### Fan Layout

**Trigger**: ≥70% tall images (aspect ratio > 1.2)

**Characteristics:**
- Images rotated and fanned from bottom-center anchor
- Dynamic angles based on image count:
  - 2 images: ±15°
  - 3 images: -25°, 0°, +25°
  - 4+ images: 60° total spread
- Dynamic horizontal spread (wider with more images)
- Center images rendered last (appear in foreground)
- Scaled to 60-75% of canvas height

**Example Use Case**: Tall product shots, phone cases, bottles

---

### Stack Layout

**Trigger**: ≥70% wide images (aspect ratio < 0.8)

**Characteristics:**
- Images stacked with peek-through effect
- Back-to-front rendering
- X-peek: 60px, Y-peek: 40px
- All images scaled to consistent width (500-700px)
- Centered horizontally and vertically
- No rotation

**Example Use Case**: Laptop images, wide product photos, packaging

---

### Grid Layout

**Trigger**: Mixed/standard images (doesn't meet fan or stack criteria)

**Characteristics:**
- Adaptive grid based on count:
  - 2 images: 2×1 grid
  - 3-4 images: 2×2 grid
  - 5-6 images: 3×2 grid
  - 7-9 images: 3×3 grid
  - 10 images: 4×3 grid
- Images centered in cells
- 20px padding within each cell
- Maintains aspect ratios
- No rotation

**Example Use Case**: Product catalogs, variety shots, mixed products

---

### Mixed Layout

**Trigger**: Mix of tall AND wide images (standard <50%)

**Characteristics:**
- **Background**: Tall images fanned from bottom (60% canvas height)
- **Foreground**: Wide images stacked in center (55% canvas width)
- Both groups share bottom baseline anchor
- Creates dramatic depth effect
- Tall images use center/bottom origin
- Wide images use left/top origin

**Example Use Case**: Product collections with varied dimensions

---

## Technical Details

### Architecture

```
┌─────────────────────────────────────────┐
│         Flask Web Server (app.py)       │
│  Routes: /, /upload, /composite, etc.   │
└─────────────┬───────────────────────────┘
              │
              ↓
┌─────────────────────────────────────────┐
│  Compositor Engine (product_compositor) │
│  - Layout algorithms                    │
│  - Image processing                     │
│  - Metadata generation                  │
└─────────────┬───────────────────────────┘
              │
              ↓
┌─────────────────────────────────────────┐
│     PIL/Pillow Image Library            │
│  - Resize, rotate, composite            │
│  - Alpha compositing                    │
└─────────────────────────────────────────┘
```

### Session Management

- **UUID-based sessions**: Each browser session gets unique ID
- **File storage**: Uploads in `uploads/`, outputs in `outputs/`
- **Metadata tracking**: Stores positioning data for re-editing
- **Auto-cleanup**: Files tied to session lifecycle

### Image Processing Pipeline

1. **Upload**: Save to `uploads/` directory
2. **Analyze**: Calculate aspect ratios, classify images
3. **Layout Selection**: Choose fan/stack/grid/mixed based on composition
4. **Transform**: Resize, rotate images according to layout
5. **Composite**: Paste images onto canvas with alpha blending
6. **Metadata**: Generate positioning data (if editing enabled)
7. **Save**: Write composite to `outputs/` directory

### Editor Technology Stack

- **Fabric.js**: Canvas manipulation library
  - Version: 5.3.0
  - Features: Drag, resize, rotate, layer management
  - Size: ~200KB
- **Origin Points**: Center/bottom for rotated, left/top for non-rotated
- **Coordinate Transform**: Handles rotation with proper math matrices
- **Real-time Updates**: Event-driven UI updates

---

## Configuration

### Canvas Size

Default: 1000×1000px

To change, edit `product_compositor.py`:
```python
CANVAS_SIZE = (1000, 1000)  # Change to desired size
```

### Aspect Ratio Thresholds

Default: Tall > 1.2, Wide < 0.8

To change, edit `product_compositor.py`:
```python
TALL_THRESHOLD = 1.2  # Images taller than this are "tall"
WIDE_THRESHOLD = 0.8  # Images wider than this are "wide"
```

### Scaling Targets

Fan layout height scaling:
```python
# In layout_fan():
if num_images <= 3:
    target_height = min(max_safe_height, 700)
elif num_images <= 5:
    target_height = min(max_safe_height, 600)
else:
    target_height = min(max_safe_height, 500)
```

Stack layout width scaling:
```python
# In layout_stack():
if num_images <= 3:
    target_width = min(max_safe_width, 700)
elif num_images <= 5:
    target_width = min(max_safe_width, 600)
else:
    target_width = min(max_safe_width, 500)
```

### Spacing

Stack peek offsets:
```python
x_peek = 60  # Horizontal offset
y_peek = 40  # Vertical offset
```

Fan spread factor:
```python
base_spread = 0.8
spread_increment = 0.4  # Per additional image
```

---

## Troubleshooting

### Common Issues

#### "No module named 'flask'"
**Solution**: Install dependencies
```bash
pip install -r requirements.txt
```

#### "Maximum 10 images allowed"
**Cause**: More than 10 images uploaded
**Solution**: Remove some images using the X button or "Clear All"

#### "Please provide 2-10 images"
**Cause**: Less than 2 images uploaded
**Solution**: Upload at least 2 images

#### Images appear stretched in preview
**Cause**: CSS object-fit setting
**Note**: This is just preview display; final composite maintains aspect ratios

#### Composite doesn't match expected layout
**Cause**: Image aspect ratios don't meet layout thresholds
**Solution**: Check aspect ratios - must have ≥70% tall or wide for fan/stack

#### Editor shows rotated images incorrectly
**Cause**: Origin point mismatch (fixed in v2.0)
**Solution**: Ensure using latest version with proper origin point handling

#### Edited composite has spacing issues
**Cause**: Dimension extraction issue (fixed in v2.0)
**Solution**: Ensure using `obj.width * obj.scaleX`, not `getScaledWidth()`

---

## Browser Compatibility

Tested and working on:
- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

**Note**: Internet Explorer is not supported (requires modern JavaScript features)

---

## Performance

- **Upload**: Instant (local processing)
- **Composite Generation**: 1-2 seconds for 10 images
- **Editor Loading**: <1 second
- **Edit Rendering**: 1-2 seconds for 10 images
- **Memory**: ~50MB typical usage
- **Max File Size**: 16MB per image

---

## File Structure

```
image-productizer/
├── app.py                      # Flask web server
├── product_compositor.py       # Compositor engine
├── run.py                      # CLI entry point (legacy)
├── requirements.txt            # Python dependencies
├── CLAUDE.md                   # AI assistant documentation
├── SESSION_SUMMARY.md          # Development history
├── README.md                   # This file
├── templates/
│   └── index.html             # Web UI (HTML/CSS/JS)
├── uploads/                    # Temporary uploaded images (auto-created)
├── outputs/                    # Generated composites (auto-created)
└── imgs/                       # Test images (optional)
```

---

## API Endpoints

For developers integrating with the backend:

### `GET /`
Returns the web UI (index.html)

### `POST /upload`
Upload images (multipart/form-data or base64)

**Parameters:**
- `images`: File array (multipart)
- `image_data`: Base64 string (paste)
- `session_id`: UUID (optional, creates new if missing)

**Returns:**
```json
{
  "session_id": "uuid-string",
  "images": [{"id": "filename", "url": "/preview/filename"}],
  "total_count": 3
}
```

### `POST /composite`
Generate composite from uploaded images

**Parameters:**
```json
{
  "session_id": "uuid-string"
}
```

**Returns:**
```json
{
  "success": true,
  "image_url": "/output/composite_uuid.png",
  "download_url": "/download/composite_uuid.png"
}
```

### `POST /get-editor-data`
Get metadata for editor

**Parameters:**
```json
{
  "session_id": "uuid-string"
}
```

**Returns:**
```json
{
  "success": true,
  "composite_url": "/output/composite_uuid.png",
  "images": [
    {
      "original_path": "uploads/uuid.png",
      "preview_url": "/preview/uuid.png",
      "x": 500,
      "y": 920,
      "width": 400,
      "height": 600,
      "rotation": -15,
      "z_index": 0,
      "origin_x": "center",
      "origin_y": "bottom"
    }
  ],
  "canvas_size": [1000, 1000]
}
```

### `POST /save-edited-composite`
Render edited composite

**Parameters:**
```json
{
  "session_id": "uuid-string",
  "transformations": [
    {
      "image_id": "uploads/uuid.png",
      "x": 520,
      "y": 900,
      "width": 420,
      "height": 630,
      "rotation": -10,
      "z_index": 1,
      "origin_x": "center",
      "origin_y": "bottom"
    }
  ]
}
```

**Returns:**
```json
{
  "success": true,
  "image_url": "/output/composite_uuid_edited.png",
  "download_url": "/download/composite_uuid_edited.png"
}
```

### `POST /remove`
Remove an image from session

**Parameters:**
```json
{
  "session_id": "uuid-string",
  "image_id": "filename.png"
}
```

### `POST /clear`
Clear all images from session

**Parameters:**
```json
{
  "session_id": "uuid-string"
}
```

---

## Development

### Running Tests

Currently manual testing. Automated tests coming soon.

**Test checklist:**
- [ ] Upload via drag & drop
- [ ] Upload via file browser
- [ ] Upload via paste
- [ ] Remove individual images
- [ ] Clear all images
- [ ] Create fan layout (3 tall images)
- [ ] Create stack layout (3 wide images)
- [ ] Create grid layout (6 mixed images)
- [ ] Create mixed layout (2 tall + 2 wide)
- [ ] Edit composite (move, resize, rotate)
- [ ] Change layer order
- [ ] Re-edit edited composite
- [ ] Download composite

### Code Style

- **Python**: PEP 8 style guidelines
- **JavaScript**: ES6+ features, camelCase
- **HTML/CSS**: Semantic HTML5, BEM-like class naming

### Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

---

## License

MIT License - See LICENSE file for details

---

## Credits

- **Image Processing**: Pillow (PIL Fork)
- **Web Framework**: Flask
- **Canvas Editor**: Fabric.js
- **Development**: Claude Code AI assistance

---

## Changelog

### Version 2.0 (2025-11-14)
- Added interactive composite editor with Fabric.js
- Drag, resize, rotate, and layer management
- Metadata system for precise image positioning
- Origin point handling for correct rotation
- Re-editing support loads edited version
- Fixed coordinate system for proper rotation math
- Comprehensive documentation

### Version 1.0 (2025-11-12)
- Initial release
- Flask web application with drag & drop upload
- Automatic layout selection (fan, stack, grid, mixed)
- Smart scaling and positioning algorithms
- Session management
- Professional beige/tan UI

---

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check SESSION_SUMMARY.md for detailed implementation notes
- Review CLAUDE.md for development guidance


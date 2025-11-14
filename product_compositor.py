import os
from PIL import Image, ImageDraw
import math

# --- Configuration ---
CANVAS_SIZE = (1000, 1000)
TALL_THRESHOLD = 1.2  # aspect ratio (height / width)
WIDE_THRESHOLD = 0.8  # aspect ratio (height / width)

def analyze_images(image_paths):
    """
    Opens images and classifies them as 'tall', 'wide', or 'standard'.
    Returns a list of tuples: (Image, 'type', aspect_ratio)
    """
    classified_images = []
    for path in image_paths:
        if not os.path.exists(path):
            print(f"Warning: Image file not found {path}. Skipping.")
            continue
            
        try:
            img = Image.open(path).convert("RGBA")
            width, height = img.size
            if width == 0 or height == 0:
                print(f"Warning: Image {path} has zero dimension. Skipping.")
                continue

            aspect_ratio = height / width
            
            if aspect_ratio > TALL_THRESHOLD:
                img_type = 'tall'
            elif aspect_ratio < WIDE_THRESHOLD:
                img_type = 'wide'
            else:
                img_type = 'standard'
                
            classified_images.append((img, img_type, aspect_ratio))
        except Exception as e:
            print(f"Error opening or analyzing {path}: {e}")
            
    return classified_images

def paste_with_alpha(canvas, img, x, y):
    """
    Pastes an image (with transparency) onto a canvas.
    """
    # Ensure x, y are integers
    x, y = int(round(x)), int(round(y))
    canvas.paste(img, (x, y), img)

def create_composite_image(image_paths, output_path="composite_output.png", return_metadata=False):
    """
    Main function to create the composite image.
    If return_metadata=True, returns a dict with image positioning data.
    """
    if not (2 <= len(image_paths) <= 10):
        print(f"Error: Must provide 2 to 10 images. You provided {len(image_paths)}.")
        return None if return_metadata else None

    images_data = analyze_images(image_paths)
    if not images_data:
        print("Error: No valid images to process.")
        return None if return_metadata else None

    # Create a new blank (transparent) canvas
    canvas = Image.new('RGBA', CANVAS_SIZE, (0, 0, 0, 0))

    # --- Layout Logic ---
    counts = {'tall': 0, 'wide': 0, 'standard': 0}
    for _, img_type, _ in images_data:
        counts[img_type] += 1

    total_images = len(images_data)

    # Calculate percentages
    tall_pct = counts['tall'] / total_images
    wide_pct = counts['wide'] / total_images
    standard_pct = counts['standard'] / total_images

    # Store metadata if requested
    metadata = []

    # Rule 1: Predominantly Tall images -> Fan layout
    if tall_pct >= 0.7:
        print("Applying 'Fan' layout for tall images.")
        if return_metadata:
            metadata = layout_fan(canvas, images_data, image_paths, return_metadata=True)
        else:
            layout_fan(canvas, images_data)

    # Rule 2: Predominantly Wide images -> Stack layout
    elif wide_pct >= 0.7:
        print("Applying 'Stack' layout for wide images.")
        if return_metadata:
            metadata = layout_stack(canvas, images_data, image_paths, return_metadata=True)
        else:
            layout_stack(canvas, images_data)

    # Rule 3: Mix of Tall and Wide (not mostly standard) -> Mixed layout
    elif tall_pct > 0 and wide_pct > 0 and standard_pct < 0.5:
        print("Applying 'Mixed' layout for combination of tall and wide images.")
        if return_metadata:
            metadata = layout_mixed(canvas, images_data, image_paths, return_metadata=True)
        else:
            layout_mixed(canvas, images_data)

    # Rule 4: Mixed or Standard -> Grid layout
    else:
        print("Applying 'Grid' layout for mixed/standard images.")
        if return_metadata:
            metadata = layout_grid(canvas, images_data, image_paths, return_metadata=True)
        else:
            layout_grid(canvas, images_data)

    # Save the final image
    canvas.save(output_path)
    print(f"Successfully created composite image at {output_path}")

    if return_metadata:
        return {
            'images': metadata,
            'canvas_size': CANVAS_SIZE
        }
    return None

# --- Layout Implementations ---

def layout_fan(canvas, images_data, image_paths=None, return_metadata=False):
    """
    Fans out images, anchoring them at the bottom center.
    If return_metadata=True, returns list of image position/transform data.
    """
    num_images = len(images_data)
    metadata = [] if return_metadata else None
    
    # Define angles
    if num_images == 2:
        angles = [-15, 15]
    elif num_images == 3:
        angles = [-25, 0, 25]
    elif num_images == 4:
        angles = [-30, -10, 10, 30]
    else: # 5 or more
        base_angle_range = 70 # Total angular spread
        angles = [a for a in range(-base_angle_range // 2, base_angle_range // 2 + 1, int(base_angle_range / (num_images - 1)))]
        # Adjust if the step creates too many or too few angles
        if len(angles) < num_images:
            while len(angles) < num_images:
                angles.insert(0, angles[0] - (angles[1] - angles[0]))
        elif len(angles) > num_images:
            angles = angles[ (len(angles) - num_images) // 2 : (len(angles) - num_images) // 2 + num_images ]


    # Scale images to a consistent height, accounting for canvas size and number of images
    # For fan layout, images should fit within the canvas with room for rotation and spread
    max_safe_height = int(CANVAS_SIZE[1] * 0.75)  # Leave 25% margin for rotation

    # Adjust for number of images (more images = smaller size to fit)
    if num_images <= 3:
        target_height = min(max_safe_height, 700)
    elif num_images <= 5:
        target_height = min(max_safe_height, 600)
    else:
        target_height = min(max_safe_height, 500)

    max_scaled_width = 0
    scaled_images_data = [] # Store (scaled_img, original_width, original_height)
    for img, img_type, aspect_ratio in images_data:
        img_ratio = img.width / img.height
        new_width = int(target_height * img_ratio)

        # Ensure width doesn't exceed canvas width
        max_safe_width = int(CANVAS_SIZE[0] * 0.4)  # Max 40% of canvas width per image
        if new_width > max_safe_width:
            new_width = max_safe_width
            target_height = int(new_width / img_ratio)

        scaled_img = img.resize((new_width, target_height), Image.Resampling.LANCZOS)
        scaled_images_data.append((scaled_img, img.width, img.height))
        if new_width > max_scaled_width:
            max_scaled_width = new_width

    # Anchor point (bottom center of the "fan")
    # This is the point where all images will pivot from their bottom center
    anchor_x = CANVAS_SIZE[0] / 2
    anchor_y = CANVAS_SIZE[1] - 100 # A bit from the bottom

    # Prepare for drawing order: center image last (in foreground)
    # This ensures images overlap correctly (closer to center are on top)
    sorted_indices = sorted(range(num_images), key=lambda k: abs(angles[k]), reverse=True)

    # Paste images
    for z_idx, i in enumerate(sorted_indices):
        scaled_img, orig_w, orig_h = scaled_images_data[i]
        angle = angles[i]
        
        # Rotate around the bottom center of the *scaled* image
        # 1. Create a larger canvas for rotation
        rot_canvas = Image.new('RGBA', (scaled_img.width * 2, scaled_img.height * 2), (0,0,0,0))
        # 2. Paste the image at an offset so its bottom center aligns with the rot_canvas center
        rot_offset_x = (rot_canvas.width - scaled_img.width) / 2
        rot_offset_y = rot_canvas.height - scaled_img.height # Align bottom
        rot_canvas.paste(scaled_img, (int(rot_offset_x), int(rot_offset_y)), scaled_img)
        
        # 3. Rotate the rot_canvas
        rotated_rot_canvas = rot_canvas.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
        
        # Now we need to find where the *original* bottom center of the scaled_img
        # landed on the rotated_rot_canvas, and use that to position on the main canvas.
        
        # Calculate where the pivot point (bottom center of scaled_img) is relative to the
        # top-left of the rotated_rot_canvas
        
        # Original pivot in rot_canvas coordinates
        pivot_in_rot_canvas_x = rot_offset_x + scaled_img.width / 2
        pivot_in_rot_canvas_y = rot_offset_y + scaled_img.height # Bottom edge

        # Find this point on the rotated_rot_canvas
        # This requires matrix math, but we can approximate for small rotations or use PIL's internals.
        # A simpler approach: Calculate the new bounding box of the rotated image.
        # The rotation transforms the corners. We need to find the bottom-center of the *visible product*.
        
        # Let's adjust the positioning after rotation
        # The key is to find the lowest point of the rotated image and align it with anchor_y
        
        # A more robust way: use expand=False first to get the rotation without expanding,
        # then expand and calculate offsets. Or calculate the original bottom center after expansion.
        
        # Let's simplify and make sure the *entire rotated image* is positioned correctly.
        # The pivot point is anchor_x, anchor_y on the main canvas.
        # The rotated_rot_canvas has its own top-left.
        # We want the 'pivot_in_rot_canvas' to map to 'anchor_x, anchor_y'

        # Calculate the top-left corner of where rotated_rot_canvas should be on the main canvas
        paste_x = anchor_x - rotated_rot_canvas.width / 2 # Center horizontally roughly
        
        # For vertical: find the bottom-most pixel of the rotated image
        # This is more complex than just its height after expansion.
        
        # Let's re-think the positioning to align the *bottom* of the *product*
        # The `expand=True` makes the image bigger to fit the rotated content.
        # The origin (0,0) of this new image will be different.
        
        # A simple method that often works for fan:
        # Scale and then rotate around its center, but adjust paste position.
        
        rotated_img = scaled_img.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
        
        # Position so that the bottom-center of the *original* bounding box
        # is at (anchor_x, anchor_y)
        
        # The bounding box of the original (unrotated) image *within* the expanded rotated_img
        # would be around the center of the rotated_img.
        
        # Let's consider the bounding box of the *rotated* object itself, not the expanded canvas.
        # This is hard to get directly from PIL without a mask.
        
        # Simplified:
        # Calculate the offset for each image to fan out horizontally
        # and adjust the vertical position to keep bottoms aligned.
        
        # To make it fan from the bottom, we need to calculate the actual bottom
        # coordinates of the rotated image.
        
        # The bottom-most point of the rotated image:
        # Assuming rotation around the center, the bottom of the *rotated bounding box*
        # will be lower/higher depending on the angle.
        
        # Let's use the bounding box logic.
        # For small angles, the height of the product doesn't change much.
        
        # If the image is rotated, its corners move. The bottom-center of the *original* image
        # needs to be the anchor.
        
        # Option 1: Rotate, then calculate new bounding box and position
        
        # The `paste_x` and `paste_y` need to refer to the top-left of the `rotated_img`.
        # The `anchor_x`, `anchor_y` is where the bottom-center of the `scaled_img` should land.

        # Let's define the original bottom center in `scaled_img` coordinates
        orig_bottom_center_x = scaled_img.width / 2
        orig_bottom_center_y = scaled_img.height

        # Calculate the top-left of the rotated image on the canvas.
        # This requires understanding how PIL's `rotate(expand=True)` affects origin.
        # It expands the canvas so that the entire rotated image fits, and the original
        # center of the image *before rotation* becomes the center of the new expanded canvas.

        # So, the center of `scaled_img` is (scaled_img.width/2, scaled_img.height/2).
        # This point will be at (rotated_img.width/2, rotated_img.height/2) in `rotated_img`'s coordinates.

        # To find the `orig_bottom_center_x, orig_bottom_center_y` on the `rotated_img`
        # we need to rotate these points around `(scaled_img.width/2, scaled_img.height/2)`
        
        cx, cy = scaled_img.width / 2, scaled_img.height / 2
        
        # Translate point so center is origin
        p_x = orig_bottom_center_x - cx
        p_y = orig_bottom_center_y - cy

        # Rotate point (angle in radians)
        angle_rad = math.radians(-angle) # PIL rotates counter-clockwise for positive angles
        rot_p_x = p_x * math.cos(angle_rad) - p_y * math.sin(angle_rad)
        rot_p_y = p_x * math.sin(angle_rad) + p_y * math.cos(angle_rad)

        # Translate back
        rot_p_x += cx
        rot_p_y += cy

        # Now `(rot_p_x, rot_p_y)` is the bottom-center of the *original* scaled_img
        # within the *original bounding box coordinates* if it were on a rotated canvas.
        
        # When `expand=True`, the origin of `rotated_img` shifts.
        # The amount it shifts is:
        shift_x = (rotated_img.width - scaled_img.width) / 2
        shift_y = (rotated_img.height - scaled_img.height) / 2
        
        # So, the actual bottom-center in `rotated_img` coordinates is:
        final_rot_bottom_center_x = rot_p_x + shift_x
        final_rot_bottom_center_y = rot_p_y + shift_y

        # Now, position the `rotated_img` so its `(final_rot_bottom_center_x, final_rot_bottom_center_y)`
        # aligns with the `(anchor_x, anchor_y)` on the main canvas.
        
        paste_x = anchor_x - final_rot_bottom_center_x
        paste_y = anchor_y - final_rot_bottom_center_y

        # Horizontal spread - scale based on number of images for wider fan effect
        # More images = wider spread to create a more pronounced fan
        # Calculate horizontal offset based on angle and image count
        # This creates the "fanning out" effect at the bottom base
        base_spread = 0.8
        spread_increment = 0.4
        spread_factor = base_spread + (num_images - 2) * spread_increment
        horizontal_offset = angle * spread_factor
        paste_x += horizontal_offset

        paste_with_alpha(canvas, rotated_img, paste_x, paste_y)

        # Collect metadata if requested
        if return_metadata and image_paths:
            # For fan layout, anchor is at bottom-center with horizontal offset
            # Store the actual anchor point used for positioning
            anchor_x_with_offset = anchor_x + horizontal_offset

            metadata.append({
                'original_path': image_paths[i],
                'x': int(anchor_x_with_offset),
                'y': int(anchor_y),
                'width': scaled_img.width,  # Pre-rotation width
                'height': scaled_img.height,  # Pre-rotation height
                'rotation': angle,
                'z_index': z_idx,
                'origin_x': 'center',
                'origin_y': 'bottom'  # Fan layout uses bottom-center anchor
            })

    if return_metadata:
        return metadata


def layout_stack(canvas, images_data, image_paths=None, return_metadata=False):
    """
    Stacks wide images, peeking out from behind.
    Pastes from back to front.
    If return_metadata=True, returns list of image position/transform data.
    """
    num_images = len(images_data)
    metadata = [] if return_metadata else None

    # Scale images to a consistent width, accounting for canvas size
    max_safe_width = int(CANVAS_SIZE[0] * 0.75)  # Max 75% of canvas width

    # Adjust for number of images
    if num_images <= 3:
        target_width = min(max_safe_width, 700)
    elif num_images <= 5:
        target_width = min(max_safe_width, 600)
    else:
        target_width = min(max_safe_width, 500)

    scaled_images = []
    max_height = 0

    for img, _, _ in images_data:
        img_ratio = img.height / img.width
        new_height = int(target_width * img_ratio)

        # Ensure height doesn't make the stack too tall
        # Account for stacking with peek effect
        y_peek = 40
        estimated_stack_height = new_height + (num_images - 1) * y_peek
        max_safe_height = int(CANVAS_SIZE[1] * 0.85)

        if estimated_stack_height > max_safe_height:
            # Scale down to fit
            new_height = (max_safe_height - (num_images - 1) * y_peek)
            target_width = int(new_height / img_ratio)

        scaled_img = img.resize((target_width, new_height), Image.Resampling.LANCZOS)
        scaled_images.append(scaled_img)
        max_height = max(max_height, new_height)

    # Define offsets
    x_peek = 60
    y_peek = 40

    # Calculate starting position for the *backmost* image
    # to center the whole stack
    # Use the widest image for width calculation
    max_width = max(img.width for img in scaled_images)
    total_stack_width = max_width + (num_images - 1) * x_peek
    total_stack_height = scaled_images[0].height + (num_images - 1) * y_peek

    start_x = (CANVAS_SIZE[0] - total_stack_width) / 2
    start_y = (CANVAS_SIZE[1] - total_stack_height) / 2

    # Paste images from back (index 0) to front (index -1)
    for i, img in enumerate(scaled_images):
        pos_x = start_x + i * x_peek
        pos_y = start_y + i * y_peek
        paste_with_alpha(canvas, img, pos_x, pos_y)

        # Collect metadata if requested
        if return_metadata and image_paths:
            metadata.append({
                'original_path': image_paths[i],
                'x': int(pos_x),
                'y': int(pos_y),
                'width': img.width,
                'height': img.height,
                'rotation': 0,
                'z_index': i,
                'origin_x': 'left',
                'origin_y': 'top'  # Stack layout uses top-left positioning
            })

    if return_metadata:
        return metadata

def layout_mixed(canvas, images_data, image_paths=None, return_metadata=False):
    """
    Handles mixed tall and wide images with layered composition.
    Tall images are fanned in the background, wide images stacked in the foreground.
    If return_metadata=True, returns list of image position/transform data.
    """
    metadata = [] if return_metadata else None

    # Separate images by type, keeping track of original indices
    tall_images = []
    tall_indices = []
    wide_images = []
    wide_indices = []
    standard_images = []
    standard_indices = []

    for idx, (img, t, ar) in enumerate(images_data):
        if t == 'tall':
            tall_images.append((img, t, ar))
            tall_indices.append(idx)
        elif t == 'wide':
            wide_images.append((img, t, ar))
            wide_indices.append(idx)
        else:
            standard_images.append((img, t, ar))
            standard_indices.append(idx)

    # Add standard images to the smaller group to balance
    if len(tall_images) <= len(wide_images):
        tall_images.extend(standard_images)
        tall_indices.extend(standard_indices)
    else:
        wide_images.extend(standard_images)
        wide_indices.extend(standard_indices)

    if len(tall_images) > 0 and len(wide_images) > 0:
        # Step 1: Render tall images as FAN in BACKGROUND
        num_tall = len(tall_images)

        # Calculate fan angles for tall images
        if num_tall == 1:
            angles = [0]
        elif num_tall == 2:
            angles = [-15, 15]
        elif num_tall == 3:
            angles = [-25, 0, 25]
        else:
            base_angle_range = 60
            angles = [a for a in range(-base_angle_range // 2, base_angle_range // 2 + 1, int(base_angle_range / (num_tall - 1)))]
            if len(angles) < num_tall:
                while len(angles) < num_tall:
                    angles.insert(0, angles[0] - (angles[1] - angles[0]))
            elif len(angles) > num_tall:
                angles = angles[(len(angles) - num_tall) // 2 : (len(angles) - num_tall) // 2 + num_tall]

        # Scale tall images for background fan (slightly smaller to not overwhelm)
        target_height = min(int(CANVAS_SIZE[1] * 0.6), 550)

        scaled_tall = []
        for img, _, _ in tall_images:
            img_ratio = img.width / img.height
            new_width = int(target_height * img_ratio)
            max_safe_width = int(CANVAS_SIZE[0] * 0.35)
            if new_width > max_safe_width:
                new_width = max_safe_width
                target_height_adj = int(new_width / img_ratio)
            else:
                target_height_adj = target_height
            scaled_img = img.resize((new_width, target_height_adj), Image.Resampling.LANCZOS)
            scaled_tall.append(scaled_img)

        # Position for fan anchor (bottom center, slightly lower)
        anchor_x = CANVAS_SIZE[0] / 2
        anchor_y = CANVAS_SIZE[1] - 80

        # Paste tall images in fan formation (back to front from edges)
        sorted_indices_local = sorted(range(num_tall), key=lambda k: abs(angles[k]), reverse=True)

        for z_idx, i in enumerate(sorted_indices_local):
            scaled_img = scaled_tall[i]
            angle = angles[i]

            # Rotate the image
            rotated_img = scaled_img.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)

            # Calculate bottom-center position after rotation
            cx, cy = scaled_img.width / 2, scaled_img.height / 2
            orig_bottom_center_x = scaled_img.width / 2
            orig_bottom_center_y = scaled_img.height

            p_x = orig_bottom_center_x - cx
            p_y = orig_bottom_center_y - cy

            angle_rad = math.radians(-angle)
            rot_p_x = p_x * math.cos(angle_rad) - p_y * math.sin(angle_rad)
            rot_p_y = p_x * math.sin(angle_rad) + p_y * math.cos(angle_rad)

            rot_p_x += cx
            rot_p_y += cy

            shift_x = (rotated_img.width - scaled_img.width) / 2
            shift_y = (rotated_img.height - scaled_img.height) / 2

            final_rot_bottom_center_x = rot_p_x + shift_x
            final_rot_bottom_center_y = rot_p_y + shift_y

            paste_x = anchor_x - final_rot_bottom_center_x
            paste_y = anchor_y - final_rot_bottom_center_y

            # Add horizontal spread - scale based on number of tall images for wider fan effect
            base_spread = 0.8
            spread_increment = 0.4
            spread_factor = base_spread + (num_tall - 2) * spread_increment
            horizontal_offset = angle * spread_factor
            paste_x += horizontal_offset

            paste_with_alpha(canvas, rotated_img, paste_x, paste_y)

            # Collect metadata if requested
            if return_metadata and image_paths:
                orig_idx = tall_indices[i]
                # For fan layout (tall images), anchor is at bottom-center with horizontal offset
                anchor_x_with_offset = anchor_x + horizontal_offset

                metadata.append({
                    'original_path': image_paths[orig_idx],
                    'x': int(anchor_x_with_offset),
                    'y': int(anchor_y),
                    'width': scaled_img.width,  # Pre-rotation width
                    'height': scaled_img.height,  # Pre-rotation height
                    'rotation': angle,
                    'z_index': z_idx,  # Background images get lower z-index
                    'origin_x': 'center',
                    'origin_y': 'bottom'  # Fan layout uses bottom-center anchor
                })

        # Step 2: Render wide images as STACK in FOREGROUND (center)
        num_wide = len(wide_images)

        # Scale wide images for foreground stack (more prominent)
        target_width = min(int(CANVAS_SIZE[0] * 0.55), 550)

        scaled_wide = []
        for img, _, _ in wide_images:
            img_ratio = img.height / img.width
            new_height = int(target_width * img_ratio)

            # Ensure stack doesn't get too tall
            y_peek = 40
            estimated_stack_height = new_height + (num_wide - 1) * y_peek
            max_safe_height = int(CANVAS_SIZE[1] * 0.5)

            if estimated_stack_height > max_safe_height:
                new_height = (max_safe_height - (num_wide - 1) * y_peek)
                target_width_adj = int(new_height / img_ratio)
            else:
                target_width_adj = target_width

            scaled_img = img.resize((target_width_adj, new_height), Image.Resampling.LANCZOS)
            scaled_wide.append(scaled_img)

        # Stack positioning (centered horizontally, bottom-aligned with fan)
        y_peek = 40
        x_peek = 50

        max_width = max(img.width for img in scaled_wide)
        total_stack_width = max_width + (num_wide - 1) * x_peek
        total_stack_height = scaled_wide[0].height + (num_wide - 1) * y_peek

        # Position stack horizontally centered
        start_x = (CANVAS_SIZE[0] - total_stack_width) / 2

        # Position stack so its bottom aligns with the fan anchor (bottom of tall images)
        # Bottom of stack = start_y + total_stack_height
        # We want bottom of stack = anchor_y
        start_y = anchor_y - total_stack_height

        # Ensure it doesn't go off top
        if start_y < 50:
            start_y = 50

        # Paste wide images from back to front
        for i, img in enumerate(scaled_wide):
            pos_x = start_x + i * x_peek
            pos_y = start_y + i * y_peek
            paste_with_alpha(canvas, img, pos_x, pos_y)

            # Collect metadata if requested (wide images are in foreground, higher z-index)
            if return_metadata and image_paths:
                orig_idx = wide_indices[i]
                metadata.append({
                    'original_path': image_paths[orig_idx],
                    'x': int(pos_x),
                    'y': int(pos_y),
                    'width': img.width,
                    'height': img.height,
                    'rotation': 0,
                    'z_index': num_tall + i,  # Foreground images get higher z-index
                    'origin_x': 'left',
                    'origin_y': 'top'  # Stack layout uses top-left positioning
                })

    elif len(tall_images) > 0:
        # Only tall images, use fan layout
        if return_metadata and image_paths:
            # Get paths for tall images only
            tall_paths = [image_paths[i] for i in tall_indices]
            metadata = layout_fan(canvas, tall_images, tall_paths, return_metadata=True)
        else:
            layout_fan(canvas, tall_images)
    else:
        # Only wide images, use stack layout
        if return_metadata and image_paths:
            # Get paths for wide images only
            wide_paths = [image_paths[i] for i in wide_indices]
            metadata = layout_stack(canvas, wide_images, wide_paths, return_metadata=True)
        else:
            layout_stack(canvas, wide_images)

    if return_metadata:
        return metadata

def layout_grid(canvas, images_data, image_paths=None, return_metadata=False):
    """
    Arranges images in a smart grid.
    If return_metadata=True, returns list of image position/transform data.
    """
    num_images = len(images_data)
    metadata = [] if return_metadata else None
    
    # Determine grid dimensions (cols, rows)
    if num_images <= 2:
        cols, rows = 2, 1
    elif num_images <= 4:
        cols, rows = 2, 2
    elif num_images <= 6:
        cols, rows = 3, 2
    elif num_images <= 9:
        cols, rows = 3, 3
    else: # 10
        cols, rows = 4, 3 # Will have 2 empty cells

    cell_width = CANVAS_SIZE[0] // cols
    cell_height = CANVAS_SIZE[1] // rows
    
    # Padding within cell
    padding = 20
    
    max_w = cell_width - 2 * padding
    max_h = cell_height - 2 * padding

    img_index = 0
    for r in range(rows):
        for c in range(cols):
            if img_index >= num_images:
                break
                
            img, _, _ = images_data[img_index]

            # Scale image to fit cell (make a copy to avoid modifying original)
            img_copy = img.copy()
            img_copy.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)

            # Calculate position to center image in cell
            cell_left = c * cell_width
            cell_top = r * cell_height

            paste_x = cell_left + (cell_width - img_copy.width) / 2
            paste_y = cell_top + (cell_height - img_copy.height) / 2

            paste_with_alpha(canvas, img_copy, paste_x, paste_y)

            # Collect metadata if requested
            if return_metadata and image_paths:
                metadata.append({
                    'original_path': image_paths[img_index],
                    'x': int(paste_x),
                    'y': int(paste_y),
                    'width': img_copy.width,
                    'height': img_copy.height,
                    'rotation': 0,
                    'z_index': img_index,
                    'origin_x': 'left',
                    'origin_y': 'top'  # Grid layout uses top-left positioning
                })

            img_index += 1
        if img_index >= num_images:
            break

    if return_metadata:
        return metadata

def create_custom_composite(image_paths, transformations, output_path, canvas_size=CANVAS_SIZE):
    """
    Create composite from explicit transformations (for manual editing).

    Args:
        image_paths: List of original image file paths
        transformations: List of dicts with {image_id, x, y, width, height, rotation, z_index}
        output_path: Where to save output PNG
        canvas_size: Tuple (width, height)
    """
    # Create blank canvas
    canvas = Image.new('RGBA', canvas_size, (255, 255, 255, 0))

    # Sort by z_index (back to front)
    sorted_transforms = sorted(transformations, key=lambda t: t.get('z_index', 0))

    for transform in sorted_transforms:
        # Find matching image by checking if the image_id (filename) is in the path
        img_path = None
        image_id = transform.get('image_id') or transform.get('original_path', '')

        # Extract just the filename from image_id if it's a full path
        if '/' in image_id or '\\' in image_id:
            image_id_filename = os.path.basename(image_id)
        else:
            image_id_filename = image_id

        for path in image_paths:
            if image_id_filename in path or os.path.basename(path) == image_id_filename:
                img_path = path
                break

        if not img_path or not os.path.exists(img_path):
            print(f"Warning: Could not find image {image_id}, skipping")
            continue

        img = Image.open(img_path).convert('RGBA')

        # Scale to target dimensions
        target_width = int(transform.get('width', img.width))
        target_height = int(transform.get('height', img.height))

        # Only resize if dimensions actually changed
        if (target_width, target_height) != (img.width, img.height):
            img = img.resize((target_width, target_height), Image.Resampling.LANCZOS)

        # Store pre-rotation dimensions for offset calculation
        pre_rotation_width = img.width
        pre_rotation_height = img.height

        # Get origin fractions (where the origin point is in the pre-rotation image)
        origin_x = transform.get('origin_x', 'left')
        origin_y = transform.get('origin_y', 'top')

        if origin_x == 'left':
            origin_frac_x = 0
        elif origin_x == 'center':
            origin_frac_x = 0.5
        elif origin_x == 'right':
            origin_frac_x = 1.0
        else:
            origin_frac_x = 0

        if origin_y == 'top':
            origin_frac_y = 0
        elif origin_y == 'center':
            origin_frac_y = 0.5
        elif origin_y == 'bottom':
            origin_frac_y = 1.0
        else:
            origin_frac_y = 0

        # Origin point in pre-rotation image coordinates
        origin_point_x = pre_rotation_width * origin_frac_x
        origin_point_y = pre_rotation_height * origin_frac_y

        # Rotate (if needed)
        rotation = transform.get('rotation', 0)
        if rotation != 0:
            img = img.rotate(-rotation, expand=True, resample=Image.Resampling.BICUBIC)

            # Calculate where the origin point moved to after rotation
            # Center of pre-rotation image
            cx = pre_rotation_width / 2
            cy = pre_rotation_height / 2

            # Translate origin point to be relative to center
            px = origin_point_x - cx
            py = origin_point_y - cy

            # Rotate the point to match PIL's rotation
            # IMPORTANT: Image coordinates have y pointing DOWN (not up like in math)
            # Standard rotation matrix assumes y points up, so we negate py before rotation
            # and negate the result back
            angle_rad = math.radians(-rotation)
            rotated_px = px * math.cos(angle_rad) - (-py) * math.sin(angle_rad)
            rotated_py = px * math.sin(angle_rad) + (-py) * math.cos(angle_rad)
            rotated_py = -rotated_py  # Negate back to image coordinates

            # After expand=True, the center shifts
            # The new center is at the center of the rotated image
            new_cx = img.width / 2
            new_cy = img.height / 2

            # The rotated origin point in the new image coordinates
            rotated_origin_x = new_cx + rotated_px
            rotated_origin_y = new_cy + rotated_py

            # Paste position so that the rotated origin point ends up at (x, y)
            x = int(transform.get('x', 0))
            y = int(transform.get('y', 0))
            paste_x = x - rotated_origin_x
            paste_y = y - rotated_origin_y
        else:
            # No rotation, simple offset from origin point
            x = int(transform.get('x', 0))
            y = int(transform.get('y', 0))
            paste_x = x - origin_point_x
            paste_y = y - origin_point_y

        # Paste with alpha
        paste_with_alpha(canvas, img, paste_x, paste_y)

    # Save
    canvas.save(output_path, 'PNG')
    print(f"Successfully created custom composite at {output_path}")

# This allows the script to be run directly for testing,
# but it's designed to be imported.
if __name__ == "__main__":
    print("This is a library. Please use 'run.py' to execute.")
    # Example test call:
    # test_images = ['product_1.png', 'product_2.png', 'product_3.png']
    # if all(os.path.exists(p) for p in test_images):
    #     create_composite_image(test_images, 'test_output_fan.png')
    # else:
    #     print("Cannot run test, product images not found.")
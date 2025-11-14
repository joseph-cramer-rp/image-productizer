import os
import glob
from product_compositor import create_composite_image

# --- Configuration ---
# Define the output filename
OUTPUT_FILENAME = "composite_output.png"

def main():
    print("Starting product composite creation...")
    
    # Use glob to find all .png files in the current directory
    all_png_files = glob.glob('*.png')
    
    # Filter out the output file itself, so it doesn't get included as an input
    # on subsequent runs.
    input_images = [f for f in all_png_files if f != OUTPUT_FILENAME]
    
    if not input_images:
        print("No input PNG files found (excluding 'composite_output.png').")
        print("Please add 2-10 product PNGs to this directory.")
        return

    if not (2 <= len(input_images) <= 10):
        print(f"Found {len(input_images)} images. The script requires 2 to 10 images.")
        print("Please adjust the number of PNGs in the directory.")
        return

    print(f"Found {len(input_images)} images: {', '.join(input_images)}")
    
    # The create_composite_image function already contains the logic
    # to analyze the images and pick the correct layout.
    create_composite_image(input_images, OUTPUT_FILENAME)

if __name__ == "__main__":
    main()
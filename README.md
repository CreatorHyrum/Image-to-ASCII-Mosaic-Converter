# Image to ASCII Art Converter

A Python utility that transforms image files into ASCII art text representations with customizable conversion parameters.

## Overview

This program converts any supported image file into ASCII art by mapping pixel brightness values to ASCII characters. It provides flexible configuration options to control the output quality, style, and appearance of the resulting ASCII art.

## Folder Structure

- **input/**: Place your image files here. Supported formats include `.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`, `.webp`, and `.tiff`.
- **output/**: The program automatically saves converted ASCII art as `.txt` files here. Each output file corresponds to an input image with the same name.

## Installation

Ensure you have Python 3.7+ installed and the required dependency:

```bash
pip install Pillow
```

## Usage

### Basic Usage

Run the script with default settings:

```bash
python image_to_ascii_converter.py
```

This processes all images in the `input/` folder and saves ASCII art to the `output/` folder.

### Command-Line Arguments

Customize the conversion with the following options:

- `--input`: Path to input folder (default: `./input`)
- `--output`: Path to output folder (default: `./output`)
- `--width`: Output width in characters (default: 100, range: 20-300)
- `--aspect-ratio`: Character aspect ratio adjustment (default: 0.55)
- `--contrast`: Contrast enhancement factor (default: 1.0)
- `--brightness`: Brightness enhancement factor (default: 1.0)
- `--charset`: ASCII character set to use (`minimal`, `light`, `standard`, `dense`, `extended`; default: `standard`)
- `--invert`: Invert the ASCII mapping so dark areas use light characters

### Examples

```bash
# Increase output width to 150 characters
python image_to_ascii_converter.py --width 150

# Use dense character set with enhanced contrast
python image_to_ascii_converter.py --charset dense --contrast 1.2

# Invert colors and use extended charset
python image_to_ascii_converter.py --charset extended --invert

# Process custom input and output directories
python image_to_ascii_converter.py --input ./my_images --output ./ascii_results
```

## Features

- **Multiple Character Sets**: Choose from minimal, light, standard, dense, or extended ASCII character sets
- **Image Enhancement**: Adjust brightness and contrast before conversion
- **Aspect Ratio Control**: Fine-tune the appearance by adjusting character aspect ratio
- **Batch Processing**: Automatically processes all supported images in the input folder
- **Logging**: Detailed console output showing progress and any issues
- **Format Support**: Handles JPEG, PNG, GIF, BMP, WebP, TIFF, and more
- **Automatic Output Directory**: Creates the output folder if it doesn't exist

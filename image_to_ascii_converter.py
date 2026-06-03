#!/usr/bin/env python3
"""
Image to ASCII Converter
Converts image files to ASCII art text representations with dynamic configuration.
"""

import os
import sys
import argparse
import logging
from pathlib import Path
from typing import Tuple, List, Optional
from PIL import Image, ImageEnhance, ImageOps
import io


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ASCIIConverter:
    """Convert images to ASCII art with configurable parameters."""
    
    # ASCII character sets ordered by density (lightest to darkest)
    ASCII_SETS = {
        'minimal': ' .:-=+*#%@',
        'light': ' .\'`^",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$',
        'standard': ' .:-=+*#%@',
        'dense': '@%#*+=-:. ',
        'extended': '█▓▒░ .',
    }
    
    # Supported image formats
    SUPPORTED_FORMATS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff'}
    
    def __init__(
        self,
        width: int = 100,
        aspect_ratio: float = 0.55,
        contrast: float = 1.0,
        brightness: float = 1.0,
        charset: str = 'standard',
        invert: bool = False
    ):
        """
        Initialize ASCII converter with configuration parameters.
        
        Args:
            width: Output width in characters (default 100)
            aspect_ratio: Character aspect ratio adjustment (default 0.55)
            contrast: Contrast enhancement factor (default 1.0)
            brightness: Brightness enhancement factor (default 1.0)
            charset: ASCII character set to use (default 'standard')
            invert: Invert the ASCII mapping (dark becomes light) (default False)
        """
        self.width = max(20, min(width, 300))  # Constrain between 20-300
        self.aspect_ratio = max(0.3, min(aspect_ratio, 1.0))  # Constrain aspect ratio
        self.contrast = max(0.5, contrast)
        self.brightness = max(0.5, brightness)
        self.charset = self._get_charset(charset, invert)
        self.invert = invert
        
        logger.info(
            f"Converter initialized: width={self.width}, "
            f"aspect_ratio={self.aspect_ratio}, contrast={self.contrast}, "
            f"brightness={self.brightness}"
        )
    
    def _get_charset(self, charset_name: str, invert: bool) -> str:
        """Get and optionally invert the ASCII character set."""
        charset = self.ASCII_SETS.get(charset_name.lower(), self.ASCII_SETS['standard'])
        if invert:
            charset = charset[::-1]
        return charset
    
    def _load_and_prepare_image(self, image_path: str) -> Optional[Image.Image]:
        """
        Load image and apply enhancements.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Prepared PIL Image object or None if loading fails
        """
        try:
            img = Image.open(image_path)
            
            # Convert RGBA to RGB (handle transparency)
            if img.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', img.size, (255, 255, 255))
                background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = background
            elif img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Apply brightness and contrast enhancements
            img = ImageEnhance.Brightness(img).enhance(self.brightness)
            img = ImageEnhance.Contrast(img).enhance(self.contrast)
            
            logger.info(f"Loaded image: {Path(image_path).name} (size: {img.size})")
            return img
            
        except Exception as e:
            logger.error(f"Failed to load image {image_path}: {e}")
            return None
    
    def _calculate_dimensions(self, img: Image.Image) -> Tuple[int, int]:
        """
        Calculate output dimensions based on image aspect ratio.
        
        Args:
            img: PIL Image object
            
        Returns:
            Tuple of (width, height) in characters
        """
        img_width, img_height = img.size
        aspect = img_height / img_width
        
        output_width = self.width
        output_height = int(output_width * aspect * self.aspect_ratio)
        
        # Ensure minimum dimensions
        output_height = max(5, output_height)
        
        return output_width, output_height
    
    def _resize_image(self, img: Image.Image, new_size: Tuple[int, int]) -> Image.Image:
        """Resize image using high-quality resampling."""
        return img.resize(new_size, Image.Resampling.LANCZOS)
    
    def _pixel_to_ascii(self, brightness: float) -> str:
        """
        Convert pixel brightness to ASCII character.
        
        Args:
            brightness: Normalized brightness value (0.0-1.0)
            
        Returns:
            ASCII character
        """
        # Clamp brightness to valid range
        brightness = max(0.0, min(1.0, brightness))
        
        # Map brightness to character index
        index = int(brightness * (len(self.charset) - 1))
        return self.charset[index]
    
    def convert_to_ascii(self, image_path: str) -> Optional[str]:
        """
        Convert an image file to ASCII art.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            ASCII art string or None if conversion fails
        """
        # Load and prepare image
        img = self._load_and_prepare_image(image_path)
        if img is None:
            return None
        
        # Convert to grayscale
        img_gray = ImageOps.grayscale(img)
        
        # Calculate output dimensions
        output_width, output_height = self._calculate_dimensions(img_gray)
        
        # Resize image to match output dimensions
        img_resized = self._resize_image(img_gray, (output_width, output_height))
        
        # Convert pixels to ASCII
        pixels = img_resized.load()
        ascii_lines = []
        
        for y in range(output_height):
            line = []
            for x in range(output_width):
                # Get pixel brightness (0-255) and normalize to 0-1
                pixel_value = pixels[x, y]
                normalized_brightness = pixel_value / 255.0
                
                # Convert to ASCII character
                char = self._pixel_to_ascii(normalized_brightness)
                line.append(char)
            
            ascii_lines.append(''.join(line))
        
        ascii_art = '\n'.join(ascii_lines)
        logger.info(f"Successfully converted {Path(image_path).name} to ASCII art")
        return ascii_art
    
    def save_ascii_art(self, ascii_art: str, output_path: str) -> bool:
        """
        Save ASCII art to a text file.
        
        Args:
            ascii_art: ASCII art string
            output_path: Path to save the text file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(ascii_art)
            logger.info(f"Saved ASCII art to {output_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to save ASCII art to {output_path}: {e}")
            return False


def find_image_files(input_folder: str) -> List[str]:
    """
    Find all supported image files in the input folder.
    
    Args:
        input_folder: Path to the input folder
        
    Returns:
        List of image file paths
    """
    input_path = Path(input_folder)
    
    if not input_path.exists():
        logger.error(f"Input folder does not exist: {input_folder}")
        return []
    
    if not input_path.is_dir():
        logger.error(f"Input path is not a directory: {input_folder}")
        return []
    
    image_files = []
    for ext in ASCIIConverter.SUPPORTED_FORMATS:
        image_files.extend(input_path.glob(f'*{ext}'))
        image_files.extend(input_path.glob(f'*{ext.upper()}'))
    
    # Remove duplicates
    image_files = list(set(image_files))
    
    logger.info(f"Found {len(image_files)} image files in {input_folder}")
    return sorted(image_files)


def process_images(
    input_folder: str,
    output_folder: str,
    width: int = 100,
    aspect_ratio: float = 0.55,
    contrast: float = 1.0,
    brightness: float = 1.0,
    charset: str = 'standard',
    invert: bool = False
) -> Tuple[int, int]:
    """
    Process all images in input folder and save ASCII art to output folder.
    
    Args:
        input_folder: Path to input folder
        output_folder: Path to output folder
        width: Output width in characters
        aspect_ratio: Character aspect ratio
        contrast: Contrast enhancement
        brightness: Brightness enhancement
        charset: ASCII character set
        invert: Invert ASCII mapping
        
    Returns:
        Tuple of (successful_count, failed_count)
    """
    # Create output folder if it doesn't exist
    output_path = Path(output_folder)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Initialize converter
    converter = ASCIIConverter(
        width=width,
        aspect_ratio=aspect_ratio,
        contrast=contrast,
        brightness=brightness,
        charset=charset,
        invert=invert
    )
    
    # Find image files
    image_files = find_image_files(input_folder)
    
    if not image_files:
        logger.warning("No image files found to process")
        return 0, 0
    
    successful = 0
    failed = 0
    
    for image_path in image_files:
        logger.info(f"Processing: {image_path.name}")
        
        # Convert to ASCII
        ascii_art = converter.convert_to_ascii(str(image_path))
        
        if ascii_art is None:
            failed += 1
            continue
        
        # Generate output filename
        output_filename = image_path.stem + '.txt'
        output_file = output_path / output_filename
        
        # Save ASCII art
        if converter.save_ascii_art(ascii_art, str(output_file)):
            successful += 1
        else:
            failed += 1
    
    return successful, failed


def main():
    """Main entry point for the script."""
    # Get script directory
    script_dir = Path(__file__).parent.absolute()
    default_input = script_dir / 'input'
    default_output = script_dir / 'output'
    
    parser = argparse.ArgumentParser(
        description='Convert images to ASCII art',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python image_to_ascii_converter.py
  python image_to_ascii_converter.py --width 150 --contrast 1.2
  python image_to_ascii_converter.py --charset dense --invert
  python image_to_ascii_converter.py --input custom_input --output custom_output
        """
    )
    
    parser.add_argument(
        '--input', type=str, default=str(default_input),
        help=f'Input folder containing image files (default: {default_input})'
    )
    parser.add_argument(
        '--output', type=str, default=str(default_output),
        help=f'Output folder for ASCII art text files (default: {default_output})'
    )
    parser.add_argument(
        '--width', type=int, default=100,
        help='Output width in characters (default: 100, range: 20-300)'
    )
    parser.add_argument(
        '--aspect-ratio', type=float, default=0.55,
        help='Character aspect ratio adjustment (default: 0.55, range: 0.3-1.0)'
    )
    parser.add_argument(
        '--contrast', type=float, default=1.0,
        help='Contrast enhancement factor (default: 1.0, min: 0.5)'
    )
    parser.add_argument(
        '--brightness', type=float, default=1.0,
        help='Brightness enhancement factor (default: 1.0, min: 0.5)'
    )
    parser.add_argument(
        '--charset', choices=['minimal', 'light', 'standard', 'dense', 'extended'],
        default='standard',
        help='ASCII character set to use (default: standard)'
    )
    parser.add_argument(
        '--invert', action='store_true',
        help='Invert ASCII mapping (dark becomes light)'
    )
    parser.add_argument(
        '--verbose', action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    # Set logging level
    if args.verbose:
        logger.setLevel(logging.DEBUG)
    
    logger.info("=" * 60)
    logger.info("Image to ASCII Converter")
    logger.info("=" * 60)
    
    
    # Process images
    successful, failed = process_images(
        input_folder=args.input,
        output_folder=args.output,
        width=args.width,
        aspect_ratio=args.aspect_ratio,
        contrast=args.contrast,
        brightness=args.brightness,
        charset=args.charset,
        invert=args.invert
    )
    
    # Summary
    logger.info("=" * 60)
    logger.info(f"Processing Complete")
    logger.info(f"Successful: {successful}, Failed: {failed}")
    logger.info("=" * 60)
    
    return 0 if failed == 0 else 1


if __name__ == '__main__':
    sys.exit(main())

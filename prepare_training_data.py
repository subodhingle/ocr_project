"""Script to prepare training data from prescription images and text files."""
import sys
import os
import argparse
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.training_service import training_service
from app.utils.logging import setup_logging, get_logger

setup_logging()
logger = get_logger(__name__)


def prepare_from_directory(images_dir: str, labels_file: str):
    """
    Prepare training data from a directory of images and a labels file.
    
    Args:
        images_dir: Directory containing prescription images
        labels_file: Text file with format: filename.jpg|Extracted text here
    """
    images_path = Path(images_dir)
    
    if not images_path.exists():
        logger.error(f"Images directory not found: {images_dir}")
        return
    
    if not os.path.exists(labels_file):
        logger.error(f"Labels file not found: {labels_file}")
        return
    
    # Read labels
    with open(labels_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    added_count = 0
    error_count = 0
    
    logger.info(f"Processing {len(lines)} samples...")
    
    for line in lines:
        line = line.strip()
        if not line or '|' not in line:
            continue
        
        try:
            # Parse line: filename.jpg|Text content
            filename, text = line.split('|', 1)
            image_path = images_path / filename
            
            if not image_path.exists():
                logger.warning(f"Image not found: {image_path}")
                error_count += 1
                continue
            
            # Add to training data
            success = training_service.add_training_sample(
                image_path=str(image_path),
                corrected_text=text.strip()
            )
            
            if success:
                added_count += 1
                logger.info(f"Added: {filename}")
            else:
                error_count += 1
                logger.error(f"Failed to add: {filename}")
                
        except Exception as e:
            logger.error(f"Error processing line: {line[:50]}... - {e}")
            error_count += 1
    
    logger.info("=" * 60)
    logger.info(f"Successfully added: {added_count} samples")
    logger.info(f"Errors: {error_count}")
    logger.info("=" * 60)
    
    # Show updated stats
    stats = training_service.get_training_stats()
    logger.info(f"Total training samples: {stats['total_samples']}")


def create_sample_labels_file(output_file: str = "labels.txt"):
    """Create a sample labels file for reference."""
    sample_content = """# Training Data Labels File
# Format: filename.jpg|Extracted text from prescription
# One entry per line

prescription_001.jpg|Dr. John Smith, Amoxicillin 500mg TDS x 7 days, Paracetamol 650mg SOS
prescription_002.jpg|Rx: Cetirizine 10mg OD x 5 days, Azithromycin 500mg OD x 3 days
prescription_003.jpg|Patient: Test Patient, Metformin 500mg BD, Glimepiride 2mg OD
prescription_004.jpg|Atorvastatin 10mg OD, Aspirin 75mg OD, Pantoprazole 40mg OD
prescription_005.jpg|Levothyroxine 50mcg OD empty stomach, Calcium 500mg BD

# Add your own entries below:
"""
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(sample_content)
    
    logger.info(f"Sample labels file created: {output_file}")
    logger.info("Edit this file and add your image filenames and corresponding text")


def main():
    """Main script."""
    parser = argparse.ArgumentParser(
        description="Prepare training data for handwriting OCR model"
    )
    
    parser.add_argument(
        "--images-dir",
        type=str,
        help="Directory containing prescription images"
    )
    
    parser.add_argument(
        "--labels-file",
        type=str,
        help="Text file with image labels (format: filename.jpg|text)"
    )
    
    parser.add_argument(
        "--create-sample",
        action="store_true",
        help="Create a sample labels file for reference"
    )
    
    parser.add_argument(
        "--output",
        type=str,
        default="labels.txt",
        help="Output file for sample labels (default: labels.txt)"
    )
    
    args = parser.parse_args()
    
    if args.create_sample:
        create_sample_labels_file(args.output)
        return
    
    if not args.images_dir or not args.labels_file:
        parser.print_help()
        print("\nExample usage:")
        print("  1. Create sample labels file:")
        print("     python prepare_training_data.py --create-sample")
        print("\n  2. Prepare training data:")
        print("     python prepare_training_data.py --images-dir ./prescriptions --labels-file labels.txt")
        return
    
    prepare_from_directory(args.images_dir, args.labels_file)
    
    print("\nNext steps:")
    print("  1. Review training data: python train_model.py --stats-only")
    print("  2. Train model: python train_model.py --epochs 50")


if __name__ == "__main__":
    main()

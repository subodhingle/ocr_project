"""Command-line script for training the handwriting OCR model."""
import sys
import argparse
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.training_service import training_service
from app.utils.logging import setup_logging, get_logger

setup_logging()
logger = get_logger(__name__)


def main():
    """Main training script."""
    parser = argparse.ArgumentParser(
        description="Train handwriting OCR model for prescription digitization"
    )
    
    parser.add_argument(
        "--collect",
        action="store_true",
        help="Collect training data from database first"
    )
    
    parser.add_argument(
        "--epochs",
        type=int,
        default=50,
        help="Number of training epochs (default: 50)"
    )
    
    parser.add_argument(
        "--batch-size",
        type=int,
        default=16,
        help="Batch size for training (default: 16)"
    )
    
    parser.add_argument(
        "--train-split",
        type=float,
        default=0.8,
        help="Train/validation split ratio (default: 0.8)"
    )
    
    parser.add_argument(
        "--stats-only",
        action="store_true",
        help="Only show training statistics without training"
    )
    
    args = parser.parse_args()
    
    # Show statistics
    stats = training_service.get_training_stats()
    logger.info("=" * 60)
    logger.info("TRAINING STATISTICS")
    logger.info("=" * 60)
    logger.info(f"Total training samples: {stats['total_samples']}")
    logger.info(f"Model exists: {stats['has_model']}")
    logger.info(f"Model path: {stats['model_path']}")
    logger.info(f"Annotations file: {stats['annotations_file']}")
    logger.info("=" * 60)
    
    if args.stats_only:
        return
    
    # Collect from database if requested
    if args.collect:
        logger.info("Collecting training data from database...")
        count = training_service.collect_from_database()
        logger.info(f"Collected {count} samples from database")
        
        # Update stats
        stats = training_service.get_training_stats()
        logger.info(f"Total samples now: {stats['total_samples']}")
    
    # Check if we have enough data
    if stats['total_samples'] < 10:
        logger.error("Not enough training data! Need at least 10 samples.")
        logger.error("Use --collect to gather data from database or add samples manually.")
        return
    
    # Train model
    logger.info("=" * 60)
    logger.info("STARTING MODEL TRAINING")
    logger.info("=" * 60)
    logger.info(f"Epochs: {args.epochs}")
    logger.info(f"Batch size: {args.batch_size}")
    logger.info(f"Train/Val split: {args.train_split}")
    logger.info("=" * 60)
    
    try:
        results = training_service.train_model(
            epochs=args.epochs,
            batch_size=args.batch_size,
            train_split=args.train_split
        )
        
        logger.info("=" * 60)
        logger.info("TRAINING COMPLETED SUCCESSFULLY!")
        logger.info("=" * 60)
        logger.info(f"Epochs trained: {results['epochs_trained']}")
        logger.info(f"Final training loss: {results['final_loss']:.4f}")
        if results['final_val_loss']:
            logger.info(f"Final validation loss: {results['final_val_loss']:.4f}")
        logger.info(f"Training samples: {results['train_samples']}")
        logger.info(f"Validation samples: {results['val_samples']}")
        logger.info(f"Model saved to: {stats['model_path']}")
        logger.info("=" * 60)
        
        logger.info("\nTo use the trained model:")
        logger.info("1. Set use_custom_model=True in OCR service")
        logger.info("2. Or call: ocr_service.extract_text(image_path, use_custom_model=True)")
        
    except ValueError as e:
        logger.error(f"Training error: {e}")
        logger.error("Make sure you have enough training data!")
    except Exception as e:
        logger.error(f"Unexpected error during training: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

"""
Training script for DeepFake Detection Image Model
"""

import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent))

import torch
import torch.nn as nn
import torch.optim as optim
from torch.optim.lr_scheduler import ReduceLROnPlateau
import numpy as np
from tqdm import tqdm
import argparse
import time

from src.model import create_model
from src.preprocessing import create_data_loaders, get_class_names
from src.utils import (
    get_device, set_seed, save_checkpoint, save_training_history,
    plot_training_history, AverageMeter, calculate_accuracy, logger
)


def train_epoch(
    model: nn.Module,
    train_loader,
    criterion,
    optimizer,
    device: torch.device,
    epoch: int
) -> tuple:
    """
    Train for one epoch.
    
    Returns:
        (average_loss, average_accuracy)
    """
    model.train()
    
    losses = AverageMeter()
    accuracies = AverageMeter()
    
    pbar = tqdm(train_loader, desc=f"Epoch {epoch} [Train]")
    
    for batch_idx, (images, targets) in enumerate(pbar):
        images = images.to(device)
        targets = targets.to(device)
        
        # Forward pass
        outputs = model(images)
        loss = criterion(outputs, targets)
        
        # Backward pass
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        
        # Calculate metrics
        acc = calculate_accuracy(outputs, targets)
        
        # Update meters
        losses.update(loss.item(), images.size(0))
        accuracies.update(acc, images.size(0))
        
        # Update progress bar
        pbar.set_postfix({
            'loss': f'{losses.avg:.4f}',
            'acc': f'{accuracies.avg:.2f}%'
        })
    
    return losses.avg, accuracies.avg


def validate(
    model: nn.Module,
    val_loader,
    criterion,
    device: torch.device,
    epoch: int
) -> tuple:
    """
    Validate the model.
    
    Returns:
        (average_loss, average_accuracy)
    """
    model.eval()
    
    losses = AverageMeter()
    accuracies = AverageMeter()
    
    pbar = tqdm(val_loader, desc=f"Epoch {epoch} [Val]")
    
    with torch.no_grad():
        for images, targets in pbar:
            images = images.to(device)
            targets = targets.to(device)
            
            # Forward pass
            outputs = model(images)
            loss = criterion(outputs, targets)
            
            # Calculate metrics
            acc = calculate_accuracy(outputs, targets)
            
            # Update meters
            losses.update(loss.item(), images.size(0))
            accuracies.update(acc, images.size(0))
            
            # Update progress bar
            pbar.set_postfix({
                'loss': f'{losses.avg:.4f}',
                'acc': f'{accuracies.avg:.2f}%'
            })
    
    return losses.avg, accuracies.avg


def main(args):
    """Main training function."""
    
    # Set random seed for reproducibility
    set_seed(args.seed)
    
    # Setup paths
    project_root = Path(__file__).parent.parent
    data_dir = project_root / args.data_dir
    checkpoint_dir = project_root / "checkpoints"
    results_dir = project_root / "training_results"
    
    checkpoint_dir.mkdir(exist_ok=True)
    results_dir.mkdir(exist_ok=True)
    
    logger.info("="*50)
    logger.info("DeepFake Detection Model Training")
    logger.info("="*50)
    logger.info(f"Data directory: {data_dir}")
    logger.info(f"Batch size: {args.batch_size}")
    logger.info(f"Learning rate: {args.lr}")
    logger.info(f"Epochs: {args.epochs}")
    logger.info(f"Image size: {args.image_size}")
    
    # Get device
    device = get_device()
    
    # Create data loaders
    logger.info("\nLoading datasets...")
    train_loader, val_loader, test_loader = create_data_loaders(
        data_dir=data_dir,
        batch_size=args.batch_size,
        num_workers=args.num_workers,
        use_weighted_sampler=args.use_weighted_sampler,
        image_size=args.image_size
    )
    
    # Get class names
    class_names = get_class_names(data_dir)
    logger.info(f"Classes: {class_names}")
    
    # Create model
    logger.info("\nCreating model...")
    model = create_model(
        num_classes=len(class_names),
        pretrained=args.pretrained,
        dropout=args.dropout,
        device=device
    )
    
    # Define loss function
    if args.use_class_weights:
        # Calculate class weights for imbalanced datasets
        from collections import Counter
        targets = []
        for _, target in train_loader.dataset:
            targets.append(target)
        
        class_counts = Counter(targets)
        total = len(targets)
        weights = [total / (len(class_counts) * class_counts[i]) for i in range(len(class_counts))]
        class_weights = torch.FloatTensor(weights).to(device)
        
        criterion = nn.CrossEntropyLoss(weight=class_weights)
        logger.info(f"Using weighted loss with class weights: {weights}")
    else:
        criterion = nn.CrossEntropyLoss()
        logger.info("Using standard CrossEntropyLoss")
    
    # Define optimizer
    optimizer = optim.Adam(model.parameters(), lr=args.lr, weight_decay=args.weight_decay)
    
    # Learning rate scheduler
    scheduler = ReduceLROnPlateau(
        optimizer,
        mode='min',
        factor=0.5,
        patience=args.patience,
        min_lr=1e-7
    )
    
    # Training history
    history = {
        'train_loss': [],
        'train_acc': [],
        'val_loss': [],
        'val_acc': [],
        'learning_rates': []
    }
    
    # Training loop
    logger.info("\nStarting training...")
    logger.info("="*50)
    
    best_val_acc = 0.0
    best_epoch = 0
    start_time = time.time()
    
    for epoch in range(1, args.epochs + 1):
        logger.info(f"\nEpoch {epoch}/{args.epochs}")
        logger.info("-"*50)
        
        # Train
        train_loss, train_acc = train_epoch(
            model, train_loader, criterion, optimizer, device, epoch
        )
        
        # Validate
        val_loss, val_acc = validate(
            model, val_loader, criterion, device, epoch
        )
        
        # Update learning rate
        scheduler.step(val_loss)
        current_lr = optimizer.param_groups[0]['lr']
        
        # Update history
        history['train_loss'].append(train_loss)
        history['train_acc'].append(train_acc)
        history['val_loss'].append(val_loss)
        history['val_acc'].append(val_acc)
        history['learning_rates'].append(current_lr)
        
        # Log epoch results
        logger.info(f"\nEpoch {epoch} Results:")
        logger.info(f"Train Loss: {train_loss:.4f} | Train Acc: {train_acc:.2f}%")
        logger.info(f"Val Loss: {val_loss:.4f} | Val Acc: {val_acc:.2f}%")
        logger.info(f"Learning Rate: {current_lr:.2e}")
        
        # Save checkpoint
        is_best = val_acc > best_val_acc
        if is_best:
            best_val_acc = val_acc
            best_epoch = epoch
            logger.info(f"🎯 New best validation accuracy: {best_val_acc:.2f}%")
        
        checkpoint_path = checkpoint_dir / f"checkpoint_epoch_{epoch}.pth"
        save_checkpoint(
            model=model,
            optimizer=optimizer,
            epoch=epoch,
            loss=val_loss,
            accuracy=val_acc,
            filepath=checkpoint_path,
            is_best=is_best
        )
        
        # Early stopping check
        if epoch - best_epoch >= args.early_stopping_patience:
            logger.info(f"\nEarly stopping triggered after {epoch} epochs")
            logger.info(f"Best validation accuracy: {best_val_acc:.2f}% at epoch {best_epoch}")
            break
    
    # Training complete
    total_time = time.time() - start_time
    logger.info("\n" + "="*50)
    logger.info("Training Complete!")
    logger.info("="*50)
    logger.info(f"Total training time: {total_time/60:.2f} minutes")
    logger.info(f"Best validation accuracy: {best_val_acc:.2f}% at epoch {best_epoch}")
    
    # Save training history
    history_path = results_dir / "training_history.json"
    save_training_history(history, history_path)
    
    # Plot training history
    plot_path = results_dir / "training_curves.png"
    plot_training_history(history, save_path=plot_path, show=False)
    
    logger.info(f"\nResults saved to: {results_dir}")
    logger.info(f"Best model saved to: {checkpoint_dir / 'best_model.pth'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train DeepFake Detection Model")
    
    # Data parameters
    parser.add_argument('--data_dir', type=str, default='datasets/images/8020',
                        help='Path to dataset directory')
    parser.add_argument('--image_size', type=int, default=224,
                        help='Input image size')
    
    # Model parameters
    parser.add_argument('--pretrained', action='store_true', default=True,
                        help='Use ImageNet pretrained weights')
    parser.add_argument('--dropout', type=float, default=0.3,
                        help='Dropout rate')
    
    # Training parameters
    parser.add_argument('--batch_size', type=int, default=32,
                        help='Batch size for training')
    parser.add_argument('--epochs', type=int, default=30,
                        help='Number of training epochs')
    parser.add_argument('--lr', type=float, default=0.001,
                        help='Initial learning rate')
    parser.add_argument('--weight_decay', type=float, default=1e-4,
                        help='Weight decay for optimizer')
    parser.add_argument('--patience', type=int, default=5,
                        help='Patience for learning rate reduction')
    parser.add_argument('--early_stopping_patience', type=int, default=10,
                        help='Patience for early stopping')
    
    # Data loading parameters
    parser.add_argument('--num_workers', type=int, default=4,
                        help='Number of data loading workers')
    parser.add_argument('--use_weighted_sampler', action='store_true',
                        help='Use weighted sampling for class imbalance')
    parser.add_argument('--use_class_weights', action='store_true',
                        help='Use class weights in loss function')
    
    # Other parameters
    parser.add_argument('--seed', type=int, default=42,
                        help='Random seed for reproducibility')
    
    args = parser.parse_args()
    
    try:
        main(args)
    except KeyboardInterrupt:
        logger.info("\nTraining interrupted by user")
    except Exception as e:
        logger.error(f"\nTraining failed with error: {e}", exc_info=True)
        sys.exit(1)

"""
Quick training script for fast model training (fewer epochs for testing)
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

import torch
import torch.nn as nn
import torch.optim as optim
from torch.optim.lr_scheduler import ReduceLROnPlateau
import numpy as np
from tqdm import tqdm
import time

from src.model import create_model
from src.preprocessing import create_data_loaders, get_class_names
from src.utils import (
    get_device, set_seed, save_checkpoint, save_training_history,
    plot_training_history, AverageMeter, calculate_accuracy, logger
)


def train_epoch(model, train_loader, criterion, optimizer, device, epoch):
    """Train for one epoch."""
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


def validate(model, val_loader, criterion, device, epoch):
    """Validate the model."""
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


def main():
    """Quick training with reduced epochs for testing."""
    
    # Configuration
    CONFIG = {
        'data_dir': 'datasets/images/8020',
        'batch_size': 32,
        'epochs': 10,  # Reduced for quick training
        'lr': 0.001,
        'weight_decay': 1e-4,
        'patience': 3,
        'early_stopping_patience': 5,
        'num_workers': 4,
        'seed': 42
    }
    
    # Set seed
    set_seed(CONFIG['seed'])
    
    # Setup paths
    project_root = Path(__file__).parent.parent
    data_dir = project_root / CONFIG['data_dir']
    checkpoint_dir = project_root / "checkpoints"
    results_dir = project_root / "training_results"
    
    checkpoint_dir.mkdir(exist_ok=True)
    results_dir.mkdir(exist_ok=True)
    
    logger.info("="*50)
    logger.info("QUICK TRAINING MODE (10 epochs)")
    logger.info("="*50)
    logger.info(f"Data directory: {data_dir}")
    logger.info(f"Batch size: {CONFIG['batch_size']}")
    logger.info(f"Learning rate: {CONFIG['lr']}")
    logger.info(f"Epochs: {CONFIG['epochs']}")
    
    # Get device
    device = get_device()
    
    # Create data loaders
    logger.info("\nLoading datasets...")
    train_loader, val_loader, test_loader = create_data_loaders(
        data_dir=data_dir,
        batch_size=CONFIG['batch_size'],
        num_workers=CONFIG['num_workers'],
        use_weighted_sampler=False
    )
    
    # Get class names
    class_names = get_class_names(data_dir)
    logger.info(f"Classes: {class_names}")
    
    # Create model
    logger.info("\nCreating model...")
    model = create_model(
        num_classes=len(class_names),
        pretrained=True,
        dropout=0.3,
        device=device
    )
    
    # Define loss and optimizer
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=CONFIG['lr'], weight_decay=CONFIG['weight_decay'])
    scheduler = ReduceLROnPlateau(optimizer, mode='min', factor=0.5, patience=CONFIG['patience'])
    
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
    
    for epoch in range(1, CONFIG['epochs'] + 1):
        logger.info(f"\nEpoch {epoch}/{CONFIG['epochs']}")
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
        
        # Log results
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
        
        # Early stopping
        if epoch - best_epoch >= CONFIG['early_stopping_patience']:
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
    
    logger.info("\n" + "="*50)
    logger.info("Next Steps:")
    logger.info("1. Evaluate model: python scripts/evaluate_image_model.py")
    logger.info("2. Run app: streamlit run app.py")
    logger.info("="*50)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("\nTraining interrupted by user")
    except Exception as e:
        logger.error(f"\nTraining failed with error: {e}", exc_info=True)
        sys.exit(1)

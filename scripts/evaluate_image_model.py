"""
Evaluation script for DeepFake Detection Image Model
"""

import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent))

import torch
import torch.nn as nn
import numpy as np
from tqdm import tqdm
import argparse
import json
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report
)

from src.model import create_model
from src.preprocessing import create_data_loaders, get_class_names
from src.utils import (
    get_device, load_checkpoint, plot_confusion_matrix, logger
)


def evaluate_model(
    model: nn.Module,
    test_loader,
    device: torch.device,
    class_names: list
) -> dict:
    """
    Evaluate model on test set.
    
    Returns:
        Dictionary containing evaluation metrics
    """
    model.eval()
    
    all_predictions = []
    all_targets = []
    all_probabilities = []
    
    logger.info("Evaluating model on test set...")
    
    with torch.no_grad():
        for images, targets in tqdm(test_loader, desc="Evaluating"):
            images = images.to(device)
            targets = targets.to(device)
            
            # Forward pass
            outputs = model(images)
            probabilities = torch.softmax(outputs, dim=1)
            _, predicted = torch.max(outputs, 1)
            
            # Store results
            all_predictions.extend(predicted.cpu().numpy())
            all_targets.extend(targets.cpu().numpy())
            all_probabilities.extend(probabilities.cpu().numpy())
    
    # Convert to numpy arrays
    all_predictions = np.array(all_predictions)
    all_targets = np.array(all_targets)
    all_probabilities = np.array(all_probabilities)
    
    # Calculate metrics
    accuracy = accuracy_score(all_targets, all_predictions) * 100
    precision = precision_score(all_targets, all_predictions, average='weighted') * 100
    recall = recall_score(all_targets, all_predictions, average='weighted') * 100
    f1 = f1_score(all_targets, all_predictions, average='weighted') * 100
    
    # Per-class metrics
    precision_per_class = precision_score(all_targets, all_predictions, average=None) * 100
    recall_per_class = recall_score(all_targets, all_predictions, average=None) * 100
    f1_per_class = f1_score(all_targets, all_predictions, average=None) * 100
    
    # Confusion matrix
    cm = confusion_matrix(all_targets, all_predictions)
    
    # Classification report
    report = classification_report(
        all_targets,
        all_predictions,
        target_names=class_names,
        digits=4
    )
    
    # Compile results
    results = {
        'overall': {
            'accuracy': float(accuracy),
            'precision': float(precision),
            'recall': float(recall),
            'f1_score': float(f1)
        },
        'per_class': {
            class_names[i]: {
                'precision': float(precision_per_class[i]),
                'recall': float(recall_per_class[i]),
                'f1_score': float(f1_per_class[i])
            }
            for i in range(len(class_names))
        },
        'confusion_matrix': cm.tolist(),
        'classification_report': report,
        'predictions': all_predictions.tolist(),
        'targets': all_targets.tolist(),
        'probabilities': all_probabilities.tolist()
    }
    
    return results


def print_results(results: dict, class_names: list):
    """Print evaluation results in a formatted way."""
    
    logger.info("\n" + "="*60)
    logger.info("EVALUATION RESULTS")
    logger.info("="*60)
    
    # Overall metrics
    logger.info("\nOverall Metrics:")
    logger.info("-"*60)
    logger.info(f"Accuracy:  {results['overall']['accuracy']:.2f}%")
    logger.info(f"Precision: {results['overall']['precision']:.2f}%")
    logger.info(f"Recall:    {results['overall']['recall']:.2f}%")
    logger.info(f"F1-Score:  {results['overall']['f1_score']:.2f}%")
    
    # Per-class metrics
    logger.info("\nPer-Class Metrics:")
    logger.info("-"*60)
    for class_name in class_names:
        metrics = results['per_class'][class_name]
        logger.info(f"\n{class_name}:")
        logger.info(f"  Precision: {metrics['precision']:.2f}%")
        logger.info(f"  Recall:    {metrics['recall']:.2f}%")
        logger.info(f"  F1-Score:  {metrics['f1_score']:.2f}%")
    
    # Confusion Matrix
    logger.info("\nConfusion Matrix:")
    logger.info("-"*60)
    cm = np.array(results['confusion_matrix'])
    logger.info(f"           Predicted")
    logger.info(f"           {' '.join([f'{name:>10}' for name in class_names])}")
    for i, name in enumerate(class_names):
        logger.info(f"Actual {name:>5}: {' '.join([f'{cm[i][j]:>10}' for j in range(len(class_names))])}")
    
    # Classification Report
    logger.info("\nDetailed Classification Report:")
    logger.info("-"*60)
    logger.info(results['classification_report'])


def main(args):
    """Main evaluation function."""
    
    # Setup paths
    project_root = Path(__file__).parent.parent
    data_dir = project_root / args.data_dir
    checkpoint_path = project_root / args.checkpoint
    results_dir = project_root / "training_results"
    
    results_dir.mkdir(exist_ok=True)
    
    logger.info("="*60)
    logger.info("DeepFake Detection Model Evaluation")
    logger.info("="*60)
    logger.info(f"Data directory: {data_dir}")
    logger.info(f"Checkpoint: {checkpoint_path}")
    
    # Get device
    device = get_device()
    
    # Create data loaders
    logger.info("\nLoading datasets...")
    _, _, test_loader = create_data_loaders(
        data_dir=data_dir,
        batch_size=args.batch_size,
        num_workers=args.num_workers,
        image_size=args.image_size
    )
    
    # Get class names
    class_names = get_class_names(data_dir)
    logger.info(f"Classes: {class_names}")
    
    # Create model
    logger.info("\nCreating model...")
    model = create_model(
        num_classes=len(class_names),
        pretrained=False,  # We'll load from checkpoint
        device=device
    )
    
    # Load checkpoint
    logger.info(f"\nLoading checkpoint from: {checkpoint_path}")
    checkpoint = load_checkpoint(checkpoint_path, model)
    
    # Evaluate
    results = evaluate_model(model, test_loader, device, class_names)
    
    # Print results
    print_results(results, class_names)
    
    # Save results
    results_file = results_dir / "evaluation_results.json"
    with open(results_file, 'w') as f:
        # Remove large arrays from JSON (keep metrics only)
        save_results = {
            'overall': results['overall'],
            'per_class': results['per_class'],
            'confusion_matrix': results['confusion_matrix'],
            'classification_report': results['classification_report']
        }
        json.dump(save_results, f, indent=4)
    
    logger.info(f"\nResults saved to: {results_file}")
    
    # Plot confusion matrix
    cm = np.array(results['confusion_matrix'])
    cm_plot_path = results_dir / "confusion_matrix.png"
    plot_confusion_matrix(cm, class_names, save_path=cm_plot_path, show=False)
    logger.info(f"Confusion matrix plot saved to: {cm_plot_path}")
    
    logger.info("\n" + "="*60)
    logger.info("Evaluation Complete!")
    logger.info("="*60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evaluate DeepFake Detection Model")
    
    # Paths
    parser.add_argument('--checkpoint', type=str, default='checkpoints/best_model.pth',
                        help='Path to model checkpoint')
    parser.add_argument('--data_dir', type=str, default='datasets/images/8020',
                        help='Path to dataset directory')
    
    # Evaluation parameters
    parser.add_argument('--batch_size', type=int, default=32,
                        help='Batch size for evaluation')
    parser.add_argument('--num_workers', type=int, default=4,
                        help='Number of data loading workers')
    parser.add_argument('--image_size', type=int, default=224,
                        help='Input image size')
    
    args = parser.parse_args()
    
    try:
        main(args)
    except FileNotFoundError as e:
        logger.error(f"\nFile not found: {e}")
        logger.error("Please ensure the checkpoint file exists and the path is correct.")
        sys.exit(1)
    except Exception as e:
        logger.error(f"\nEvaluation failed with error: {e}", exc_info=True)
        sys.exit(1)

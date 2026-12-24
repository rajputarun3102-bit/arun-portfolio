# Alzheimer's MRI Classification — Ensemble Research Pack

Academic experimental code by Arun Rajput for four-class MRI image classification.

## Research workflow
- Train ResNet-18 and DenseNet-121 on a four-class ImageFolder dataset.
- Load the matching existing EfficientNet-B0 baseline checkpoint.
- Compare individual models with equal-weight soft voting.
- Generate confusion matrices, accuracy/F1/AUC comparisons and ROC/precision-recall plots.

## Setup
Python, PyTorch, Torchvision, NumPy, scikit-learn and Matplotlib.

```bash
pip install -r requirements.txt
python train_backbones.py --data "/path/to/dataset" --model resnet18 --epochs 3
python train_backbones.py --data "/path/to/dataset" --model densenet121 --epochs 3
python ensemble.py --data "/path/to/dataset" --efficientnet outputs/best_model.pth
python visualize_results.py
```

Use the exact dataset split and baseline checkpoint described in [README_ENSEMBLE.txt](README_ENSEMBLE.txt). The original baseline training script, checkpoint, MRI images, and measured outputs are not included in the supplied research pack. Results depend on the actual training runs.

## Limitations
This code is an academic research prototype, not a clinical diagnostic system. The image-level split may allow participant overlap; patient-level independent splits and external validation are needed. The dataset does not demonstrate future disease progression. No new accuracy or AUC claim is made here.

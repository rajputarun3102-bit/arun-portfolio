ALZHEIMER'S MRI FOUR-CLASS ENSEMBLE RESEARCH PACK
================================================

This pack is designed to sit in the ROOT of your existing project:
GenAI_AD_Early_Prediction_Model_Starter

It does not replace your original train_four_class.py or your EfficientNet
baseline checkpoint. It adds ResNet-18, DenseNet-121, soft voting, and plots.

EXPECTED DATASET:
/path/to/dataset
  MildDemented\
  ModerateDemented\
  NonDemented\
  VeryMildDemented\

IMPORTANT:
- Keep your existing EfficientNet checkpoint at outputs\best_model.pth.
- The checkpoint must be from your 3-epoch run at image size 128, seed 42.
- This code expects the exact alphabetical ImageFolder class order:
  MildDemented, ModerateDemented, NonDemented, VeryMildDemented.
- It reproduces the same deterministic image-level split as train_four_class.py.
- The split is image-level, not patient-level. If multiple images belong to
  the same participant, leakage may occur.
- The current dataset does not establish future MCI-to-AD progression or
  clinical diagnostic validity.
- The ensemble uses equal-weight soft voting; no test-set weight tuning.

STEP 1 — Put these files in the project root:
  train_backbones.py
  ensemble.py
  visualize_results.py

STEP 2 — Open PowerShell in the project root and activate your usual
Python environment. Required packages include torch, torchvision, numpy,
scikit-learn, matplotlib, and tqdm.

STEP 3 — Train ResNet-18 (3 epochs, same setup):
python -u train_backbones.py --data "/path/to/dataset" --model resnet18 --epochs 3 --batch-size 2 --image-size 128 --workers 0

STEP 4 — Train DenseNet-121:
python -u train_backbones.py --data "/path/to/dataset" --model densenet121 --epochs 3 --batch-size 2 --image-size 128 --workers 0

Each run may take a long time. Let it finish. Do not start both training
processes simultaneously on the 4 GB GPU.

STEP 5 — Evaluate all three models and ensemble:
python -u ensemble.py --data "/path/to/dataset" --batch-size 2 --image-size 128 --workers 0

STEP 6 — Generate figures:
python visualize_results.py

OUTPUTS:
outputs\resnet18\best_model.pth
outputs\resnet18\history.json
outputs\densenet121\best_model.pth
outputs\densenet121\history.json
outputs\ensemble_metrics.json
outputs\*_test_predictions.npz
visualizations\accuracy_comparison.png
visualizations\macro_f1_comparison.png
visualizations\macro_auc_comparison.png
visualizations\classwise_f1.png
visualizations\confusion_matrix_*.png
visualizations\roc_*.png
visualizations\precision_recall_*.png
visualizations\*_training_accuracy.png
visualizations\*_training_loss.png

RESEARCH REPORTING:
Report the measured values, including when the ensemble is worse than an
individual model. Compare to papers only after checking task, classes, data,
split strategy, patient-level independence, and metrics.

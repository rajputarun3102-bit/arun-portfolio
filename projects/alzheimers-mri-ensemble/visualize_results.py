"""
Generate research figures after running ensemble.py.
Run: python visualize_results.py
Outputs: visualizations/*.png
"""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay, roc_curve, auc, precision_recall_curve, average_precision_score
from sklearn.preprocessing import label_binarize

OUT=Path("outputs"); VIZ=Path("visualizations"); VIZ.mkdir(exist_ok=True)
metrics_path=OUT/"ensemble_metrics.json"
if not metrics_path.exists():
    raise SystemExit("Missing outputs/ensemble_metrics.json. Run ensemble.py after training all three models.")
data=json.loads(metrics_path.read_text(encoding="utf-8"))
models=data["models"]; classes=data["classes"]

def savefig(name):
    plt.tight_layout()
    plt.savefig(VIZ/name,dpi=180,bbox_inches="tight")
    plt.close()

# Overall model metrics
names=list(models.keys())
for key,title,filename in [
    ("test_accuracy","Test accuracy by model","accuracy_comparison.png"),
    ("macro_f1","Macro-F1 by model","macro_f1_comparison.png"),
    ("macro_ovr_auc","Macro one-vs-rest AUC by model","macro_auc_comparison.png")]:
    vals=[models[n][key] if models[n][key] is not None else np.nan for n in names]
    plt.figure(figsize=(9,5)); bars=plt.bar(names,vals)
    plt.ylabel(key.replace("_"," ").title()); plt.title(title); plt.ylim(0,1.05); plt.xticks(rotation=15,ha="right")
    for b,v in zip(bars,vals):
        if np.isfinite(v): plt.text(b.get_x()+b.get_width()/2,v+0.015,f"{v:.3f}",ha="center",fontsize=9)
    savefig(filename)

# Class-wise F1
plt.figure(figsize=(10,5)); x=np.arange(len(classes)); width=0.8/max(len(names),1)
for i,name in enumerate(names):
    vals=[models[name]["classification_report"][c]["f1-score"] for c in classes]
    plt.bar(x+(i-(len(names)-1)/2)*width,vals,width,label=name)
plt.xticks(x,classes,rotation=15,ha="right"); plt.ylabel("F1 score"); plt.ylim(0,1.05); plt.title("Class-wise F1 comparison"); plt.legend(fontsize=8)
savefig("classwise_f1.png")

# Confusion matrix and ROC / PR curves from saved probability outputs
for file_key,name in [
    ("efficientnetb0_test_predictions.npz","EfficientNet-B0"),
    ("resnet18_test_predictions.npz","ResNet-18"),
    ("densenet121_test_predictions.npz","DenseNet-121"),
    ("ensemble_test_predictions.npz","Ensemble (soft voting)")]:
    path=OUT/file_key
    if not path.exists():
        continue
    d=np.load(path); y=d["y_true"]; probs=d["probabilities"]; pred=probs.argmax(axis=1)
    cm=confusion_matrix(y,pred,labels=list(range(len(classes))))
    disp=ConfusionMatrixDisplay(cm,display_labels=classes)
    fig,ax=plt.subplots(figsize=(7,6)); disp.plot(ax=ax,values_format="d",xticks_rotation=30,colorbar=False)
    ax.set_title(f"Confusion matrix — {name}"); fig.tight_layout(); fig.savefig(VIZ/f"confusion_matrix_{file_key.replace('_test_predictions.npz','')}.png",dpi=180,bbox_inches="tight"); plt.close(fig)
    # one-vs-rest ROC
    y_bin=label_binarize(y,classes=list(range(len(classes))))
    plt.figure(figsize=(7,6))
    for i,c in enumerate(classes):
        fpr,tpr,_=roc_curve(y_bin[:,i],probs[:,i]); plt.plot(fpr,tpr,label=f"{c} (AUC={auc(fpr,tpr):.3f})")
    plt.plot([0,1],[0,1],"--",label="Chance"); plt.xlabel("False positive rate"); plt.ylabel("True positive rate"); plt.title(f"One-vs-rest ROC — {name}"); plt.legend(fontsize=7)
    savefig(f"roc_{file_key.replace('_test_predictions.npz','')}.png")
    # one-vs-rest precision-recall
    plt.figure(figsize=(7,6))
    for i,c in enumerate(classes):
        precision,recall,_=precision_recall_curve(y_bin[:,i],probs[:,i]); ap=average_precision_score(y_bin[:,i],probs[:,i])
        plt.plot(recall,precision,label=f"{c} (AP={ap:.3f})")
    plt.xlabel("Recall"); plt.ylabel("Precision"); plt.title(f"Precision–recall curves — {name}"); plt.legend(fontsize=7)
    savefig(f"precision_recall_{file_key.replace('_test_predictions.npz','')}.png")

# Training curves for models with history
for model in ["resnet18","densenet121"]:
    path=OUT/model/"history.json"
    if path.exists():
        h=json.loads(path.read_text(encoding="utf-8"))
        plt.figure(figsize=(7,5)); plt.plot(h["epoch"],h["train_accuracy"],marker="o",label="Training accuracy"); plt.plot(h["epoch"],h["validation_accuracy"],marker="o",label="Validation accuracy")
        plt.xlabel("Epoch"); plt.ylabel("Accuracy"); plt.ylim(0,1); plt.title(f"{model} accuracy by epoch"); plt.legend(); savefig(f"{model}_training_accuracy.png")
        plt.figure(figsize=(7,5)); plt.plot(h["epoch"],h["train_loss"],marker="o",label="Training loss"); plt.plot(h["epoch"],h["validation_loss"],marker="o",label="Validation loss")
        plt.xlabel("Epoch"); plt.ylabel("Loss"); plt.title(f"{model} loss by epoch"); plt.legend(); savefig(f"{model}_training_loss.png")

print(f"Created visualizations in: {VIZ.resolve()}")
print("Figures include accuracy, macro-F1, macro-AUC, class-wise F1, confusion matrices, ROC and precision-recall curves.")

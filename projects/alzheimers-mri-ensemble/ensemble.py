"""
Evaluate EfficientNet-B0 + ResNet-18 + DenseNet-121 using equal-weight
soft voting. Expects:
  outputs/best_model.pth                 (existing EfficientNet baseline)
  outputs/resnet18/best_model.pth
  outputs/densenet121/best_model.pth

Uses the same deterministic split (seed 42 by default) and only evaluates
the test set after checkpoints are fixed. It does not tune weights on test.
"""
import argparse, json
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, roc_auc_score, f1_score, precision_score, recall_score
from torch.utils.data import DataLoader, Subset
from torchvision import datasets, models, transforms
from tqdm import tqdm

def build_model(name, n):
    if name=="efficientnet_b0":
        m=models.efficientnet_b0(weights=None); m.classifier[1]=nn.Linear(m.classifier[1].in_features,n)
    elif name=="resnet18":
        m=models.resnet18(weights=None); m.fc=nn.Linear(m.fc.in_features,n)
    elif name=="densenet121":
        m=models.densenet121(weights=None); m.classifier=nn.Linear(m.classifier.in_features,n)
    else: raise ValueError(name)
    return m

def get_probs(model, loader, device, pin, desc):
    model.eval(); ys=[]; probs=[]
    with torch.no_grad():
        for x,y in tqdm(loader,desc=desc,unit="batch",dynamic_ncols=True):
            x=x.to(device,non_blocking=pin)
            probs.extend(torch.softmax(model(x),dim=1).cpu().numpy().tolist())
            ys.extend(y.numpy().tolist())
    return np.asarray(ys), np.asarray(probs)

def metrics_for(y, p, classes):
    pred=p.argmax(axis=1)
    try: auc=float(roc_auc_score(np.eye(len(classes))[y],p,multi_class="ovr",average="macro"))
    except ValueError: auc=None
    rep=classification_report(y,pred,target_names=classes,output_dict=True,zero_division=0)
    return {
        "test_accuracy":float(accuracy_score(y,pred)),
        "macro_f1":float(f1_score(y,pred,average="macro",zero_division=0)),
        "macro_precision":float(precision_score(y,pred,average="macro",zero_division=0)),
        "macro_recall":float(recall_score(y,pred,average="macro",zero_division=0)),
        "macro_ovr_auc":auc,
        "classification_report":rep,
        "confusion_matrix_rows_true_columns_predicted":confusion_matrix(y,pred,labels=list(range(len(classes)))).tolist(),
        "predicted_labels":pred.tolist(),
    }

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--data",required=True)
    p.add_argument("--seed",type=int,default=42)
    p.add_argument("--batch-size",type=int,default=2)
    p.add_argument("--image-size",type=int,default=128)
    p.add_argument("--workers",type=int,default=0)
    p.add_argument("--efficientnet",default="outputs/best_model.pth")
    p.add_argument("--resnet",default="outputs/resnet18/best_model.pth")
    p.add_argument("--densenet",default="outputs/densenet121/best_model.pth")
    args=p.parse_args()
    root=Path(args.data).expanduser()
    if not root.is_dir(): raise SystemExit(f"Dataset folder not found: {root}")
    tf=transforms.Compose([transforms.Grayscale(num_output_channels=3),transforms.Resize((args.image_size,args.image_size)),transforms.ToTensor(),transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])])
    ds=datasets.ImageFolder(str(root),transform=tf)
    expected=["MildDemented","ModerateDemented","NonDemented","VeryMildDemented"]
    if ds.classes != expected:
        raise SystemExit(f"Class order mismatch. Expected {expected}; got {ds.classes}. Do not compare until corrected.")
    targets=np.asarray(ds.targets); idx=np.arange(len(targets))
    trainval,test=train_test_split(idx,test_size=0.15,random_state=args.seed,stratify=targets)
    train,val=train_test_split(trainval,test_size=0.1764705882,random_state=args.seed,stratify=targets[trainval])
    test_dl=DataLoader(Subset(ds,test.tolist()),batch_size=args.batch_size,shuffle=False,num_workers=args.workers,pin_memory=torch.cuda.is_available())
    device=torch.device("cuda" if torch.cuda.is_available() else "cpu"); pin=device.type=="cuda"
    specs=[("EfficientNet-B0", "efficientnet_b0",Path(args.efficientnet)),("ResNet-18","resnet18",Path(args.resnet)),("DenseNet-121","densenet121",Path(args.densenet))]
    probs_by_name={}; y_ref=None
    for label,arch,path in specs:
        if not path.is_file(): raise SystemExit(f"Missing checkpoint: {path}\nTrain all models first.")
        ckpt=torch.load(path,map_location=device)
        if ckpt.get("class_names") != ds.classes: raise SystemExit(f"Class labels in {path} do not match dataset.")
        model=build_model(arch,len(ds.classes))
        model.load_state_dict(ckpt["model_state_dict"]); model.to(device)
        y,probs=get_probs(model,test_dl,device,pin,f"Predicting {label}")
        if y_ref is None: y_ref=y
        elif not np.array_equal(y_ref,y): raise SystemExit("Test label order mismatch.")
        probs_by_name[label]=probs
    # Equal-weight soft voting; no weights are selected using the test set.
    ensemble_probs=np.mean(np.stack(list(probs_by_name.values()),axis=0),axis=0)
    results={"task":"four-class MRI image classification","classes":ds.classes,"split_counts":{"train":len(train),"validation":len(val),"test":len(test)},"ensemble_method":"equal-weight soft voting","note":"Image-level split; participant-level leakage may occur. Not a clinically validated diagnosis or MCI-to-AD progression model.","models":{}}
    out=Path("outputs"); out.mkdir(exist_ok=True)
    for label,probs in probs_by_name.items():
        results["models"][label]=metrics_for(y_ref,probs,ds.classes)
        np.savez_compressed(out/(label.lower().replace("-","").replace(" ","_")+"_test_predictions.npz"),y_true=y_ref,probabilities=probs)
    results["models"]["Ensemble (soft voting)"]=metrics_for(y_ref,ensemble_probs,ds.classes)
    np.savez_compressed(out/"ensemble_test_predictions.npz",y_true=y_ref,probabilities=ensemble_probs)
    (out/"ensemble_metrics.json").write_text(json.dumps(results,indent=2),encoding="utf-8")
    print("\nTEST RESULTS")
    for name,m in results["models"].items():
        print(f"{name:24s} accuracy={m['test_accuracy']:.4f} macro-F1={m['macro_f1']:.4f} macro-AUC={m['macro_ovr_auc']}")
    print(f"\nSaved: {out/'ensemble_metrics.json'}")
    print("Predictions saved under outputs/*_test_predictions.npz")

if __name__=="__main__": main()

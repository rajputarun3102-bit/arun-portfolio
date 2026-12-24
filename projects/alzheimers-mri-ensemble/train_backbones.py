"""
Train ResNet-18 or DenseNet-121 on the same four-class MRI dataset and
deterministic 70/15/15 image-level split used by train_four_class.py.

Run from the project root:
python train_backbones.py --data "C:\\Users\\ARUN\\Downloads\\archive\\Data" --model resnet18 --epochs 3 --batch-size 2 --image-size 128 --workers 0
python train_backbones.py --data "C:\\Users\\ARUN\\Downloads\\archive\\Data" --model densenet121 --epochs 3 --batch-size 2 --image-size 128 --workers 0
"""
import argparse, json, random, time
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, roc_auc_score
from torch.utils.data import DataLoader, Subset
from torchvision import datasets, models, transforms
from tqdm import tqdm

def seed_everything(seed):
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(seed)

def make_model(name, num_classes, pretrained=False):
    if name == "resnet18":
        weights = models.ResNet18_Weights.DEFAULT if pretrained else None
        model = models.resnet18(weights=weights)
        model.fc = nn.Linear(model.fc.in_features, num_classes)
    elif name == "densenet121":
        weights = models.DenseNet121_Weights.DEFAULT if pretrained else None
        model = models.densenet121(weights=weights)
        model.classifier = nn.Linear(model.classifier.in_features, num_classes)
    else:
        raise ValueError("model must be resnet18 or densenet121")
    return model

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", required=True)
    p.add_argument("--model", choices=["resnet18", "densenet121"], required=True)
    p.add_argument("--epochs", type=int, default=3)
    p.add_argument("--batch-size", type=int, default=2)
    p.add_argument("--lr", type=float, default=1e-4)
    p.add_argument("--image-size", type=int, default=128)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--workers", type=int, default=0)
    p.add_argument("--pretrained", action="store_true")
    args = p.parse_args()
    seed_everything(args.seed)

    root = Path(args.data).expanduser()
    if not root.is_dir(): raise SystemExit(f"Dataset folder not found: {root}")
    expected = {"MildDemented","ModerateDemented","NonDemented","VeryMildDemented"}
    missing = sorted(x for x in expected if not (root/x).is_dir())
    if missing: raise SystemExit(f"Missing class folders {missing} in {root}")

    norm = transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])
    train_tf = transforms.Compose([
        transforms.Grayscale(num_output_channels=3),
        transforms.Resize((args.image_size,args.image_size)),
        transforms.RandomHorizontalFlip(0.5), transforms.RandomRotation(5),
        transforms.ToTensor(), norm])
    eval_tf = transforms.Compose([
        transforms.Grayscale(num_output_channels=3),
        transforms.Resize((args.image_size,args.image_size)),
        transforms.ToTensor(), norm])

    base = datasets.ImageFolder(str(root), transform=eval_tf)
    targets = np.asarray(base.targets); all_idx = np.arange(len(targets))
    train_val_idx, test_idx = train_test_split(all_idx, test_size=0.15, random_state=args.seed, stratify=targets)
    train_idx, val_idx = train_test_split(train_val_idx, test_size=0.1764705882, random_state=args.seed, stratify=targets[train_val_idx])
    augmented = datasets.ImageFolder(str(root), transform=train_tf)
    train_ds, val_ds, test_ds = Subset(augmented, train_idx.tolist()), Subset(base,val_idx.tolist()), Subset(base,test_idx.tolist())

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    pin = device.type == "cuda"
    loader_args = dict(batch_size=args.batch_size, num_workers=args.workers, pin_memory=pin)
    train_dl = DataLoader(train_ds, shuffle=True, **loader_args)
    val_dl = DataLoader(val_ds, shuffle=False, **loader_args)

    model = make_model(args.model, len(base.classes), args.pretrained).to(device)
    loss_fn = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr)
    out = Path("outputs") / args.model
    out.mkdir(parents=True, exist_ok=True)
    best_acc = -1
    history = {"epoch": [], "train_loss": [], "train_accuracy": [], "validation_loss": [], "validation_accuracy": []}
    print(f"Model={args.model} | device={device} | classes={base.classes} | split={len(train_ds)}/{len(val_ds)}/{len(test_ds)}", flush=True)
    print("WARNING: image-level split; participant-level leakage may occur if multiple images belong to one person.", flush=True)

    for epoch in range(1, args.epochs+1):
        model.train(); total_loss=0.; correct=0; seen=0; start=time.time()
        for x,y in tqdm(train_dl, desc=f"{args.model} epoch {epoch}/{args.epochs}", unit="batch", dynamic_ncols=True):
            x=x.to(device,non_blocking=pin); y=y.to(device,non_blocking=pin)
            optimizer.zero_grad(set_to_none=True)
            logits=model(x); loss=loss_fn(logits,y); loss.backward(); optimizer.step()
            n=y.size(0); total_loss += loss.item()*n; correct += (logits.argmax(1)==y).sum().item(); seen+=n
        train_loss=total_loss/seen; train_acc=correct/seen
        model.eval(); vl=0.; vc=0; vs=0
        with torch.no_grad():
            for x,y in tqdm(val_dl, desc="Validation", unit="batch", dynamic_ncols=True):
                x=x.to(device,non_blocking=pin); y=y.to(device,non_blocking=pin)
                logits=model(x); loss=loss_fn(logits,y); vl += loss.item()*y.size(0); vc += (logits.argmax(1)==y).sum().item(); vs+=y.size(0)
        val_loss=vl/vs; val_acc=vc/vs
        history["epoch"].append(epoch); history["train_loss"].append(train_loss); history["train_accuracy"].append(train_acc)
        history["validation_loss"].append(val_loss); history["validation_accuracy"].append(val_acc)
        print(f"Epoch {epoch}: train_loss={train_loss:.4f} train_acc={train_acc:.4f} val_loss={val_loss:.4f} val_acc={val_acc:.4f} time={time.time()-start:.1f}s", flush=True)
        if val_acc > best_acc:
            best_acc=val_acc
            torch.save({"model_state_dict":model.state_dict(),"class_names":base.classes,"image_size":args.image_size,"architecture":args.model,"seed":args.seed}, out/"best_model.pth")
            print(f"Saved best checkpoint: {out/'best_model.pth'}", flush=True)
        (out/"history.json").write_text(json.dumps(history,indent=2),encoding="utf-8")
    print("Training finished. Best validation accuracy:", best_acc)
    print("Next run ensemble.py from the project root after both backbones finish.")

if __name__ == "__main__": main()

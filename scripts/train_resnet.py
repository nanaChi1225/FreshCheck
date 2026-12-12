"""Train one variant at a time. Default to a single small smoke epoch."""
import argparse
import csv
import hashlib
import json
import os
import platform
import sys
from time import perf_counter
from pathlib import Path
from uuid import uuid4

import torch
import torchvision
from torch.utils.data import DataLoader

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from freshcheck.config import DEFAULTS, ROOT, directory, read_config
from freshcheck.device import select_device, use_amp
from freshcheck.evaluate import evaluate, prediction_rows
from freshcheck.labels import LABELS
from freshcheck.manifest import PREDICTION_FIELDS, validate_manifest
from freshcheck.reproducibility import seed_all
from freshcheck.resnet import Photos, build, optimizer, training_mode
from freshcheck.splits import load


@torch.inference_mode()
def predict(model, loader, device, expected):
    model.eval()
    probs = [model(x.to(device)).softmax(1).cpu() for x, _ in loader]
    return prediction_rows(expected, torch.cat(probs).numpy())


def run(args, variant):
    config = read_config("resnet.yaml")
    if not args.full:
        config.update(epochs=1, batch_size=6)
    elif args.epochs is not None:
        config["epochs"] = args.epochs
    if args.batch_size:
        config["batch_size"] = args.batch_size
    seed_all(args.seed)
    device = select_device(args.device)
    train, val = load("train", 0 if args.full else 2), load("val", 0 if args.full else 1)
    rows = train + val
    validate_manifest(rows)
    expected = validate_manifest(val)
    root = Path(os.getenv("FRESHCHECK_KAGGLE_DIR", ROOT/"dataset"))
    weights = None if args.random_smoke else directory("checkpoint_dir")/"resnet18-f37072fd.pth"
    model = build(variant, weights).to(device)
    opt = optimizer(model, config)
    amp = use_amp(device)
    scaler = torch.amp.GradScaler("cuda", enabled=amp)
    generator = torch.Generator().manual_seed(args.seed)
    batch = config["batch_size"]
    train_loader = DataLoader(Photos(train, root, variant, config, True), batch_size=batch,
                              shuffle=True, generator=generator, num_workers=args.workers)
    val_loader = DataLoader(Photos(val, root, variant, config, False), batch_size=batch,
                            shuffle=False, num_workers=args.workers)
    mode = "full" if args.full else "smoke"
    out = directory("results_dir") / f"{variant}-{mode}-{uuid4().hex}"
    out.mkdir(parents=True)
    config.update(model=variant, mode=mode, seed=args.seed, device=str(device), amp=amp,
                  python=platform.python_version(), torch=str(torch.__version__),
                  torchvision=str(torchvision.__version__), cuda=torch.version.cuda,
                  weights_sha256=hashlib.sha256(weights.read_bytes()).hexdigest() if weights else None,
                  train_n=len(train), val_n=len(val), classes=LABELS, workers=args.workers,
                  rows_sha256=hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest())
    (out/"config.json").write_text(json.dumps(config, indent=2))
    print(out, device, flush=True)
    if not args.full:
        before = {name:t.detach().cpu().clone() for name,t in model.state_dict().items()}
    best, best_epoch = -1., 0
    for epoch in range(1,config["epochs"]+1):
        start = perf_counter()
        training_mode(model, variant)
        total = 0.
        for step,(x,y) in enumerate(train_loader,1):
            opt.zero_grad(set_to_none=True)
            with torch.autocast(device_type="cuda", enabled=amp):
                loss = torch.nn.functional.cross_entropy(model(x.to(device)), y.to(device))
            if not torch.isfinite(loss):
                raise ValueError("Non-finite loss")
            scaler.scale(loss).backward()
            scaler.step(opt)
            scaler.update()
            total += loss.item()*len(x)
            if step % 50 == 0:
                print(f"Epoch {epoch} batch {step}/{len(train_loader)} after {perf_counter()-start:.1f}s", flush=True)
        train_time = perf_counter()-start
        if not args.full:
            changed = {k for k,t in model.state_dict().items() if not torch.equal(before[k],t.cpu())}
            assert "fc.weight" in changed
            if variant=="M3":
                assert all(k.startswith("fc.") for k in changed)
            else:
                assert "conv1.weight" in changed
        preds = predict(model,val_loader,device,expected)
        score = evaluate(preds,expected)["macro_f1"]
        log = dict(epoch=epoch, train_loss=total/len(train), val_macro_f1=score,
                   train_seconds=train_time, epoch_seconds=perf_counter()-start)
        with (out/"history.jsonl").open("a") as f:
            print(json.dumps(log),file=f)
        if args.full:
            print(log,flush=True)
        if score>best:
            best, best_epoch = score, epoch
            torch.save(model.state_dict(),out/"best.pt")
            saved = preds
        if epoch-best_epoch >= config["patience"]:
            break
    model.load_state_dict(torch.load(out/"best.pt",map_location=device,weights_only=True))
    preds = predict(model,val_loader,device,expected)
    if any(abs(a[k]-b[k])>1e-5 for a,b in zip(saved,preds,strict=True) for k in PREDICTION_FIELDS[2:]):
        raise ValueError("Reloaded validation predictions differ")
    metrics = evaluate(preds,expected,[i/100 for i in range(20,101)])
    metrics["best_epoch"] = best_epoch
    (out/"metrics.json").write_text(json.dumps(metrics,indent=2,allow_nan=False))
    with (out/"val.csv").open("x",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=PREDICTION_FIELDS)
        writer.writeheader()
        writer.writerows(preds)
    print(variant,mode,"reloaded",len(preds),"predictions",flush=True)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model",choices=["M3","M4","M5"])
    parser.add_argument("--device",default=DEFAULTS["device"])
    parser.add_argument("--seed",type=int,default=DEFAULTS["seed"])
    parser.add_argument("--batch-size",type=int)
    parser.add_argument("--epochs",type=int,help="Override the epoch cap for a full split run")
    parser.add_argument("--workers",type=int,default=0)
    parser.add_argument("--full",action="store_true")
    parser.add_argument("--random-smoke",action="store_true")
    args = parser.parse_args()
    if args.epochs is not None and (not args.full or args.epochs < 1):
        parser.error("--epochs requires --full and a positive integer")
    if args.full and (not args.model or args.random_smoke):
        parser.error("Full training requires one model and ImageNet weights")
    for name in ([args.model] if args.model else ["M3","M4","M5"]):
        run(args,name)

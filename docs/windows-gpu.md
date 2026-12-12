# Windows CUDA handoff

Use only an authorized workstation, private storage and an approved session.
The training archive is private. Confirm dataset permissions before transfer.
Keep personal GitHub tokens off shared machines. An offline code ZIP also works.

1. Clone the code or extract the code ZIP into a dedicated folder. Extract
   FreshCheck-training.zip at its root. Expect dataset/train, data/metadata
   with train.csv and val.csv, and checkpoints/resnet18-f37072fd.pth.
2. Open PowerShell there and activate an approved Python 3.11 environment.
   Check the existing GPU environment before installing anything.

```powershell
nvidia-smi --query-gpu=name,driver_version,memory.total,memory.free,utilization.gpu --format=csv
python --version
python -c "import torch, torchvision; print(torch.__version__, torchvision.__version__, torch.version.cuda, torch.cuda.is_available())"
python scripts/check_environment.py
python scripts/check_training_data.py
```

Use requirements-prep.txt for non-torch dependencies in a dedicated environment
after approval. Use compatible CUDA torch and torchvision builds. Do not change
drivers. If CUDA is unavailable stop before training. Check both free memory
and permission to use the GPU. The verifier checks all image hashes, the exact
SVM manifest fingerprint, weights and project disk space.

```powershell
python scripts/train_resnet.py --device cuda
```

This runs one small smoke epoch per variant. Confirm successful reloads and
the recorded device. After explicit full-run approval, run sequentially in a
persistent logged-in session. Check the exit status before each next command.

```powershell
python scripts/train_resnet.py --model M3 --device cuda --full
python scripts/train_resnet.py --model M4 --device cuda --full
python scripts/train_resnet.py --model M5 --device cuda --full
```

Copy the three results/*-full-* directories back through approved storage.
Keep the model, validation CSV, metrics, history and configuration together.
No test data is required. If necessary, reduce --batch-size consistently
across variants and document the change. CUDA performance is unmeasured.

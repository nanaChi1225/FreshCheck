# FreshCheck

CS 441 project on visible spoilage in apples, bananas and oranges. The six labels describe appearance only. They cannot establish food safety.

**Team start:** [December 13 handoff](HANDOFF.md) · [Validation report](reports/validation/README.md) · [Data card](docs/DATA_CARD.md)

The primary study uses seed 441. Additional seeds measure stability.
The [independent evaluation](reports/independent/README.md) is complete.
All five models used the same 293 reviewed web photos and their original
validation-selected thresholds. Keep this split out of model selection.

For analysis install
requirements-analysis.txt in addition to platform-specific torch and
torchvision. For collection also install requirements-collection.txt.

## Phase 1 setup

Run commands from the repository root. Use Python 3.11. The current Mac
environment was created from the existing cs441 interpreter with
`python -m venv --system-site-packages .venv`. It inherits packages from
that environment, including torch and torchvision. Local installs stay in
.venv. Activate with `source .venv/bin/activate` on macOS/Linux or
`.venv\Scripts\Activate.ps1` in Windows PowerShell.

For a fresh checkout with uv installed, create an isolated environment:

```sh
uv venv --python 3.11
uv sync --locked --inexact
```

Alternatively create and activate a Python 3.11 venv and run
`python -m pip install -r requirements.txt`. The lock and requirements
cover core dependencies only. Install a compatible torch/torchvision
pair separately in a clean environment using the approved platform build
for CPU, Apple Silicon or CUDA. The Mac used torch 2.15.0 and torchvision
0.29.2. Avoid exact sync on an environment with separate ML packages.

After activation:

```sh
python scripts/check_environment.py
python -m pytest -q
```

The check runs four integers on the selected device. Set device in
configs/default.yaml to auto, cpu, mps or cuda. Only CUDA enables AMP.
Seeding does not guarantee identical results across hardware.

## Data contract

Paths resolve relative to the checkout. Override with FRESHCHECK_DATA_DIR,
FRESHCHECK_RESULTS_DIR or FRESHCHECK_CHECKPOINT_DIR. Runtime directories
are local and may need creation on fresh checkouts.

Use configs/classes.yaml for every class index. Read metadata CSV files
with csv.DictReader. See src/freshcheck/manifest.py for FIELDS. Use
train, val, development or test. Keep exclusions and ambiguous candidates
in a separate review log. Use unknown for unavailable optional metadata.
Assign group_id after reviewing related images. Run validate_manifest on
all splits together before freezing. It checks declared identifiers and
hashes. It cannot verify image contents, human review or source rights.

Validate each prediction file against the ID-to-class mapping for its
own split. Use exactly this header:

```csv
image_id,y_true,y_pred,confidence,p0,p1,p2,p3,p4,p5
```

Use integer IDs, first maximum for ties and maximum probability for confidence.
Keep abstention separate. Select models and thresholds on validation or a
separate development set only. Keep the independent test locked.

## Phase 2 candidate review

With the environment activated, install requirements-collection.txt if needed.
Run `python scripts/review.py` and open review.html locally. Rebuild after
adding downloaded candidates. Browser imports remain local to the current tab.
Keep originals and export before closing or refreshing. Use a separate export
per reviewer. Suggested labels are search hints and can bias reviewers.

- For your own photos select a batch suggestion or leave it blank.
- Click a Google Images query to prefill the suggestion. Check the original
  site, record its page URL, direct image URL and license, then import one
  downloaded photo. Keep originals alongside exported CSVs. Do not publish unverified images.
- Check origin and visible condition individually. Use Confirm checked photos
  to accept checked pending items together. Use Ambiguous for unclear cases.
- CSV exports include unresolved items with blank labels. They are review logs.
  Curate and adjudicate them before building manifests. Independent manifests
  require status=confirmed, annotator_ids and pipe-separated annotator_labels.
  Check provenance, licensing and near duplicates separately.
- Define simple as a plain surface without distracting objects, cluttered as
  competing objects or patterns. Normal lighting clearly shows surface detail.
  Challenging lighting includes deep shadow, glare or strong color casts.
  Use unknown where evidence is insufficient.

The limited pilot uses source pages in configs/pilot.json. After rate limits
clear, use `python scripts/pilot.py --one` first. Stop on 429. Inspect one
successful record before continuing. Run `node tests/review.cjs` after
generating the sheet to check review transitions.

## Kaggle inventory and grouped split

Install requirements-prep.txt in the activated environment. Place the extracted
train and test folders under dataset/. For another location pass --root PATH
to audit_kaggle.py and set FRESHCHECK_KAGGLE_DIR for smoke_svm.py.
Kaggle manifest paths are relative to that dataset root. Use a fresh
FRESHCHECK_DATA_DIR for a new inventory. Scripts create CSVs exclusively
to avoid overwriting previous work.

```sh
python scripts/audit_kaggle.py --smoke
python scripts/audit_kaggle.py
python scripts/check_pairs.py
python scripts/prepare.py --smoke
python scripts/prepare.py
python scripts/smoke_svm.py
```

Only the outer training tree enters splitting. Group by original class folder
and screenshot filename after removing transform prefixes. Connect families
with any 64-bit DCT pHash pair at Hamming distance at most four and take
connected components. Select the most class-balanced validation fold of five
(seed 441, minimum summed squared deviations from 20% per class).
Inspect kaggle_review.csv manually. Hash similarity is a precaution, not
confirmation of duplication. Both splits contain pre-existing augmentations.
The SVM smoke script checks interfaces only. No performance claims.

## Validation and SVM runs

Use `python scripts/train_svm.py` for a small CPU integration check.
After compute approval, append `--full --kernel linear --C 1` for one
configuration on the complete training and validation manifests. An RBF
run accepts `--kernel rbf --gamma scale` or numeric gamma. Each run
writes config, fitted estimators, validation probabilities and metrics
to its own results directory. M1 consumes the first 1024 histogram bins,
M2 includes the last 10 LBP bins. Scaling and sigmoid calibration use
three grouped training folds. Average the three calibrated predictors.
Compare validation macro-F1 across configurations before locking choices.

For all models use freshcheck.evaluate.prediction_rows in manifest order.
For saved CSVs pass csv.DictReader and validated manifest ID mapping to
freshcheck.evaluate.evaluate. Fruit uses summed probabilities by fruit.
Spoilage uses total spoiled probability >= 0.5. Coverage uses maximum
six-class probability >= threshold. Accepted accuracy is six-class accuracy.
False-fresh counts use accepted spoiled samples predicted fresh by the
binary rule. Undefined selective accuracy is null. No threshold is locked.

## Previous Openverse pilot (inactive)

Install both prep and collection requirements. Run
`python scripts/openverse_pilot.py --one` for one attempt and remove
`--one` for the approved two-per-query pilot. Run
`python scripts/audit_candidates.py` against the Kaggle inventory, then
`python scripts/review.py`. Keep the JSON sidecars with original photos.
Review source, creator, license and task suitability manually before use.

## Built-in image search pilot

The current local queue uses scripts/image_search.py and its --fallback
option with curated URL lists in configs/. The cap is two per suggestion
and 12 overall. Source links and unknown license status are recorded.
Use python scripts/audit_candidates.py and python scripts/review.py
after collection. Review each original page and licensing before inclusion.
Do not redistribute the review page or private images. Save review CSV
before refresh. Search suggestions are not annotations.

## Expanded private review queue

Built-in image search records are kept locally in data/metadata/search_*.jsonl.
Each record contains a query, suggested_label, source_page_url and image_url.
Review queued sources before use. The private queue and image files are
excluded from Git. The collector checks image-host robots rules, avoids
redirects, requires a decoded JPEG, PNG or WebP of at least 224 pixels on
each side and caps each suggestion at 50. Run one collector at a time.

```sh
python scripts/collect_batch.py --limit 6
python scripts/audit_candidates.py
python scripts/review.py --per-class
node tests/review.cjs
```

The default process attempts one URL per image host across runs. The optional
--revisit flag allows a separate pass on previously successful hosts only
for additional distinct sources, subject to a maximum of three saved files
per host. Failed hosts remain excluded. Keep data/metadata/candidate_attempts.jsonl
to resume. The image-host check does not verify reuse rights or task suitability.

Use review.html for the combined sheet or data/review/*.html for smaller
private sessions. Reopen the generated files after a rebuild. Export before
closing each sheet. Use a separate reviewer ID per person. Include plausible
single-target photos only after checking original context, provenance, rights,
and any pairs in data/metadata/candidate_pairs.csv. Exclude ML mirrors,
synthetic images, illustrations, unrelated produce and uncertain provenance.
Keep ambiguous conditions separate. Suggestions are visible to reviewers.
Record this potential source of bias when reporting agreement.

## ResNet-18

See [Windows GPU handoff](docs/windows-gpu.md). Use requirements-prep.txt
and compatible torch/torchvision packages. Place the official ImageNet
[ResNet-18 weights](https://download.pytorch.org/models/resnet18-f37072fd.pth)
in checkpoints/. Run from the project root:

```sh
python scripts/check_training_data.py
python scripts/train_resnet.py --device mps
```

The default smoke uses 12 train and 6 validation samples, one epoch. Full
runs require --full and --model M3, M4 or M5. M3 freezes the backbone
including BatchNorm statistics. M4 and M5 fine-tune all layers. All training
variants use horizontal flips. M5 also uses mild brightness/contrast jitter
and occasional blur. Validation uses deterministic resizing and ImageNet
normalization. Select by validation macro-F1 with patience 4, up to 15 epochs.
Each run saves its best weights and verifies reloaded predictions. Only CUDA
uses AMP. No final test input is accepted by the training split loader.

### Verify validation runs

Run the comparison with four explicit local run directories in this order:
the shared SVM run, then one full run per CNN. Replace the example paths.

```sh
python scripts/compare_validation.py results/svm-full-ID results/M3-full-ID results/M4-full-ID results/M5-full-ID
```

The comparison verifies the manifest fingerprint, class order and saved
metrics. It also checks the selected epoch against the validation history.
The CSV epoch_seconds column sums training and validation durations across
all epochs. Exclude the M3 timing trial from the full-schedule comparison.

### Remaining evaluation tooling

Run the primary analysis from existing artifacts with the handoff instructions.
For training repeats use the exact original group split and the following
command once per M4/M5 and 42/2026 combination after compute approval:

```sh
python scripts/train_resnet.py --device mps --full --model M4 --workers 2 --seed 42
```

Use `python scripts/seed_report.py` after all six M4/M5 runs exist locally.
It checks consistent full-run settings, validation IDs, metrics and peak epochs.
The summary uses the arithmetic mean and sample SD (denominator n−1).
The primary evaluation archive deliberately excludes the additional seed
checkpoints. The committed seed tables and histories are enough to inspect
repeatability without running the additional training jobs.

The reports use the explicit run names in scripts/validation_report.py.
For a new experiment, set its own list of run names and use a new --out
directory. Preserve the team's original policy file. The optional local
`python scripts/pack_evaluation.py` command builds the image-free evaluation
bundle from the primary runs and refuses to overwrite an existing archive.

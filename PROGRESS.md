# FreshCheck progress

## 2026-12-12 | Phase 0 and Phase 1 complete

- Reviewed AGENTS.md and the seven-page proposal. Initially no Git repo.
  Initialized local main. No remote configured. Proposal excluded from Git
  because it contains personal details.
- Apple M2 Pro, 32 GiB, macOS 26.6.2. Python 3.11.16, uv 0.13.14,
  torch 2.15.0 and torchvision 0.29.2. Local venv inherits cs441.
  Core dependencies locked separately from hardware-specific packages.
- Added canonical labels, configurable paths, device selection, seed helper,
  manifest and prediction validators. Default seed 441 is provisional.
- `.venv/bin/python -m pytest -q` passed 17 tests (2 config, 4 device
  and seed, 11 manifest and prediction). Fixtures only.
- `.venv/bin/python scripts/check_environment.py` returned 14 on CPU
  inside sandbox and 14 on MPS outside sandbox. AMP disabled on both.
  CUDA priority tested with mocks. Windows/Linux and CUDA unverified.
- `.venv/bin/uv lock --check --offline --cache-dir .uv-cache` passed.
- No images collected, training runs, metrics or test evaluations.

## Pending

1. Confirm Kaggle URL, license, classes, counts and original split. Agree
   on permitted web sources and review criteria before a small pilot.
2. Implement collection, review, duplicate grouping and split preparation.
   Target 120–180 verified independent test images. Freeze before evaluation.
3. Build shared evaluation and M1/M2 SVM baselines, then M3–M5 ResNet-18.
   Select checkpoints by validation Macro-F1. Lock thresholds before test.
4. Compare M2 vs M5 and M4 vs M5 with paired uncertainty analysis.
   Report coverage, false-fresh decisions and subgroup counts.
5. Confirm course timezone, AI disclosure, team roles and submission links.
   Reserve December 13 for reporting and student-created video.

Remote GPU permission and hardware remain unknown. No remote work started.

## Phase 2A in progress | 2026-12-12

- Approved Commons pilot capped at two per query. Selected 12 candidate
  page links from web search. First single-item attempt stopped on HTTP 429.
  Zero images saved. Remote download and metadata extraction remain unverified.
- Generated local review.html. Supports query hints, batch suggestions, manual
  correction, checked-only confirmation, ambiguous/excluded states and CSV.
  No labels or study results collected. Browser state is temporary.
- Python suite passed 19 tests. Node mock DOM review transitions passed.
  Full browser workflow, adjudication, perceptual deduplication, curation,
  and dataset preparation are pending.

## Kaggle source review | 2026-12-12

- Proposal match: Sriram Reddy Kalluri, [Fruits fresh and rotten for classification](https://www.kaggle.com/datasets/sriramr/fruits-fresh-and-rotten-for-classification).
- [Public Kaggle metadata](https://www.kaggle.com/api/v1/datasets/view/sriramr/fruits-fresh-and-rotten-for-classification) returned version 1, totalBytes 1949616736, licenseName Unknown and no file entries in the view response.
- [Secondary inventory](https://github.com/sandesh5400/Freshness-Detection-for-Fruits-CNN#dataset) reports 10,901 train and 2,698 test across six classes. Counts and duplicates remain unverified locally.
- No dataset downloaded. Resolve permitted use and get download approval first. If used, group related training images before train/validation splitting. Exclude the Kaggle test split from final evaluation. Do not redistribute the images.

## Local Kaggle audit and grouped preparation | 2026-12-12

- User supplied dataset/. Both copies matched SHA256 for all 13,599 PNGs.
  Kept both on disk, ignored in Git. Outer copy decoded without errors,
  13,599 distinct SHA256 values. License remains unknown.
- Outer train 10,901, Kaggle test 2,698. All 1,310 test filename families
  occurred among the 1,511 training families. Kaggle test excluded from ML.
- Approved grouping by family plus pHash distance <=4. 431 cross-family
  pairs flagged including 107 across labels. Manual inspection pending.
  All pairs and families checked for split isolation. No labels changed.
- Seed 441, train 8,725 (1,003 groups), val 2,176 (238 groups).
  In class ID order train counts 1355/1876/1266/1780/1173/1275,
  validation 338/466/315/444/293/320.
- README sequence passed including 24-file audit smoke and 152-row split smoke.
  M1 HSV 16x8x8, M2 adds 10-bin uniform LBP on square 3x3 neighborhoods.
  Linear SVC C=1, training-only scaling. Smoke 30 train and 12 validation
  images, both passed. Python suite 19 passed. No performance evaluation.
- Pending manual pair review, usage clarification, full evaluation and runs.

## SVM and shared evaluation | 2026-12-12

- Commons file page accessible. upload.wikimedia.org returned 429 again
  after a bounded Retry-After delay. Stopped with zero saved candidates.
- Added shared metrics and validation-only trainer. Linear C=1 CPU smoke,
  seed 441, 72 train / 18 validation, training-only three-fold grouped
  sigmoid calibration. Run svm-smoke-df359d2c376f478bbe04796df54807a3.
  Reloaded both estimators and reproduced probabilities and JSON metrics.
  20 Python tests passed. No full run, model selection or locked threshold.
- Next decisions: alternate permitted collection source, approval for full
  CPU runs and confirmation of permitted dataset use. Pair review pending.

## Full CPU validation and Openverse pilot | 2026-12-12

- Approved run svm-full-db67007ee4dd45a79c707940df4c1d16. Linear C=1,
  three grouped calibration folds, seed 441, 8725 train and 2176 validation.
  Recomputed all metrics from prediction CSVs and checked probabilities for
  22 rows per reloaded model. 20 Python tests and Node review checks passed.
- Validation only. No threshold locked. No independent test predictions.

| Model | Accuracy | Macro F1 | Fruit accuracy | Freshness accuracy | Spoiled precision | Spoiled recall | False fresh |
|---|---:|---:|---:|---:|---:|---:|---:|
| M1 | 84.05% | 0.8400 | 88.10% | 92.74% | 92.47% | 94.88% | 63 |
| M2 | 89.48% | 0.8928 | 93.66% | 94.12% | 95.24% | 94.31% | 70 |

- M2 at exploratory 0.50 threshold rejected 140, covered 93.57%,
  accepted accuracy 92.39%, 50 accepted false-fresh decisions.
- Openverse Flickr pilot saved 12 photos with creator, license and source
  metadata, two per query. No SHA256 or pHash distance <=4 flags within
  candidates or against Kaggle inventory. Review still required. Some
  titles suggest peels or prepared foods. Zero human-confirmed labels.
  Review before scaling. Kaggle license remains unknown.

## Source change | 2026-12-12

- Removed the 12 Openverse pilot JPEGs and 12 matching sidecars after
  checking provider, timestamp and SHA256. Regenerated the review page
  with no embedded photos. Kaggle data and trained models retained.
- Google Images manual discovery is active. Six bilingual query pairs,
  source capture, local import and reviewer CSV. Opened the first search.
  No Google photos imported or verified yet. No API key or paid service.

## Google selection session | 2026-12-12

Opened the local review sheet and Google Images for moldy apples.
Google result URLs containing imgrefurl and imgurl can prefill both
source fields. Browser import and CSV logic passed Node mock tests.
No API credentials detected in environment. No photos imported.

## Built-in image search pilot | 2026-12-12

- User approved built-in search. Commons rate limited again. Downloaded
  12 JPEGs from other public sources, two per suggested class. No prior
  Openverse hash prefix matched. Each has its own source page and sidecar.
- All 12 pending human review with unknown license. Private review only.
  No verified test labels. No SHA256 or pHash distance <=4 hits against
  the Kaggle inventory or within the new batch. This cannot rule out leakage.
- Rebuilt review.html with 12 previews. Node mock checks and 20 Python
  tests passed. Await source, rights and label review before scaling.

## Expanded private candidate collection | 2026-12-12

- Retained the 12 built-in search pilot records and added 288 pending
  photos from multilingual built-in image searches. No Google provider
  attribution assumed. All 300 have distinct source page URLs, image
  hostnames and SHA256 IDs. No previous Openverse ID prefix matched.
- 50 suggestions per class. All 300 license fields unknown, no human
  labels, no frozen test set. Review provenance, usage rights and quality
  before inclusion. Record exclusions and group shared origins.
- python scripts/audit_candidates.py flagged one within-queue pair at
  distance 2 under spoiled_orange, none against Kaggle at distance <=4.
  Retained and marked both for manual review. Hash screening is incomplete
  evidence. Distinct hosts do not guarantee independent observations.
- python scripts/review.py --per-class generated the combined and six
  class sheets. Verified 50 records each, same 300 IDs as combined sheet,
  two warning cards. node tests/review.cjs passed and pytest passed 20.
  No training, tuning or model inference on these candidates.

## ResNet-18 implementation and private handoff | 2026-12-12

- Verified ImageNet weights. Shared split loader across SVM and CNN.
  Verified 10,901 local image hashes and exact SVM split fingerprint.
- python scripts/train_resnet.py --device mps passed M3, M4 and M5 with
  12 train, 6 validation, one epoch each. M3 also passed CPU smoke.
  Frozen backbone state stayed fixed for M3. M4/M5 updated conv1.
  Reloaded best checkpoints reproduced validation predictions. 24 tests passed.
- Local private training ZIP passed CRC checks for 10,904 entries.
  No full CNN runs, CUDA measurements, remote access or pushes.

## GitHub setup | 2026-12-12

Created private repository nanaChi1225/FreshCheck and connected origin.
Initial checks passed (24 Python tests and Node review checks). Keep
datasets, credentials, generated reviews, results and weights local.

# FreshCheck progress

## Current status

The [independent test](reports/independent/README.md) is complete.
Use the frozen results for reporting. Do not tune or repeat review on this split.
[Validation results](reports/validation/README.md) are available separately.

## 2026-12-12 | Frozen independent evaluation

The team confirmed non-ML provenance and internal course use. Of 300 web
candidates, 293 were included, five excluded and two left pending.
No retained hash flags within test or against the Kaggle inventory.
Ran prepare_test.py audit and freeze, evaluate_locked.py preflight and
--final on CPU (seed 441), then plot_results.py. Rechecked the lock,
review hash, files and prediction metrics. M3 scored 240/293. M5 gained
2.05 points over M4 (adjusted p = 0.286). No test-based tuning.
Local run: results/independent-f85de14f4b3f4840a5a0b6b6cc75863e.
Next, integrate findings into the report and verify submission links.
Earlier entries are historical.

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

## Local M3 timing trial | 2026-12-12

- Run M3-full-fa5ba0405d274b598c84aeb2d83343bd. Command: python scripts/train_resnet.py --device mps --model M3 --full --epochs 1 --workers 2
- One epoch only, frozen ImageNet backbone, batch 32, seed 441. Training
  31.37 s, epoch including validation 49.46 s, command 71.30 s including
  reload and prediction verification. macOS time -l peak footprint
  1,626,572,528 bytes (not total unified GPU memory).
- Recomputed metrics from 2,176 validation CSV rows. Accuracy 96.7371%,
  Macro-F1 0.967422, spoiled recall 99.1057%,
  false fresh 11. 24 unit tests passed.
- No independent test access, full schedule, M4 or M5 timing runs.

## Full local MPS runs | 2026-12-12

Ran python scripts/train_resnet.py --model MODEL --full --device mps --workers 2
sequentially for M3, M4 and M5. Seed 441, batch 32, 15-epoch cap,
patience 4, no AMP. All stopped early. Total recorded epoch time 1301.4 s
including validation, excluding process setup and final reload.

| Model | Run | Epochs | Best | Accuracy | Macro-F1 | Spoiled recall | False fresh |
|---|---|---:|---:|---:|---:|---:|---:|
| M3 | M3-full-4c449e77a8a740b4a09e26d84e1ebe04 | 11 | 7 | 98.35% | 0.9832 | 99.43% | 7 |
| M4 | M4-full-4101cad5f43e4833a254fc30883f9cd9 | 5 | 1 | 99.08% | 0.9902 | 99.02% | 12 |
| M5 | M5-full-b2f723b681a144bb94d6f41c8e89cd21 | 6 | 2 | 99.26% | 0.9922 | 99.27% | 9 |

Each checkpoint reproduced its 2,176 validation predictions after reload.
scripts/compare_validation.py verified the split, class order, best epochs
and recomputed metrics across M1–M5. Output results/validation-e016e28b59344e159ccd6ca3c7134192.csv.
M5 had four more correct six-class predictions than M4. Single-seed
validation only. No significance or domain robustness claim. Independent
test remains unused. Abstention threshold is still open.

## December 12 handoff preparation

- See HANDOFF.md for team tasks, private inputs and validation-only vs
  final commands. Human labeling remains the critical dependency. The
  candidate collection has no approved independent manifest. No model
  has been evaluated on those photos.
- User confirmed seed 441 as primary and at least 90% validation coverage.
  Locked M1–M5 at 0.48, 0.53, 0.87, 0.97, 0.96 respectively. Threshold grid,
  tie rules, report tables, figures and caveats in reports/validation/.
- Validation paired accuracy differences with clustered inference:
  M5 minus M2 +9.79 pp, M5 minus M4 +0.18 pp. The latter interval includes zero.
  Seven M5 false-fresh errors survived rejection, all in one source group.
  Inspected one actual image from each of the two implicated orange groups.
- Isolation check: rebuilt all seed-441 report data from the private
  evaluation ZIP in a temporary folder. Files matched byte for byte.
  CPU deployment reproduced all five models on 12 validation examples.
  Freeze and final-report logic tested using isolated unit fixtures only.
- Additional M4 and M5 runs use 42 and 2026, with no changes to splits,
  checkpoints selected for test, or abstention policy.

## December 12 | Repeat runs complete

All four additional MPS jobs exited successfully, using batch 32,
two workers, 15 epochs maximum and patience four. Added runs took
2,099.52 seconds of recorded epoch time including validation.
All six runs passed scripts/seed_report.py checks for consistent settings,
split, best epoch and recomputed metrics.

| Model | Seed | Epochs | Best epoch | Accuracy | Macro-F1 |
|---|---:|---:|---:|---:|---:|
| M4 | 42 | 5 | 1 | 98.90% | 0.9873 |
| M5 | 42 | 7 | 3 | 99.63% | 0.9956 |
| M4 | 2026 | 7 | 3 | 99.31% | 0.9931 |
| M5 | 2026 | 11 | 7 | 99.68% | 0.9962 |

Across all three seeds, M4 accuracy was 99.10% ± 0.21 pp and M5
99.53% ± 0.23 pp (sample SD). Full results in reports/validation/.
Remaining experiments require independent human-reviewed images:
final M1–M5 comparison, domain gaps, test coverage and paired inference,
subgroup and actual test-error analysis. Source and rights review, team
contributions, course policy and submission checks remain open.

## December 12 | Report draft

- Filled the shared CS 441 template in a local Word copy. Exported a nine-page
  PDF with Word and checked section breaks. Markdown contains the answer text.
- See reports/FreshCheck-draft.docx and reports/FreshCheck-draft.pdf.
  The original Google Doc is unchanged. Verify final test results, contribution
  statements, private link access, AI disclosure and video URL before submitting.

## Private review kits | December 12

Prepared data/annotation-kits/FreshCheck-{Apple,Banana,Orange,All}.zip
locally. Each includes START-HERE.txt and offline preview pages. Checked
all 300 unique pending records, decoded every preview, checked JavaScript
syntax and verified ZIP integrity. No public upload. Use only in approved
review settings. Exports belong under data/reviews/ on the coordinator Mac.

## December 12 | Human review imports

Copied six original review CSVs into data/reviews/ without replacing images.
All 300 unique IDs matched local file hashes. There are 293 confirmed
records, five excluded and two pending (both spoiled-orange suggestions).
The 298 non-pending records are in data/metadata/adjudication.csv. Each
has one reviewer. See data/metadata/pending_reviews.csv for the remaining
two, including ec5a255edeb3, near match to confirmed d3f95bf192.
All 293 confirmed entries retain their suggested labels. Lighting and
license are unknown for all 293, background unknown for 290. Review sources,
permissions, exclusions and sampling before freeze. No final test run.

## December 12 | Private draft archive

Created data/FreshCheck-test.zip locally (83,509,470 bytes). Two-image
packaging smoke passed. Verified archive CRC, six original review logs,
and all 293 extracted images by SHA256 and decoding. Five excluded and two
pending images omitted. test_draft.csv is a candidate inventory only.
No freeze, final inference or upload. SHA256 of ZIP:
b919671a40e3a4a6cb11e441bfe74947e508544f1715f91d07ce03b517a0f492

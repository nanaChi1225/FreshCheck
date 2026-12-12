# FreshCheck | December 13 handoff

## Results available before review

All five models, three-seed M4/M5 validation, locked thresholds and evaluation
tools are complete. [Validation results](reports/validation/README.md) and
[seed table](reports/validation/seeds.csv) are ready. Next: [human review and
test freeze](HANDOFF.md#1-split-review-work-now). Independent test results
are pending. Earlier progress entries are chronological snapshots.

**Start with human review. Do not retrain or tune on independent photos.**
The five seed-441 models and decision thresholds are fixed. The test set
is not frozen. There are 300 unverified web candidates and no confirmed
independent results at this handoff.

- [Validation tables, figures and limitations](reports/validation/README.md)
- [Data card](docs/DATA_CARD.md) and [progress log](PROGRESS.md)
- [Frozen model and threshold choices](reports/validation/policy.json)

## 1. Split review work now

Suggested roles only. Assign one person per fruit and rotate second reviews.
Download a CSV from the private repository. Keep IDs as text.

| Queue | Web candidates | What to check |
|---|---:|---|
| [Apple](docs/review/apple.csv) | 100 | A visible target and unambiguous condition |
| [Banana](docs/review/banana.csv) | 100 | Ripening freckles alone do not establish spoilage |
| [Orange](docs/review/orange.csv) | 100 | Check ec5a255e and d3f95bf1 for shared origin |

1. Check the original page, rights and exact photo. Reject dataset mirrors,
   synthetic images, mixed targets or uncertain provenance. Twelve direct
   URLs were omitted to avoid embedding access parameters. If an exact
   photo cannot be matched, request local review by its ID or exclude.
2. Set reviewer to a stable pseudonym and status to confirmed, ambiguous,
   or excluded. Only confirmed records get a label. Allowed values are
   fresh_apple, spoiled_apple, fresh_banana, spoiled_banana, fresh_orange,
   spoiled_orange. For uncertain cases leave label empty. Never use model
   output or search terms as truth.
3. Record license, background (simple or cluttered), lighting (normal or
   challenging), and visible severity if known. Simple means no distracting
   objects. Challenging means glare, strong shadows or color cast. Keep
   unknown if uncertain. Preserve columns. Save UTF-8 CSV separately per
   reviewer. Review independently before discussing disagreements.
4. The original Mac can alternatively use data/review/*.html with embedded
   previews and visible suggestions. Export before closing. Do not commit
   private photos or these HTML sheets. For authorized self-captures use
   the local self-captured import and preserve the exact original bytes
   under data/raw/. Avoid identifying details. Keep the same fruit together.

## 2. Coordinator on the original Mac

Run from the repository root. Keep the existing .venv and private folders.
Collect exports under data/reviews/ (plural). Never put exports in docs/review/.
Use one final export per person per image, without overlapping duplicate logs.

```sh
source .venv/bin/activate
python scripts/evaluate_locked.py
python scripts/prepare_test.py draft
```

The first command after activation is a **validation-only** deployment check.
Drafting combines non-pending votes by image hash and restores local source
metadata. It does not freeze or evaluate anything. An existing draft is
protected. Retain original reviews and finish all imports before drafting.

Edit data/metadata/adjudication.csv in a CSV editor. Keep votes intact.
Use the include field for every reviewed row. Enter yes only after checking
the label, non-ML provenance and permission for study use. Set
provenance_verified and rights_reviewed to yes only when established.
Unknown license is not permission. Keep the exclusion_reason empty for
included cases. For others use no and record a specific exclusion_reason.
Resolve disputes with another human before drafting or exclude. A blank
majority label cannot be included without documented human adjudication.
Record actual single vs multiple reviews and agreement. Do not silently
discard dissenting votes. Keep context changes and adjudication notes.

Set a common group_id for all related source photos, repeated fruit or
near copies, including related self-captures. Use fruit_instance_id when
known. Prefer one example per source. Check the split and family counts
before locking. Target 120–180 balanced eligible photos, never pad counts.

```sh
python scripts/prepare_test.py audit
```

Review data/metadata/test_pair_review.json. Remove overlaps with Kaggle.
Exclude one of duplicate test photos or group related photos. Mark
pair_reviewed as distinct on the flagged row only after establishing
it is unrelated to every flagged match. Repeat audit until resolved.
Check for dependencies that hashes missed. Do not use predictions in review.

## 3. Only after the team approves the final manifest

```sh
python scripts/prepare_test.py freeze
python scripts/evaluate_locked.py --final
```

Freeze writes test.csv and test.lock.json once. See data/metadata/review_summary.json
for actual review and exclusion counts. Agreement here is the proportion
of photos with unanimous class votes among photos with two or more confirmed
votes. Ambiguous or excluded votes are omitted from that denominator.
Report the denominator and disputed review count together. The evaluator verifies the
frozen manifest, image hashes, policy, split and model hashes. Record its
printed results/independent-* directory. For example, replace RUN below.

```sh
python scripts/plot_results.py results/independent-RUN
```

Read summary.csv, coverage.csv, validation_minus_test.csv, classes.csv,
paired.csv, subgroups.csv, confusion.png and errors.csv (if any errors).
Differences are fractions. Multiply by 100 for percentage points. Inspect
actual errors using image IDs. Subgroups are descriptive. Report absent
self-captures or small strata honestly. No post-test threshold changes.
Keep private outputs local until an authorized release review.

## 4. Running on another authorized computer

The private Git repo includes code, plots and summary evidence. It does
not contain images, model weights or reviewer logs. On a fresh Python 3.11
environment install requirements-analysis.txt plus compatible torch and
torchvision as in README. Use an approved private channel to transfer
data/FreshCheck-evaluation.zip from the Mac (about 132 MiB, no photos).
Extract into a clean clone at the root. This includes only primary
checkpoints, prediction artifacts and training metadata. Use only trusted
joblib files. Never overwrite working metadata. The SHA256 is
f49b549f3fe91f3b9c21c9bd72b3b0a71c6944f1cfd4e030c814f2bdab9a725e.

To reproduce the seed-441 report from the bundle without training images:

```sh
python scripts/validation_report.py --out results/reproduced
python scripts/plot_results.py results/reproduced
```

The deployment check additionally needs the original dataset/train folder.
Final evaluation needs approved test files, sidecars and the lock. The
simplest route is to run it on the original Mac. The older training ZIP
is insufficient for final inference. Do not rely on the earlier code ZIP.

## 5. Submission checks

- Use the official report template. Include every member, contributions,
  page mappings, citations and required AI-use disclosure. Verify course
  timezone and AI rules with staff. Deadline listed as December 13, 2026,
  11:59 pm. No late days.
- Confirm graders can access the code and data card. A private URL alone
  does not grant access. Verify any shared links as the intended reader.
- Distinguish validation, repeated seeds and independent evaluation.
  Include uncertainty and limitations. Update actual sample counts.
- Students must create their own slides and 5–6 minute video.

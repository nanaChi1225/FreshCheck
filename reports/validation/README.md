# Validation evidence

These are checkpoint selection results on 2,176 Kaggle validation images
in 238 groups. They do not estimate independent real-world performance.

| Model | Accuracy | Macro-F1 | Spoiled recall | Threshold | Coverage | Accepted accuracy | False fresh, all → accepted |
|---|---:|---:|---:|---:|---:|---:|---:|
| M1 HSV | 84.05% | .8400 | 94.88% | .48 | 91.54% | 87.30% | 63 → 43 |
| M2 HSV + LBP | 89.48% | .8928 | 94.31% | .53 | 90.49% | 93.40% | 70 → 44 |
| M3 Frozen | 98.35% | .9832 | 99.43% | .87 | 91.77% | 100.00% | 7 → 0 |
| M4 Fine-tuned | 99.08% | .9902 | 99.02% | .97 | 90.90% | 99.80% | 12 → 4 |
| M5 Augmented | 99.26% | .9922 | 99.27% | .96 | 97.15% | 99.67% | 9 → 7 |

The seed-441 runs and SHA256 hashes are fixed in [policy.json](policy.json).
Higher coverage among accepted cases trades off with error risk. Choose
the maximum accepted six-class accuracy subject to at least 90% validation
coverage, breaking ties by higher coverage then lower threshold. The grid
is 0 plus 0.20–1.00 in 0.01 steps, with acceptance at or above the cutoff.
Coverage may differ on new data. Accuracy among accepted cases excludes
rejections. The binary freshness rule sums spoiled probabilities and treats
0.5 as spoiled. A false-fresh error is a spoiled example classified fresh
by this rule. Fruit prediction also marginalizes over freshness. Neither
rule necessarily matches the six-class argmax. Confidence is the maximum
six-class probability. Calibration on independent images is unknown.

![Coverage and accuracy](coverage.png)

## What changed

M2 improved six-class accuracy by 5.42 percentage points over M1 but
increased false-fresh errors. M4 improved accuracy over M3 while missing
more visibly spoiled examples. M5 had the highest overall validation accuracy.
M3 rejected 179 images to achieve zero observed accepted errors. It may
still fail under distribution shift.

The primary comparison is paired six-class correctness on the same IDs.
For validation we resampled **whole source groups** 10,000 times, preserving
all images per sampled group. Reported intervals are percentile intervals
for image-weighted accuracy differences. The two-sided group swap test
randomly exchanges predictions within each group as a unit under the
exchangeability null (10,000 draws, plus-one correction, seed 441). Holm
adjustment covers two pre-specified comparisons. Validation inference is
exploratory because the same split informed model selection.

| Difference | Gains / losses | Difference in pp | 95% CI in pp | Adjusted p |
|---|---:|---:|---:|---:|
| M5 minus M2 | 214 / 1 | +9.79 | +5.13 to +13.99 | 0.00020 |
| M5 minus M4 | 11 / 7 | +0.18 | −0.65 to +0.79 | 0.660 |

The validation data do not establish an augmentation advantage. For the
independent study use exact two-sided McNemar only with independent pairs.
If related examples remain, retain the group analysis and its assumptions.

![Learning curves](learning.png)

## Observed failure cases

All nine M5 false-fresh cases came from two spoiled-orange validation groups.
Seven from group prefix 329f6c78b8 exceeded 0.999 confidence and passed
the 0.96 threshold. The highest-confidence example (ID prefix b3df7f86825c)
is a rotated orange on a pale background with dark surface marks and a
rough light patch. Two errors in group 000a652443 were rejected (0.957
and 0.826). The translated example has large black borders. These are
visual observations, not evidence that the background caused the failures.
Repeated variants can magnify a single source error. No labels were changed.

![Confusion matrices](confusion.png)

See [summary](summary.csv), [per-class metrics](classes.csv),
[coverage grid](coverage.csv), [paired estimates](paired.csv),
[training logs](histories.json) and [error IDs](errors.csv).

## Stability across training seeds

Same grouped split and 2,176 validation images throughout. The mean and
sample standard deviation describe retraining variation. These are three
paired training runs per model, not three independent validation sets.

| Model | Accuracy, mean ± SD | Macro-F1, mean ± SD | Spoiled recall, mean ± SD |
|---|---:|---:|---:|
| M4 | 99.10% ± 0.21 pp | 0.9902 ± 0.0029 | 99.16% ± 0.46 pp |
| M5 | 99.53% ± 0.23 pp | 0.9947 ± 0.0022 | 99.35% ± 0.08 pp |

M5 exceeded M4 on six-class accuracy in each matched seed (441, 42, 2026).
The average difference was 0.43 percentage points. Spoiled recall did not
improve consistently. With seed 2026, M4 had four false-fresh errors and
M5 had seven. The repeats do not change the seed-441 primary analysis.

[All six runs](seeds.csv) · [Summary statistics](seed_summary.csv) · [Epoch logs](seed_histories.csv)

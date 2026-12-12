# FreshCheck data card

## Purpose

Predict visible spoilage of an apple, banana or orange in an RGB photo.
The six classes are in [classes.yaml](../configs/classes.yaml). The inspection
decision flags uncertainty. Appearance cannot establish food safety.

## Training and validation

Source: [Sriram Reddy Kalluri, Fruits fresh and rotten for classification, Kaggle v1](https://www.kaggle.com/datasets/sriramr/fruits-fresh-and-rotten-for-classification).
The Kaggle API returned an unknown license. Confirm permitted use and do not
redistribute the images. Exclude the duplicate nested copy and original
Kaggle test directory. Every one of the latter's 1,310 filename families also
occurs in the training tree. An exact SHA256 match is stronger evidence of
duplication than related filenames.

| Label | Training | Validation |
|---|---:|---:|
| fresh_apple | 1355 | 338 |
| spoiled_apple | 1876 | 466 |
| fresh_banana | 1266 | 315 |
| spoiled_banana | 1780 | 444 |
| fresh_orange | 1173 | 293 |
| spoiled_orange | 1275 | 320 |
| All | 8725 | 2176 |

The 10,901 training-tree files contain pre-existing rotations, translations,
flips and noise variants. We retained them, combining 1,511 filename families
with perceptual hash links (64-bit DCT, Hamming distance at most four).
The resulting split has 1,003 training and 238 validation groups. All 431
cross-family candidate pairs stayed on the same side. Of those, 107
cross-label pairs warrant manual review. Hash checks cannot exclude all
overlap. Neither the number of files nor the number of inferred groups
establishes the number of independent fruit instances.

## Independent data at handoff

300 private candidate photographs from built-in multilingual image search,
50 search suggestions per class. Source URLs, retrieval timestamps, queries,
SHA256 and image URLs are preserved in local sidecars. 300 distinct source
pages and image hosts. No exact duplicates. One near-match pair among the
orange candidates and no flags against the Kaggle inventory at the chosen
distance. All initial license fields are unknown. The team confirmed non-ML origin and internal course use for 293 photos.
Five were excluded and two remained pending. The frozen test has 100 apples,
96 bananas and 97 oranges. All had one review. No retained hash pairs were
flagged. See the [test results](../reports/independent/README.md). Do not distribute
unlicensed files, browser previews or personal data.

Search results are a convenience sample subject to source, language,
presentation and selection biases. Check for generated content, mirrors,
synthetic backgrounds, screenshots and ambiguous targets. Do not treat
normal ripening spots alone as spoilage. Keep uncertain cases out of primary
analysis. Reserve self-captured photos for approved use with consent.
Record group IDs for repeated fruits, related photos and shared sources.
The link-only review sheets omit search-derived labels. Reviewers using
the local HTML see suggestions. Document which review method was used.

## Frozen test distribution and limitations

| Fruit | Fresh | Spoiled |
|---|---:|---:|
| Apple | 50 | 50 |
| Banana | 50 | 46 |
| Orange | 49 | 48 |

All 293 images came from the web. Each was treated as a separate group.
Single reviews prevent agreement estimates. The five exclusions had no
specific reason recorded. Background was unknown for 290 photos, simple
for two and cluttered for one. Lighting and severity were unknown throughout.
Image licenses remain unknown. The internal course use confirmation does
not authorize public redistribution.

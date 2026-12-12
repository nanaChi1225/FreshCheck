# FreshCheck independent test

We tested five models on the same 293 web photos. We fixed the seed (441),
weights and confidence thresholds before testing. We used the validation
set to choose thresholds with at least 90% coverage. No model reached that
coverage on the web photos. We kept the original thresholds.

M3 (frozen ResNet-18) classified 240 of 293 photos correctly (81.91%).
Its accuracy fell by 16.43 percentage points from validation, the smallest
drop among the five models. At a threshold of 0.87 it accepted 232 photos
and classified 214 correctly (92.24%). It sent 61 for inspection.
Of 144 spoiled examples, 23 were called fresh before abstention and 10
remained among accepted predictions. We sum the three spoiled probabilities
and use a cutoff of 0.5 for this binary decision.

M5 (fine-tuning with extra augmentation) detected 124 of 144 spoiled
examples (86.11%), the highest spoiled recall. For six-class accuracy it
beat M2 by 35.15 percentage points (paired bootstrap 95% CI 28.33 to 41.98,
Holm-adjusted exact McNemar p < 0.001). Its gain over M4 was 2.05 points
(95% CI -1.02 to 5.12, adjusted p = 0.286). We cannot conclude that the
extra augmentation improved accuracy. The M3 ranking is descriptive.

Each retained photo had one review. All retained labels matched the search
suggestions, so reviewer bias is possible. We cannot estimate agreement.
We treated photos as independent groups. Hash checks cannot rule out
related photos. We had no self-captured photos and too little metadata
to compare environments. Visible spoilage does not establish food safety.

Use summary.csv for fixed thresholds, paired.csv for primary comparisons
and confusion.png for the six-class errors. Coverage curves are descriptive.

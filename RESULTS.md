# BARBIE functional evaluation

These are historical results from the CIFAR-10 ResNet-18 adaptation, using
40 benign and 40 poisoned checkpoints per attack. They were reviewed from
saved RCS summaries; a fresh end-to-end run of this repository has not yet
been completed. The RCS experiment used one feature reconstruction repetition,
an other-loss coefficient of 0.5, and a feature-influence threshold of 0.01.

## Historical AUROC

| Attack | Benign | Poisoned | `score_z_max` | `score_boundary_max` |
|---|---:|---:|---:|---:|
| BadNets | 40 | 40 | 0.8659375 | 0.7625 |
| BPP | 40 | 40 | 0.945 | 0.9125 |
| WaNet | 40 | 40 | 0.8925 | 0.7625 |
| AdaptiveBlend | 40 | 40 | 0.9340625 | 0.9125 |
| ReFool | 40 | 40 | 0.985625 | 0.9875 |
| SIG | 40 | 40 | 0.8878125 | 0.9125 |
| BadNets (additional 30+30 run) | 30 | 30 | 0.9133333333333333 | 0.8666666666666667 |

The scores are continuous anomaly scores from `scripts/export_barbie_scores.py`,
with poisoned models as the positive class. The exporter estimates benign
statistics from the benign models in the same RCS input set. These are therefore
in-sample AUROCs, not independent held-out estimates. They suggest discrimination
on these checkpoints; reproduction of the paper's original results and validation
on separate calibration and test checkpoints remain pending.

## Running the adapted evaluation

Set `SOURCE_ROOT` to a checkpoint directory structured as described in the README.
The following command repeats the historical configuration on user-supplied
checkpoints and writes RCS matrices and score summaries under `results/`:

```bash
SOURCE_ROOT=/path/to/checkpoints BENIGN_LIMIT=40 POISON_LIMIT=40 \
OTHER_LOSS_COEFFICIENT=0.5 FEATURE_INFLUENCE_THRESHOLD=0.01 \
bash scripts/run_cifar10_resnet18_each_attack_10x10.sh AdaptiveBlend badnet bpp refool sig wanet
```

The exact historical checkpoints are not included. The generated scores may
therefore differ from the table above.

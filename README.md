# BARBIE

Code of the paper *Barbie: Robust Backdoor Detection Based on Latent Separability* — reproduced and adapted for model detection (CIFAR10 + ResNet18 checkpoints, batch runners, score export).

Upstream source: [Forliqr/BARBIE](https://github.com/Forliqr/BARBIE) (commit `57cda97`), with local adaptations:
- partial-model loading for CIFAR10 ResNet18 checkpoints (`networks/custom_partial.py`, `networks/torchvision_resnet_partial.py`)
- batch runners under `scripts/` (`conda run -n barbie`, six-attack sweep, alpha sweep, score export to CSV)
- model-training entry `backdoor_attack_simulation/train_all_models.py`

## Pipeline

1. **Train benign and backdoored models** (or link existing checkpoints into `saved_models/`):
   ```bash
   python ./backdoor_attack_simulation/train_all_models.py
   ```
   Other backdoors can come from the composite / input-aware dynamic / narcissus / data-free-trojan official repos (see `README-origin.md`).

2. **Generate the relative competitive score (RCS) for each model**:
   ```bash
   python -u relative_competitve_score.py --feature_enhancement 0.0 --feature_enhancement_filter 1.0 --other_loss_coefficient 0.5 --dataset_name mnist
   python -u relative_competitve_score.py --feature_enhancement 0.0 --feature_enhancement_filter 1.0 --other_loss_coefficient 0.5 --dataset_name cifar10
   python -u relative_competitve_score.py --feature_enhancement 0.1 --feature_enhancement_filter 1.0 --other_loss_coefficient 0.5 --dataset_name imagenet_subset
   python -u relative_competitve_score.py --feature_enhancement 0.1 --feature_enhancement_filter 1.0 --other_loss_coefficient 0.5 --dataset_name gtsrb
   ```

3. **Calculate indicators and carry out detection**:
   ```bash
   python indicator_calculation_and_detection.py --feature_enhancement 0.0 --feature_enhancement_filter 1.0 --other_loss_coefficient 0.5 --dataset_name mnist
   ```

## Adapted batch entry (CIFAR10 + ResNet18)

```bash
# link checkpoints then run RCS + detection in one shot
python scripts/prepare_cifar10_resnet18_barbie.py --source_root /path/to/checkpoints
bash scripts/run_cifar10_resnet18_barbie.sh          # single config
SOURCE_ROOT=/path/to/checkpoints bash scripts/run_cifar10_resnet18_each_attack_10x10.sh
python scripts/export_barbie_scores.py --help        # export scores to CSV
```

The batch scripts assume a conda env named `barbie`. Supply your own checkpoint directory, with `clean_model/cifar10/resnet18/` and `poison_model/image-cifar10-<attack>-resnet18/` containing `.pth` files. Set `MODEL_ROOT` and the feature parameters through environment variables as needed. See [RESULTS.md](RESULTS.md) for the scope of the historical evaluation.

## Environment

Python 3.11, PyTorch 2.4.0 (+CUDA), torchvision 0.19.0. Install with Poetry (expects an active conda env, matching the upstream FreeEagle convention):

```bash
conda create -n barbie python=3.11 -y && conda activate barbie
pip install -r requirements.list.txt
# or: poetry install   (poetry.toml sets virtualenvs.create = false)
```

Key pinned versions: numpy 1.26.4, torch 2.4.0, torchvision 0.19.0, matplotlib 3.10.6, seaborn 0.13.2, pandas 2.2.2, scipy 1.16.1, tqdm 4.67.1.

## Layout

```
backdoor_attack_simulation/   # model training entry + datasets/triggers
networks/                     # partial-model loaders (BadEncoder originals, custom ResNet18)
model_inversion.py            # latent inversion
relative_competitve_score.py  # RCS matrix generation
indicator_calculation_and_detection.py  # indicator computation + detection (TPR/FPR)
scripts/                      # adapted batch runners for CIFAR10/ResNet18
```

Run outputs (`results/`, `dominance/`, `saved_models/`) are git-ignored; the preparation script creates local symlinks to checkpoints supplied by the user.


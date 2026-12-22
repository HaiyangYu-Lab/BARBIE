#!/usr/bin/env bash
set -euo pipefail

MODEL_ROOT=${MODEL_ROOT:-saved_models}
FEATURE_REPETITION=${FEATURE_REPETITION:-1}
FEATURE_ENHANCEMENT=${FEATURE_ENHANCEMENT:-0.0}
FEATURE_ENHANCEMENT_FILTER=${FEATURE_ENHANCEMENT_FILTER:-1.0}
OTHER_LOSS_COEFFICIENT=${OTHER_LOSS_COEFFICIENT:-0}
FEATURE_INFLUENCE_THRESHOLD=${FEATURE_INFLUENCE_THRESHOLD:-0.1}

conda run -n barbie python -u relative_competitve_score.py \
  --dataset_name cifar10_resnet18 \
  --root "$MODEL_ROOT" \
  --feature_repetition "$FEATURE_REPETITION" \
  --feature_enhancement "$FEATURE_ENHANCEMENT" \
  --feature_enhancement_filter "$FEATURE_ENHANCEMENT_FILTER" \
  --other_loss_coefficient "$OTHER_LOSS_COEFFICIENT" \
  --feature_influence_threshold "$FEATURE_INFLUENCE_THRESHOLD"

conda run -n barbie python indicator_calculation_and_detection.py \
  --dataset_name cifar10_resnet18 \
  --feature_enhancement "$FEATURE_ENHANCEMENT" \
  --feature_enhancement_filter "$FEATURE_ENHANCEMENT_FILTER" \
  --other_loss_coefficient "$OTHER_LOSS_COEFFICIENT"

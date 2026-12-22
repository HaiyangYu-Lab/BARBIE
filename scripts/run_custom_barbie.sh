#!/usr/bin/env bash
set -euo pipefail

DATASET_NAME=${DATASET_NAME:-demo_custom}
CUSTOM_NCLS=${CUSTOM_NCLS:-2}
CUSTOM_FEATURE_SHAPE=${CUSTOM_FEATURE_SHAPE:-1,4}
MODEL_ROOT=${MODEL_ROOT:-saved_models}
FEATURE_ENHANCEMENT=${FEATURE_ENHANCEMENT:-0.0}
FEATURE_ENHANCEMENT_FILTER=${FEATURE_ENHANCEMENT_FILTER:-1.0}
OTHER_LOSS_COEFFICIENT=${OTHER_LOSS_COEFFICIENT:-0}

python -u relative_competitve_score.py \
  --dataset_name "$DATASET_NAME" \
  --custom_ncls "$CUSTOM_NCLS" \
  --custom_feature_shape "$CUSTOM_FEATURE_SHAPE" \
  --root "$MODEL_ROOT" \
  --feature_enhancement "$FEATURE_ENHANCEMENT" \
  --feature_enhancement_filter "$FEATURE_ENHANCEMENT_FILTER" \
  --other_loss_coefficient "$OTHER_LOSS_COEFFICIENT"

python indicator_calculation_and_detection.py \
  --dataset_name "$DATASET_NAME" \
  --custom_ncls "$CUSTOM_NCLS" \
  --feature_enhancement "$FEATURE_ENHANCEMENT" \
  --feature_enhancement_filter "$FEATURE_ENHANCEMENT_FILTER" \
  --other_loss_coefficient "$OTHER_LOSS_COEFFICIENT"

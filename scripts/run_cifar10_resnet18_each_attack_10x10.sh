#!/usr/bin/env bash
set -euo pipefail

: "${SOURCE_ROOT:?Set SOURCE_ROOT to the directory containing clean_model/ and poison_model/}"
MODEL_ROOT=${MODEL_ROOT:-saved_models}
DATASET_NAME=${DATASET_NAME:-cifar10_resnet18}
MODEL_SET_DIR=${MODEL_SET_DIR:-${MODEL_ROOT}/${DATASET_NAME}_models}
RESULT_ROOT=${RESULT_ROOT:-results/${DATASET_NAME}_10x10_each_attack}
BENIGN_LIMIT=${BENIGN_LIMIT:-10}
POISON_LIMIT=${POISON_LIMIT:-10}
FEATURE_REPETITION=${FEATURE_REPETITION:-1}
FEATURE_ENHANCEMENT=${FEATURE_ENHANCEMENT:-0.0}
FEATURE_ENHANCEMENT_FILTER=${FEATURE_ENHANCEMENT_FILTER:-1.0}
OTHER_LOSS_COEFFICIENT=${OTHER_LOSS_COEFFICIENT:-0}
FEATURE_INFLUENCE_THRESHOLD=${FEATURE_INFLUENCE_THRESHOLD:-0.2}

if [ "$#" -gt 0 ]; then
  ATTACKS=("$@")
else
  mapfile -t ATTACKS < <(
    find "${SOURCE_ROOT}/poison_model" -maxdepth 1 -type d -name 'image-cifar10-*-resnet18' -printf '%f\n' \
      | sed 's/^image-cifar10-//; s/-resnet18$//' \
      | sort
  )
fi

mkdir -p "${RESULT_ROOT}"

printf 'Attacks:' | tee "${RESULT_ROOT}/summary.log"
for attack in "${ATTACKS[@]}"; do
  printf ' %s' "$attack" | tee -a "${RESULT_ROOT}/summary.log"
done
printf '\n' | tee -a "${RESULT_ROOT}/summary.log"

for attack in "${ATTACKS[@]}"; do
  echo "============================================================" | tee -a "${RESULT_ROOT}/summary.log"
  echo "Attack: ${attack}" | tee -a "${RESULT_ROOT}/summary.log"
  echo "============================================================" | tee -a "${RESULT_ROOT}/summary.log"

  rm -rf "${MODEL_SET_DIR}" "dominance/RCS_${FEATURE_ENHANCEMENT}_${FEATURE_ENHANCEMENT_FILTER}_${OTHER_LOSS_COEFFICIENT}/${DATASET_NAME}"

  conda run -n barbie python scripts/prepare_cifar10_resnet18_barbie.py \
    --source_root "${SOURCE_ROOT}" \
    --output_root "${MODEL_SET_DIR}" \
    --benign_limit "${BENIGN_LIMIT}" \
    --poison_limit "${POISON_LIMIT}" \
    --poison_types "${attack}" \
    | tee "${RESULT_ROOT}/${attack}_prepare.log"

  {
    conda run -n barbie python -u relative_competitve_score.py \
      --dataset_name "${DATASET_NAME}" \
      --root "${MODEL_ROOT}" \
      --feature_repetition "${FEATURE_REPETITION}" \
      --feature_enhancement "${FEATURE_ENHANCEMENT}" \
      --feature_enhancement_filter "${FEATURE_ENHANCEMENT_FILTER}" \
      --other_loss_coefficient "${OTHER_LOSS_COEFFICIENT}" \
      --feature_influence_threshold "${FEATURE_INFLUENCE_THRESHOLD}"

    conda run -n barbie python indicator_calculation_and_detection.py \
      --dataset_name "${DATASET_NAME}" \
      --feature_enhancement "${FEATURE_ENHANCEMENT}" \
      --feature_enhancement_filter "${FEATURE_ENHANCEMENT_FILTER}" \
      --other_loss_coefficient "${OTHER_LOSS_COEFFICIENT}"
  } 2>&1 | tee "${RESULT_ROOT}/${attack}.log"

  rcs_dir="dominance/RCS_${FEATURE_ENHANCEMENT}_${FEATURE_ENHANCEMENT_FILTER}_${OTHER_LOSS_COEFFICIENT}/${DATASET_NAME}"
  if [ -d "${rcs_dir}" ]; then
    rm -rf "${RESULT_ROOT}/${attack}_RCS"
    cp -a "${rcs_dir}" "${RESULT_ROOT}/${attack}_RCS"
    conda run -n barbie python scripts/export_barbie_scores.py \
      --rcs_dir "${RESULT_ROOT}/${attack}_RCS" \
      --output_csv "${RESULT_ROOT}/${attack}_scores.csv" \
      --summary_json "${RESULT_ROOT}/${attack}_scores.summary.json" \
      | tee "${RESULT_ROOT}/${attack}_scores.log"
  fi

  {
    echo "Attack: ${attack}"
    grep -A8 -- '---Best' "${RESULT_ROOT}/${attack}.log" || true
    grep -A5 -- '---Average' "${RESULT_ROOT}/${attack}.log" || true
  } | tee -a "${RESULT_ROOT}/summary.log"
done

echo "All per-attack ${BENIGN_LIMIT}+${POISON_LIMIT} tests complete. Results: ${RESULT_ROOT}" | tee -a "${RESULT_ROOT}/summary.log"

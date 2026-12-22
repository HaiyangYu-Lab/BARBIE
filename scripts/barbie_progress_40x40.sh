#!/usr/bin/env bash
set -euo pipefail

ROOT=${1:-results/cifar10_resnet18_40x40}
WORK_BASE=${WORK_BASE:-${TMPDIR:-/tmp}/barbie_40x40_workers}
TOTAL_PER_ATTACK=${TOTAL_PER_ATTACK:-80}

printf 'BARBIE progress root: %s\n' "$ROOT"
printf 'time: %(%F %T)T\n' -1
printf '\n'

printf '%-16s %8s %8s %8s %s\n' attack rcs total percent state
for attack in AdaptiveBlend badnet bpp refool sig wanet; do
  rcs_count=0
  state='pending'
  if [ -d "$ROOT/$attack" ]; then
    state='running/done'
  fi
  for worker in "$WORK_BASE"/gpu*; do
    d="$worker/dominance/RCS_0.0_1.0_0.5/cifar10_resnet18"
    if [ -d "$d" ]; then
      c=$(find "$d" -maxdepth 1 -type f -name '*.csv' 2>/dev/null | grep -c "/${attack}\|poisoned_${attack}\|benign" || true)
      # Current worker dominance dir only belongs to one active attack until script copies result.
      if [ "$c" -gt "$rcs_count" ]; then
        rcs_count=$c
      fi
    fi
  done
  if [ -d "$ROOT/$attack/${attack}_RCS" ]; then
    rcs_count=$(find "$ROOT/$attack/${attack}_RCS" -maxdepth 1 -type f -name '*.csv' 2>/dev/null | wc -l)
    state='done'
  elif [ -f "$ROOT/$attack/summary.log" ] && grep -q 'All per-attack' "$ROOT/$attack/summary.log" 2>/dev/null; then
    state='done'
  elif [ -f "$ROOT/$attack/live.log" ]; then
    state='running'
  fi
  pct=$(awk -v c="$rcs_count" -v t="$TOTAL_PER_ATTACK" 'BEGIN{if(t>0) printf "%.1f", 100*c/t; else print "0.0"}')
  printf '%-16s %8s %8s %7s%% %s\n' "$attack" "$rcs_count" "$TOTAL_PER_ATTACK" "$pct" "$state"
done

printf '\nrecent progress:\n'
tail -20 "$ROOT/progress.log" 2>/dev/null || true

printf '\nlatest result markers:\n'
for attack in AdaptiveBlend badnet bpp refool sig wanet; do
  if [ -f "$ROOT/$attack/summary.log" ]; then
    printf -- '--- %s ---\n' "$attack"
    grep -E 'TPR:|FPR:|All per-attack|Attack:' "$ROOT/$attack/summary.log" 2>/dev/null | tail -12 || true
  fi
done

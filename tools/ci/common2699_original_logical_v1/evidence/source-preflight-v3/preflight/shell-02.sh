python3.12 -I -S -B tools/ci/common2699_original_logical_v1/source_preflight.py --output "$EVIDENCE_ROOT/source-preflight"
python3.12 -I -S -B tools/ci/common2699_original_logical_v1/run.py --plan --group "$GROUP" --output "$EVIDENCE_ROOT/execution" > "$EVIDENCE_ROOT/execution-plan.json"

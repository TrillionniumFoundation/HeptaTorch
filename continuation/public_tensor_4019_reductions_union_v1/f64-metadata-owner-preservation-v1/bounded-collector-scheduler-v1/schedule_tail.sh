
launch="$UNION_SCOPE/collector-launch"
schedule="$UNION_SCOPE/collector-schedule"
mkdir "$launch" "$schedule"
declare -a collector_keys=("core_mean" "core_typed" "public_mean_tensor" "public_mean_functional" "public_interfaces" "f32_mean100" "arg164_scalar29")
declare -a collector_pids=()
declare -a active_keys=()
readonly max_parallel_collectors=2
failure=0
total_launched=0
total_reaped=0
printf '{"schema":"heptatorch.public4019-unified-native.bounded-schedule.v1","max_parallel_collectors":2,"collector_invocations":7,"finite_suite_families":7,"planned_native_children":14,"planned_reference_children":7,"cold_builds":2,"original_outer_seconds":3600,"original_cleanup_seconds":30,"original_seal_seconds":60,"original_child_seconds":600,"postvalidation_deadline_seconds_where_present":300,"original_step_minutes":75,"all_original_calls_preserved":true,"resource_contention_cause_proven":false,"full_PyTorch_qualification":false}\n' >"$schedule/plan.json"
: >"$schedule/events.tsv"
for ((batch_start=0; batch_start<${#collector_keys[@]}; batch_start+=max_parallel_collectors)); do
  collector_pids=()
  active_keys=()
  for ((index=batch_start; index<batch_start+max_parallel_collectors && index<${#collector_keys[@]}; index++)); do
    key="${collector_keys[$index]}"
    "run_$key" >"$launch/$key.stdout" 2>"$launch/$key.stderr" &
    pid=$!
    collector_pids+=("$pid")
    active_keys+=("$key")
    total_launched=$((total_launched+1))
    printf 'launched\t%s\t%s\t%s\t-\n' "$key" "$pid" "$EPOCHREALTIME" >>"$schedule/events.tsv"
  done
  for index in "${!collector_pids[@]}"; do
    code=0
    wait "${collector_pids[$index]}" || code=$?
    key="${active_keys[$index]}"
    total_reaped=$((total_reaped+1))
    printf 'reaped\t%s\t%s\t%s\t%s\n' "$key" "${collector_pids[$index]}" "$EPOCHREALTIME" "$code" >>"$schedule/events.tsv"
    status=RETURNED_NONZERO
    if [ "$code" -eq 0 ]; then
      status=RETURNED_ZERO
    else
      failure=1
    fi
    printf '{"schema":"heptatorch.public4019-unified-native.collector-launch.v1","key":"%s","status":"%s","exit_code":%s,"original_outer_seconds":3600,"original_cleanup_seconds":30,"original_seal_seconds":60,"original_child_seconds":600,"postvalidation_deadline_seconds_where_present":300,"raw_original_streams_preserved":true,"historical_pass_transferred":false,"full_PyTorch_qualification":false}\n' \
      "$key" "$status" "$code" >"$launch/$key.exit.json"
  done
done
test "$total_launched" -eq 7
test "$total_reaped" -eq 7
printf '{"schema":"heptatorch.public4019-unified-native.bounded-schedule-complete.v1","max_parallel_collectors":2,"launched":%s,"reaped":%s,"all_seven_returned":true,"historical_pass_transferred":false,"full_PyTorch_qualification":false}\n' \
  "$total_launched" "$total_reaped" >"$schedule/complete.json"
printf '{"schema":"heptatorch.public4019-unified-native.seven-calls.v1","all_returned_zero":%s,"collector_invocations":7,"finite_suite_families":7,"planned_native_children":14,"planned_reference_children":7,"build_directory":"%s","cold_builds":2,"historical_pass_transferred":false,"full_PyTorch_qualification":false}\n' \
  "$([ "$failure" -eq 0 ] && printf true || printf false)" "$UNION_SCOPE/native" >"$launch/complete-launch-status.json"
exit "$failure"

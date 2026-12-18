# Actual 3485 original binary source domain

This component follows the complete actual binary wrapper chain and keeps the original retained-body predicate unchanged. The complete source pin is 97bb8f85f8a969287740d79619f76ae28a9ddccd8d38ecb53111063a59b5585c (3485 functions, 11,574,785 bytes); canonical800 is aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c.

The chain is binary → f64binaryad_previous_binary → f64inplacead_previous_binary → halfscalar2975_previous_binary → unchanged public_f64_binary. A header-only inverse checks the retained alias separately; it never replaces the actual root.

Actual v2 passes 578 source cells: 4 operations × 16 dtype pairs × 9 complete unsigned64 requires-grad partitions, plus two first-validity-failure paths over the opaque operation interval 1..4. Each successful path preserves the original argument order and opaque return. Failed validity retains its original calls/error effects without additional descriptor reads.

Repeated validation is accepted only after checking the complete original validity decision tree and its read-only success closure. The actual valid wrapper is proved equivalent for original ranks 0..4. The source domain requires original live Owner rows and stable memory until the unchanged computation. New F64/Half arithmetic and arbitrary malformed memory are outside this domain.

Run with asserted CPython3.12 using -I -S -B:

```sh
python3 -I -S -B tools/current_runtime/f64_factory3485_binary_domain_v1/binary_domain.py --source /absolute/path/aggregate3485.hepta --canonical tools/current_runtime/source/runtime.hepta --output /new/path/source-report.json
python3 -I -S -B tests/f64_factory3485_binary_domain_v1/controls.py --consumer tools/current_runtime/f64_factory3485_binary_domain_v1/binary_domain.py --source /absolute/path/aggregate3485.hepta --canonical tools/current_runtime/source/runtime.hepta --output /new/path/controls.json
```

Independent controls pass 1 positive, 14 semantic rejections and 2 complete-source rejections. No HIA or Torch execution occurs. Full reports and all original failure records are archived under reports/f64_factory3485_binary_domain_v1/actual-v2.

The first control incorrectly expected changing only the left F64 dtype test to admit an original dtype pair; the unchanged right test still excluded it. The corrected control changes both literals. Production predicates were not weakened. The full initial failure, both versions and exact inverse edits are retained.

The separate complete 12-component dispatch diagnosis remains under reports/f64_factory3485_command_domain_v1/independent-v1: nine passed, publication/argument/binary rejected the unadapted reader. This component supplies the actual binary-wrapper proof. Publication and argument integration, FE domains, all33 source gates, fresh double-cold binding and same-image full35 native execution remain mandatory. All qualification flags remain false.


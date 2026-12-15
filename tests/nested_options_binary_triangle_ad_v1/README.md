# Complete 2384 source and cold-build admission

This directory contains exactly two Python entry points, `preflight.py` and `binding.py`. Together with the three construction entry points in `tools/current_runtime/nested_options_binary_triangle_ad_v1`, they form the complete five-file source and artifact admission package.

`preflight.py` requires both original complete source preflights: binary 2375 and triangular AD 2380. It checks that both refer to the identical whole 2371 preflight, rechecks every original input, reexecutes all binary/unary and original graph source controls, compiles every complete new Python body, and verifies the whole inherited coordinator and artifact-reader inverses. It does not execute a native tensor request.

`binding.py` admits only profile `nestedbinarytrianglead_2384`, with 2,384 functions and prefix `hianestedbinarytrianglead`. It reads the complete new candidate, verifies the retained executions of the common source and both siblings, reruns their complete source construction, restores both parent sources from the union, independently repartitions the result and checks every artifact and process of both fresh cold builds. Original hash pins, including a predecessor hash containing the digits 2380, remain unchanged.

The source workflow is `.github/workflows/hia-nested-options-binary-triangle-ad.yml`. The whole original AD workflow, the complete binary-specific source assertions and every new union acceptance check remain explicit. Full source and partial failure evidence is archived even when an earlier step fails.

Run source admission after the complete parent preflights:

```text
python3.12 -I -S -B tests/nested_options_binary_triangle_ad_v1/preflight.py \
  --binary-report BINARY_2375_PREFLIGHT.json \
  --ad-report TRIANGLE_AD_2380_PREFLIGHT.json \
  --output NEW_COMBINED_PREFLIGHT.json
```

Run complete cold-pair readback after the combined builder succeeds:

```text
python3.12 -I -S -B tests/nested_options_binary_triangle_ad_v1/binding.py \
  --application COMPLETE_APPLICATION \
  --output NEW_COLD_PAIR_REPORT.json
```

The reports distinguish successful source admission and native construction from numerical qualification. All original binary, triangle, AD, resource, training and 86-stage populations require execution on the combined image. The existing 20 MiB recovery failure and mixed-engine gradient qualification remain open until their original complete gates pass.

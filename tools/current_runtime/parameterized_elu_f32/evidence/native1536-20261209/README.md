# Completed ELU 1536 source and report portion

This directory preserves complete selected reports and public terminal streams for the actual strict reference, development pilot, two fresh cold builds, complete physical native capture, and physical replay. The source capsule also has a successful remote full readback and a separately executed portable local readback. The raw numerical/owner archive has not been uploaded by this portion.

The complete source archive is 859456 bytes, SHA256 1e2e7d2981785426312dc5f5b30ee358ce19c78b4774f941ee8747e0cdc2952d. To verify and extract its 421 members, run from this directory:

    python3 -I -S -B verify_source_capsule.py elu-complete-sources.tar.xz --expected-sha256 1e2e7d2981785426312dc5f5b30ee358ce19c78b4774f941ee8747e0cdc2952d --extract /tmp/elu994-restored-sources --output /tmp/elu994-source-readback.json

Both output paths must be new. The extracted runtime/ directory contains the complete actual 994-function aggregate, 21 source units, and the buildable manifest. The executed-inputs/ directory contains every captured source snapshot and its original path binding. These 411 recorded input paths are retained exactly; the source capsule does not claim to package the installed compiler/oracle executables, native object bytes, or every runtime filesystem dependency.

The complete original 1536 fixture file and observed Torch rows are included losslessly as reference/cases.json.xz and reference/observations.jsonl.xz. Their decoded SHA256 values are ba925aa6522f85bba0c6994e226e910853a48eb48f8ca805aff4d68f42679464 and 3e1d684a3e5cc3a99025a8151abafa2529e39ad404750daf418325dbb6b83a89. These are actual observations from the strict fixed wheel, not expected values synthesized from the native implementation.

The native physical gate and replay refer to /home/qq/heptatorch-cbbf7222-20261208/elu-native-captured1536-physical-v1. Its original job is 1a25959063b-e37d-20dbb and complete report SHA256 is 41f41eed642f53656bd15de331a74c2c5ee9ca623fb4c023c3ccc47757f74acf. The physical replay job is 1a2595dcfb3-e37d-20e4c and its report SHA256 is 50de91c8db391311930c0890884b7a2dabecb62adc1377cb9639806736e7b2b4. The replay reuses the unchanged numerical assertions, independently consumes all public frames/owners, and explicitly does not claim a second ELU mathematical oracle. Its 15082-entry read ledger remains in the complete remote replay output.

The public source-capsule reader checks all source-member bytes and bindings. It does not rerun native numerical execution, inspect absent ELF/object bytes, or re-execute the complete source-inverse algorithm. The original native/source proofs and cold-build reports are preserved separately and keep their actual scope.

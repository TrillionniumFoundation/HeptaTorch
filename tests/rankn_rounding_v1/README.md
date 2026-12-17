# Actual-reference native rounding gate

`cases.py` and `inputs-lock.json` fix 322 raw IEEE recipes and 12 retained-view
recipes before reference collection. Actions 1–3 verify inherited neg/abs/sign;
actions 4–6 verify trunc/floor/ceil. Every actual reference output is required.

```sh
/absolute/pinned-python -I -B tests/rankn_rounding_v1/reference.py \
  --output /new/rounding-reference
python3 -I -S -B tests/rankn_rounding_v1/run.py \
  --binary /absolute/cold-build/heptatorch \
  --build-report /absolute/cold-build/build.json \
  --reference /absolute/rounding-reference --output /new/rounding-native
```

For a composed image, add its explicit `--expected-source-sha256`. The binder
checks the complete runtime, exact new HIA bodies, manifest, every compiler
source/object/stream and the full ordered linker request and image.

The reference requires exact Torch 2.15.0+cpu, its fixed Git commit, AVX2 and one
thread. Three official SHA-pinned loaded members are checked before and after
actual execution. The receipt records source identities, interpreter and process
maps. This is scoped development provenance; full wheel/installation custody is
not claimed.

The native runner reuses the original unary executor's unchanged numerical,
Owner and lifetime predicates with six fixed actions and actual Torch expected
bytes, then compares all eleven output fields. Additional controls check genuine
views after public-root release, invalid packets, late rollback and six real
allocation refusals under an observed 56 MiB child address-space limit. Every
native process must terminate cleanly with both EOFs. Raw frames and complete
Owner CAS remain in each execution directory.

[qualification.json](qualification.json) binds both tested images, the exact
actual reference, the original signaling-NaN failure and all observed counts.
This compact Git record is not a full raw archive. No independent pure replay,
canonical promotion or complete PyTorch contract closure is claimed.

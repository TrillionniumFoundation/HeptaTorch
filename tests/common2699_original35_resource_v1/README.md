# Bounded complete original groups on common2699

This is a separate resource profile for the complete Bool27 and Integral24
routes in `tests/common2699_original35_v1`. It retains a byte-exact inverse of
the entire prior original76 supervisor, while explicitly selecting the actual
group, current image and current build configuration. It changes no native,
reference, numerical, Owner, rollback, allocation-control or pure-reader code.

One complete group may start with at least **900,000,000 bytes free on the actual
workspace output filesystem** and **2,000,000,000 bytes MemAvailable**. During
execution it maintains 512 MiB of free output space and 512 MiB MemAvailable.
All retained attempts for that group count toward a **250 MiB** cap, with an
early stop at **225 MiB**. It measures `/tmp` for evidence but allocates its
controlled output under the selected workspace. This does not claim execution
under the original76 or Sum32 resource profiles.

The controller preserves all process identity and pidfd cleanup checks and
records observed owned RSS. A resource refusal is retained immediately. It
never waits for space, starts in the background, resumes a partial group, or
joins partial attempts into a success.

Example source plan (use fresh output and control names):

```bash
python -I -S -B tests/common2699_original35_resource_v1/run.py \
  --suite bool27 \
  --build-report /work/common2699/build.json \
  --binding-config /work/common2699-original35-source/binding-inputs.json \
  --frozen-package tests/common2699_original35_resource_v1/frozen-package.json \
  --output /work/legacy2699-bool27-native-v1 \
  --control-directory /work/legacy2699-bool27-plan-v1 \
  --plan
```

Use `--execute` and a separate fresh control directory for the actual single
complete run after scheduling its resource window. `integral24` uses the same
complete original checks with its own owned path prefix and fresh directories.
Source and resource preparation does not grant numerical qualification.

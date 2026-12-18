# Complete original33 evidence for 8773 / feed

All 33 original source checks completed on the fixed 3398-function source and its existing 29-unit image. The result remains **31 source-admission passes and 2 failures**, with the real source-process exit code **1**.

| Phase | Actual result | Evidence |
| --- | --- | --- |
| Original33 source run | Exit 1; all 33 stages; 31 PASS / 2 FAIL | Job `1a2897304c5-774e-585e` |
| Complete existing-output archive | Exit 0; all 36 existing files | Job `1a28985b8ee-774e-5918` |
| Independent full archive readback | Exit 0; all files and bytes match | Local completion `396516`; report under `readback/` |

## Fixed subject and complete results

Source SHA256 is `8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d`. The existing image SHA256 is `feed4de3dc2072c1a2b739df7e6eba9a6a244ced5b608f971186a54768fe3819`.

The compressed archive is **5,127,953 bytes**, SHA256 `1e785ec2478f539b77fb2f116139e8f6fa892d7b98358636c54fbd47390b1b83`. It preserves **36 original files totaling 139,062,551 bytes**, including all serialized stage outputs, the entire 293,809-byte original report, execution report, original streams, materialization inventory, controller, and specification.

All **1,136 bound inputs** and **188 overlay files** remained unchanged. Original denominators remain **33 source stages, 35 groups, 16,365 cases, and 1,124/1,175 mandatory F64 cases/sessions**. Twenty-nine successful return values were serializable; both successful stages returning Python objects retain their original non-serializable status.

The failures are `actual-resource-domain` and `coordinator-resource7-actual-and-historical-source-paths`. Both reject the absent mandatory `resource_frame_domain_r151_v1/family_source.py`. The required universal family contract remains unresolved. The failed qualification and complete tracebacks are preserved.

## Complete transport and verification

The producer read and hashed all original files before and after compression. All 114 bounded base64 parts were read completely from the configured host and preserved in 29 consecutive Git groups, each created and read back in full.

The `capsule/` contains every one of the **101 input files** frozen in local Git commit `246cf71ec2d6fd4c042cf9445d4fa2016776cf9e`: actual H reads, all three retained interface refusals, per-part hashes, complete transport, actual terminal records, archive code/specification, input freeze, request, and independent verifier. Every input was frozen and read back through Git before the verifier ran.

The verifier checked every binary part, each Git object identity, the whole compressed archive, all archived files, original 31/2 outcomes, all 1,136 bound inputs, unchanged denominators, and both authoritative terminations. Raw JSON files were restored without reserialization. Its complete report is **17,968 bytes**, SHA256 `c8644730e87df25d2d12a83b36a9e3e1f38fb573acb73da629302a5cb69e64a9`.

## Offline recovery

Run from the repository root with a fresh output directory:

```sh
python3 -I -S -B \
  reports/original33_3398_source_join_r153_v2/complete-archive/capsule/verify_archive.py \
  --inputs reports/original33_3398_source_join_r153_v2/complete-archive/capsule \
  --freeze-sha256 d6c1865172e0a0b32f95e8fbda1f136f3218c8b9a1680d9a436adf3f270700eb \
  --output /tmp/heptatorch-original33-8773-readback
```

This restores `complete-results.tar.gz`, all 36 exact files under `files/`, and a new readback report. It performs file verification and extraction only.

No native tensor program, Torch reference, or process observer was executed by these requests. Original35 qualification, default-runtime promotion, and completion of a full PyTorch rewrite remain unqualified. The canonical800 default and accepted counters are unchanged.

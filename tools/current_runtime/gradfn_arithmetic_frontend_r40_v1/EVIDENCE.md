# Decoder qualification evidence

The twelve source files in this directory are byte-for-byte the files executed by the public entry qualification. `README.md` describes the source replay. The evidence archive records the completed public run, all 97 case observations, the full in-memory wire transcript, the complete plan, the forward/inverse source check, and every stdout/stderr byte from the four rejection controls and positive run.

Restore the finite evidence bytes with an existing output parent and a new absolute output path:

```sh
python3 -I -S -B restore_evidence.py --inputs-sha256 f7ab6ad11b2953c5f81739aeac8bf785a5409c767c455e849706c265c8c852aa --output /absolute/new-evidence-directory
```

The restoration utility validates every encoded and decoded size and SHA-256 before creating output and reads every written file back in full. Empty stdout/stderr streams are retained. The job-status record contains normalized observed tool returns from job `1a29f6479d3-d253-c99c`; it is not a copy of the runtime's private launch request.

This qualification covers the Python decoder, immutable weak node cache, enum mapping and input rejection. It starts no native or Torch process. Native arithmetic observations are qualified separately by `gradfn_arithmetic12_source_r40_v1`; overall PyTorch replacement remains open.

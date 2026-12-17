# Complete common2764 hosted evidence transport reader

This package reads the original receipt and every original ZIP part for run `49987544063`, attempt 1, head `97ce2763621577645d5f558503f71bf3b2b37fea`. It validates all official ZIP sizes and digests, every ZIP member and CRC, the complete ordered raw parts and archive digest, and every original PAX path, mode, file byte digest and literal link. It consumes the concatenated gzip stream to checked EOF and compares all input identities again after the read.

The preserved `original_transport.py` is the entire earlier 29,829-byte reader with SHA256 `dd6e4b3982b18f320779932bfd2219c1e0918786d4fa2ddffb1a78a6733c0454`. Loading it changes only its metadata output ceiling from 8 MiB to 64 MiB, with an exact whole-file inverse. All actual ZIP/PAX/CRC/EOF and stable-input predicates remain unchanged. Its historical original76 entry point and constants are retained but are not invoked by this adapter.

The command expects the complete captured official artifact-list response, one actual receipt ZIP, and data files named `artifact-<official-id>.zip`. It uses one MiB read buffers and keeps the manifest plus its complete output index in memory/storage. The original transport reserve is 96 MiB of filesystem space, 256 MiB MemAvailable and 128 MiB of actual cgroup headroom; these are transport limits, not a replacement for any native or reference gate limits. Plan storage for every declared original ZIP plus up to 64 MiB of transport metadata before execution. Run it in an isolated output directory whose disk has that capacity.

```sh
python3 -I -S -B read.py --metadata official-artifacts.json --receipt receipt.zip --data-directory data-parts --output complete-readback
```

The deterministic local fixture has five raw parts crossing gzip/PAX read boundaries. It completely reads two files, a directory and a literal symlink, then rejects a wrong official receipt digest, changed PAX mode, damaged gzip byte even with a rehashed wrapper, and wrong ordered part offset. All four refusals and the successful full read passed; the real CLI help also passed. These are fixture observations only. No current-run data part has been downloaded or read by this source preflight.

This reader does not execute native code or Torch and does not locally rerun the numerical or Owner predicates. Its result explicitly withholds the separate 37-stage report join and any added numerical qualification. That join must use the actual complete captured reports and frozen gate functions after the original archive has been read.

# Ordinary F32 NLL local constants: static replay and recorded objects

This capsule preserves nine same-block u64 constant substitutions in `classnll3410_forward_reduced`. It contains the complete owner19 before and after sources, the original transform and independent verifier, the typed parser, all 23 block proofs, the existing dimensions helper, and the current caller/guard scope.

From this directory, run the declared command with a fresh output directory:

```sh
python3 -I -B -S replay_local_static.py --output /tmp/nll-local-constants-replay
```

The command verifies every LOCK member, reconstructs the whole function and owner in both directions, recomputes all 49 opaque/checked events and the 89 events after expanding the unchanged helper, checks the ten original helper calls and both independent offset-96 reads, and validates the complete 6-controller / 20-request / 3-launch / 51-contract changes. All 14 original limits and the compiler digest remain fixed. Parent 82-source/14-client membership and the 64-unit import-name census are retained as pinned provenance; the runner does not restore or execute the ancestor tree.

The two compressed ELF files are recorded data. The command decompresses them and independently recomputes their section, symbol and relocation metrics. The original isolated measurement was `.text` 453,080 -> 452,927 bytes (-153), object 560,960 -> 560,808 bytes (-152), and 760 relocations on both sides. The target function itself was 120 -> 111 IR instructions. These are isolated owner19 measurements, with no linked-image, cold65, behavior or cumulative-capacity qualification transferred to this capsule.

The measured baseline is the frozen fifth-increment owner19, not the running final4402 source. The runner does not invoke a compiler, linker, source admission, native program or Torch. It writes only its local report. Original historical jobs and all six durable files were retained byte for byte in the private publication archive. Public metadata uses explicit stable identity aliases for private paths, host, job/operation identifiers and nonces; integer values and all nonidentity fields remain unchanged. Original endpoint digests and projected endpoint digests are distinguished in each request inverse.

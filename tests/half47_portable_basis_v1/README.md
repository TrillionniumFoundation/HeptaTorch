# Portable complete Half47 source admission

This checker makes the complete frozen v4 source verification executable from a real checkout without recreating historical absolute paths. It is a source admission step for the unfinished alias4/view4 successor.

Run with assertions and actual isolation flags:

```sh
python3 -I -S -B tests/half47_portable_basis_v1/verify.py \
  --basis-directory tests/unified_sqrt_l9_half47_v4 \
  --output /tmp/half47-portable-source-admission-new
```

The output directory must be new. The fixed basis contains all 13 files (308,965 bytes) committed at `868c3818421f1abf5e4cf169d592b546d1b497dd`. Every full file is checked against its SHA256, byte count and Git object ID. The three fixed gzip sources contain the complete original four-file gate, ten-file v2 predecessor, and twelve-file failed v3 source. Each is restored to a distinct real new directory and read back in full.

The checker derives the complete original `verify_successor.py` by replacing exactly four physical path expressions: its basis root, original-source repository root, v2 root, and v3 root. Reversing those four replacements must recover all 5,247 original bytes (SHA256 `1715af71503430c4b806b92baccb36c6b2811bca874eb8695a37dde9986e5bf0`). All original inverse, member-population, declaration and AST predicates execute unchanged. The derived verifier is written as a real file before import and retains its actual `__file__`.

The restored historical files are new ordinary source copies with mode 0644. This step does not claim their historical inode, ctime or mode identities. It reads no old `/data` path. An audit installed before source imports rejects process creation and Torch imports.

This new portable checker was authored and completely Git-read back while the execution environment was offline. **Its Python execution is pending** until an independent runner records a full authoritative process terminal and report. Static source review and Git equality are not a Python-execution PASS.

A successful source check cannot establish mathematical or Owner behavior, complete20 build admission, the original47 whole-suite result, sequential original239 coverage, or full PyTorch compatibility. Those remain separate actual gates.

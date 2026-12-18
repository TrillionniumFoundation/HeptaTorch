# Complete canonical3398 source lineage

The frozen 44-file source capsule is commit 55fc4fd3cc42618404b83e09f7e3760627533fb1. The actual isolated pure-source proof exited 0, with 426 stdout bytes and empty stderr. The complete original restore function remains 3,528 bytes / 4cde761f39b44d0553f86b9c2c0c60f9e78d46cbead4177f0584ef950bfbad08 and was executed unchanged.

All 3,398 original SSA checks, full dense parser (37,083 blocks / 157,063 instructions), call ABI and DAG checks were rerun. The complete 8773 -> 4dd -> a38 source bridge, direct 8773/a38 body inverses in both directions, and original a38/canonical800 inverse all passed. The new exact canonical round trip preserves 697 original functions, records 103 complete changed functions and 2,598 complete additions. Every definition and its order is accounted for. Network and child-process attempts inside the proof were zero.

The complete inverse report is actual/complete-canonical800-inverse.json. Its fields come directly from the original restore implementation. The larger actual/report.json binds all source checks, complete inputs, helper inverses and original cold-build metadata. Physical cold products and numerical behavior are outside this source-only proof; no runtime or Torch job was executed here.

API: tools/current_runtime/canonical3398_source_lineage_r153_v1/transition3398.py exports create(canonical, candidate, profile, component_admission) and the unchanged restore(candidate, canonical, delta, contract). prove.py exports prove(root, freeze_sha256, output) for a fresh complete replay of every source obligation. The frozen input-census SHA256 is 631abf1b2692a17d100d691803b61d1236f03a839ba8dfec33cdf515aa14574a.

transport.json binds every original output file. Small reports are stored directly; large files use complete gzip/base64 parts. restore_outputs.py reconstructs all original bytes into a fresh directory, checks every part and whole-file hash, and requires a single gzip EOF. The original source delta is itself a gzip/base64 output, preserved exactly under its original filename.

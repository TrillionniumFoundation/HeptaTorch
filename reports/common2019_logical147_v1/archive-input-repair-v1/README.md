# Correct the logical147 CI archive input

The failed run 49506406776 and its complete artifact observation remain preserved on main in commit 3e314f749fbd1cd3b255530999d566cf82e154a1. The requested root-sum-integral-logical147 reviewed-intent JSON does not exist at the failed revision, and its path-history query through that revision is empty.

The real original record is validation/logical-reductions-reference/execution.json, already pinned by the unchanged migration. The workflow now names it explicitly. The old reference directory selection is expanded into its other six files because the unchanged archiver rejects parent/child selection overlap. All seven original files retain their complete bytes and Git identities.

A new preflight checks all 24 workspace inputs, exact seven-file packet identities, unchanged migration pins, and missing or overlapping selections before cold builds. Both runtime-generated inputs remain required at the unchanged final gate. No native, numerical, Owner, packet, allocation, strict replay, or final missing_inputs predicate changes.

Actual validation H 1a2796c7c81-10ced-1d37d exited 0 with complete durable stdout 1089 bytes and empty stderr. It staged the required fixed-parent source objects, parsed YAML, checked every shell block, rejected an actual missing execution receipt, and used the original archiver and reader to consume all 108 source archive members. The whole workflow reverses exactly to the original after undoing the new preflight step and the two include replacements.

This source-only repair executes no native cases, changes no qualification JSON, and does not reclassify the prior failed CI. The new independent run must finish all existing gates.

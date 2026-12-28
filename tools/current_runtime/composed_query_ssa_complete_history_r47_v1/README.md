# Complete six-index source-history reconstruction

Run the exact original combined source and SSA successor inside the existing 180-second, 2-GiB source gate with `materialize.py --base-assembly ASSEMBLY --base-index INDEX --source-history-root HISTORY --output NEW_OUTPUT`.

The parent chain is fixed to the original six indexes ending at 0fd887. The command reads all six actual predecessor indexes and 660 source/client file occurrences, verifies complete directory membership and every semantic field, and records each relocated locator and recomputed parent-index identity. Sixteen in-memory malformed-history controls must reject; original history files remain unchanged. The original strict intermediate/final projection and the two source controllers are unchanged. The result reproduces all 110 corrected 41fa source/client payloads with original 64 units, fourteen limits and 2047 SSA capacity.

`WRAPPER_INVERSE.json` preserves the full original and changed wrapper. The original package and all native histories remain separate. This command executes no compiler, linker, native image or Torch. Actual CI18 execution is a subsequent gate.

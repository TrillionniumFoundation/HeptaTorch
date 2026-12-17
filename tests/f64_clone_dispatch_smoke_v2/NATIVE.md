# Actual F64 clone smoke result

The strict conditional-dispatch successor completed both fresh-reference cases
and then replayed every recorded native frame and full Owner read. This is a
bounded diagnostic of real F64 CloneBackward execution, not qualification of
the full declared rank0..4 and 256-element domain.

| Actual fixed case | Native operation | Backward behavior |
|---|---|---|
| F64 vector shape [2] | generic clone, opcode18 | three externally held explicit seeds |
| F64 scalar shape [] | preserve-format clone, opcode143 | three implicit scalar seeds |

Both cases retain the clone gradient, perform all three backwards with
retain_graph=False, accumulate a second time, clear both leaf and clone
gradients, and perform a third backward. The native output is compared directly
to fresh fixed Torch2.15.0+cpu observations; gradient values, layouts and Version
numbers are not computed as expected results by the host.

The final source SHA256 is
e3495440def4f7572ba1fbe78a29e482f69744f6b90a44eb8089d0194dcbc538.
The actual ELF is 10,391,552 bytes, SHA256
00c8f0d11438db1f8e38886fe2946dac16396c1ad1b61487b89d9ef34bde1a37.
All52 native units and the linker process ran from fresh objects.

Each native/pure pass covers 294 frames, 778 complete Owner reads, six backwards
and16 successful-allocation prefix rollbacks. The complete model checks all84
descriptor words and all eight live tables, including actual op17 parent and
graph references, independent Storage/Version objects, bound gradients,
public/stale capabilities and final reclamation. The pure replay reruns the
same complete numerical, layout, metadata, ownership and rollback functions.

The original2724 first attempt remains failed: the vector's opcode18 was
rejected with status7 before clone executed; its successful-prefix expectation
remains4. The independent scalar case passed. A narrow first dispatch correction
and its finite two-case success are retained separately. The final CFG revision
executes the leaf validator only on the selected F64/opcode18 path.

The current diagnostic tests contiguous rank0/rank1 inputs and clone-first
release. Arbitrary layouts, higher ranks, nonfinite inputs, leaf-first release,
a complete allocation-failure population and the full installed Torch RECORD
census are not claimed. The original loaded-library hashes and complete oracle
streams are checked. The hosted predecessor also provides the official wheel
readback, which remains distinct from this small collector's installation scope.

The three adapter files retain the entire original two-case gate and every
engine/model/reader assertion. Only source/native binding and source-capture
membership are extended, and complete original2724 cold admission runs again
before the successor admission.


# Descriptor page allocation and complete caller bounds

This packet proves local allocation and page-publication obligations for the
exact NG3951 source. Every definition is bound to the complete 31-unit build,
the 3,747-function projected source and the full aggregate.

The actual full run completed with exit code 0, empty stderr, and unchanged
bytes, modes and physical identities for all 47 registered inputs. The complete
1,466,427-byte proof has SHA-256
`8943fe00d25212fd0eba8909340416841f56c9a0b452f9f1b692ef07a2d313ad`.
All 18 semantic mutations were rejected before any whole-source identity gate;
their complete report is 10,998 bytes with SHA-256
`8df5fa0552a7be96911275fc7e448ce02a72eb9742a7b2c6e069ea3db6041f72`.

## Results

- Complete SSA identity flow and split-edge dominance establish node < 65536
  at all four descriptor_page call sites. This covers all ranks and loop paths
  without unfolding a sample of executions.
- Complete storage_capacity source segments and read-only helper closures show
  that success leaves the owner unchanged. Failure preserves a prior nonzero
  error or sets status 3. Only requested-capacity words and the error word can
  be written; this function does not resize or migrate an owner.
- All five alloc return paths preserve exact zero-fill/return ordering or a
  nonzero error on failure. All seven metadata writes and both slot-family
  records are checked.
- A failed allocation cannot publish a page. A successful page is completely
  zeroed before its pointer and hold handle are published.
- All 65,536 node IDs and all 256 in-page descriptor intervals are covered.
  The two header tables, tagged-address arithmetic and eight-byte kind words
  have exact nonwrapping bounds under the stated valid-extent premises.

## Complete originals and reproduction

The archive contains all 152 original files, 40,166,338 logical bytes, including
all 34 complete native-source inputs, every executed verifier source, input
ledger, complete proof/control output, original and mutated HIA bodies, process
results, source probes and development failures. Deduplicated storage retains
113 complete objects. The CRC64 XZ archive is 3,683,936 bytes with SHA-256
`cd49a23cd7026dea80caf4ed249435238ac08aa0af837f7515ed830102f6a949`.

From this namespace:

```sh
python3 -I -S -B verify.py --output /tmp/heptatorch-page-proof-fresh --replay
```

The output root must not exist. The reader verifies every full transport part,
one complete XZ stream, the full raw tar and each complete logical member. It
restores original file modes, runs the exact source theorem and controls with
new physical input identities, and compares both complete outputs byte-for-byte.

Two checker development errors are preserved: treating the F64 mutable owner
as parameter zero, and assuming one global abstract growth event rather than
the exact event on each source path. Their original results and source
snapshots are retained; the final run corrects both.

## Open global composition

Live/free extent separation and slot-generation contracts remain explicit
premises. Outer owner initialization, migration, retry/rollback and dynamic
edge-array layout must still be composed. Neither an in-bounds address nor this
local theorem establishes the global NONSCAN invariant. No native application,
Torch oracle, original GuardVM budget change, Source33 admission or default
promotion occurs here.


# Lowprecision Adam v6: complete original evidence

This delivery retains image a68e3f5f44b4ef79b5687a80696d194717410bc68f779c7d758e0be694140a2b, runtime 96c6d961, and all original execution identities. The source delivery is 162e48052d2849fa442a7b5bbc1932ab00fc4080.

## Actual results

Session 9351 passed the eight admitted ordinary cases: 72 fixed Torch stages, 24 Adam updates, 72 successful public 53 observations, and 5,776 complete frames. Child CPU was 14.462777 seconds; elapsed time was 16.078547 seconds. All 62 original files are preserved.

Session 20694 failed and was incomplete: worker exit -9, child CPU 4.481066 seconds, elapsed 4.651531767 seconds, no final worker REPORT. Case 00 completed nine stages. Cases 01 and 02 each recorded two stages and failed at step1/snapshot with 16 and 8 raw-bit differences. Cases 03–31 have no complete case file or captured streams; their startup state is not inferred. All 26 original files are preserved.

The complete terminal records the supervisor's inventory assertion and subsequent SIGKILL to the same worker PID/start_ticks. The later read-only memory observation is preserved separately; it does not establish resources at the instant of termination. The older v5 layout failures and reference session 23068 failure are unchanged.

## Two-location supervisor repair

The v3 controller preserves unique process enumeration, every stat read, and parent start_ticks equality. If the after-read confirms the parent exited, it follows the existing FileNotFoundError path before requiring a live parent in the inventory. Missing live parents, duplicate PIDs, reused start_ticks, and inaccessible metadata still fail. Its full old/new source and inverse are included.

The actual pure Python test passed 12 deterministic scenarios and a fixture with 24 rapidly exiting children, full pipe EOF and reaping. It executed no HIA, Torch, source VM, Owner or wire tests. Original application limits remain 90 CPU / 120 worker wall / 150 outer wall / 2 GiB / nice19.

## New operation24 reference

Independent session 78431 passed the predeclared 24 lawful Torch cases: Half/BFloat16 × sizes 1,16,31,32,33,64 × maximum/addcdiv_invalid. Full site bytes were checked before and after; child CPU was 23.395447 seconds and elapsed time 31.157964302 seconds. All 28 original files, including all 24 case records, are preserved.

Observed Half maximum uses 0x7e00 in scalar tails and 0xffff in full 32-lane vector blocks. Half addcdiv with an invalid quotient and NaN parameter produced 0xfe00 in these fixed cases. These observations motivate the separately bound v7 implementation; they do not convert v6 layout32 into a pass.

## Boundaries and files

The original source/image binding, worker/request derivations, full control inverses, helpers, raw reports and three complete lossless carriers are included. Archive paths preserve the historical source and physical execution identities. Replaying a request requires a separately admitted new execution identity; this delivery does not rerun an old task.

No complete32, whole Owner, complete PyTorch rewrite or aggregate cgroup qualification is granted. The original 14 caps remain unchanged. Original physical observations stay in exact raw report bytes; no parsed 64-bit physical subtree was reserialized into the summary. Main/ref installation remains with the root agent.

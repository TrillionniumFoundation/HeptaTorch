# Shared mean backward expansion

This candidate changes only `sd_backward` in frozen 4410 owner `scan3920v1_15`.
The original sum-style backward and the genuine F32 Mean backward share their
identical expansion loop. The non-Mean route still reads the original gradient
pointer at every element. The Mean route uses the existing scaled scratch and
releases its hold exactly once on each original exit.

The finite verifier compares all 22 mode/block boundaries, including opaque
calls, checked traps, successor arguments and returns. The remaining 160
functions, 95 external declarations and all 256 signatures remain unchanged.

Actual desktop compilation used the original 729088-byte HIA compiler with
SHA-256 b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f.
Both compilation processes completed successfully with empty stderr. The
before object matches the previously recorded ai395 object exactly.

| Measurement | Before | After | Change |
| --- | ---: | ---: | ---: |
| sd_backward text bytes | 18745 | 15880 | -2865 |
| Complete owner object bytes | 695856 | 692920 | -2936 |
| Function blocks | 39 | 34 | -5 |

Run the portable source and recorded-object replay with:

```sh
python3 replay_local_static.py --package .
```

The replay checks the saved complete files, reruns the finite source verifier
and reads both exact recorded ELF objects. It does not invoke a compiler or
execute an HIA image. Original subprocess budgets and all 14 limits remain in
the evidence. Full source admission, the complete 64-object cold build, the
linked image capacity and native numerical/GC qualification remain pending.

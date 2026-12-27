# Preserved combined 318 candidate cold failure

The cumulative source index `8c3bd408437fe67d37460dbdda74be4b3c4cff4e46b176f1683b03f753f8c8af` passed its source checks. Its single fresh original cold run subsequently failed: the original compiler accepted `rng03` and `scan3920v1_00` through `_27`, then refused `scan3920v1_28` with exit 2 and empty stdout and stderr. There were 30 actual child processes, 29 successful compilations, and 34 unstarted compilations. Linking was never started and no executable or new behavior result exists.

The outer cold task retained its original 600-second and 4-GiB limits. Its observed run ended with exit 1 after 69.887851626 seconds, complete output and no supervisor timeout. The complete source/control binding, original build, all process records, request, launch, cgroup observation and streams are retained verbatim. The failed unit's complete 506,325-byte source is included.

The physical index covers all 174 original files and 49,284,405 bytes. The lossless archive contains 78 complete textual records. Ninety-six raw source copies, original tools and compiler outputs remain at their indexed host paths after full-byte verification; this metadata package does not claim to upload those 47,176,130 raw bytes. No original file was deleted or altered.

Run `python3 -I -S -B VERIFY.py` to reconstruct and validate the exact archived records, all identities and the recorded failure. `--verify-host` additionally reads every original physical file and all 1,331 watched inputs. Both modes only verify records and never invoke a compiler, a native image or Torch. The original collector's source-map assertion failure and its complete, narrowly corrected inverse are retained separately from the original product failure.

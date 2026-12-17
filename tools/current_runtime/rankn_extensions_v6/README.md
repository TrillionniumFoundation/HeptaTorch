# Eleven-stage cumulative native HIA runtime

This build appends the six mixed-dtype comparison operations at60023 to the
complete2527 minimum/maximum image. It preserves all ten preceding source
stages and the complete original chain2414 paired ancestry.

The actual unified CLI cold build completed all45 units and independently
reproduced the standalone comparison build's complete source and ELF bytes.
The readback checks all138 cumulative build inputs, the16 frozen comparison
source files, and both builds'45 compiler units and46 complete compiler/linker
processes, including every input, object and stderr file.

| Product | Complete identity |
| --- | --- |
| Functions | 2,537 |
| HIA source | 7,883,241 bytes; `a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a` |
| Native ELF | 9,502,720 bytes; `1c521aca5d469d6589d88cfcfd8f53051f372f3a45ddd562fcdff6d5f7909d42` |
| Source stages | rounding, join/promotion, legacy F64 rounding, read-only validation, arg reductions, typed copy, logical reductions, chained-layout AD, clone AD, minimum/maximum, mixed comparisons |
| Native build | 45 fresh units; no reused objects |

Use the explicit unified profile with fresh output:

```sh
python3 -I -S -B tools/runtime_cli/build.py \
  --profile extensions2537 \
  --parent /absolute/path/to/chain2414/composed/aggregate.hepta \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker-image16 /absolute/path/to/generator-session-linker-image16 \
  --output /absolute/path/to/fresh-extensions2537
```

The parent, compiler and linker identities are checked before execution.
Omitting the provided parent requires the original input32 linker to rebuild
the complete ancestry. The existing source-only route supports the exact
provided parent and does not accept native tools.

`derive.py` pins the entire v5 wrapper, v5 derivation helper and original v4
builder. It reconstructs the complete frozen v5 body, applies seven explicit
changes, reverses every change, and verifies the entire predecessor byte
stream. The original v5-to-v4 inverse is retained inside the new derivation
record. The original ancestry, process, toolchain, partition and complete
input checks remain active.

`native-cli-readback-v1.json` records the actual CLI process and both original
cold builds. The CLI took34.68 seconds and retained complete stdout/stderr;
all processes exited successfully with empty compiler/linker stderr. The
existing18 launcher tests also passed with the new profile included.

These records qualify native source construction and reproducible compilation.
The comparison numerical/ownership gate and all inherited same-image runtime
populations have their own execution records. The default runtime and
whole-PyTorch acceptance counters remain unchanged.

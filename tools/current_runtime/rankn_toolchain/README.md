# Reproduce the standalone rank-N native toolchain

`bootstrap.py` builds the fixed HIA compiler and entropy session linker used by
the rank-N candidates. It accepts the existing exact Hepta checkout and a new
output directory. It does not fetch source, install Python packages, execute
tensor operations, or qualify a HeptaTorch application.

Requirements are CPython 3.12, Linux x86-64, GNU `ld`, Git, Bash, `sha256sum`, and
`cmp`. The Hepta checkout must be at
`f33d8da316de8fdf27b504371f1a5310997ff548`, retaining root `pyproject.toml` and the
`hepta`, `tools`, `examples/hia_bootstrap`, and `docs` directories. A sparse
checkout of those paths is sufficient.

From the HeptaTorch repository root:

```sh
python3 -I -S -B tools/current_runtime/rankn_toolchain/bootstrap.py \
  --upstream /absolute/path/to/fixed-hepta \
  --output /new/rankn-toolchain
```

The bootstrap reproduces the initial B0 compiler with the host assembler and
GNU linker, executes B1/B2/B3, and verifies two standalone self-rebuilds with an
empty `PATH`. It then executes the existing expanded-profile, borrowed-module,
owned-module, interactive-session, ABI3-stack and entropy-linker builders. Their
source pins, fixed compiler and linker hashes, repeated native generations, and
the original sixteen capacity controls remain in force. The fixed historical
HeptaTorch application witness comparison and the full upstream compiler
qualification campaign are separate gates; this entry point does not claim
either result.

| Tool | Output relative to the new directory | Required SHA-256 |
| --- | --- | --- |
| ABI3 compiler | `hepta-stack-budget/native/stack-module-compiler` | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| Entropy session linker | `hepta-current-entropy/generator-session-linker` | `761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e` |

`build.json` records the actual process arguments, return codes, both stream
EOFs, timing, byte counts and hashes, the pinned inputs, and final tool paths.
`processes/` retains the original stdout and stderr bytes. Each existing builder
also retains its own detailed receipts and native generations. Inputs are
checked again after completion. Failed phases retain their original logs and a
`FAIL_NATIVE_TOOLCHAIN_BUILD` receipt; a timeout never becomes a successful EOF.
Output directories must be new, so prior tool bytes or receipts cannot satisfy
another requested bootstrap.

Use the resulting tools for a candidate's own complete cold build, for example:

```sh
python3 -I -S -B tools/current_runtime/rankn_f32_binary_v1/build.py \
  --compiler /new/rankn-toolchain/hepta-stack-budget/native/stack-module-compiler \
  --linker /new/rankn-toolchain/hepta-current-entropy/generator-session-linker \
  --output /new/rankn-f32-build
```

`PASS_NATIVE_TOOLCHAIN_BUILD_ONLY` certifies only this toolchain reproduction.
It does not transfer any previous runtime result to a newly built application,
and it does not close an upstream declaration or whole-system contract.

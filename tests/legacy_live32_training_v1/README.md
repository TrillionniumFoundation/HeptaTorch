# Original Live32 replay on owned-training 2269

This entry runs the complete maintained Live32 historical-golden replay on one
explicitly selected native application:

| Binding | Required identity |
| --- | --- |
| HIA aggregate | `184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839` |
| Native ELF | `57fe4026215d8a24b922610c697a07c1e6396948adea6fdd783570284d29c126` |
| ELF bytes | 8,671,232 |
| Functions / compile units / compile-link processes | 2,269 / 41 / 42 |
| Complete native build artifacts | 129 |
| Linker | fixed image16 `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68` |

The native HIA executable performs the runtime operations. Python supplies the
original transport, capture, parsing, and comparison code.

## Fixed complete population

The input is the complete original 2019 Live32 archive: 32 trajectories, 2,132
frames, and 4,264 whole Owner observations. Its original actual Torch comparison
covered 17,455 binary32 words, 1,137,600 serialized state bytes, 238 absolute
Version comparisons, and 166 gradient-presence comparisons.

This command uses those recorded observations as its fixed expected values.
It sets `Torch_executed=false` and does not execute a new Torch oracle.
Historical runtime qualification is not transferred to the new application.

The four original partial backward prefixes and their two-record results remain
part of the denominator. The original `invalid-ordered-interval` status-7 frame
also remains. There is no case selection or new tolerance.

## Exact source adaptation

The complete original runner
`tests/legacy_live32_successor_v1/run.py` is pinned to SHA256
`f8e28f203524f1951e8f0c3b4520a9f7d7a1957579e65bb753afdcfdb9349e20`.
Its entire `replay_child`, transport, response, capture, and
`current_observation` functions remain byte-identical. Every old and new raw
Owner is decoded with the original complete 84Q and eight-table checks.
Every fresh raw Owner must equal the whole historical Owner, including the
header and the family word at byte 4088. No byte mask or projection is applied.

The changed complete declarations are `bind_current` and `main`:
they bind the actual 2269 build, select its explicit output labels, and scan
all historical request records for family-selecting commands. The scan includes
the outer 16-byte owner transport header and the unchanged inner frame header.
It does not translate requests or responses.

The original Owner-reader source is pinned to
`8d3e9a102d04cf7b9cb313fe1b8fe022e3337af8d54fac79a99e91464888ee4c`.
Five exact identity/count/file-label substitutions select 2269.
Only `derive_owner` changes; that original function still proves its entire
executed Owner checker back to the historical 2019 checker and then to the
original frozen checker. Every checker declaration except `bind_profile`
remains byte-identical.

Both whole source inverses and the actual executed runner/reader bodies are
saved before native replay. The adapter also requires all 2,132 historical
requests to omit opcodes 168, 217, 218, 220, and 221. Thus this old population
has no request that selects a typed autograd family. This additional scan
does not exempt any current Owner bytes from the full comparison.

## Complete current build binding

The original cold artifact reader
`tests/native_extensions_v3/cold_pair.py`, SHA256
`4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58`,
is derived through a complete byte inverse. Its explicit selections are 41
units, 42 processes, 39 core units, and the separately pinned image16 linker.
All original object, complete ordered link-request, source, tool, process exit,
stdout/stderr EOF, and empty-stderr checks execute.

The selected image16 limit is 16 MiB; the input and stack limits remain 32 MiB
and 8 MiB. The adapter checks the actual build's published complete image16
derivation. It does not label the larger application as an 8 MiB image.

The owned-training coordinator, its whole original derivation, every declared
input, every declared source stage, complete child reports, and actual
constructor/build process streams are bound. Both whole owned-training branch
inverses must pass. The binding is repeated after all native children finish.
The scope remains the coordinator's declared input maps; an exhaustive inventory
of every transitive constructor dependency is not claimed.

Every child executable is also read through its own `/proc/<pid>/exe` and must
match the complete selected ELF.

## Reproduction

Keep the complete successful `typed_owned_training_v1/build.py` output and all
of its declared input paths unchanged. A reconstructed-parent output and a
provided-exact-parent output are both accepted when their complete identities
and receipts pass. No ancestor native image is executed as a substitute.

Restore the fixed historical capture into a new directory:

```sh
python3 -I -S -B tests/legacy_live32_successor_v1/archive.py \
  --output "$HISTORY"
```

Run the new complete native gate into another fresh directory:

```sh
python3 -I -S -B tests/legacy_live32_training_v1/run.py \
  --build "$OWNED2269_BUILD/native" \
  --historical "$HISTORY" --output "$LIVE32_OUTPUT"
```

The archive is SHA256
`a3bf4c044d63646da5f882a3dd42fc16669f25a897c61dc1989623d555ce7b82`;
its separate full manifest is
`a6576536b9bb0175efdb676aa2021c1315c569f704c8eed9e2cc2b26eeefbc40`.
All 21,806 members, 122,205,155 bytes, and their modes are checked before and
after replay. Original external reference/build binaries are not part of that
historical archive and are not claimed as newly rechecked.

## Status and retained failures

The first attempt stopped before any native child because a declared input of
the restored older build had subsequently changed in the working repository.
It remains a failed custody admission. The next attempt used a new complete
default build and passed its build binding, then stopped before native execution
because this adapter's added opcode scan initially omitted the outer 16-byte
transport header. The failed adapter source and both failed reports are retained.

The scan now follows the original complete transport framing. The original
frame parser, raw Owner comparison, historical captures, numerical expectations,
and native HIA source were not changed. The third attempt completed with
`PASS_FRESH_NATIVE2269_FULL_LIVE32_HISTORICAL_GOLDEN` and process exit 0.

It executed all 32 distinct native children and all 2,132 frames. All 4,264 fresh
whole Owner observations matched the corresponding historical bytes, totaling
2,958,269,568 compared bytes. The four partial backward prefixes and the one
uniform refusal passed unchanged. Every child closed with exit 0 and both EOFs.
The complete historical archive was checked before and after; all 454 current
inputs and 21,448 current capture files (69,804,347 bytes) were rechecked.
The additional scan found all 2,723 original commands and no family-selecting
opcode. The 11,743,580-byte full report is SHA256
`5d3fac556e945c620f1190bff377446c319f4c781d00e947e62518af44f31c0e`.

`observed-run.json` records the exact result, source/build bindings, retained
failed attempts, and durable raw-evidence archive.

Fresh Torch execution, other historical regression populations, a complete
private-allocation transition ledger, and the full PyTorch rewrite remain
outside this command's scope.

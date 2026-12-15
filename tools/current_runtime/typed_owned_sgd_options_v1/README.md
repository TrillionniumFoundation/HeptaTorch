# Typed owned SGD: dampening and Nesterov

This independent successor composes the complete captured2299 parent with native dampening and Nesterov. The first candidate has **2,317 functions**. Its complete parent inverse and cold native build passed. The independent fixed-Torch population is pending native comparison; this checkpoint does not qualify the extended numeric domain or replace the default runtime.

## Scope and behavior

The inherited kind-3 optimizer uses Half/BFloat16 CPU tensors, dense contiguous offset-zero layouts, ranks 5 through 64, and counts 0 through 262,144. It retains existing 220/221 gradient ownership and real defined-empty gradients/buffers. Existing all-None steps remain read-only.

Dampening accepts finite signed original F32 values. For an existing buffer, HIA completes the multiply and its Version increment, computes binary64 `1-d`, checks that alpha against the target dtype's finite range, and executes a separate typed add with another Version increment. The first buffer remains the gradient clone and ignores dampening. No eager two-increment check precedes the multiply.

Nesterov creates a separate native gradient tensor after the momentum operation. Its original F32 momentum is checked as the typed add alpha. Temporary gradients are released on successful and captured outcomes; transport failure uses the original whole-frame rollback.

Default constructor validation remains the complete inherited `optimizer_defaults`: a default Nesterov configuration requires positive momentum and zero dampening before group overrides. The finite group configuration admits the separately observed override behavior. No-options occurrences delegate to complete old-function aliases.

## Explicit exception results

No opcode, optimizer kind, or request mode is allocated. The existing request is `(72, optimizer, 1, 0, 0, 0, 0, 0)`. Transport success with header value zero carries a captured optimizer exception, not a successful update. Use this directory's `client.decode_response(...).raise_for_error()` for the RuntimeError class and c10 dtype message.

| External code | Failed operation | Original coefficient in payload |
| --- | --- | --- |
| 1 | Weight-decay checked alpha | F32 weight decay |
| 2 | Learning-rate checked alpha | F32 learning rate |
| 3 | Dampening checked alpha | Signed F32 dampening d; not computed 1-d |
| 4 | Nesterov checked alpha | F32 momentum |

The old success and codes 1/2 payloads stay byte-compatible, and the extended decoder delegates them to the fixed captured2299 decoder. The old decoder rejects codes 3/4. The native internal location encoding uses occurrence stride 8 to keep four error codes disjoint; this encoding is not the wire payload.

Mode 1 preserves earlier visible operations. An existing buffer's multiply survives a later dampening-alpha error. New buffers from the failing group remain uncommitted and are released; existing buffer mutations, empty state mappings and prior parameter/group updates retain inherited captured-error semantics. Mode zero treats checked-alpha failures as status 7 with complete frame rollback. Allocation and protocol failures remain transport errors with full-frame rollback in both modes.

## Reproduce source and native build

```sh
python -I -S -B tools/current_runtime/typed_owned_sgd_options_v1/compose.py \
  --parent /absolute/path/to/captured2299/aggregate.hepta \
  --output /fresh/path/options2317
```

The exact parent SHA is `ed8272fe5c1fd35f5cf494f69305d04eb237660f96dacd5d56c865bb52d3c0b3`. The composer pins numerical r2 files from commit `ad4aa2cf9d434cc918231e9ffc426668d92af1e6`, compares their complete emitted HIA, retains six full old-function aliases, reverses the whole successor to the parent bytes, and rechecks every input.

Only six parent functions change: word validation, group configuration, the atomic and captured occurrence dispatchers, captured location packing, and captured payload generation. Twelve numeric helpers and six complete old aliases are added. The default constructor, ownership, group planning/commit, state inventory, publication, release, frame transaction and response-header functions remain byte-identical.

Use the existing `integrated_is_set_to1317_v1/partition_portable.py` and `linker_image16_v1/portable.py` with the admitted compiler/linker. Initial source SHA: `1d5ea872f0d76a484ebfbffaec91534f512e6d07fa2b64469ce9439237e83820`. Cold ELF SHA: `b0368b0a2f0753edacfb72efe5e6a6776f8bfcce9c8a68f2bc72b2c71d0e4dd8`, from 42 units and 43 compiler/linker processes.

The captured2299 registry and checker stay frozen for its independent coordinator and CI. The new options profile is separate. Numeric qualification requires fixed-Torch observations and exact raw/metadata/state/Owner comparisons; a source inverse or successful compile is not that qualification.

## Check the isolated request-mode profile

```sh
python -I -S -B tools/current_runtime/typed_owned_sgd_options_v1/check_mode.py \
  --runtime /absolute/path/to/options2317/aggregate.hepta --require \
  --output /fresh/path/options-mode-check.json
```

The separate profile binds 23 current functions, six complete parent aliases, 21 inherited route/state functions, the decoder, protocol and their producers. It also pins the frozen captured2299 checker and registry. The positive source check passed; required-mode checking rejected the plain 2299 parent and both synthetic hybrids with an old stride-4 catch or payload function. The unchanged old checker still admitted 2299. These are source consistency controls, not runtime or global opcode coverage claims.

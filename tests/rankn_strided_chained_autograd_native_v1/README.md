# Actual chained AsStrided native gate

This gate executes opcode60016 on the exact 2414-function HIA candidate against
the unchanged actual-PyTorch reference in `rankn_strided_chained_autograd_v1`.
The original population contains 1,032 recipes, 2,316 view constructions and
4,128 backward calls. It includes ranks 5–64, depths 2/3/4/8, different ranks
within a chain, offset/cropped intermediates, empty intermediates and outputs,
positive output overlap, zero strides and unusual singleton strides.

## Recorded qualification

The complete native gate and complete raw replay passed on source
`140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7`
and ELF `862c6a44dcf6797e2dbba84ad310c10bdcae0b79001d7c1609498c6b319f7a80`.
The build reproduced two cold 43-unit images with 136 identical products each.
`result-v1.json` records the finite qualification and original report hashes.

| Original fixed population | Verified count |
| --- | ---: |
| Cases | 1,032 |
| View constructions | 2,316 |
| Backward calls | 4,128 |
| Gradient clears | 1,032 |
| Prefix rollbacks | 7,476 |
| Stale handle refusals | 7,476 |
| Actual Torch differences | 0 |

Three additional private-ancestor lifetime controls also passed; their three
backward calls are separate from the original population totals. The native
capture contains 33,903 frames and 53,172 complete Owner observations. Raw
replay consumed all 62,907 recorded files and reconstructed 37,242,428,736
Owner bytes. It launched neither tensor implementation. Reference collection
used the pinned actual Torch 2.15.0+cpu wheel and checked all 12,567 immutable
installed members. Full Python/support-process custody remains a separate
supervisor requirement, as stated by the original reference reader.

## Gate behavior

`native.py` uses the existing complete paired-build reader and original wire
transport. Every view construction and backward has a failing suffix check
that must restore the complete committed Owner and pointer. Actual outputs,
leaf gradients, geometry, Storage bytes, Version and autograd identity flags
are compared with the original actual Torch observations. No host Tensor
arithmetic or gradient model is used.

The physical decoder retains a full reversible derivation of the original
direct-view observer. It preserves every geometry, row, Storage and Version
predicate and every one of the 84 descriptor-word checks. Its changed graph
census counts immediate parent edges independently from flattened `_base`
ownership: nonleaf incoming references are not leaf-gradient references.
Every private intermediate row must remain live while an actual child owns it.

Three additional native lifetime controls release the public root and all
intermediate handles, execute the original first numerical backward through
the final public view, refuse stale public access, then require full cleanup.
They cover depth2, depth8/rank64 and an empty intermediate. Their numerical
expectation is the unchanged original first actual backward. The additional
public-release ordering is explicitly a native lifetime control, not another
actual Torch lifetime experiment or another original-population case.

## Execute

First collect the original complete actual reference with its pinned private
Torch interpreter and wheel. Use the original collector's documented source
and installation checks; the native test does not substitute a reference.

```sh
/private/torch/bin/python -I -B tests/rankn_strided_chained_autograd_v1/reference.py \
  --wheel /reference/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl \
  --output /new/chain-reference

python3.12 -I -S -B tests/rankn_strided_chained_autograd_native_v1/native.py \
  --runtime /build/chain2414/native-first/heptatorch \
  --build-report /build/chain2414/report.json \
  --native-sha256 COMPLETE_NATIVE_SHA256 \
  --reference /new/chain-reference \
  --output /new/chain-native
```

The fixed complete source hash is the default `--source-sha256`. The executable
identity must be supplied explicitly from the actual build. The full original
paired-build reader runs before and after native execution.

For an initial diagnostic, pass one or more exact `--case` identifiers, such as
`--case rank05-identity-v0`. The lifetime controls still run. The report then
states the selected cases and uses a separate partial status; it cannot claim
the full original population.

## Read recorded execution

```sh
python3.12 -I -S -B tests/rankn_strided_chained_autograd_native_v1/replay.py \
  --native /new/chain-native \
  --runtime /build/chain2414/native-first/heptatorch \
  --build-report /build/chain2414/report.json \
  --native-sha256 COMPLETE_NATIVE_SHA256 \
  --reference /new/chain-reference \
  --output /new/chain-replay
```

The pure reader uses the complete unchanged original raw transport/CAS reader.
It reconsumes every recorded request, response, full Owner and original case,
and recomputes case/edge/backward/rollback counts from the fixed recipes. It
executes neither HIA nor Torch. Its semantic comparator is shared with the
native gate, so it is not presented as an independent numerical oracle.

Native output retains original wire streams, lossless Owner blocks, per-case
observations, producer source copies and completed process records. Failures
retain a separate `failure.json`; retries require fresh directories. Large raw
execution data stays in the selected output directory and is not duplicated
in this source package.

This gate does not run the inherited 2,260 direct-view cases, allocator-failure
matrix, general mixed-operation graphs, other dtypes, retained nonleaf
gradients, higher derivatives or full PyTorch acceptance. Those retain their
own implementation and execution requirements.

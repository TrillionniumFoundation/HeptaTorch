# MSELoss: frozen source, products, reference and complete wire records

This packet preserves the bounded, unweighted F32 MSE implementation and its
93 frozen cases. The population covers functional and module entry points,
`none`/`mean`/`sum`, rank 0–4, contiguous, transpose, offset/gapped, broadcast
and empty layouts; input/target/both gradients, three backward traversals,
same-operand AD, legacy arguments, warnings, and one expected API exception.
The original observer and comparison policy remain byte-for-byte unchanged.

## Historical results remain separate

| Population | Original semantic result | Record identity |
| --- | --- | --- |
| Original client | 0/93 | `mse/first-capture/native-baseline` |
| First frontend | 87/93 | `mse/first-capture/native-candidate` |
| New v3r1 source and image | 93/93; 28,035 fields; 8,426 frames | `mse/native-v3r1` |
| Current e11 client plus the two MSE changes | 186 cases, 187 sessions, 20,302 replayed frames | `mse/current-client-composition-v1` |

The current-client population combines MSE93 and load-state93 observations
from their separately recorded images. It does not establish a single fused
native image. ROOT's later axis/copy/MSE fusion is outside this packet.
The old rootfs v2 and original-v3 final raw records were lost. Their documented
custody gap remains; the new v3r1 execution is not a replacement identity for
those records. The unique Torch93 capture is reused, never recaptured here.

## Dependency and command

The immutable dependency is repository `TrillionniumFoundation/HeptaTorch`,
commit `94acd8f033aa9f663ebf6e7011106caae466fed3`, namespace
`tools/current_runtime/load_state_dict_v1`, tree
`593a53a3098ae54de1e16bf54b377902bb480491`. Restore its 1,397 content-addressed
objects using that packet's documented entry, and retain its complete 286-file
package. This packet validates every dependency file and object before use.

```sh
python3 -I -S -B reproduce.py \
  --loadstate-package /absolute/path/to/load_state_dict_v1 \
  --loadstate-objects /absolute/path/to/restored/objects \
  --output /absolute/path/to/new-mse-replay
```

Use a new output directory. `--compare-originals` additionally requires the
historical H paths and compares their physical identities; portable restoration
does not require those paths. Restoration creates new files and records their
new identities separately. It preserves the bytes and modes of all 2,963 MSE
files, the complete 3,127-file dependency history, and all 35 basis source files:
6,125 files, 471,284,298 bytes. The packet stores only 1,191 new unique content
objects; existing objects remain explicit immutable references.

## What the entry actually checks

The portable source/product checker binds all 185 original read inputs, their
old bytes/modes and recorded physical identities, then measures the restored
identities independently. It preserves the exact one-function runtime inverse,
all 31 whole-unit and manifest inverses, unchanged imports/signatures, original
14 limits, all 37 cold inputs, 32 recorded tools, 66 products, object relocations,
stack paths, complete reconstructed link request, and final ELF byte pins.
It imports the fixed builder only for source parsing and the inspector only to
read objects. It never invokes the compiler, linker, or resulting executable.

The entry regenerates the two Python frontend files from each recorded baseline
with complete byte and AST inverses. It then replays every saved request and
response through the frozen observers and compares the complete observations
and original semantic comparisons. Historical failures remain exact failures.
The four MSE populations plus current load-state controls total 465 cases and
466 sessions. Each child reader is protected by an audit hook that forbids
process creation and importing Torch. Profiles change only explicit paths;
their module pins, plan, observer, products and expectations remain unchanged.

The source change is only `scanpartial_v1_previous_incoming_describe`, in unit
`scan3920v1_14`; it uses the established contiguous incoming-gradient layout
contract and does not write Version fields. The other 3,828 bodies are unchanged.
Runtime SHA256: `320f441170fb16746b6550c1e04ca1ab1a500603f2819de8406412781dbc74af`.
ELF SHA256: `fc8f021dc32e69b027fa4f63d6e97f807585070e1f5a629688d686e5804a9ecd`.

No full MSE dtype/shape/AD compatibility, weighted MSE, original35, source33,
global qualification, or default promotion is claimed. Full private H SDK
records and the unrelated legacy diagnosis are excluded. Existing public job
identity markers are preserved as non-authentication metadata.

The complete entry also restores every file from the first successful portable
verification and its exact input packet by content references. The core
`verify.py` entry remains available for the same source/product/wire replay.
Full verification records have their own old/new physical-identity ledger.
Allow approximately 2 GB of free output space for both restored trees.

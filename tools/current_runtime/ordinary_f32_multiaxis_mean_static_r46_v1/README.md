# Ordinary F32 multi-axis mean: source and recorded unit compilation

This package preserves the frozen no-grad multi-axis mean proposal on the actual 4,402-function parent. Its local command validates the source transformation, typed and argument proofs, complete owner22 and owner27 reversals, the actual 14 client files, and four previously produced ELF objects. It does not compile, link, run the native program, import the client as a live session, or run Torch.

## Local replay

From this directory, with an existing parent directory for a fresh output:

```sh
python3 -I -B -S replay_local_static.py --output /tmp/mean-static-replay
```

The output directory must not already exist or overlap this package. The command writes REPORT.json and rejects subprocess and network use. LOCK.json fixes every package member by size, SHA-256, Git blob identity and mode. Recorded objects are bounded compressed data and are never executed.

## Implemented source scope

The original public mean method signature is preserved. A new branch in Tensor._reduce accepts tuple or list dimensions for ordinary F32 tensors with rank 0 through 4, at most 262,144 elements, and requires_grad=False. Axes are normalized before duplicate checking; an empty sequence selects all axes. Scalar axes 0 and -1 are supported through the same explicit normalization. keepdim follows the original flag validation. This does not add a dtype keyword or autograd support.

The private dispatcher retains its prior command and single-axis paths. Its new suboperation passes the original public handle to one owner27 helper. The helper accepts operation 8 only, checks the actual ordinary F32 input, shape bounds and no-grad flag, invokes the unchanged sd_sum_tensor, then performs one F32 division per result after the sum. The sum dtype argument is not claimed to disable gradients. Output-count zero skips division; a selected empty extent uses the existing F32 0/0 behavior. Existing plan, layout and capacity rejection remain in force.

The proposal adds one function, changes one dispatcher body, and changes exactly heptatorch/_tensor.py among the 14 actual client files. Owner22 reaches 256 signatures; owner27 reaches 229. A future operation is not supported merely because this private entry carries an operation parameter.

## Recorded compiler results

| Unit | .text before | .text after | Delta | Object before | Object after | Delta | Relocations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| owner22 | 330,533 | 332,205 | +1,672 | 451,048 | 453,184 | +2,136 | 752 to 754 |
| owner27 | 748,293 | 755,667 | +7,374 | 858,848 | 867,328 | +8,480 | 863 to 876 |

Each pair used the fixed original compiler, a 330-second outer budget, 4 GiB memory limit, two 120-second compiler calls and all original 14 limits. All four compiler processes exited zero with empty stderr. These results establish unit compilation and ABI evidence only. There is no linked-image size, numerical, Owner or replay qualification for this proposal in this package.

## Evidence and limits of local reproduction

Original HIA, transform, verifier, parser, recorded ELF bytes and complete two-unit before/after bodies are included. Dependency contracts are checked as complete original bytes plus the original builder's header and typed ABI; their bodies are not newly typechecked with the narrower READBUF parser. The original verifier still checks every selected function and argument path. The original 82-source maps, full manifest endpoints, runtime splice, actual client14 maps and whole inverses are preserved. The other 62 native units and the full parent runtime are referenced by their original pins; the local command does not restore or re-admit that complete parent tree.

Three original static-adapter failures are retained: source-prefix binding, support for existing buffer.len/int.cast types, and the actual command_argument wrapper partitions. Complete controller and verifier endpoints and exact repair edits are included. Their original requests and all six durable job files remain fully preserved in the private archive; the public package carries their original pins and complete reversibly projected stdout/stderr. It does not claim to rerun the historical controllers or their private requests.

The original measurement controller, its seven exact changes from the successful FIFO template, unchanged eleven helper functions, full request/launch reversals, original compiler process records and four objects are included. Public metadata uses explicit reversible identity aliases. Full original stdout was read as bytes; it was never reconstructed by JSON encoding. The strict identity scanner has no exceptions.

## Fixed upstream numerical mapping

The pinned upstream revision is 31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457. The original CPU mean_out uses sum followed by one division. The package includes the full original test_reductions.py and exact decorated methods for _test_ref, test_ref_small_input and test_empty_tensor_empty_slice.

The numerical reference mapping selects ordinary F32 CPU instances, including dimensions [0,2] and [1,3], and retains the original self.assertEqual(result, expected, exact_dtype=False). The empty-slice reference requires NaNs. The four dim_multi tests check shape and are not numerical evidence. This mapping has not been executed by this package; the original single-axis regression is not a multi-axis numerical qualification.

This package remains separate from the running combined source/cold chain and from later gradient work.

# High-rank Bool public clone route

This independent client candidate connects default `Tensor.clone()` and `heptatorch.clone(input)` for rank greater than four, Bool dtype and `requires_grad=False` to the existing HIA command `(185, 1, 1, handle)`. The original encoder pads the four reserved words with zero. The HIA implementation remains responsible for admission, storage, layout, copying, status and ownership.

## Exact production change

The base is the complete published expanded-truth client14: `_tensor.py` blob 054105b3a3b1681518528a58d4f00c6e8961d294 and `_rankn.py` blob d43de76314d811e90ee8cd112bb307d76c476314, with all fourteen identities in `literal-delta.json`. The candidate changes one complete method by inserting 459 bytes. Its complete forward and inverse reconstruct the original whole file. The other thirteen files and every other Tensor byte are unchanged.

The default high-rank path previously sent opcode18. The legacy `valid` function rejects descriptor rank greater than four. Dedicated185 accepts a rank-N handle, calls the original `rankn_views_admit`, computes layout in HIA and allocates its output. The ordinary Bool path through `rankn_index_select_admit` requires dtype at most6 excluding3 and zero gradient/requires fields; `tmv_previous_views_admit` additionally requires no history and an ordinary root or an admitted simple view/base. All these checks remain in HIA. Client metadata does not grant native admission.

The new branch rejects a response that republishes the input handle and wraps a successful result as rank-N. There is no Python numerical fallback. Low-rank clone, other dtypes, requires-grad cases and every explicit argument or memory-format request retain their original source. Explicit `memory_format=preserve_format` and `memory_format=None` remain outside this narrowly changed high-rank domain.

The required Bool kernel successor is the complete `rankn_clone_common_store.after.hepta`, blob48114d24925f7e37f9d2e368b69fb2b23deb943f. This package preserves its bytes for an explicit native prerequisite; it neither compiles nor executes that HIA function.

## Executable SOURCE scope

`apply_client.py` reads and checks all complete originals, programs, delta and candidate; imports all fourteen modules with the fixed canonical loader and its one original `nn.functional` alias; executes the real public clone methods against explicitly synthetic metadata and transport; and writes all fourteen complete final source files plus `REPORT.json`. It rereads all inputs and every emitted file. The loader is the exact23b4d3f74af733b532ef3af165b53b3fb39f3a9d successor, not the earlier alias-rejecting implementation.

The finite suite declares225 shared observations before and after. These cover six dtypes, ranks0/1/4/5/32/64, both requires-grad flags, method/function calls, explicit formats, empty shapes and invalid lifecycle/input cases. Exactly ten shared observations may change: high-rank Bool/noAD default method/function requests. The other215 must remain completely equal. The candidate adds52 observations for seven original NativeError statuses, six malformed response shapes and the immediate next call. It preserves each original NativeError object without translating status7 into a special division or clone exception. Seven mutated call paths must each be rejected.

The declared totals are225 baseline,277 candidate and502 full observations. They are execution expectations, not observed results at publication. Synthetic successful responses do not establish HIA acceptance, numerical behavior, live Owner behavior or PyTorch compatibility. The suite does not run the prior expanded-truth79/395 or the four-family native matrix. It does not transfer an earlier producer's SOURCE qualification; the separately repaired producer inputs leave these same fourteen source bytes unchanged.

Run in a fresh output directory with CPython3.12:

```sh
python3.12 -I -S -B continuation/bool_clone_rankn_public_v1/apply_client.py \
  --repository /absolute/checkout \
  --input /absolute/checkout/continuation/bool_clone_rankn_public_v1/input.json \
  --input-sha256 b070e2fd3a3342c480430ee1d570c8468d7e14af3b414bef708e5f4e16763928 \
  --output /absolute/fresh-output
```

The callable interface is `derive_client14(repository, input_value, original14=None)`, returning `(final14, complete_source_report)`. A supplied original14 must equal the complete frozen basis; this standalone derivation does not silently accept a union source. The future native gate must independently bind the candidate client14, repaired HIA image, actual Torch reference, original transport and whole Owner observations.

No workflow, ref, cold-build budget, existing frozen client14 or four-repair union is modified by this package. Actual CPython, HIA and Torch results for this public route are pending. Root publishes and schedules execution.

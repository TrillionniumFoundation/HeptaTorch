# Native strided autograd resource and Version boundaries

The unchanged 2394-function HIA image passes four actual allocation refusals and
recovery of the identical request, plus one current native changed-Version
refusal and reconstruction of a fresh differentiable view. Expected gradients
come from the first complete retained actual PyTorch case in the separate
2088-case population; the host computes no gradient.

The actual five-child run passes **177 frames, 159 complete Owner observations
and five complete Owner/pointer rollback checks**. All children exit zero with
both terminal stream EOFs. Independent replay checks all 695 original evidence
files, 111,144,816 logical Owner bytes and 48 complete Linux process records.
It launches neither HIA nor Torch and makes no prlimit call.

## Actual allocation boundary

Each resource case fills Storage rows until zero, one or two remain, while
other row tables and the descriptor page retain independently observed room.
The harness sets only its own child's soft RLIMIT_AS to observed VmSize plus
one rounded Owner mapping and 8 KiB. An ordinary metadata request must still
succeed. The operation must return allocation status 3 and preserve every
committed Owner byte and its pointer without publishing partial responses.
After restoring the original limits and releasing fillers, the byte-identical
request must succeed; its complete graph and gradient must match the retained
actual reference. The harness then verifies reclamation of every owner.

`error_contract.py` binds status 3 to the whole compiled `owners.hepta` and its
complete `make_trial`, `step_impl` and `tensor_step` functions. The complete
`/proc/<child>/{status,maps,limits,stat}` records bind the same PID incarnation,
unchanged hard limit, exact budget and actual restored limits.

The Version case checks a shared Version increment through an existing plain
alias, refusal rollback, stale-view release and successful differentiation of
a new view. **It does not claim PyTorch rejects the original stale-view
backward.** That compatibility question has a separate actual-reference gate.

## Earlier failures remain preserved

Version 1 incorrectly assumed fixed Storage capacity; the actual Owner grew
from 64 to 128 rows and succeeded. Version 2 imposed the real limit and observed
allocation status 3 with complete rollback, but incorrectly expected 8.
Both original failed runs remain unchanged. Version 3 corrects the expected
status and binds it to the existing compiled HIA contract. Complete source
inverses preserve the other original cases and numerical/ownership predicates.

## Execution

Use Python `-I -S -B` to run `supervise.py` with explicit `--runtime`,
`--build-report`, `--reference`, `--source-sha256`, `--native-sha256` and a fresh
`--output`. The actual capture is under `<output>/native`. Then run `read.py`
with the same image/build/reference/digest arguments, `--native <output>/native`
and a JSON output path outside the original capture directory. Its complete
original directory census must remain unchanged.

Source: `896cacbabece358c5d29f19b4e779f5ec45877cacedd846ca1c3dcbd419f00b3`.
ELF: `7e9295ced3f48f46d6d7dcb6c18749dbc0b2904c9063403fac5d919aa3329b4c`.
All original 2088 reference/native sources and the 2394 image remain unchanged.
Full PyTorch compatibility remains incomplete.

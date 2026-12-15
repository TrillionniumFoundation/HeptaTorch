# Native SGD options qualification

The workflow in `.github/workflows/hia-typed-owned-options-training.yml`
builds the existing options2317 HIA application with the pinned native compiler
and runs every required population on the same executable.

| Gate | Trajectories | Required result |
| --- | ---: | --- |
| Fresh actual Torch reference | 320 | All 2,560 step attempts, 164 caught exceptions and 10,200 staged-operation comparisons |
| Original native captured mode | 320 | Complete raw values, metadata, state mappings, Versions, retained views and reclamation |
| Native atomic mode zero | 280 | Every whole original trajectory whose eight actual step attempts succeed |
| Original captured-error ancestor | 96 | Fresh actual reference, unchanged native predicates and complete Owner replay |
| Original genuine momentum views | 12 | Unchanged retained-view lifetime and complete Owner checks |

The 280 mode-zero trajectories comprise 192 normal, 64 IEEE and 24 accepted
scalar-boundary trajectories. All 40 original trajectories containing
exceptions remain explicitly identified and are executed by the full320 gate.
That gate also requires atomic mode-zero refusal and full-frame rollback for
each of the 164 expected checked-alpha exceptions. The separate success gate
makes no claim about atomic-mode exception side effects.

## Preserved original predicates

`../typed_owned_sgd_options_v1/run_mode0.py` derives the complete original
320-case runner by explicit reversible edits. It changes the request mode,
checks the actual mode-zero opcode72/value1/empty-payload acknowledgement,
and selects every independently observed successful trajectory. All original
numeric, state, Tensor/Storage/Version, lifetime, protocol and whole-Owner
rollback predicates remain.

The mode-zero reader retains the unknown-mode and reserved-word controls;
none is silently removed. The inherited handler refuses words3 through7
before running a step. Both original stale-handle paths also remain.

`../typed_owned_sgd_options_v1/owner_replay_mode0.py` preserves the complete
original physical reader through its own full source inverse. Both modes
reconstruct every complete Owner and test corruption in a private copy.
The original actual reference population remains
`aa6f04cdc268072a88c1de5f96acfe8782f208e6a0674efbe0c3e9ffce3242f0`.

## Final admission

`verify.py` requires the exact 2,317-function source
`1d5ea872f0d76a484ebfbffaec91534f512e6d07fa2b64469ce9439237e83820`
and ELF
`b0368b0a2f0753edacfb72efe5e6a6776f8bfcce9c8a68f2bc72b2c71d0e4dd8`,
with42 freshly compiled units and43 compiler/linker processes.

The gate checks all ordered case IDs, the complete fresh actual-reference
binding, both physical replays, the ancestor results, and the whole official
wheel/private dependency identities before and after execution. Per-case
and aggregate parameter update counts are derived from the actual recorded
Version deltas. It also hashes every stored raw case, Owner block and process
stream and checks that the complete file census stays unchanged.

The workflow first compiles the Python drivers and checks their complete
source derivations, before the toolchain build. It preserves full builds,
observations, process streams, Owner CAS and partial failures through its
always-run artifact step.

At introduction these drivers have source review and complete inversion checks;
their Python and native qualification must come from the actual workflow
result. The interrupted predecessor's partial65 observation supplies no
complete320 qualification. The inherited CPU Half/BFloat16 domain,
original35 requirement, whole-PyTorch accounting and default runtime promotion
retain their existing gates.

# Six-field native autograd boolean state

This directory implements five HIA exports for the six boolean fields of fixed upstream C10 `AutogradState`. The value is an explicit 64-bit word. Hosts own storage and lifetime. The default word, accessors, updates and selected-field guard restoration are written in HIA; the C and Python code in the qualification package drives and observes the independently compiled native image.

## Qualification status

The authored source passed the complete static model and interface checks recorded in `reports/autograd_boolean_state_v1`. Native execution is pending the dedicated `hia-autograd-boolean-state.yml` Actions run. No native run is inferred from a source audit, planned call count or successfully archived artifact. Public PyTorch acceptance remains **HOLD: 0/2590 declarations, 0/688 derivatives and 0/17 complete subsystems**.

## Complete native qualification

The workflow retains all fourteen stages of the complete original two-cold scalar/shared compiler and actual30186 reference workflow. Five new stages admit the whole fixed source closure, prepare the original private reference environment, collect actual C10 observations, build the five-export HIA image on both fresh compilers, and independently read every response and loader lifetime. All original process and resource predicates remain required.

Each of two independent cold builds is called from C11 and C++17, each with two actual load/unload cycles. One load contains 272389 input-only requests, 364549 observed words and 346117 HIA export calls. The full plan therefore requires 2179112 requests, 2916392 words, 2768936 HIA calls, eight loads, eight unloads and forty resolved symbols. These numbers describe the required run, not an achieved result.

The private reference executes actual C10 getters, setters, AutoGradMode, AutoFwGradMode and explicit restore scopes for the other four fields. It includes 9216 nested normal scopes and 9216 nested scopes with actual inner and outer C++ exceptions. The input matrix distinguishes 118811 admitted C10 requests from 153578 invalid-uint64 wrapper refusals. The latter do not claim that C10 itself exposes a uint64 refusal API. A guard record has an explicit numeric envelope; valid contents come from actual C10 state observations.

The producer and independent reader preserve every raw request, response, process receipt, stdout, stderr, complete object and ELF, mapping record and byte identity. Original malformed-object controls and capacity refusals remain unchanged. Every native answer must equal the entire independent actual reference stream. The native caller loads no Torch implementation library. The reader starts no retained program.

## Scope

The module qualifies only explicit six-field state and selected-field restoration. Production TLS ownership, host exception-unwind integration, Tensor consumers, Python grad context managers and argument parsing, `SafePyObject`/graph execution groups, and `InferenceMode` dispatch-key sets require separate implementation and actual qualification. The new state is not a replacement for those components.

The source and wheel commits, full source closure, input identity and process budgets are in `native-contract.json`; upstream primary texts are preserved in `upstream-source.json`. `tests/autograd_boolean_state_v1/REFERENCE.md` defines actual-reference custody and output semantics. `workflow-edits.json` preserves the complete original workflow and a reversible edit ledger.

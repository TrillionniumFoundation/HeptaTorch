# Conditional predicate prefixes and an independent expression evaluator

## Exact claim

This package binds the complete projected F65 source:

- 11,923,768 bytes, SHA-256 f65b71ebf815c7597bf733483febae06db71526a4d674e25ecbf478ce2e20903;
- 3,752 complete function bodies;
- the unchanged original API, its 70 locked members, and the complete canonical 800-function source;
- a separate evaluator module. The original GuardVM, original predicates module, API identity assertions, and preflight callbacks are unchanged.

For dtype codes **1, 2, and 3**, the actual scanad3845_basic and scanad3845_view_state instructions return literal zero under the explicitly admitted read interpretation and normal-return premises below. The latter executes only its start, fields, and no blocks. It does not enter root, history, or tversion.

The 24 checked cells are two actual roots × three dtype codes × two requires-grad values × both complete structural-return outcomes. Other descriptor words, including the kind word, retain their whole unsigned 64-bit domain. Neither SCAN kind 63320 nor 63321 is removed. An unresolved selector is retained as an expression; no zero result or branch is guessed from its kind.

“Nonfloating” in a retained assertion message or an earlier development docstring is historical wording. The theorem's precise domain is the three numerical dtype codes above, not a general claim about every nonfloating or floating datatype.

## Premises and limits

The abstract input uses an original node in [1, 65535], a fixed state, and the descriptor returned by dptr(state,node). Its admitted reads are:

- state words at offsets 0, 8, and 4088 are 0, 65536, and 0 respectively;
- descriptor rank is in [0,4], dtype is one of [1,2,3], requires-grad is 0 or 1, and the words at descriptor offsets 240 and 304 are 1;
- descriptor reads are aligned words at offsets 0 through 664 of the same complete 672-byte descriptor;
- the remaining normal word reads are arbitrary u64 values. Identical read expressions refer to stable values.

Calls and reads must return normally, their memory accesses must be valid, and no external concurrent mutation may intervene. Current usize is the 64-bit target type. This proof does not establish these premises, termination of all called functions, physical pointer geometry, owner population, or live/free separation.

The structural helpers have complete parsed read-only closures. Every actual normal return is a locally typed u64 literal zero or one; both outcomes are therefore covered. The read-only native_softmin_protocol_public_count and so_version_live calls are summarized by arbitrary exact normal u64-return expressions. Their complete source bodies and closures are checked before summarization. They are not assumed to return a chosen convenient value.

Every callee actually reached by a proved prefix is independently required to have a complete read-only closure. The entire scanad3845_basic closure is also checked. No corresponding whole-function read-only claim is made for scanad3845_view_state or the inherited descriptor validator.

## Why an independent expression domain is needed

The unchanged original predicate checker actually exits 1 at an unknown select in scanad3845_selected.kind. Its frozen GuardVM admits only a concrete Boolean condition for select.

An explicit derivative that partitions the whole kind domain into [0,63319], [63320,63320], [63321,63321], and [63322,2^64-1] also exits 1. Its first non-SCAN path reaches descriptor field 96, which the unchanged predicate reader does not admit. The whole derivative, exact inverses, original reports, and complete exception states are retained. That failed first cell is not presented as successful execution of the remaining cells.

A subsequent attempted whole read-only composition exits 1 because the inherited closure contains actual error-writing instructions. The source census retains the path to tversion -> terror -> putw -> buffer.store. The current successful component restricts its claim to the prefixes it actually checks. It does not delete, whitelist, or relabel those writes.

## Expression rules

The new PredicateVM is built in a separate module and has a complete positional forward/inverse derivation back to the unchanged frozen evaluator. It retains the original 4,096-step and 128-call-depth limits, exact branch condition rule, complete instruction parsing, unknown-call refusal, and prohibition on admitting mutation primitives as readers.

A PredicateWord contains the exact operation and operands plus conservative unsigned bounds. A PredicateBoolean contains an exact Boolean expression. Comparison of disjoint bounds may yield a definite Boolean. Otherwise it retains the comparison expression. Boolean conjunction with false and disjunction with true simplify exactly.

For select(condition,yes,no), a concrete Boolean chooses its arm and identical arms collapse. An unresolved condition retains both arms as an exact expression with the union bounds. It never chooses zero merely because the condition is unresolved. A control-flow branch still requires a concrete Boolean.

Wrapping word arithmetic retains its exact expression. Bounds are widened on possible wrap. Checked shifts require a known legal count; the admitted left-shift rule additionally proves no overflow. Symbolic narrowing casts are admitted only when their bounds prove no loss. These are conditional source rules, not an implementation of tensor kernels.

## Actual records

- Original unchanged predicate observation: actual exit 1, full exception state retained.
- Four-kind derivative: actual exit 1 at explicit field 96, full exception state retained.
- Whole read-only attempt: actual exit 1 at the error-writing closure, retained.
- Restricted prefix v2: actual exit 0; complete 992,204-byte result, SHA-256 d817aa8132b3d48ccbda03d0cdbcef0f84579da4159162331e60642ff5676275.
- Independent controls: actual exit 0; all 18 controls and 47 expression-evaluation cells pass.

The 18 controls include changed dtype acceptance, reversed view routing into an unproved root, changed zero returns, a structural return outside {0,1}, a real store added to a read helper, both unchanged whole-closure refusals, a mutation reader, shift overflow, a lossy symbolic cast, exact step/depth limits, the original unknown-select refusal, and three deliberately incorrect independent evaluators.

The v1-to-v2 source changes and runner changes are preserved as complete bidirectional byte inverses. No previous failure is overwritten.

## Public recovery

The portable reader restores every indexed original byte and mode into a new directory, records new physical identities, checks every complete original stream and termination record, and executes the preserved source runners again. Successful result and control reports must match whole bytes. For the three expected failures, complete reports and exception observations must match; the complete traceback comparison permits only the explicitly recorded old-to-new directory relocation. Original and new tracebacks are both retained.

Restoring a file gives it a new physical identity. It does not recreate the producer's original inode or execution identity.

## Remaining obligations

This package is not a replacement for an original source33 callback. A callback that normally returns a dictionary would be treated as successful by the old coordinator; this limited result must not be wired into that path as if all premises had been proved.

The inherited validator's error-writing frame, complete original predicate population, source33, original35, whole owner/provenance closure, default promotion, and a full PyTorch rewrite remain unqualified. No native process or Torch oracle was executed here. The newer 108770/07fa binary successor receives no qualification from this F65 component.

# NG3951 command-domain source increment

This package contains source proofs against the exact NG projected source
`0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3`,
the complete predecessor `8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2`,
and canonical800 `aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c`.
All three complete sources and the complete frozen command helper package are
preserved in the lossless archive. No native program or Torch was executed here.

## Proven increments

- `to_command_ng.py`: whole-block inverse and forward reconstruction, followed
  by actual-current and predecessor tracing of all 192 original dtype/command
  cases. The added F64 reshape branch is unreachable in dtype 0 through 3.
- `lookup_ng.py`: full u64 kind partition explicitly includes 63320 and 63321.
  Every successful inherited lookup is read-only; a repeated lookup on the
  same state returns the same node. First-lookup failure still executes once.
  Complete former lookup bodies and their original error tails are retained.
- `scan_postconditions_ng.py`: actual scan basic/view/gradient nonfloating
  exclusions, including arbitrary other descriptor words and every u64 result
  of the structural prerequisite. Unknown branches are rejected. The proof
  checks all transitively called bodies on the reachable prefix; later
  unreachable branches containing `tversion -> terror` are not called pure.
- `predicates_ng.py`: 24 actual nonfloating predicate paths under the explicit
  non-scan population premise, retaining all old geometry and leaf checks.
- Five negative controls actually reject a lookup writer, two weakened dtype
  guards, a changed alias body and a changed whole current source.

The earlier complete component probe is preserved as well. Argument 8568,
prefix, publication, entry, binary and owner-offset checks passed on current NG
source. The old unadapted lookup, to-command and predicate checks failed;
their complete original report remains in the archive.

## Open obligation — source33 remains HOLD

The former lookup proof allowed arbitrary kind values. Excluding 63320/63321
requires complete original16/resource7 opcode-to-constructor-to-descriptor-kind
provenance, including temporary nodes created inside a frame. A census of
archived owner states alone cannot establish this. The conditional lookup and
predicate results must not be promoted to final admission until this premise
is separately discharged. No original numerical assertion, recipe, population,
reference, frozen NG HIA, default runtime or existing API was modified.

The source origin censuses in `evidence/development` are explicitly exploratory.
They preserve unresolved values, cycle/bound results and are not qualification.
The first broad recursion census was manually stopped with exit 130; the
bounded replacement completed and still reports unknown origins. An initial
postcondition attempt rejected a transitive writer; its source and failure are
preserved before the reachable-prefix proof was introduced.

## Reproduce the independent reader

Run from an ordinary checkout with Python's standard library:

```sh
python3 -I -S -B tools/current_runtime/successor_admission/command_domains_ng3951_v1/verify.py --output /run/ng3951-command-independent
```

The output directory must be new. The reader verifies all transport pieces,
the entire gzip and raw tar, every archived member/mode, then executes the
source proof again from restored complete inputs. It requires exactly equal
proof objects and negative-control outcomes. The restored run has its own
receipt and retains the explicit population HOLD.

`source-lock-delta.json` pins the four additive modules. Integration interfaces:
`to_command_ng.prove(source, previous, canonical, C)`;
`lookup_ng.prove(a, previous, h, G, old_lookup)`;
`scan_postconditions_ng.prove(a, previous, G)`;
`predicates_ng.prove(a, previous, h, G, M, scan_module)`.
The final API/source-lock adaptation belongs to the combined admission task;
this increment leaves both original files byte-identical.

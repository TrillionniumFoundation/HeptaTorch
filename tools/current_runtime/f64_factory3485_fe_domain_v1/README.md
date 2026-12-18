# Independent 3485 GC eligibility candidate and original FE source gate

This package produces a separate source candidate and checks it with the complete
original FE proof. It performs no compiler, ELF, native tensor, Torch, numerical,
or cold-build execution. All original numerical predicates and a new physical
cold-build admission remain required.

| Subject | Bytes | Functions | SHA-256 |
| --- | ---: | ---: | --- |
| Complete input 3485 source | 11,574,785 | 3485 | `97bb8f85f8a969287740d79619f76ae28a9ddccd8d38ecb53111063a59b5585c` |
| Independent GC candidate | 11,581,825 | 3485 | `d21a92777d4be709d05872a6d7d838bc8c2016c4106ab634923ce6bcb4b15787` |

The input source and its build identity cannot be relabelled as this candidate.
The producer requires the complete input bytes, makes exactly eight complete
function replacements, checks all 3485 ordered function names, and reconstructs
the entire input through the inverse replacements. All 3477 other bodies and
every byte outside those eight bodies remain unchanged.

## Original whole-source gates

Every `candidate.derive` invocation executes the unchanged
`original_static_gates` function from the complete pinned factory producer.
Its four complete pinned dependencies check every one of the 3485 functions:
global SSA uniqueness and block arity, the complete dense source envelope,
internal call arity and an acyclic call graph with the unchanged exact external
interface, and the original highest SSA slot bound of 2047. The original block
parameter bound remains 16. The candidate's measured highest SSA slot is 1504.
The source-gate wrapper calls no compiler or native execution entry point.

The earlier `8d8deb` candidate passed the FE source domain but was rejected by
the original global SSA check. Two added sets of block parameters reused names.
This fourth candidate applies only block-local alpha renaming to those two
functions, preserving the original continuation text. The complete old failure,
old FE reports, rename map and both full sources are retained. The old FE pass
does not qualify that rejected source for a build.

## Changes and their generic scope

`ranknmmad3128_gc_selected` checks the allocated node bounds and owned field
before descriptor classification. Its AD eligibility checks use the original
necessary conditions: `requires_grad == 1`, kind 25 and dtype 0 or 4. Eligible
objects use the existing complete readonly selected/valid chain. Other allocated
objects retain the original rank, high-rank geometry and held-input routes. The
low-rank held route checks its necessary `incoming > 0` condition before the
complete readonly plain validation. There is no FE dtype or shape exception.

The readonly valid function has a complete inverse to the original valid
function. Its two invalid-node `terror(1)` calls return zero without publishing
an error. Source partitions prove that every return value is unchanged. Invalid
GC eligibility leaves error handling to the original release. Existing high-rank
and held continuations remain complete; the return proof treats their results as
opaque full unsigned 64-bit values rather than assuming they are booleans.

`f64ad_geometry` checks its existing necessary dtype-4 condition after a bounded
node check and before deeper geometry reads. Every original F64 continuation
remains byte exact. The whole original 21-function closure is readonly, and full
unsigned partitions prove that all excluded dtypes already return zero.

The graph and Tensor release wrappers under each of
`halfmmad2962_previous_`, `halfscalar2975_previous_` and
`f64binaryad_previous_` retain every original classify predicate. They first use
the existing bounded `halfclone2806_selected`, then their original classify
condition, then the complete `unifiedhalf2876_selected` validation. The latter
implies the former and has a complete 40-function readonly closure. The proof
checks every Boolean relation `U and C == H and C and U`, with `U` implying `H`,
and preserves the entire effectful validation or legacy continuation exactly
once. Non-GC users of these shared selectors are unchanged.

These preservation claims concern complete valid objects. The new bounds and
retirement classification returns zero without introducing a GC error write;
this is the intentional eligibility correction. No claim is made that the old
eager validation of arbitrary malformed memory had identical trapping behavior.

## Original FE proof remains complete

`fe_domain.py` is a nine-edit whole-file derivative of
`successor_image16_v1/fe_domain.py`. The edits identify the complete independent
3485 candidate and replace the old F64 parser inverse with the exact seven-line
Half/BF16 guard inverse. `verify_derivation.py` reconstructs every original byte
in both directions. Only `complete_inverses` and `prove_bodies` change; the whole
`guard_proofs`, pure-closure, geometry and CLI functions remain byte exact.

The three adjacent helpers are unchanged complete copies with their original
immutable SHA-256 pins. The 99 selected functions remain 97 aggregate functions
plus the two complete external rounding leaves in the original `rng03.hepta`.
The aggregate denominator remains 88 unchanged bodies and nine complete wrapper
inverses/delegations. The eight candidate edits do not change these 97 bodies.

The original `requires_grad=0` FE domain, 84 descriptor words, all eight Owner
tables, three allocations, two live tensors and one unpublished promotion
retirement are preserved. A successful validation requires all 380 cases,
524 completed leaves and zero unfinished or discarded branches. This is a
source-domain result only.

## Interfaces and reproduction

`candidate.derive(source_bytes)` returns `(candidate_bytes, report)` and
`candidate.source_paths()` returns every complete producer dependency, including
the entire original static-gate closure.
`candidate_relations.prove(basis_bytes, candidate_bytes)` returns the generic
source relation report; its `source_paths()` includes the complete helper and
producer closure. `fe_domain.prove_bodies` retains the original complete input
interface and accepts only the fixed candidate identity above.

From a complete repository checkout, with the separately reconstructed full
input source available as `SOURCE_97BB`, run:

```sh
python3 -I -S -B tools/current_runtime/f64_factory3485_fe_domain_v1/validate.py \
  --basis SOURCE_97BB \
  --canonical tools/current_runtime/source/runtime.hepta \
  --support tools/current_runtime/source/units/rng03.hepta \
  --contract tools/current_runtime/half_addsub_fe_owner_contract.json \
  --tombstone tools/current_runtime/half_addsub_fe_tombstone_contract.json \
  --original-fe tools/current_runtime/successor_image16_v1/fe_domain.py \
  --output /tmp/new-independent-fe3485-attempt
```

The output must be new. The driver runs four isolated Python children for the
producer, generic relations, original FE proof and controls. Each child receives
one CPU, 4 GiB address space, a 1200-second deadline and 15-second cleanup period.
Complete requests, stdout, stderr, terminal states and child reports are retained
on failure as well as success. No source, original test, runtime default or
existing numerical denominator is rewritten by this command.

The report package under `reports/f64_factory3485_fe_domain_v1` preserves the
original strict rejection, two unsuccessful intermediate candidates, the third
candidate's FE pass followed by its original SSA rejection, and the fourth
candidate with corrected SSA names. Validation retains generic relation proofs,
two positive and 27 negative controls, and the independent four-child chain.
The six added controls exercise the original global SSA, dense parser, call
arity, call DAG, 17-parameter refusal and exact 2048-slot refusal.
Compressed evidence contains complete files, with whole archive and member
identities; it is not a replacement of a report by counts or selected lines.

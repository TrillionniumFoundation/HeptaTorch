# Native-backed public dtype objects, in an explicit private namespace

This route adds a concrete public-object integration layer to the existing HIA
dtype, argument, native-domain and property kernels. The candidate creates real
CPython extension objects, binds all 57 public dtype names to 47 canonical
singletons, implements the five dtype properties and two conversions using HIA
results, and sends the entire original 30,186-call argument matrix through those
objects. It does not install itself as the global torch package.

**The new object route is source-only until its own complete workflow succeeds.**
Earlier native-domain and property evidence is a required ancestor, not an
object-runtime result. No acceptance ledger, denominator, verifier registry or
canonical runtime manifest is changed by this package.

## Semantic and host responsibilities

The complete 25-function property program remains byte-identical inside the
30-function, nine-export aggregate. Five added HIA functions implement bounded
metadata lookup and its public scalar entry. HIA supplies all primary names,
aliases, enum names, property values, conversion results and packed error
statuses. No Python or C dtype-name/property table initializes the candidate.

The documented CPython extension API supplies object allocation, descriptor
invocation, references, exception construction and module/type lifetime. The C
adapter receives a callable that invokes the actual property and metadata
exports. It uses PyType_FromModuleAndSpec, PyType_GetModuleState,
PyType_GenericAlloc and ordinary module state; it uses no private CPython
structures or memory patching. CPython assistance is an explicit transport
dependency, and the route never labels that transport a pure-HIA frontend.

The original Python argument/override engine is retained as a complete receiving
source. Its single source edit replaces the unused static name-table line with
an empty list, retaining every original line position. All 19 fields of every
nonmodule CodeType, including nested code and live methods, are checked against
the original source compiled at its original filename. The actual native-backed
type, singleton tuple, identity map and HIA-obtained names are then installed in
that engine's private globals. Original binding/error/override bodies remain
unchanged. Both original nonstring-key cases and all existing literal outcome
checks remain present.

The older engine still owns Python mode-stack mechanics and portions of public
error/object formatting. Those are explicit host semantics under the original
bounded argument profile. This package does not infer that every Python
frontend obligation is closed because the finite matrix passes.

## The additional HIA ABI

heptatorch_dtype_object takes three uint64 arguments: operation, dtype and index.
The high 32 bits of its result contain status and the low 32 bits contain value.

| Operation | Meaning | Valid index |
| --- | --- | --- |
| 0 | Primary-name length | 0 |
| 1 | Primary-name byte | Less than the actual length |
| 2 | Alias length, including an absent alias | 0 |
| 3 | Alias byte | Less than the actual length |
| 4 | Enum-name length | 0 |
| 5 | Enum-name byte | Less than the actual length |

The materialized Python dtype domain is ScalarType 0 through 46. Undefined is
not a Python singleton. Operation validation precedes dtype validation, which
precedes index validation. Statuses are success 0, invalid dtype 1, invalid
operation 2 and invalid index 3. Every error has a zero low word. An empty alias
has length zero and rejects every byte index. Bounds are checked before byte
arithmetic; executed shifts are at most 56 bits.

The six complete upstream object/naming sources are pinned at both
31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457 and the official wheel commit
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. Whole-file equality, the complete
ScalarType macro and all getDtypeNames branches are checked. The source model
covers 141 lengths, 696 bytes, 15,950 boundary requests, every added block and
edge, and six rejecting source mutations. These are source checks; they are not
Torch observations or native qualification.

## Independent actual reference

The new reference retains the complete existing 329-property observer,
supervisor, full private-prefix checks, original source custodians, mapped
official libraries and pure reader. It adds all 57 bindings and 1,252 ordinary
object requests. An additional source custodian retains the original 38 source
pairs and captures six whole object-source pairs, for 44 pairs and 88 full
files. The original property reference and the new object reference remain
separate actual processes. Their entire property ABI expansions must agree.

The new reference obtains actual objects from the fixed official Torch wheel.
It records exact type names, repr/str, alias identity, process-local addresses
and hashes, all 57-by-57 identity/equality/inequality relations, set/dict
behavior, and full outcomes for these requests:

- Every object's reduction, copy, deepcopy, truth value, attribute refusal and
  weak-reference behavior.
- Three reduce-ex protocols for every object.
- Both assignment and deletion for every one of the five properties.
- Positional and keyword arity refusals for all three explicit methods.
- Type construction, subclassing and type mutation attempts.
- Wrong-receiver invocation for all five getsets and all three methods.

The candidate and reference use the same complete observation helper at the
same real filename. All 329 property rows are compared byte-for-byte, including
full traceback, exception arguments, representation and warnings. All 1,252
object outcomes and warnings are compared in full, including literal
tracebacks. Raw addresses and hash numbers are retained; cross-process numeric
address/hash equality is not an object contract. Each process must independently
prove canonical identity, alias identity, stable hashes and all complete
comparison matrices.

Metadata expectations come from those actual Python bindings and the complete
fresh 4,608-call official ATen C++ reference. The latter records actual
c10::toString names for every enum in both argument positions. All 4,608 rows
and the whole C++ compiler/header/library/private/process custody gate are read
before their enum text is used. No candidate table or source-model result
supplies a runtime expected value.

## Complete populations and process scopes

The foreign-call fixture invokes the complete original eight-export constructor
at its original source path. Its entire wire, ordering and result words remain
an unchanged prefix. The additional metadata fixture contains every actual
length and byte plus 9,710 separate raw ABI controls. These invalid ABI inputs
are not passed to Torch.

Let A be the abbreviation bytes independently observed by the existing property
reference, and B the primary/alias/enum bytes independently observed by the new
reference. Counts are derived from complete actual records, not filled from
source constants.

| Population | Per foreign load | Across eight foreign loads |
| --- | ---: | ---: |
| Original five-export calls | 67,344 | 538,752 |
| Added native-domain calls | 6,728 | 53,824 |
| Property semantics | 329 + A | 8 × (329 + A) |
| Property raw ABI controls | 11,500 | 92,000 |
| Metadata semantics | 141 + B | 8 × (141 + B) |
| Metadata raw ABI controls | 9,710 | 77,680 |

With the source-consistent observations A=221 and B=696, the native total would
be 96,669 calls per load and 773,352 calls overall. The reader requires those
counts to arise from the actual complete reference data. The earlier successful
property route's 688,976 calls remain a distinct workflow execution and an
unchanged ordered prefix of the new native fixtures.

The new libraries are independently compiled and linked through both original
cold HIA compiler chains. C11 and C++17 each perform two complete load/call/unload
phases in each cold: eight native foreign lifetimes and 72 export dlsym calls.
All real seven-argument binding calls, original object refusals, output atomicity
checks, exact-capacity checks, scalar 26,912-call gates and shared 53,824-call
gates remain required. The original 17 property workflow preparation/execution
steps are preserved byte-for-byte before the appended route.

Each cold additionally compiles the original call adapter and new object
adapter independently, retaining all compiler/header/dependency/source/binary
receipts. Separate owned candidate processes execute:

| Candidate population | Per cold | Both cold builds |
| --- | ---: | ---: |
| Original public argument recipes | 30,186 | 60,372 |
| Original argument native trace | 361,866 | 723,732 |
| Complete property observations | 329 | 658 |
| Ordinary object requests | 1,252 | 2,504 |
| Surviving-owner lifetime modes | 4 | 8 |
| Partial-construction failures | 6 | 12 |
| Wrong host-context controls | 2 | 4 |

The argument journal retains the original 11-word format and indices. A separate
seven-word object journal records every real property/metadata callback. The
reader checks every word against actual reference values, exact construction
prefixes, complete repr transactions, the full property/object operation plan,
and all lifetime plans. No old journal is filtered or renumbered.

The argument process owns one HIA handle. The object process owns one main
handle and four further lifetime-test handles. Across both cold builds these
are 12 complete frontend HIA lifetimes and 84 export lookups; CPython extension
loads are recorded separately as host infrastructure. These counts are kept
distinct from the eight foreign C/C++ lifetimes.

## Documented ownership and actual lifetime gates

A private module owns backend, dtype type and canonical tuple references.
The heap type owns its associated module. Each singleton visits its type
during cyclic collection; its payload is only a scalar ID. Default documented
heap deallocation untracks/frees the instance and releases the type reference.
Module traversal and clearing expose and release all owned state. The type is
immutable and disallows public construction and subclassing.

A returned conversion takes a new reference to the canonical tuple entry.
Getsets and methods validate the associated module and canonical receiver
before using its scalar. Repr and reduction read the actual HIA primary name.
Construction cleanup preserves the original exception object with the
documented CPython 3.12 raised-exception APIs.

Static C review is not a lifetime proof. The actual suite must additionally
show that a retained instance, type, descriptor or bound method keeps the
context and native backend reachable after dropping the namespace reference
and performing cyclic collection. Each surviving owner must still make real
HIA calls. After releasing the final owner, weak references to context/backend
must be dead, the exact native-close receipt must exist, every raw call must be
retained, and the actual library mappings must be absent.

Six failures at distinct real construction callback positions require the
original exception identity and release of the partially built context/type/
singleton graph. Two additional wrong-host-context controls make zero native
calls. These are explicitly host C-API infrastructure controls, separate from
actual Torch observations and native mathematical populations.

Official API documentation:

- https://docs.python.org/3.12/c-api/type.html
- https://docs.python.org/3.12/c-api/typeobj.html
- https://docs.python.org/3.12/c-api/module.html
- https://docs.python.org/3.12/howto/isolating-extensions.html

## Admission, execution and remaining obligations

check.py invokes the complete original property and argument source gates,
the complete new core constructor, whole source inverses, protected helper
bodies, all 19 receiving CodeType fields, ordinary AST/container census,
all raw metadata source controls and the complete workflow inverse.
source-edits.json binds the final guard without a hash cycle: the guard reads
the ledger and checks its complete own file identity; the workflow independently
pins both. The workflow ledger binds the complete old/new workflow and retains
every original execution step and budget.

The workflow prepares the ordinary Python development headers using the whole
existing step, retains all original cold/property stages, captures fresh object
source/reference evidence, builds both new native libraries, and runs an
independent complete pure readback. The original mode-preserving archive
includes every source, private reference, original ZIP, new result/exception,
native word, map, owned process, compiler header and receipt. Artifact transport
cannot convert a failed computation into a qualification.

The following remain outside this bounded route and remain open:

- Installing and integrating the candidate into the global torch namespace,
  including import, pickle module lookup and all public package behavior.
- Full dtype object/type behavior beyond the explicit complete finite profile,
  including static/immortal implementation parity and broader extension hooks.
- Complete frontend dispatch, override/extension registration and remaining
  host-owned argument/object/error mechanics outside the original matrix.
- All backend/Tensor dtype-domain behavior and every unrelated upstream schema.
- Integration with the canonical current-runtime manifest, which still describes
  the earlier 800-function runtime, and source-owned acceptance verifiers for
  the repository's full 2,590-schema and 688-derivative contracts.

Standard CPython allocation and reference transport alone are not used as a
blanket reason to dismiss HIA semantic work. The completed bounded obligations,
actual remaining host semantics, missing global integration and larger
acceptance contracts are recorded separately. The acceptance counts remain
their existing facts until the repository's actual full admission requirements
are satisfied.

## Fresh parent readback receipts

The unchanged property workflow runs its complete parent readers before this route. The new `parent.py` keeps every original scalar/shared predicate and changes only the scalar receipt label from `arguments-` to `dtype-object-arguments-`. Direct original-reference reads use `dtype-object-fixture-` for their before, after and final receipts. These distinct paths satisfy the original readers' fresh-output requirement without overwriting any property-route evidence. The complete parent source and its one-edit forward and inverse proof are retained in `source-edits.json`.

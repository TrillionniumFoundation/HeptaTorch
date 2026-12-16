# Actual Torch qualification for native high-rank clone

The initial 2,477-function image passes the complete opcode-60020 gate:
260 main recipes, 1,040 backward calls, 12 additional source-mutation recipes,
four graph-lifetime controls, 32 protocol and admission controls, and two
actual allocation failures followed by identical-request recovery. The gate
retains complete native transport and Owner bytes, and independently rereads
all 3,617 recorded actual-reference states from that raw evidence.

The checked source SHA256 is
`38245df6605b374125758681bf2b4280a500fd7b1de347e8dad80028b2296427`.
Its fresh 44-unit native image SHA256 is
`8f1798f155df20da9acfed454dee04344637967b5c861e0eb388435d83a9b23f`.
`qualification.json` binds the complete build, reference and execution reports.
The endpoint and implementation bounds are documented in
`tools/current_runtime/rankn_clone_autograd_v1/README.md`.

## Reference and numerical coverage

`cases.py` fixes literal input and seed bits, geometry, view recipes and call
ordering. It does not compute expected output or gradient values. The actual
Torch collector makes 260 clones, 464 `as_strided` views and 1,040 successful
backward calls: 1,764 counted operation calls. It also clears the bound leaf
gradient once per recipe. All ranks 5 through 64, both preserve and contiguous
formats, and source-view depths 0, 1, 2 and 8 occur in the population.

The cases include nonzero storage offsets, singleton strides that are zero or
noncanonical, transposition, positive overlap, zero strides, empty outputs,
empty intermediate views and the admitted 4,096-element final-source bound.
Forward values include signed zeros, infinities, quiet and signaling NaNs.
Finite backward seeds include signed zeros, subnormals and rounding-sensitive
values. Four backward calls per recipe use `retain_graph` values true, true,
false and false, with a gradient clear after the second call.

`mutation_reference.py` separately executes 12 recipes at ranks 5 and 64,
with direct sources or view depths 1 and 8, in both formats. A plain alias
mutates the root values after the clone has been created. Actual Torch
observations establish the source Version change, the unchanged copied bits
and Version, and the correct backward result without saved source values.
These recipes add 72 counted clone/view/backward calls.

Both collectors launch the pinned Torch 2.15.0+cpu interpreter in a separate
process under the existing strict-oracle lock. They record its git identity,
three loaded member hashes, CPU capability, thread settings and source-file
hashes before and after execution. The explicit environment uses AVX2 and
`MKL_CBWR=COMPATIBLE`, with one thread. Full wheel and installation custody is
not claimed by this gate. Complete stdout, stderr and process receipts remain
beside each reference observation file.

## Native state, lifetime and failure checks

`binding.py` reconstructs the complete supplied parent and every native body,
then checks the fresh compilation manifest, all 44 native objects, compiler,
image16 linker and final executable. The complete source inverse restores the
2,455-function parent byte for byte. The original Current35 read-only closure
predicate also passes on this exact composed source.

`observer.py` preserves the original complete descriptor and Owner decoder,
adding a narrow operation-17 branch with a reversible source transformation.
It checks every descriptor word, all eight Owner tables, full logical and
physical values, shape and strides, Storage and Version identities and counts,
public references, enabled graph edges, true view-root holds and gradient
bindings. Copies have exclusive data Storage and Version and no Saved,
ViewInfo or incoming graph hold. Numerical comparison uses the actual Torch
states without a Python gradient model or a relaxed NaN comparison.

The main population verifies forward copying, repeated accumulation, gradient
acquisition, clear and reclamation. Every recipe also has full-frame rollback
checks around construction, each backward and clear, plus a stale-copy check.
The four lifetime controls cover two independent copies with their public
root dropped, both copy destruction orders, a privately retained source view,
and an eight-view chain sharing its root with an independent direct copy.
The 12 mutation recipes use the existing native alias mutation route and
compare the full resulting state to the separately collected actual reference.

The 32 refusal controls cover malformed headers and reserved words, missing
and stale handles, copy-to-copy inputs, gradient-bearing and nonfinite seeds,
wrong seed shape or layout, unsupported dtypes and ranks, nonleaf gradient
access, invalid retention flags, and rollback after successful earlier frame
commands. The old opcode-185 and opcode-60018 no-AD admissions remain checked.

For each of forward allocation and backward allocation, the resource test
applies a real soft `RLIMIT_AS` to the live native child while filling actual
Storage table rows. The failed operation returns allocation status 3 and
preserves the entire committed Owner and pointer. After restoring the limit
and releasing pressure, the identical request succeeds in the same process
and matches the retained actual Torch state. All involved owners are reclaimed.

The successful run contains 7,055 frames, 9,265 Owner observations and 52 clean
native sessions, each ending with exit code zero and both stream EOFs. All
3,617 numerical states are decoded again from the retained raw Owner bytes
and compared with the unchanged reference observations at the end of the run.

## Reproduce

Run from the repository root. Use new output directories so earlier evidence
is retained. The pinned interpreter must remain the virtual-environment path;
resolving its symlink changes which site-packages are selected.

```sh
python3 -I -S -B tests/rankn_clone_autograd_v1/reference.py \
  --python /path/to/torch-reference/bin/python \
  --output FRESH_REFERENCE

python3 -I -S -B tests/rankn_clone_autograd_v1/mutation_reference.py \
  --python /path/to/torch-reference/bin/python \
  --output FRESH_MUTATION_REFERENCE

python3 -I -S -B tests/rankn_clone_autograd_v1/run.py \
  --binary FRESH_BUILD/native/heptatorch \
  --build-report FRESH_BUILD/native/build.json \
  --parent-source COMPLETE_PARENT_AGGREGATE \
  --expected-source-sha256 COMPLETE_RUNTIME_SHA256 \
  --reference FRESH_REFERENCE \
  --mutation-reference FRESH_MUTATION_REFERENCE \
  --output FRESH_NATIVE_GATE
```

`--expected-parent-sha256` defaults to the exact 2,455-function parent.
Composition on a different admitted parent must supply its complete digest.
The gate binds every inherited and new function body, allowing only an exact
retained dispatcher alias and the two named F64-profile aliases when a later
composition wraps those functions. The six shared clone admission and lifetime
wrappers must remain exact.

The native gate reads freshly collected actual observations; it does not
launch Torch itself. Its `fresh_torch_executed` field is therefore false while
`actual_torch_reference` is true. The two collector reports separately attest
the real reference executions.

## Retained setup failures and boundaries

The first reference supervisor attempt resolved the virtual-environment
interpreter symlink, causing `ModuleNotFoundError: torch` before any reference
operation. Its process receipt and streams remain in
`clone-autograd-reference-v1`. The correction preserves the interpreter path.

The first full native gate stopped during resource setup because two imports
of the same inherited wire module created different Python `Payload` classes.
Its failed runner, input receipt, failure and raw sessions remain in
`clone-ad2477-native-v1`. The runner now verifies the exact inherited transport
path and shares that module instance with the unchanged pressure helper.
The source, native image and actual reference observations did not change.
The full gate then ran fresh in `clone-ad2477-native-v2` and passed.

This qualification covers the stated F32 leaf and existing strided-view
sources. It does not admit copy-to-copy graphs, copies as later view bases,
other gradient dtypes, retained nonleaf gradients or higher-order derivatives.
It does not change the default runtime or claim a complete PyTorch rewrite.

# Typed optimizer loading: finite SOURCE candidate

This isolated candidate changes four complete methods of canonical
`heptatorch/_optimizer/loading.py`. It does not replace the installed package,
change native operators, edit the original optimizer scenarios, or relax their
strict comparator.

The changes preserve real eager container-subclass constructors; reconstruct
builtin bytes/bytearray; retain original range/memoryview constructor refusals;
and align admitted group-default insertion and failure progress with the fixed
Torch Optimizer, SGD, Adam and AdamW source. A constructor that leaves the
recursive generator unconsumed is rejected while Owner locks remain held.
The generator is closed on every constructor exit.

Exact builtin strings use the real `str(generator)` constructor observed in
the pinned Torch implementation. The returned representation retains its real
local function name and process address. No reference address is copied and no
code object is renamed. String subclasses and arbitrary lazy Iterable inputs
remain outside this finite compatibility extension.

The recovered original cases 21 and 22 each have exactly one compared
difference: metadata.name is "keep" in Native and a generator representation
in fixed Torch. All eight Tensor snapshots' original compared fields and all
other compared metadata agree in these six recovered cases. The independent
complete evidence is linked in READY.json. This does not grant a new numerical
qualification, and implementing the constructor rule does not make independent
process addresses a deterministic exact-match oracle.

Run the SOURCE controls after materializing the listed files:

```sh
python3.12 -I -S -B continuation/optimizer_typed_load_v1/recursive-container-candidate-v1/check_source.py --repository . --input continuation/optimizer_typed_load_v1/recursive-container-candidate-v1/source-input.json --output /tmp/optimizer-recursive-source-fresh
```

The output directory must be absent. The full `source-report.json` records all
35 controls, original errors, and partial observations. These controls execute
complete selected source method bodies against actual Python containers and
RLocks. Native import and scalar constructors are explicitly recording seams;
they do not execute Tensor arithmetic or import Torch.

Actual CPython execution of this new control script and an independent
two-process actual-Torch reference self-comparison are pending. Original
case/comparator bytes and prior qualifications remain unchanged.

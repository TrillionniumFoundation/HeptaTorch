# Explicit sum overloads: bounded source and frontend layer

This package is an opt-in reversible layer on the exact public `gradfn_arithmetic12_source_r40_v1` source and its thirteen-module arithmetic frontend. It does not change production defaults. All 17 full-rewrite gates remain HOLD.

## Observed difference and change

Two fresh actual PyTorch processes observed the same 32-case reference, byte for byte. The population is F32/F64 tracked 2-by-2 input tensors and sixteen sum call forms per dtype. A call with omitted dim returns a SumBackward0 node; explicit dim=None, empty dimension lists/tuples, full dimension tuples, or a single dimension returns SumBackward1. The keepdim-only boolean calls raise the captured TypeError. Each accepted operation is observed through two backwards, retained gradients, held Node identity and public values/shape/dtype/version.

The previous Node12 image with its original frontend passed 2/32. This layer passes 32/32, comparing all 6536 fields with no tolerance, dropped fields, or NaN/signed-zero normalization. The original twelve arithmetic Node cases also pass 12/12 and all 2184 fields. Every native session's lifetime audit passes and complete captured request/response bytes replay to identical observations.

Five complete HIA bodies change: reduce_axis, axis_source, axis_source_forward, back_axis, and publicinspect_typed_body_v1. The remaining 3936 core bodies are byte-identical. F32 explicit all-dimension sums use the existing operation 274 with an exact full-axis mask and the existing forward/backward loops. Their native graph kind is 18, with a distinct internal all-axis marker. F64 uses its existing packed-axis operation and distinguishes omitted-dim provenance. Query 5 adds native enum 11 for SumBackward1; Python maps only the explicit native enum and does not infer graph names.

Only _tensor.py changes in the thirteen-module frontend. The full old/new file, three exact literals, complete module tables and inverse are included. Mean routing and the Node decoder/cache implementation are unchanged. The native implementation admits bounded rank 0..4 paths, but this 32-case numerical population is specifically the recorded 2-by-2 overload population. It is not evidence for every shape, dtype, reduction order or PyTorch API.

## Reconstruct exact source

First reconstruct the public Node12 source parent. Its complete forty-five-file input table is in CONTRACT.json; the parent runtime is d9e37c41c2a1a289bda91c031a0cded68802b066505ba15f51b2b6dae3294bea. Then run:

```sh
python3 -I -S -B apply.py --basis /absolute/node12-source --output /absolute/new-sum-source --inputs-sha256 09ed5a358289584faaadf9ea3f5c2ab1770940cfe29f4b5e196fc4c8181dfa4d
python3 -I -S -B apply.py --basis /absolute/new-sum-source --output /absolute/reversed-node12-source --inputs-sha256 09ed5a358289584faaadf9ea3f5c2ab1770940cfe29f4b5e196fc4c8181dfa4d --reverse
```

This constructs all 45 source/helper files, including the complete runtime and 41 compilation units, by exact whole-function replacement and frozen unit layout. Both support units, every import/export prefix and function placement remain unchanged. The fixed source builder checks all fourteen capacities, module dependencies, the scoped function graph and exactly 32768 support-inclusive external calls. No compiler, native runtime or Torch process is started by apply.py.

For the frontend, supply the original thirteen-module arithmetic client directory:

```sh
python3 -I -S -B apply_frontend.py --basis /absolute/node12-client/heptatorch --output /absolute/sum-client/heptatorch --inputs-sha256 09ed5a358289584faaadf9ea3f5c2ab1770940cfe29f4b5e196fc4c8181dfa4d
python3 -I -S -B apply_frontend.py --basis /absolute/sum-client/heptatorch --output /absolute/reversed-client/heptatorch --inputs-sha256 09ed5a358289584faaadf9ea3f5c2ab1770940cfe29f4b5e196fc4c8181dfa4d --reverse
```

Outputs must be absent. Both entry points reject optimized Python, wrong input pins, changed parents, and existing output directories before overwriting anything.

## Actual build and numerical evidence

Two independent cold output directories each ran 41 compilers and one linker without object reuse. Both actual ELF censuses contain 32768 external relocations. All 45 whole-product size/hash pairs match across the builds. The target image is 14929920 bytes, SHA256 695cfdacfecc845aa6abf46b0284ac89bc9efd48d6ff066d5de6c0aca13811c3. There is no remaining external-call headroom.

The original cold plans, launcher sources, native32 and original12 controllers, frozen32 executable fixture, both actual reference rows, whole native observation rows, comparison reports, current product descriptor and recorded SDK status/log responses are included. Large evidence files use explicitly pinned gzip/base64 carriers described in DECODED_FILES.json. The full private wire files remain in the recorded actual-run namespaces; this compact package does not claim to contain those binary trace trees or the complete installed Torch tree.

The original 32-case baseline failures and the earlier missing-image launch failure are retained. The missing historical output was not recreated in place: new source/client copies and a newly cold-built exact image have explicit physical identities. Complete source/frontend inverses remain separate from numerical qualification.

This is a portable source/frontend apply package with preserved qualification drivers and data. It does not by itself provide a one-command public-parent-to-cold-to-numerical chain; the separate end-to-end builder can append these apply stages and explicitly rebind the included unchanged controller. Source reconstruction never transfers numerical qualification. The independently assigned 2130+14 integration run is a separate result and is not claimed by this package.

Each actual Torch capture checked all 12567 installed members (751277549 bytes), modes and nine physical fields before and after. Those captures do not admit the historical pip-install receipt, do not reread the official wheel archive, and do not qualify the production oracle. These limitations and all full-rewrite HOLD states remain explicit.

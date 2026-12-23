# Bounded native SGD v2 acceptance for cumulative 4065

This package runs the seven frozen stateful SGD control programs and original SGD/low-rank family against the explicitly supplied 7dce native image and exact active fourteen-module client. It does not build or select a historical executable.

    python3 -I -S -B run.py --native /absolute/cold/native/heptatorch --client14 /absolute/cold/source/client14 --torch-python /absolute/oracle/bin/python --output /absolute/new-output

The native directory must contain the original builder's actual build.json, 42 objects, compilation inputs/stderr, link.request.bin and link.stderr. Every one of the 43 full process streams, 60 source files, fourteen modules, fixed compiler/linker identities and all fourteen limits are checked. Source defaults to candidate beside client14; --source explicitly selects an equivalent source tree. No compiler is invoked by acceptance.

The repository must contain the previously published tools/current_runtime/sgd_lowrank_owned_joint_r43_v1/public dependency: all 145 files at its exact INPUTS pin. Standard checkout layout is found through the entry's ancestors; use --repository when running this standalone package elsewhere. The parent is read completely and never changed. --inputs-sha256 can pin this package's complete index.

The supplied Torch interpreter must provide the frozen actual Torch version and exact sgd.py source recorded in CONTRACT.json. Keep its virtual-environment executable path; it is invoked with -I -B. Native probes retain the existing isolated /usr/bin/python3 invocation. Numerical arithmetic in the tested implementation remains in HIA. Every runtime/output/owner-helper binding is fully reversible. Original numerical, metadata, owner, lifetime, error and whole-wire assertions are unchanged.

Coverage: direct16, owner16, state12, layout20 numeric plus4 atomic errors, IEEE16, coefficient6 numeric plus2 error texts, protocol63, original SGD82, protocol25, integration52, matrix156, gradfn64, lowrank48 and fresh4000-frame/196-owner replay. The protocol25 extension changes only next unsupported version2 to3; the original failure and complete inverse are retained.

V2 retains whole-frame rollback on error. Sequential Torch error-side-effects parity is OPEN here. The independent wire3 successor is not included. Finite nonnegative scalar, CPU F32/F64 low-rank and exact buffer dtype/device/shape restrictions remain. The checkpoint codec is not torch.save compatibility. New stateful controls primarily supply explicit gradients and do not claim end-to-end momentum-training coverage. Full PyTorch replacement, original full35 gates and default promotion are not claimed.

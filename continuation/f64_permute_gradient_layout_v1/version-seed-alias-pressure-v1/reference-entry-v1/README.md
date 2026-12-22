# Fixed-Torch seed/alias observations

This separate entry runs the fixed 2.15.0+cpu wheel (source commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e) twice, in two fresh private reference processes. Each process executes all 16 literal scenarios from the complete plan. Both returned and raised backward outcomes are saved exactly. The entry does not load a native candidate and does not use a mathematical prediction to decide which outcome Torch must produce.

The observations cover ordinary/strided/tracked/self seeds, a seed with its own gradient binding, an existing leaf gradient used as a transpose seed, identical-layout overlap, clone parents, retained output gradients, empty and rank-zero tensors, Saved version state and repeated backward. Each complete case retains Storage, Version, logical and physical bytes, original exceptions, cleanup observations and its complete plan. The two reference processes produce 32 complete case records.

The original private-reference boundary, its 11 provenance checks, the complete process intent and runner receipt, original stdout/stderr, normal exit/EOF/cleanup requirements and 600-second supervisor limits remain in place. The original three preparation/after-environment steps are byte-for-byte unchanged. The actually missing private-site-packages.pth sibling is now included in all 23 fixed source inputs, the exact checkout and the exact workflow triggers. The source gate compiles every Python input with actual CPython 3.12 before preparation.

The final suite uses explicit tuple arguments for both permute calls, including the empty tuple for rank zero. It is the unchanged de92fdd1fb3d5ebc6086ab52e97a1a22d8b81a67 suite authored alongside the fixed plan. TorchAPI and ProgressAPI are copied whole from the existing actual Tensor observation adapter. Torch close operations are the original no-op reference operations; no native Owner cleanup is claimed by this reference-only entry.

Every original runner, stream, child report, final collector report and complete output custody is retained. All JSON bytes use the existing complete bounded base64 console transport. The always-run retention step rereads every physical output byte and preserves the collector exit verdict. If setup or a process fails, its original exception and partial case progress remain available; the failure does not grant qualification.

The fixed constructor starts from saved input bytes and replays 347 source/identity/whole-span/inverse/interface checks. It reconstructs the complete driver, manifest and workflow and compares them to their actual Git blob readbacks. This source evidence does not claim that CPython, Torch or native execution has already happened. The GitHub workflow is the next real execution.

Original 54-case strict comparisons, previously observed differences and native candidates remain unchanged. These observations inform the pending seed Storage/Version contract; they do not rewrite its previous results.

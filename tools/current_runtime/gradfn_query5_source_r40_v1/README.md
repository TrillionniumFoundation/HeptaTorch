# Native grad_fn query5 source layer

This package reconstructs the exact 3941-function native query5 layer from the fixed 41-unit parent source. It changes eight complete functions and moves fourteen whole functions between units. The two support units and all fourteen limits remain unchanged. The package does not promote defaults or include a Python frontend.

## Exact source endpoints

Parent runtime: 12980377 bytes, SHA256 44be433ca2c0144d587cfc176c8094c39a135189cf358e15e91fe1c7ff010d29. Parent manifest: 9147 bytes, SHA256 b8e4bb05275bdd487c2320a9ab5f8cb25c8292da75b4ac2871a5e058b155efda.

Target runtime: 12999435 bytes, SHA256 1022eeaf8a5f8284832a4204d463b79a41f1b00e50925333aef6e14d313ff125. Target manifest: 9175 bytes, SHA256 f54b3dfa6e025b2ba8cb30fd3639ff2b8013ab063ac599b90572e3be05397ac0. Target counts: 3941 functions, 40489 blocks, 182044 instructions, 41 units.

## Rebuild and reverse

Run from any directory with this package present. Both output directories must be absent, absolute, and separate from their basis directory. A basis is a repository-shaped directory containing tools/current_runtime/source, tools/current_runtime/build.py, and tools/stack_budget/inspect_stack.py.

```sh
python3 -I -S -B /absolute/package/apply.py --inputs-sha256 fa91b37523176bc45dd92e18ec40586209eef3a2701adee9beaff2076cff3eb7 --basis /absolute/parent-candidate --output /absolute/query5-candidate
python3 -I -S -B /absolute/package/apply.py --inputs-sha256 fa91b37523176bc45dd92e18ec40586209eef3a2701adee9beaff2076cff3eb7 --basis /absolute/query5-candidate --output /absolute/recovered-parent --reverse
```

The reader verifies the complete pinned package, all source files, full function bodies, exact unit prefixes and order, support-local names, preserved imports, both module and scoped function DAGs, and the original capacities before writing. The reverse operation restores every parent source byte. It starts no compiler, native runtime, or Torch process. LAYOUTS.json.gz.b64 is base64 of deterministic gzip; its compressed and decoded identities are in CONTRACT.json.

## Native behavior and proof boundary

ABI.json fixes opcode96/mode5 in HTINSP01. A supported nonleaf query returns a 48-byte native identity/provenance snapshot. The four bounded names are TransposeBackward0, PermuteBackward0, AsStridedBackward0, and CloneBackward0. Creation metadata is recorded at native transpose/permute creation; a genuine public history epoch distinguishes a rebased view. Unsupported nonleaf origins explicitly refuse. Stale no_grad-created views refuse with64115 independent of current grad mode. This layer leaves ordinary metadata modes0/2 unchanged.

Two independent fresh builds each ran41 compiler processes and one linker. The actual ELF census was32768 in each build, including34 support-unit relocations. All45 complete core products were compared byte for byte. The identical image is14925824 bytes, SHA256 65aa411a31a28b5669567fbf36119b356c85308c8d2c49274b3944637b0bf451. No external-call headroom remains. Reports preserve both cold invocations, the source-only phases, the first real compiler refusal, and its original failed input. Later loops preserve the six metadata reads and six response writes in their original dynamic order while reducing static call sites by10.

ROOT's separate numerical qualification uses its explicitly pinned frontend and unchanged reference40/reference28/ROOT24 fixtures. At package preparation, ROOT reported33/40 and26/28 exact cases, and24/24 ROOT24 cases, with lifecycle and saved-wire replay passing. The remaining9 cases concern ordinary metadata history refresh and F32 is_leaf diagnostic text. A separate boundary also observed rejection of complex leaf queries and12 tracked arithmetic/unary Node cases. These remain outside this package's four supported Node names. They are not closed by this source package; ROOT's external results are not promoted to package-local numerical proof. All17 full-rewrite gates remain HOLD.

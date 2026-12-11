# Frozen Softmax1253 and F32 Neg1221 union

This source union adds the four original Neg helpers and replaces its three dispatch/layout functions. All three old targets are byte-identical across both parents. The other 1,250 selected functions stay unchanged. Both entire selected1253 and Neg1221 sources can be recovered exactly from this candidate and the frozen common1217 source.

Candidate SHA256: `d624a5b5a0a731e4401732dd382a4647aacd8a98f37ea36b00427ad516f1b793`; 1,257 functions. All parent and per-function identities are recorded in source-contract.json. Run project.py with unoptimized CPython 3.12 and -I -S -B, providing --selected, --negative, --common complete parent files and a new --output directory.

The original parser and alpha audit accept the entire source with the unchanged 16-parameter limit. Five actual changed-input controls are refused. This is source composition evidence only. Complete original800 admission, original source controls, cold construction, numerical and lifecycle gates, and physical replay remain required on this source. Existing numerical results remain bound to their original sources; full PyTorch closure is not claimed.

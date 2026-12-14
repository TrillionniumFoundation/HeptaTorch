# Wire167 fixed48 native comparison core

This directory contains the complete reviewed comparison core for the frozen 1,565-function HIA candidate. It has **not** run SOURCE, a cold build, the native candidate or independent replay. Admission, qualifier and the final bound contract are still being completed; this directory is not a runnable qualified replacement for the default runtime.

The independent reference source is in `../overlap_view_vjp167_reference_v1/`. Its 48 recipes comprise four dtype blocks (F32, F64, Half and BF16), each with twelve geometries and boundary inputs. Every reference recipe will be measured. The proposed native plan contains 36 numerical results and 12 explicit implementation-domain refusals; a native refusal never claims that PyTorch refused that operation.

`cases.py` retains each complete original observation, including the raw gradient with no native counterpart. It compares the normalized independent gradient export, all seventeen observable fields, all physical and logical bytes, and both release orders. An unexpected reference error stops admission rather than changing the matrix.

`gate.py` performs the actual wire167 request; no Python derivative calculation supplies a native result. It inspects all original input witnesses before any query, all eight live Owner tables, exact Storage and Version references, graph and ViewInfo ownership, and complete reclamation. Successful cases include a valid VJP followed by a malformed action to check whole-Owner rollback. All cases include a late view-creation refusal.

The frozen planned execution count is 48 children and 744 exchanges: 36 cases at sixteen exchanges, plus 12 cases at fourteen. It plans 180 committed Tensor creations and releases, 48 late creation rollbacks and 36 late VJP rollbacks. These are expectations, not observed results. Complete original captures and a separate pure replay are required before any qualification is recorded.

The native transport, original noAD reader, strict-leaf reader, arena inspector and wire support are complete unchanged predecessor sources. The AD observer adds the two reduced-precision dtype tags. The root review checks all eleven whole source bodies, three complete forward/inverse module derivations and the unchanged helpers. See `../../../evidence/overlap-view-vjp167-fixed48-source-v2/native-core-root-review.json` for the exact source identities.

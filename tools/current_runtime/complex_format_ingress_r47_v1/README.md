# Native108 tracked complex memory-format ingress

Original case2888 sends command108 with source complex64, target complex128, copy1 and channels-last format2. The complete native request reaches `to_tensor`, whose prior format gate accepts only source dtype5/6. The gate therefore returns status7 before calling the existing public cast implementation.

The patch adds the narrow existing public-copy scope at this ingress: source dtype7/8, rank at most4, requires_grad1, enabled grad mode, target dtype0/4/5/6/7/8/14..17, explicit copy1 and format2/3. Format/rank validation stays in the public copy function. Existing half routes retain their prior checks. Unsupported dtype, C32, disabled/untracked complex inputs, unknown format and copy=false keep their original rejection through this added scope.

The complete before/after function and reversible edit are included. The physical unit remains at256 signatures,121 definitions and135 imports; instructions increase from7091 to7126. The patch calls the unit's existing local getter and existing imported dptr, adding no import or function. The complete post-edit physical unit is retained.

MODEL.py executes both complete ingress bodies plus the current complete public cast and original dtype_width with the unchanged original HIA interpreter. Its descriptor reads and terminal allocation/delegation boundary are explicit synthetic contracts. The frozen population has51840 paired cases,16 boundary controls and12 mutation controls. Actual execution is recorded separately. Full SOURCE, fresh65 compilation, downstream channels-last values/gradients and full3043 remain pending.

# Native108 tracked complex memory-format ingress

Original case2888 sends command108 with source complex64, target complex128, copy1 and channels-last format2. The complete native request reaches `to_tensor`, whose prior format gate accepts only source dtype5/6. The gate therefore returns status7 before calling the existing public cast implementation.

The patch adds the narrow existing public-copy scope at this ingress: source dtype7/8, rank at most4, requires_grad1, enabled grad mode, target dtype0/4/5/6/7/8/14..17, explicit copy1 and format2/3. Format/rank validation stays in the public copy function. Existing half routes retain their prior checks. Unsupported dtype, C32, disabled/untracked complex inputs, unknown format and copy=false keep their original rejection through this added scope.

The complete before/after function and reversible edit are included. The physical unit remains at256 signatures,121 definitions and135 imports; instructions increase from7091 to7126. The patch calls the unit's existing local getter and existing imported dptr, adding no import or function. The complete post-edit physical unit is retained.

MODEL.py executes both complete ingress bodies plus the current complete public cast and original dtype_width with the unchanged original HIA interpreter. Its descriptor reads and terminal allocation/delegation boundary are explicit synthetic contracts. The frozen population has51840 paired cases,16 boundary controls and12 mutation controls. Actual execution is recorded separately. That initial freeze preceded the separate actual executions below. The source-obligations JSON preserves that original planning state.

## Executed results

The [complete V2 component](../../../validation/r47-complex-format-ingress-component-actual-v2/README.md) passed all 51,856 paired records and 12 mutation controls. The failed V1 negative-control fixture remains archived.

The [fresh65/native execution](../../../validation/r47-complex-format-ingress-fresh65-backward3-actual-v1/README.md) produced image `e09e853ccff08313f807ab7ebd8f4716091876accdcccdbe38d219e9d6b5acce`. All 16 forward observations and all 18 backward results and gradient snapshots matched the unchanged frozen cases across both clients. Case 2888 now completes its channels-last copy and all three gradients. Complete SOURCE, whole-machine readback and original3043 acceptance remain independent gates for this exact endpoint.

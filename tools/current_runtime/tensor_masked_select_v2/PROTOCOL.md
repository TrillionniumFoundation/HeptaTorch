# Opcode160, version1, action1

The fixed eight-word command is `[160,1,1,input,mask,0,0,0]`. Version/action/reserved words are validated before either public lookup. Input lookup precedes mask lookup. The mask must have public dtype1 (Bool); input dtype is one of0/1/2/4/5/6. The declared graph/requires flags for both inputs must be zero. Other flags and stale handles retain the existing errors.

Success emits the ordinary unary-owned-result record through a full copy of the frozen159 emitter with only function name and opcode changed. The output handle is newly owned, and public entry and the old command chain are unchanged. The whole operation executes in the existing public transaction.

Shape compatibility is checked by right-aligned broadcasting; size1 dimensions broadcast to the other extent, including0. Logical coordinates enumerate the broadcast shape in C order. Only Bool output bytes are canonicalized:00 remains00 and every nonzero byte becomes01. All other data words are copied bit for bit. A private context hold stores the broadcast shape and validated geometry/cache. Both input caches are reread after result allocation because allocation may relocate Owner memory. The context is released on success; public transaction rollback handles every error.

The fixed reference and independent census establish the stated word rule and initial output Version0 for the frozen20640 reference. This HIA candidate has no interpreted, compiled or native numerical qualification yet. Allocation failures, full schemas, AD, out and GPU remain separate domains.

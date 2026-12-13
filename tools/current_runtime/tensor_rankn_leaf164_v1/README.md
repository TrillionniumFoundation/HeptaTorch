# Inactive rank-N strict leaf / no_grad fill proposal

This source is based on complete 0433ad83 parent (1493 functions), preserving its 981-byte data_alias function. The candidate has 1505 functions: 1484 parent bodies unchanged, 9 parent bodies changed by full reversible edits, and 12 added bodies. It is not SOURCE, cold, native, or replay qualified.

## Public route and scope

New opcode 164, version 1, has five actions: enable requires_grad on an existing strict floating leaf-compatible descriptor; query that strict leaf; read its logical values; release that strict leaf; and construct a detached noAD alias sharing its Storage and Version. Action 5 retains the original rank-N geometry parser and descriptor constructor. Original opcode 147 and its strict noAD lookup remain unchanged. Opcode 163 keeps its original numeric fill body, typed scalar word, checked address traversal, preflight Version capacity, and exactly one Version bump including zero elements.

The enable transition writes only descriptor byte offset 32 from 0 to 1, after the full geometry validation, floating dtype check, self-root check, live Version check, and 61 exact zero-field requirements. It creates no Storage, Version, graph edge, gradient binding, view/base relationship, or saved history. Repeating enable on the same strictly valid leaf is idempotent. Query/read return the original rank-N payload schema; storage_offset conversion remains explicit element units in the wire query and bytes in the 17-field oracle snapshot.

With this leaf admitted, original rankn_fill_tensor already rejects no_grad=0 with status 5 before Version preflight or writes. no_grad=1 follows the unchanged numeric path. Detached aliases are still noAD descriptors with independent Tensor identities; their shared Storage and Version use original bind_alias retains and original releases. Strict leaf release uses the original public reference-count decrement and graph collection, and the extended geometry release validates the complete strict leaf before dropping its original hold.

## Global invariant closure

The new strict leaf class is added to the complete descriptor checks used by fill lookup, Owner audit, geometry hold audit, and extended retained-row release. F64 and Half/BF16 audits retain their original checks and add a narrow complete strict-leaf branch. The older scalar_previous_dtype_audit also contains a real dtype != 0 / requires_grad rejection; the proposal adds the same strict-leaf branch there, rather than leaving the new wide floating leaf unreachable. All old failure paths remain for descriptors outside that complete class.

The included original source basis contains the full query/read/constructor/alias/refcount/GC/gradient/history functions, not only selected fragments. The actual candidate aggregate and full inverse back to 0433 are separately immutable. This is a selected semantic call-chain basis, not a claim that every transitive runtime path has been numerically qualified.

## Actual reference boundary

Original fixed reference 151e2 remains all 48 cases / 112 fill calls, with 107 successful fills and 5 original exceptions, 1568 complete snapshots. Cases 32/33 are F32 leaves and 34/35 F64 leaves; only these four AD cases correspond to this strict leaf class. False-no_grad cases preserve bytes and Version; true-no_grad cases increment the shared Version once and leave independent control unchanged. Cases 36..39 are Half/BF16 AD views with AsStridedBackward0 and a real base; this proposal does not impersonate those views with a leaf or claim their numerical success. Their exact observations remain in the immutable extraction. Case 42 is pre-wire int64 scalar-conversion overflow, not a native wire status.

The code permits the strict leaf class for dtype codes 0/4/5/6. The present fixed AD reference supplies leaf observations for F32/F64 only; Half/BF16 leaf behavior is an unqualified extension until a separately reviewed actual observation and native test exist. General backward/autograd, AD views, post-result mutation contracts, and allocation-failure rollback qualification are not claimed.

## Static validation and preserved failures

A local stdlib-only structural checker verified all 21 complete new/changed functions, 232 blocks, 1614 instructions, 406 typed calls, 232 terminators, 13 changed-module edits, 13 copied-module edits, exact old support-call population (57), and unchanged numeric fill/address/data_alias bodies. It does not execute HIA, the fixed parser, a compiler, Tensor code, or Torch. Its original v1 failure is preserved: the alias function header used different parameter names from its new entry block. Version 2 changes only that header's names, not types, order, or body. The unrelated initial support-call checker assumption and two local preparation errors are also retained.

Current source is ready for independent semantic review. No H request or new SOURCE/native execution is part of this package.

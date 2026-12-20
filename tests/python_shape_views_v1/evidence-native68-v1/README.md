# Native Python shape and view APIs

This change adds Tensor.permute, Tensor.unsqueeze, Tensor.squeeze and
Tensor.reshape, and supports one inferred -1 dimension in Tensor.view.
The Python layer validates axes and shapes, constructs native requests, and
wraps the returned native handles. Tensor data, aliases, contiguous copies,
Storage/Version ownership, and backward execution remain in HIA.

| API | Current interface |
| --- | --- |
| permute(*dims) | One unique axis per dimension; tuple/list and negative axes are accepted, with a maximum rank of 64. |
| unsqueeze(dim) | Insert one singleton dimension, including negative positions; the result must fit rank 64. |
| squeeze(dim=None) | Remove singleton dimensions, either all, one axis, or a tuple/list of unique axes. |
| view(*shape) | Native aliasing and shape inference for rank 0 through 4; at most one dimension may be -1. |
| reshape(*shape) | Native shape inference, aliasing when possible, or a native contiguous copy, for rank 0 through 4. |

Native dtype, geometry and autograd admission determine support for each
operation. F64 tracked general views and rank greater than four reshape remain
open runtime work.

## Actual validation

The unchanged 68-case runner was executed again after the executor reset.
All **68/68 passed**, exit status was zero, stderr was empty, and the
controller recorded a stopped child after 7.168753 seconds. The native image
was 13,701,120 bytes with SHA-256
ef5aa2d7a4f66e3b43148abed8f5d870d79185491109af5a9fea87536611c910.
Its full bytes were checked before and after the run.

The source delta retains 82 existing function bodies unchanged. Six functions
are added, including two helpers; only the existing Tensor.view body changes.
Complete prior and resulting bodies and whole-file identities are retained in
source-delta.json.

The archive index describes all 430 original files: complete native request
and response traces, every case report, process and terminal records, executed
bindings and runners, and source evidence. The 1,307,553 original file bytes
are preserved in a 147,465-byte archive transported as two Base64 files.
Every member and mode was independently checked against the retained original.

Run Python with -I -S -B on restore_verify.py to verify the complete archive.
Add --output /fresh/directory to restore all files. Restoration performs no
native execution. The executable suite is
tests/python_shape_views_v1/execute.py; it requires --binary, --sha256 and a
fresh --output directory.

This result qualifies the stated cases on the specified image. Full-rewrite
acceptance gates and the default runtime selection remain unchanged.

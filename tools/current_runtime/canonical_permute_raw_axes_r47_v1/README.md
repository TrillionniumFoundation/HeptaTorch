# Canonical permute raw axes

The canonical Tensor.permute method normalized negative dimensions before packing the native request. The matching client retained the original dimensions. The frozen Torch2.15.0+cpu saved-parameter reference shows that PermuteBackward0._saved_dims preserves the original axis bit patterns as unsigned64 values. For example, -1 is reported as18446744073709551615. All18 frozen permutation cases preserve these values before backward, after backward, and after deleting the output reference.

This isolated client increment changes exactly one payload argument from *axes to *dims. It preserves the original normalized axes calculation and every type/range/duplicate/rank check, the opcode116/159 routing and rank0 behavior. The final method is byte-identical to the existing matching method. The full canonical _tensor.py retains136789 bytes and changes SHA256 from f658ddd0cad06fc924f87d41f4ac8591a3abc9d150308c081c5e0d0620ae0e2c to2cfa771da94ec55f34e68c15f405d3af355a954860e3f0be595cb83f92215d16. All27 other client files are byte-identical.

The complete reference observation was recovered from its published zlib/base64 member with exact compressed and decoded SHA256 checks. It was not regenerated. This package includes its original58 cases, controller, actual six records within the original consumer request and complete original observations. JSON unsigned64 values are retained in their original bytes; the derived summary uses decimal strings.

## Actual limited verification

The isolated CLI completed exit0. It reads all28 fixed client files, constructs a separate28-file candidate and verifies the complete inverse. Dispatch controls execute the full original and changed methods with their original _integer/_axis/Payload definitions and a recording mock session. They do not execute a real Session, HIA, Torch or numerical implementation.

The368 controls comprise216 valid requests and152 invalid requests. All120 nonnegative or empty requests remain byte-identical. All96 requests containing negative axes retain the signed64 input payload and match the matching client. Invalid cases retain identical error types, messages and control traces, with no recorded command. Normalized output shapes in the report are arithmetic checks only; they are not native tensor results.

These controls are separate from original318 and original3043. They do not close native layout, Owner, gradient or Node-lifetime contracts. A new real-native compatibility run must bind its own source/native/client identities through Numeric's coordinated execution.

## Reproduce the client-only overlay

Run python3 -I -S -B APPLY.py --base-assembly <directory> --output <fresh>. The base must contain client14 and canonical-client14 with the exact fixed28 contents. The input directory is never modified. Physical paths may differ, but every whole file hash and the complete member sets must match. The fixed5c2 source index identifies the client donor; this entry does not revalidate or execute its source82 and must not be used as an asserted new native binding.

All original product files, complete old/new method and file bodies, exact one-edit transform, complete28 inverse, actual controls and records are included. No refs, trees, commits, cold builds or native jobs are started by this entry.

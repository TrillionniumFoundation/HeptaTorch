# Raw F64 NaN operand-order diagnostic

This independent diagnostic captures actual Torch raw bits for add, in-place add, multiplication and three elementary autograd contributions. It does not execute HIA, alter any old expected value, or grant native qualification.

The fixed lengths are 1, 3, 4, 7, 8, 9 and 17. Eight explicit pairs include signed quiet NaNs and signalling NaNs with distinct payloads; both operand orders and constant or rotating lane patterns are retained. The 224 primitive rows preserve all 672 actual operations. The 21 elementary graphs use the exact published 17-word recipes, record all 63 real incoming leaf contributions with a byte-only hook, and preserve the complete pre- and post-accumulation bits. Hook instrumentation is explicitly diagnostic and makes no claim about original allocation or gradient Version qualification.

The actual P8 interpreter is reused under the original nonblocking strict Oracle lock. The complete original 13,180-byte P8 reader runs before and after with only its fresh output path changed. All eleven provenance predicates, 12,567 installed-member identities, 13,337 wheel members, original process and resource readers, actual pip/PEP610 records, and three complete loaded-file identities remain required. The profile preserves 2 GiB startup disk and memory, 2 GiB memory reserve, 512 MiB disk reserve, 64 MiB output cap, and bounded 300/120/300 second phases.

Source preparation alone is not a successful actual capture. All future results must identify the new independent output and original process receipts; earlier helper transport errors remain preserved.

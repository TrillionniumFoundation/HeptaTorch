# Actual public dtype reference

This independent workflow records the complete frozen public dtype domain from
the original private CPU PyTorch wheel. It does not execute HIA or qualify a
native or Python frontend.

The source baseline is commit31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457; the
wheel reports Gitd0f2af8b66b20da4baa50644c0cd3f887a2eae2e. These are different
identities. The workflow downloads, retains, hashes, and compares all15 complete
relevant files at both commits, including enum/classification/promotion sources,
native declarations, Python dtype construction, parser, error formatter,
generated binding logic, and mode support. Source equality is not treated as a
proof of compiled-wheel semantics.

Every47 primary dtype, ten aliases, and the four builtin classes int/float/bool/
complex participates in each ordered61-by61 pair for both public functions.
Four real argument forms (positional, named, reversed keyword order, and mixed)
produce29,768 actual pair invocations. Another418 cases retain invalid values,
arity/duplicate/unknown keywords, unrelated __torch_function__ objects,
subclass precedence, NotImplemented and raised exceptions, nested modes, mode
delegation, and mode disable/restoration. Each case also makes a plain public
call before and after it; those60,372 additional calls check mode restoration.
Dtype properties, methods, singleton aliases, construction and subclass refusal
are observed before and after. No numeric answer or exception text is predicted
or normalized by the observer.

All30,186 rows are durably written before final JSON publication. The pure
reader requires every durable row to equal the complete final row and checks
every actual result, exception field, argument descriptor and dispatch event.
The original full private installation, dependency, wheel, lock, source,
process/EOF/cleanup and actual libtorch mapping custody remains in place.
The producer remains bounded by the original900-second host supervision.

The source checker fully inverts all35 observer edits to the complete31,798-byte
original and checks eight whole unchanged custody definitions. It also inverts
all16 workflow edits to the complete14,063-byte original and requires every
explicit original/current input in checkout and archive. Only new namespaces
are written. Native dtype rules, native ABI, Python compatibility, all-dtype
Tensor arithmetic and the full PyTorch rewrite remain separately unqualified.

# Public dtype rules: complete frozen 47-type domain

This is an opt-in native HIA scalar library for the complete public ScalarType
domain in the pinned PyTorch source. It does not change the private Tensor dtype
numbering, any Tensor admission guard, the canonical runtime, or the production
acceptance registry. The public Double identifier is 7; private Tensor Int32 is
also numbered 7 in a different protocol. No implicit conversion is permitted.

`kernels.hepta` contains twelve pure scalar functions. The two public functions
implement ordered canCast/promoteTypes decisions, including the complete
fourteen-type promotion table and all other public-type rejection branches.
The same-type result precedes unsupported-category checks, as in the frozen
source. Bare unsigned, Float8, quantized, bits, and internal-table rejection
branches remain distinct. Six-bit table cells are split after column 9, so the
largest executed right shift is 54.

`exports.hepta` contains exactly the scalar-export header followed by every
kernel byte. `heptatorch_dtype.h` specifies a two-u64 SysV call and a packed u64
result: high 32 bits are an error kind; low 32 bits contain the successful result.
No HIA heap, Tensor, Owner, or borrowed-view state is used.

The stock fixed Hepta native compiler supports scalar SysV exports. The
HeptaTorch stack-module compiler deliberately replaces that convention with a
private descriptor ABI and is unsuitable for these public symbols. Native
qualification must use the stock scalar compiler, inspect the entire ET_REL
symbol inventory, and call the actual symbols from independent foreign callers.
Dynamic shared linking still relies on an external linker unless a separate HIA
shared-object implementation is provided; a Python ctypes wrapper is not a
complete HIA Python frontend.

The source model report is an independently interpreted HIA/source check only.
It records all 2,209 ordered dtype pairs for each API and invalid raw identifiers,
but contains no compiler, native, or Torch execution. Actual public Torch dtype
objects, aliases, built-in Python types, keyword and error behavior, and
__torch_function__/TorchFunctionMode handling require their own fresh, fully
bound observation before Python compatibility is claimed. The generic argument
parser can also admit unrelated objects implementing __torch_function__; the
simple dtype/type predicate alone is not the complete public parser behavior.

No completed API, native ABI, dynamic-library, all-Tensor-dtype, or full-PyTorch
qualification is asserted by these source files.

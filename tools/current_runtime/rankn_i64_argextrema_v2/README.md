# Native CPU I64 argmin and argmax

Ten new HIA functions extend the exact 1409-function source `5c43e415e0a83df16c35dadba1f205bb2417db9fdd47d5a9db3d1eda44d73642`. The complete parent is recoverable byte for byte. Its outer dispatcher is the only changed parent function, with the original dispatcher retained under a renamed symbol. Internal function counts are not API coverage.

## Protocol and behavior

Opcode 153 version 1 uses `[153,1,action,input_handle,has_dim,dim,keepdim,0]`. Action 1 selects argmin and action 2 argmax. has_dim=0 requires dim=0 and reduces C logical flattening. has_dim=1 selects the signed I64 dimension represented by a u64 word. Negative axes normalize against the rank, including scalar axes 0 and -1. has_dim and keepdim must each be 0 or 1. Invalid format is status 7, an invalid Tensor handle status 1, and invalid or empty selected dimensions status 2.

The input domain is the existing CPU no-gradient I64 geometry, ranks 0 through 64. Results are fresh independent I64 tensors with canonical C strides, independent Storage and Version, zero offset and version zero. An empty input with no dimension, or a selected dimension of size zero, is rejected. Empty outputs due to another zero-size dimension are valid. Ownership, release and transaction machinery is unchanged.

Signed comparison flips the sign bit before unsigned comparison. Index zero is replaced only by a strictly better value, retaining the first logical index on ties. Selected-axis loops use the C logical inner extent and the existing stride-aware checked accessor. Flattening uses inner extent one. I64 values are never converted to floating point.

## Evidence boundary

Independent fixed PyTorch inputs were frozen before candidate execution: 85,072 cases over 1,462 geometries and six layouts. The reference observed 56,076 successes and 28,996 IndexError results. All successful versions were zero, including singleton dimensions. The original eleven provenance checks and 12,567 installed-file checks before and after observation were retained. Inventory target `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457` is separately distinguished from the actual wheel build commit.

Source proof and cold compilation do not replace native numerical, protocol, rollback and independent replay qualification. No full dtype, out, autograd, accelerator or public API coverage or default-runtime promotion is claimed here.

## Source guard correction

The preserved first SOURCE run refused a parent literal 153 before partition or compilation. Complete source inspection found exactly one such literal in the unchanged numeric seed lookup `exha_amd_seed_group_2`, which has no calls or protocol reads. V2 pins the entire 16,731-byte lookup and requires the complete literal census to equal that one exact function. It retains the failed first run and the full former composer inverse. HIA implementation bytes and all parent preservation predicates are unchanged.

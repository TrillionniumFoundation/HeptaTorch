# state_copy60200 independent core SOURCE review

This package closes the requested core boundary review at contract 0cb2634bcba5563eed1377f5eea6d3f07ed6311e. It does not admit the author's not-yet-final package or any actual native result.

The independent verifier produced 432 checks over 36 fixed whole SOURCE inputs. All 46 supplied helper bodies were bound to their exact ranges in 25 complete original provider modules. The complete original Owner module and the complete old/new unit60 inverse were checked. Manual review covered the public-capability chain, constructor-to-Storage address relation, maximum affine span, raw-width copy, shared Version update, whole-Owner mutation predicate, Saved checking, and the original Parameter detach/leaf pattern.

The address argument requires a valid Owner built by the original constructors. It does not claim to validate arbitrary corrupt private descriptor pointers. On that premise, the checked maximum affine offset bounds every byte accessed by the copy loop; the loop allocates nothing and does not edit descriptor/Storage/Version/AD metadata. Version overflow is checked before stores. Self and empty copies skip only data and still increment Version once.

Ordinary errors use the unchanged trial Owner and discard it, preserving the complete original data and Version. The original retained/Saved semantic-error commit paths remain separate. The new primitive does not make a general claim that every error rolls back.

The future native source contains complete capacity, late-error, empty/self overflow, affine-fault, Saved, and Parameter-like alias assertions. No CPython, HIA, native, Torch, actual payload, log, START, or ref operation was executed by this review. Native image/ELF/stack/runtime qualification remains HOLD. The full author package is still pending.

A first verifier invocation correctly stopped because this review's input-construction spread overwrote the owners role label. The complete input before/after and failure are retained. Only that role label was corrected; every production source byte is unchanged.

Replay: load the exact review.js text as a function and call reviewStateCopyCoreBoundary(fixed, readWhole, U, gitBlobSha), where readWhole(pin) returns the entire pinned SOURCE string. U and gitBlobSha are the existing pinned identity helpers listed in READY.json. The complete output must equal complete-result.json. This limited review did not rerun the author's broad suite or claim a fresh remote replay of its own result.

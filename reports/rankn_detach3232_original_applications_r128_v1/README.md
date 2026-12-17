# Original training and F32 application replay on detach3232

The complete source manifest contains the unchanged original drivers, literal cases, original32 fixed reference, observer bases and all controller inverses. Only exact image identity, source identity and report/controller paths change, with complete source inverses back to the prior combined3227 controllers. No frozen driver or literal case is altered.

Actual native execution used ELF SHA256 16175dcbbd28f41bc48a94a49cf98bc74e24af41d8e3b7c1ffa1152a6999ca95. The original 32 training cases ran three backward/update/held rounds each: all 96 rounds passed, with 4138 frames and 8276 complete Owner endpoints. The F32 application passed three steps, 18 forward checks and six held-gradient checks, with 234 frames and 468 Owner endpoints. Both suites reported zero differences and zero errors.

The original32 reference remains 613362 bytes, SHA256 97b3b89c3149ae302967596be17cd80462c303f9d0d56c06d4a943e982865033. It is not represented as a new Torch capture for this image. These low-rank regressions do not qualify the subsequent GC guard, any combined image, or new shared-gradient/detach interactions.

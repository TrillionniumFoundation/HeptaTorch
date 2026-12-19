# Complete existing native3908 ZIP and report metadata

This receiver verifies the complete existing artifact from run50541854499/job155951286411 without starting a compiler, native image, or Torch. The original run remains failed at its inline export cap. The whole ZIP and all three members are checked through their exact original extent, CRC, deflate EOF and SHA-256. The original archive manifest and complete export plan are preserved byte for byte.

This stage receives original metadata and the entire compressed archive. Decoded TAR report payloads, native ELF/stack report semantics, application results and performance qualification remain pending. The complete plan will determine fixed bounded report windows. No report is replaced by a summary.

The three original source helpers are byte-identical to the existing artifact receiver. Their legacy transport names remain unchanged; the fixed originating run, artifact and complete member identities bind the scope. Metadata export keeps the original 4MiB encoded cap, 1MiB raw stream cap, 16KiB chunks and full input/output identity checks.

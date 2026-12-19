# Collection callback identity isolation

A finite source peer found that the original collection ZIP-admission adapter passed a shallow receipt to its external member callback. The expanded-identity object used by its post-callback comparison was consequently shared with that callback.

The corrected source saves the expected byte count and SHA-256 as independent scalars before the callback, records a recursively copied and frozen internal receipt, and passes a separate recursively copied and frozen receipt to the callback. The full expanded bytes are hashed again after the callback against the saved scalars. Event metadata receives a separate frozen identity. ZIP decoding, all exact profiles, original numerical limits, the original byte populations, and both original failure boundaries are unchanged.

The complete replay capsule retains all four previous files, the three exact ZIP source edits, all coordinate inverses, the three necessary dependency-pin updates, and 31 source/immutable-copy checks. No archive, original receiver, application, native image, or Torch program was executed. No actual artifact corruption or semantic failure is inferred. The original ready package 2a963c2b4b5528de71e256667c14a080a59d5462 remains an immutable historical source candidate and is not relabeled as an actual receive failure.

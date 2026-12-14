# Complete original CI artifact

Seven binary parts preserve the exact artifact of successful run 49388401217, artifact 16808416202. Concatenate part-00.bin through part-06.bin without separators and decode XZ. [master.json](master.json) and [complete-manifest.json](complete-manifest.json) fix every part, offset and digest.

XZ: 25,726,884 bytes; SHA256 bf84cfbb5ff3f0ea876eb4980c53c6b9730e0a7c4b9c6171509c4c81b3a80895.

Original ZIP: 42,451,920 bytes; SHA256 70cd59a25cccfcb8d7f0bf663419944942aa384d41ef8c6900b10ad69ffd4687.

All seven remote binary bodies, complete concatenation, bounded XZ decoding, EOF, no trailing data and equality to the original ZIP were verified. All 1049 ZIP members and source/build/process relationships were independently verified; ROOT repeated that complete verification with the exact same 2389-byte result. [Actual run evidence](../own1565-ci-source-cold-eof-actual49388401217-v1/) preserves the result. These readers execute no produced ELF or Torch code. Old failed run 49344264769 remains failure.

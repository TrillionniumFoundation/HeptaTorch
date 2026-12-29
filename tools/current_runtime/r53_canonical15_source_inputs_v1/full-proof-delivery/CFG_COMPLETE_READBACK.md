# Complete original CFG readback

This increment preserves the original five compressed-proof envelopes byte for byte. All 114 physical pages were read completely; the 5,242,785-byte zlib stream was independently decoded to the complete 26,082,150-byte JSON document, with exact SHA-256, strict stream termination and Adler verification. Every Git envelope was read back in full after creation.

The independent graph review covers all 8,954 records: 4,463 aggregate functions and 4,491 physical function instances across the original 64 units. It recomputes incoming edge counts, checks every declared block and edge target, and traverses each function from its declared entry. All 88,605 block instances are reachable. The 108,138 directed edge occurrences include 116 repeated branch destinations; these are preserved and counted as edge occurrences, as declared by the original proof.

Six of the eight original complete proof documents are now delivered. The complete client-input and member before/after relation documents remain in transport. This increment does not execute SOURCE, a compiler, or a native model and does not establish full PyTorch qualification.

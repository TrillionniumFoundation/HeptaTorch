# Public F64 factory: remove the repeated mutable argument

The previous BF source calls the four-buffer factory wrapper with the same
mutable state buffer twice. The original compiler rejects that call. This
producer replaces only the public `command` function with an inlined 60029
path. All other 3,484 complete functions, including the three original factory
helpers, the old dispatcher and the original dropout path, remain unchanged.

| Source | Complete bytes | SHA256 |
| --- | ---: | --- |
| Original BF parent | 11,582,524 | `bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8` |
| Alias-free successor | 11,598,882 | `e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d` |

The selected input opcode is immutable and equal to 60029. The transformation
retains the three original helper opcode reads and every reachable original
instruction in its original order. It folds only branches whose conditions
are proved constant by conservative dataflow, converts two original tail
calls into CFG jumps and removes the fourth buffer's unused CFG positions.
Every retained instruction is checked for a use of that removed capability.

The original reserved-field checks, record reads, state allocation-floor
snapshot, factory parser arguments, tensor publication, cleanup, first-error
behavior and four-word response remain in the selected path. The original
non-60029 dispatcher branch remains byte-for-byte unchanged. This assumes the
original capability contract: the immutable input, mutable output and mutable
state are separate capabilities. No buffer allocation or compiler change is
introduced.

`source.py` provides `transform(parent, bind=None)`, `inverse(candidate,
bind=None)`, `prove(parent, candidate, bind=None)` and `source_paths()`.
The complete source inverse restores the original BF bytes; the original
eight-header inverse then restores the original 8c029 bytes. Every basis file
is bound by its full bytes, SHA256, Git blob identity and physical identity.

`execute.py` invokes the two source CLIs using the unchanged original
`basis-process.py` runner: 1,200 seconds, 15 seconds of cleanup, 4 GiB address
space and one CPU per child. The interpreter is the fixed CPython 3.12.16 ELF.
The source CLI passed all original whole-source SSA, call-arity/DAG, dense
parser, entry-parameter and SSA-slot checks. Controls passed one positive and
eleven required capability-provenance or whole-source refusals.

The original rejected aliased source is a provenance and source-relation
input, not a successful native reference. These source checks do not replace
fresh native compilation, linking, two independent cold builds, the original
35 numerical groups or the F64 numerical populations. No prior numerical
qualification is transferred to the successor.

Complete original inputs, generated sources, process requests, stdout,
stderr, terminal records and controls are preserved under
`reports/f64_factory3485_noalias_v1/source-controls-v1`.

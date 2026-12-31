# Compact ordered-zero HIA candidate — qualification pending

The actual HIA source replaces repeated u8-to-u64 conversions with a u8 OR fold,
and replaces seven repeated u64-to-usize casts per word with usize wrap additions
from one cast base. Both words retain all eight ordered loads and the complete
original mutation/refusal suffix. Its body is 6,510 bytes and has 117 ordinary
instructions, versus 8,064 bytes and 145 in the predecessor. All source and
controller changes have complete byte inverses.

The first source-preparation process returned executor exit 137 after
0.914023749 seconds, without captured output or a completed report. The executor
subsequently disconnected and reset both temporary filesystems. Its termination
cause is not established. This directory records the candidate and that real
failed/incomplete attempt; it grants no source, model, machine, native, runtime,
original3043 or full-project qualification. The already-published zero candidate
is unchanged. New isolated validation will retain its separate actual results.

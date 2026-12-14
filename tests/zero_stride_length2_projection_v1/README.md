# Independent integer projection of opcode 215 length-two sums

This separately added package compares the proposed rule against every actual
observation from the frozen length-two boundary collector. It does not edit the
reference producer, original 24-case reference, or any native implementation.

The candidate selects the first NaN input. Half retains its sign and payload and
sets the quiet bit. BFloat16 maps all NaN results to positive `0x7fc0`. Opposite
infinities produce Half `0xfe00` or BFloat16 `0x7fc0`. Finite inputs are decoded as
exact integer powers of two, summed exactly, rounded to binary32 using nearest
even, then rounded to the destination format. The leading and final positive-zero
additions make exact zero positive. The model uses no Python floating-point
arithmetic, Torch conversion, imported HIA helper, or native child.

`compare.py --collection PATH --output NEW_JSON` consumes every input pair,
layout, gradient lane and untouched base slot from all 29,920 observations. Its
result without `--custody-analysis` is explicitly a numerical comparison with
private-custody completion still unclaimed. Passing the full frozen reader's
analysis with `--custody-analysis PATH` binds the separately completed private
custody, process records and raw-row replay. Both modes preserve every mismatch
in the output JSON; a mismatch returns failure. Numerical agreement is not an
opcode 215 native qualification.

Run using `/usr/bin/python3.12 -I -S -B compare.py ...`. The raw corpus and actual
observation stream are each bound by complete SHA256. The model and comparator
source inventory is captured before and after execution.

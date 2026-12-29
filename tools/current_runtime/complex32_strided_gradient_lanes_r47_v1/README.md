# Complex32 packed strided-gradient addition

This candidate corrects the dtype13 arithmetic branch in the complete existing strided60015_add_gradient function. A complex32 element occupies four bytes containing two binary16 lanes. The prior route selected a four-byte real arithmetic tag. The candidate loads the same four bytes from each existing native element address, adds real and imaginary binary16 lanes independently through the existing tag5 helper, and stores their packed four-byte result at the original destination.

The whole-function forward and reverse relation is included. Non-complex32 types preserve the original arithmetic helper, tags and widths. Original output-alias and action checks, element count, address calculation, iteration order and store path remain. The candidate adds no function or distinct call dependency; the existing arithmetic helper is called twice for complex32.

This is a frozen candidate for complete HIA model verification and exact binding to the current source-v5 physical owner. It does not enable high-rank input construction or grant numerical, Owner, SOURCE or native qualification. The independent high-rank source and lifecycle work remains open.

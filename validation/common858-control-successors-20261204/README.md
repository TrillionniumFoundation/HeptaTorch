# Original common CPU matrix on expanded858

The exact858-function native source
`4003b18743e6e21c8662401d3f5bc4e02dcf382c0db18c44b7801f768d225f55`
and ELF
`ca22ffd950f56b380e140ebb8a180544ceae7fe1a5e1cf62d517cf8505196731`
passed the original1,093-case /95,351-element common CPU matrix.

All23 original control recipes were executed. Three F32 gradient requests
(trunc/floor/ceil) received explicit eager-Torch numerical and backward
successors. The original square backward, three remaining gradient
refusals, six stale-handle refusals, seven noncontiguous F32 refusals and
three copysign dtype refusals all retained their required behavior. Three
additional successful-prefix/invalid-suffix frames preserved complete owner
state. The final physical owner audit found zero live Tensor, Version,
Saved, or gradient-Hold objects, with only the verified descriptor pages
remaining.

The raw execution contains11,638 native protocol frames. All11 original
Torch provenance expressions passed. The frozen complete expanded source
reviewer was invoked before and after execution, and all original cold-build
source/tool/object/image/process records were independently checked.

`common858-execution.tar.xz` preserves the complete actual process receipt,
stdout/stderr, native input/output frames, physical owner snapshots,
reference provenance, full source admission and all1,093 result rows.
Every archived member was read back in full and checked against
`archive.json`. This result is scoped CPU validation and does not register
full PyTorch declarations or subsystem contracts as complete.

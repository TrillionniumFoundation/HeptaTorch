# Read-only private strided validation

This HIA module replaces the error-reporting Version accessor in two private
validators with a read-only predicate. The changed functions are
`strided60015_view_valid` and `stridedchain2409_root_view_valid`. Their complete
old bodies remain under explicit aliases; public `tversion` keeps its original
error semantics.

The new predicate reads the descriptor Version handle, checks liveness, then
compares the saved counter. Missing Versions yield false. Original header
validators already establish live Version ownership on admitted inputs. The
earlier source-callgraph finding alone did not demonstrate an error-state write
on valid inputs.

Composition verifies all pinned helpers, the complete parent byte inverse, and
the original read-only operation allowlists. The unchanged Current35 closure
predicate passes with 16 public and 86 private functions. The exact 2431 parent
becomes 2434. Its fresh 44-unit ELF is
`f2a289a250da81e2474ab87c17fd71ea1a192ae60600133fbcba94af36682aa9`.
Training and graph executions have separate records. The repair also composes
into the [cumulative runtime](../rankn_extensions_v2/README.md).

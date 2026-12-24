# Correct the geometry source instruction count

The original ARM SOURCE and x86 native jobs in run 51540790865 both stopped in the source application before compilation. Their complete stderr reports show that the fixed `+2 == 198438` instruction-count assertion rejected the exact supplied geometry candidate.

The original builder counts instructions with `raw.count(b" = ")`. The complete 14,587,782-byte aggregate has 4,211 functions, 43,186 blocks and 198,436 such instructions. The unchanged geometry candidate adds one block and one assigned comparison; its branch terminator does not add an occurrence of that assignment delimiter. The complete candidate therefore has 4,211 functions, 43,187 blocks and 198,437 instructions. Its target function changes from 43 to 44 instructions.

This successor corrects the exact count assertion, its diagnostic text, the reported instruction delta and the declared source metadata. The candidate HIA function and complete expected owner-unit identity stay identical to the original geometry candidate. The original apply program and workflow remain available at their original paths; other consumers of their physical-custody helpers remain bound to those originals.

The new workflow runs the same complete recovery and original GuardVM SOURCE controls on ARM, then independently repeats SOURCE and both original cold builds on x86. All 14 compiler limits, 330-second builder deadline, full products, relocation checks, physical custody and complete output retention remain required. Original SOURCE33 four-case runtime regressions remain pending and are explicitly reported as pending.

The committed review records complete aggregate counts, exact three apply edits, full forward/inverse construction from the earlier ancestor, the exact workflow transformation and all 22 fixed runtime files. Actual CPython SOURCE and cold-build qualification require this new workflow to execute; this source review does not grant them.

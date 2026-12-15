# Complete Int32 logical reference extension

This package extends the original six-dtype logical populations with explicit
signed32-bit inputs. All original physical recipes, raw boundary words, aliases,
gradient-input cases, dimension arguments, keepdim choices and refusal inputs
remain in their original relative order.

| Population | Original inputs | Added Int32 inputs | Total inputs | Native reduction configurations |
| --- | ---: | ---: | ---: | ---: |
| Scalar any/all/count_nonzero | 489 | 79 | 568 | 1704 |
| Dimension-selected logical reductions | 285 | 45 | 330 | 13960 |

The actual reference executes every configuration on both its original input
and detached alias: 31328 calls in these two populations. It additionally
retains all original five gradient leaf/view pairs per family, totaling560
gradient-input calls, and all105 original invalid/duplicate normalized-axis
observations. These figures describe the required finite population.

Int32 words include zero, one, minus one, both signed extrema and adjacent
extreme values. Only zero belongs to the integer zero pool; 0x80000000 is
nonzero. All original rank/layout combinations remain, including rank64,
gapped and permuted strides, broadcasts, extreme singleton strides and empty
descriptors. Physical inputs use exactly four bytes per Int32 element.

## Complete source derivation

Six physical files retain complete original producers. The scalar reference
and both collector files are byte-identical to their originals. The dimension
reference changes one dependency path so its actual custody includes the
extended scalar recipe source. The two recipe files change only the explicit
dtype map, new raw-word population, integer truth-pool classification, linked
recipe identity and population census.

source-edits.json records full-file identities and every exact replacement.
check.py independently reconstructs each current file, restores every original
byte, and compares all retained original recipe objects and dimension choices.
It also checks all current and original gradient/refusal populations. This
source step executes neither PyTorch nor a native application.

references.py reuses the entire original bind_reference function from each
fully pinned original native producer. It changes only the fixed population
count, proves the complete function inverse, and applies every original
observation, process, EOF, installed-member, exact-producer and recipe predicate
to the new real output files.

## Actual reference workflow and scope

The workflow installs the locked official reference and all locked dependencies,
copies the complete independent interpreter and installation, and supervises the
two real reference children. Complete environment custody is rechecked afterward.
All source files, outputs, child process streams, reference installation and
partial failures are retained. Every archive member is independently read back,
including the exact selected private interpreter bytes and mode.

These reference producers do not build or execute HeptaTorch. Native acceptance
also requires the complete combined Int32/dataflow image, all original receiving
regressions, every full original numerical and Owner predicate, newly extended
native populations, retained physical replay and allocation recovery. Reference
success cannot qualify the native implementation or the full PyTorch rewrite.

## Complete native executors on2360

The four full original230/231 native and raw replay files are retained physically in the two extended packages. The native ledger reconstructs each whole file from its original with explicit image, source/module and population edits, then inverts every byte. All original numerical, transport, Owner, gradient, alias, release and refusal predicates remain; the complete scalar population is568 and the axis population330. The only physical Owner-reader change adds dtype7 with width4 to the original complete decoder.

`native_check.py` validates those full inverses, imports all four executors without invoking the native application, counts all preserved and additional requests, and requires both native reference-reader functions to equal the separately revalidated original full functions. `native_adapters.py --family 230|231 --mode native|replay` runs a complete selected entry and binds both exact2360 cold builds through the original full artifact predicates. `execute.py` adds six fresh actual-reference/native/raw-replay stages to a same-image coordinator. It retains all774 original detached inputs, adds124 Int32 inputs, repeats all10 original gradient inputs and all105 original axis refusals, and replays354 complete structural numerical cases. The new total is15664 detached native reductions plus560 original gradient reductions. Source validation does not establish a numerical outcome; these entries require actual execution on the2360 image.

The complete2360 admission additionally reconstructs all three private fill policies, the single original fill admission call change, and both whole final-to-intermediate and final-to-original source inverses. The original native numerical, lifetime, refusal, transport and complete Owner predicates remain in the full source derivations.

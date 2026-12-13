# Inactive CPU where162 source

This directory contains a complete HIA implementation draft for the Tensor/Tensor form of `where` over frozen masked_scatter1475. The whole candidate is 4,868,484 bytes, SHA256 `d61679e8d0868bcc8395011ceef5cf0fbf2dbfef15a199aafe669a26e3cd771a`, with 1,486 complete functions. Eleven functions are added. Only the public command dispatcher changes; the old dispatcher remains as a whole-body alias, and all 1,474 other parent functions remain byte-identical.

## Operation and boundaries

Wire `[162,1,1,condition,self,other,0,0]` selects self or other at every coordinate of their three-way broadcast with the Bool condition. The initial native domain is CPU, no autograd, rank 0–64, six public dtypes (0,1,2,4,5,6), and identical self/other dtypes. The public Tensor lifecycle, Owner transaction, shape bounds and storage limits are inherited unchanged. The output has fresh Tensor/Storage/Version identity and no view relationship to any input.

Output geometry follows the fixed upstream TensorIterator input order condition/self/other: three-input contiguous, channels_last and equal dense fast paths; otherwise signed byte-stride permutation and empty-stride normalization. Element copying is opaque and dtype-width aware. Raw Bool words, initial Version and exact output layout are source-derived hypotheses awaiting this operation's own fixed-wheel observation. Mixed-dtype promotion, scalar overloads, out=, condition-only tuple output, CUDA and derivatives remain outside this draft. None of the 2,590 full schemas or 688 derivative contracts is newly declared complete.

## What actually ran

The local stdlib-only verifier reconstructed the whole parent from its actual 1467 Git source and all eight complete 161 bodies, composed this candidate, reversed it exactly, AST-parsed the project and recipe modules, and ran the original pinned builder's seven unchanged parser AST nodes. It parsed 1,486 functions, 18,507 blocks and 67,987 instructions. Thirty-six full-body variants were constructed and independently parsed as well-formed HIA; that is parser preparation, not semantic mutant detection. V8 checks also covered all new SSA definitions, call arities, block parameter limits and repeated mutbuf arguments.

No new remote H job, formal complete SOURCE/ancestor controls, partition, compiler, HIA interpreter, Torch reference, native qualifier or pure replay ran. `semantic_reference_frozen` is false, so formal `verify_inputs`, `verify_source` and `compose` deliberately refuse this inactive contract. The pure `compose_static(parent_bytes, atom_bytes)` entry reconstructs source without executing a product.

## Reproduction and next validation

`parent-reconstruction.json` retains the exact 1467→1475 append bodies and original dispatcher replacement; its base is actual Git blob `9aebe7dbc5b43ce02e5d217c9c279668b977949a`. The eleven added HIA bodies, before/after command, generators, complete parent project, fixed parser source and full inverse are present. `reference_cases.py` deterministically generates 48 inactive small-wheel recipes (43 bounded, two explicit broadcast-error characterizations, one huge-empty stride characterization, and two outside-domain promotion observations). Recipes were generated; no operation results were assumed or measured.

Before formal SOURCE, freeze a separately reviewed reference contract using the original 11+12,567 custody chain. Observe all 17 metadata fields, complete selected bytes, input invariance, output identity/Version and release order. Then compose the new SOURCE controller with the entire unchanged1475 ancestor gates and all original diagnostics. The 36 new variants are prepared for two whole-source admission entries (72 planned refusals), with positive baseline admission first. Current parser acceptance is not that future refusal or numeric result. Cold/native/pure each need their own exact review and actual identity.

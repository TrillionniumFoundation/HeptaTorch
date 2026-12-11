# Exact F32 Softmax source layer (1247 functions)

This independent layer contains the complete 241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6 HIA candidate. The immediate parent is the strictly serialized 1233-function Softmin protocol-v2 source 7c743e8df6d17fcf199548970967e9d0af1bf9a88d0cf5960efb170a9af923d9. The intermediate two-function normalization source c88125ae6cac30c4187c7b1808955651f4483e553cf9329a68debfec0bf93a42 is recovered byte for byte before that parent. The original failed extra-LF source and the earlier numerical/observer failures remain separate immutable evidence.

## Actual numerical change

Four complete functions change: softmax, softmax_group, softmax_forward_group, and native_softmin_protocol_nograd_softmax. Fourteen private helpers implement the observed F32 word, exponent, reduction, and normalization behavior. The complete before/after bodies and every edit are in derivation.json. Global shared addf/subf/mulf/divf/expf bodies remain unchanged. This layer changes shared Softmax mathematical behavior; it does not claim that all numerical bodies are unchanged.

The last-axis test is normalized_axis + 1 == effective_rank, not inner_size == 1. The final-axis vector reduction uses eight lanes and the observed 4/2/1 tree, with the original short-row scalar path. Other axes preserve sequential dimension reduction and distinguish complete eight-column vector blocks from scalar remainder columns. Classification preserves the observed input NaN sign/payload after quieting and uses negative indefinite only for the classified invalid operations.

The fixed PyTorch source commit is d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. Complete SoftMaxKernel.cpp, functional_base.h, and vec256_float.h are retained with official Git blob identities. Read-only disassembly of the exact reference libtorch_cpu.so confirms final-axis normalization operands: full vectors multiply invsum then exp; the partial vector tail multiplies exp then invsum. All evidence and the successful original disassembly-process terminal are bound in official-evidence.json. No general NaN-payload commutativity claim is made.

## Same-source actual models

source-models.json pins each original full report, exact successful H terminal, complete stdout/stderr, executed model/adapter source, and the original fixed inputs. All four model jobs use this same 241f source:

* Five geometries: 205 complete entry frames, 30 whole-Owner legacy equivalences, five whole-Owner mode-1 equivalences, 15 same-edge targeted calls, and 30 audits.
* All 40 Saved-alias cases and all 110 lifecycle cases.
* All 1576 fixed forward fixtures: 1440 complete forward/metadata comparisons and 136 exact dimension refusals with status 2.
* All 36 additional Softmin/Softmax axis fixtures and a real HIA wrong-inner-one-as-last-axis negative control.

These are full HIA entry/Owner interpretation models, not native qualification, OS allocation failure tests, or an exhaustive proof for every floating-point word. The 1576 report is a forward matrix and is not claimed as the full backward matrix. The original 418-failure report and the wrong public Softmax wire observer (911d) are retained; the latter is corrected only from unary selector 20 to the actual public command (21,20,input,dim), with the full old observer inverse.

## Source and compiler gates

The five executable framework files retain complete original files and complete byte inverses in framework-origin/ and framework-derivation.json. The projection CLI is copied from the complete pinned common framework with only its partition name/prefix changed. Actual compiler units are discovered from the original partition, with the original 120-second limit per unit.

The cold builder executes every inherited source control: 861 prior variants + 65 common variants + 58 protocol variants + 46 exact-math variants = 1030 damaged complete sources and 2060 production refusals. The original 111 controls run exactly once. The additional 32 corrupt actual-model receipts are counted separately. The builder checks the exact decomposition before either independent cold build. Original source-control (7200 seconds), projection (1800), each cold-build (1800), and compiler limits remain unchanged.

The formal SOURCE workflow separately runs local 46/92 controls with the 32 actual-terminal refusals, every physical compiler unit, and the complete original800 inverse under 1800/3600/5400-second stage budgets. No cold build or native numerical result is implied by source installation. Root owns the single later cold launch.

The parent wire 140 and 141 support is deliberately bounded. Mode 0 creates no autograd record; mode 1 preserves the original Softmin path. Wire 141 handles only the same canonical backward edge, returns owned references to the actual seed object, and does not run the graph or write public .grad. This is not the full autograd.grad API. Separate wire 142 and Neg-layout development are not included in this frozen candidate.

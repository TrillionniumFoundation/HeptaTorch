# F64 direct-leaf elementary autograd

This isolated native HIA package adds public F64 negation, square, and left-AD multiplication by a right noAD F64 scalar. The parent is the exact corrected lookup2789 aggregate: 9,145,425 bytes, SHA256 `b12572ac9b6c9ba8c9e36247c3343ef99c9a2a11bbd4a00f31c20d8139d7fec9`.

## Actual state

The complete source admission executed successfully on the candidate with 2,805 functions, 9,197,173 bytes and SHA256 `a7a5169c2285ad407f4c327297cb9f859de9e17dcc748fdca02757ff9756b9fd`. It preserves the complete original parent by inverse, passes the unchanged strict native source parser and complete structural checker, binds all 604 current native dependencies and 588 parent dependencies, preserves the original complete u64 command routing, and rejects all five genuinely modified source controls. All 21 physical producer/parent inputs were unchanged before and after admission.

**Native compilation and actual numerical, Saved, gradient and lifetime qualification are pending.** Source admission is not runtime qualification.

## Bounded operation domain

The three public operations are unary `(3,6,input)` (negation), unary `(3,16,input)` (square), and binary `(2,3,left,right)` (multiplication). The AD input must be an owned direct F64 leaf, rank zero through four, with no more than 256 logical elements. Multiplication additionally requires a separate owned rank-zero, one-element F64 noAD right operand. Every operation outside these exact branches uses its entire original function.

Seven existing functions receive complete original-body aliases: `unary`, `binary`, `f64ad_node_valid`, `f64ad_chain_check`, `f64ad_step`, `f64ad_accumulate`, and `tensor_row_release`. Sixteen functions are added, including those seven aliases. No descriptor field or public opcode is added.

Negation has no Saved value. Square retains its input with the original Saved version check. Multiplication retains both actual graph parents and saves the right constant; mutating the left operand does not invalidate that constant derivative, while mutating the saved right constant must refuse backward. The existing leaf-gradient accumulation path is retained. The first retained gradient on one of these new nonleaf nodes uses independent contiguous storage and Version zero; existing bindings delegate to the complete original accumulation implementation.

## Full-source admission

`compose.py` provides `compose(parent_path, expected_parent_sha256=PARENT, repository=None)`, `compose_bytes(parent_bytes, repository=None)`, and `source_paths(repository=None)`. Both composition entry points execute full emission, original-body inverse, the strict native parser, all call/SSA/block/DAG/readonly checks and the five source corruption controls. They return complete source bytes and the full admission report.

`build.py` derives the entire fixed image16 build driver by an exact reversible source transformation. Its compiler/linker, fresh object, partition, ABI and process predicates are preserved. It takes `--parent`, `--output`, `--compiler`, `--linker-image16`, and optional `--repository` and `--timeout`; it does not predict a native ELF identity or unit count.

## Preserved attempts

The earlier draft used the actual 21f225 parent whose one extra top-level newline was later rejected by the strict native parser. The corrected parent removes only that byte; all 2,789 function bodies remain identical. Its full identity correction is recorded.

The first complete v2 source attempt failed because its final negative-control mutation did not change the selected old handler body. The v3 correction changes the control to a real modification of the original argument admission and proves the exact source inverse. All original v2 input text and failure streams remain retained. Neither failure is classified as a passed native attempt.

The complete source evidence is under `evidence/source-v3/`. Native attempts and numerical evidence are added separately without changing these frozen source identities.

# Common3692 direct-gradient rank correction v6

This successor applies the standalone MSE3619 v5 rank correction to the complete common3692 v5 source. It replaces only `gradient_direct`, adding the parent-rank read, rank equality, and conjunction with the existing equal-numel predicate. All other 3,691 complete functions are identical to the previous common source.

The source package contains all 216 original common source files under `basis-core3692/` and all 133 corrected standalone MSE source files under `basis-mse3619-v5/`. Both captured MSEv4 ancestors are required to agree on every original file. No original package, inner proof, public case, reference producer, comparison threshold, resource limit, or optimizer/loss helper is rewritten.

## Full source reproduction

```sh
python3 -I -S -B compose.py --parent /absolute/path/to/saved3595-aggregate.hepta --output /fresh/absolute/output
```

The Saved3595 parent is 11,610,531 bytes with SHA256 `44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15`. The original common composer runs first and reproduces the 11,877,005-byte previous source and its complete 418,244-byte source proof. The full old proof is stored unchanged in `complete_previous_core_source_proof`, identified separately by `previous_core_source_proof_identity`.

The standalone MSEv5 composer then executes against the fully reproduced L1 parent. It reruns the complete MSEv4 chain and all 18 original controls, verifies the full function inverse and all 3,618 other bodies, and runs four new rank controls. Its complete proof is retained as `complete_MSE_v5_source_proof`, with its own serialized identity. The old MSE proof nested in both paths must be identical.

The combined gate checks all 3,691 unchanged bodies, recovers the previous common source byte-for-byte, and executes 17 direct whole-source inverses: all 15 previous ancestors plus previous common3692 and corrected standalone MSE3619. The original full strict parser, call ABI/DAG, SSA ceiling 2,047, block-argument limit 16, and source controls remain. The four added controls reject a missing rank predicate, a rank-bypassing branch, the wrong rank-read call ABI, and a duplicate full function.

The result has 3,692 functions and 11,877,133 bytes. The gate computes the new SHA256. All N-D, NaN, L1, Adagrad, RMSprop, cumsum, metadata, previous fallback, explicit MSE edge, and incoming-route bodies retain their exact prior bytes.

## Qualification boundary

The previous standalone MSE public192 comparison's six signed-zero differences remain historical failures. This package is a source correction and transfers no native or numerical qualification. A fresh full paired build and the unchanged strict public matrices are required for a new image. Mac pure-Python source execution is distinct from the original Linux supervisor, compiler/linker, and native runtime. The old 14-field/Owner qualification and the complete PyTorch rewrite remain open.

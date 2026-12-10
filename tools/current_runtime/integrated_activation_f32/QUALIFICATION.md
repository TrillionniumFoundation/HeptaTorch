# Qualification of the complete 1027 activation image

The complete integrated source is
`43ac7a862950364431fa48dac5147676fdb6288b46a213d805499672dc45b5e4`.
The diagnostic native build produced
`39a4f537c6f803f55ead4d2f22d3208d3f76497b4954e200c0205630d580ee62`.
The new workers bind both identities, two actual cold builds and the complete
source inverse through the original 800-function runtime.

## Fixed numerical matrices

| Worker | Cases | First backwards | Comparison contract |
| --- | ---: | ---: | --- |
| `qualify_softplus.py` | 2,984 | 2,216 | Complete original Softplus matrix and numerical/ownership functions |
| `qualify_silu.py` | 820 | 772 | Complete original SiLU-FMA matrix and numerical/ownership functions |
| `qualify_composition.py` | 450 | 450 | All original 180 exact compositions plus 270 mixed activation graphs |

`derive_main.py` makes eleven exact source/admission/report substitutions for
each component worker and recovers the entire original file byte for byte.
`compare`, `observe`, `check_result` and `execute` stay byte-identical. The
generated worker verifies that derivation again before starting its oracle.
No previous component PASS is transferred to this integrated image.

The composition matrix contains all 64 ordered pairs of eight activation
families and eleven triple chains, each in six geometries: scalar, a 17-element
tail, a middle singleton, transpose, gapped strides and channels-last.
Every stage has independent output storage and unchanged input bytes/version.
The worker checks all stages, the complete root gradient including storage
gaps, the retained view gradient, graph operations and terminal Owner counts.
All 180 inherited cases retain bit-exact output and gradient comparisons. The
270 added graphs use the original component bound of `rtol=2e-6, atol=2e-7`,
with exact zero sign and infinity/NaN classification checks. The physical
reader is derived from the shared local reader with a complete byte inverse;
all original process, reference, frame and Owner checks remain in place.

## Actual evidence and remaining gates

The diagnostic integrated image passed twelve selected composition cases
covering inherited and new graphs, including noncontiguous inputs. The actual
comparison covered 862 F32 words, including 82 exact zero-sign checks; the
largest absolute difference was `2.384185791015625e-7`. This was an exploratory
development run. It does not complete the 450-case gate or strict reference
and independent-readback requirements.

The first original full two-cold attempt passed its twenty source rejection
controls, then its complete-source projection was terminated by SIGKILL after
738.542 seconds. The cause was not established. Its original records remain
failures; the diagnostic build does not substitute for this gate. A fresh full
two-cold attempt and the full numerical matrices are required.

Once the full build pair succeeds, generate specs from its original receipts:

```sh
python3 -I -S -B tools/current_runtime/integrated_activation_f32/make_specs.py \
  --build-pair /absolute/complete-two-cold \
  --oracle-python /absolute/pinned-oracle/bin/python \
  --oracle-lock /absolute/shared-oracle.lock \
  --output /absolute/fresh-integrated-matrices
```

Run each spec through the shared local recorder. Read Softplus and SiLU with
`activation_matrix_execution/read_main_local.py`; read the 450 compositions
with `read_composition.py`. Source hashes, all input rows, case counts and
timing limits are frozen before execution. Resource-heavy oracle workers
share the same lock.

These matrices do not replace the inherited complete runtime suites, F64 view
gate, or component lifecycle/resource gates. The canonical source is not
changed by this package. The fixed whole-PyTorch target and its complete
contract accounting remain unchanged.

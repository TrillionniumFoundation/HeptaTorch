# Ordinary public release regression

`test_release_lifetime.py` is the exact 16,539-byte, 34-case suite used for
both images. SHA-256:
`6209359134dd74e6aae50e94d58b629cefc1b5eb14120968baba6723d2bccaae`.
It checks leaves, one-to-three clone parents, multiple views, release order,
values and alias layout, F64 identity/permutation gradients, repeated backward,
scalar/empty/256-element shapes, F32 and untracked controls, session close,
repeat close and audits. It confirms immediate public-handle invalidation.

```sh
python -I -S -B tests/f64_clone_view_public_release_v1/test_release_lifetime.py \
  --binary RESTORED/native-second-v1/heptatorch \
  --sha256 b8c3ff762d47bb62ea0c4240f0bb5de10b9e1bae6aff9acbbf2fd3b1ad5b6933 \
  --bindings RESTORED/test-inputs/bindings/python \
  --output NEW_TEST_DIRECTORY
```

Use `RESTORED/basis/native-first-v1/heptatorch` and its pinned
`69b2bb5bab65c6b917da22b7e9f61ba7bf9d07be3ef9fd297d5e6aea73cce39b`
digest to reproduce the basis comparison. Expected outcomes are **9/34** on
the basis and **34/34** on the candidate; old failures are ordinary status-9
refusals followed by the client's recorded abort, not native clean-exit passes.

The unchanged prior focused20, flatten46 and shape68 runners and exact six
binding files are preserved in the archive. This test uses independently
specified numerical expectations and does not run Torch. It qualifies only
these finite functionality cases, not source33, original35 or the full goal.

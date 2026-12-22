# Exact public parent chain

The direct parent is [f32_f64_fill_joint_source_r40_v1](../f32_f64_fill_joint_source_r40_v1/README.md). Its entry is [apply.py](../f32_f64_fill_joint_source_r40_v1/apply.py). The independently read parent README is 10539 bytes / SHA-256 `40600fc3704bfe8674085da06248fa2bc638cbf43c0a73d708dbbf0f053829f5`; its entry is 8876 bytes / `8ae4cd00285df10ec779b759d7075ed39db48de5441f12482a3ee648b80ef9e4`.

That parent consumes the 3920-function source reconstructed by [alpha_view_joint_source_r40_v1](../alpha_view_joint_source_r40_v1/README.md). Its 3920 runtime is 12877931 bytes / `90d0cefd2d4ac8651cc8e429c08154662c9f1b20f52393885b79e50e5797e1d1`; its manifest is 8420 bytes / `c9d9279ebd626cbfee13a693cd61aa514db64bf8497b1b36473222b58699e72f`.

After following that published 3920 parent chain, reconstruct the direct parent:

```sh
python3 -I -S -B tools/current_runtime/f32_f64_fill_joint_source_r40_v1/apply.py \
  --basis /absolute/fixed3920/candidate/tools/current_runtime/source \
  --output /absolute/new3935
```

The 3935 entry accepts a **source directory**. This 3941 entry instead accepts the **repository-shaped candidate** emitted by that parent:

```sh
python3 -I -S -B tools/current_runtime/integration3941_source_r40_v1/apply.py \
  --basis /absolute/new3935/candidate \
  --output /absolute/new3941 \
  --inputs-sha256 4fc4ed5ba5af2170ca6dcc980a74553aa51edc3c6afed1e3a39c025e250bae18
```

Every output directory must be absent. These source reconstruction commands neither run Torch nor inherit another candidate's native qualification. The 3941 packet independently records its exact emitted source and the corresponding observed first cold build.

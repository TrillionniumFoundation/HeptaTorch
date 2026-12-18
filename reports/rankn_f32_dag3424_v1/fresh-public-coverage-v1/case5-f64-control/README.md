# Unchanged F64 control on exact3424

The complete unchanged source-model producer reports PASS. The root has independently decoded every complete state, original entry attempt, public frame and tensor/state binding: 76 public frames, 77 actual entry attempts, 39 complete states, 16 tensor observations and 1 original bounded growth retry. The exact execution input is regenerated in full from the frozen six-fixture packet and the original primary input; all original runtime code remains unchanged.

The frozen fixture is exactly original17 case16: two F64 matmuls with shared internal input, two backward rounds, independently held gradients, binding clears and final empty Owner.

This publication preserves the complete actual source trace and completed structural data audit. A separate full semantic review of numerical values, lifetime controls and the entire ordered protocol is pending; it will be published without replacing this raw trace. Native and Torch execution are not inferred from these records, and full PyTorch qualification remains open.

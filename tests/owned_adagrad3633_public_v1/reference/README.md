# Dense Adagrad fixed reference source

This package prepares 48 finite CPU F32/F64 Adagrad traces with eight cycles each. Its structural source gate requires 3450 tensor observations; actual reference observations must independently reach these counts.

The observer calls the fixed official `torch.optim.Adagrad` implementation with `foreach=False`, `fused=False` and `differentiable=False`. The 32 core cases cover both parameter dtypes and the complete product of lr_decay, weight_decay, initial accumulator and maximize choices. Additional cases cover scalar, matrix, 17-element and empty parameters; lr zero; mixed parameter dtypes; two initial groups; a lazily initialized added group; and F32/F64 default scalar dtype changes while existing state retains its dtype.

The constructor creates step and sum eagerly even with absent gradients. An added group stays without state until its first defined gradient. Both paths initialize sum from the constructor defaults initial_accumulator_value; group override values remain observable but do not replace that initializer. Each defined gradient, including a defined zero, follows the fixed single-tensor sequence. An absent gradient skips that parameter update.

`run.py` and `collect.py` preserve the complete original private-Python coordinator, existing strict-oracle.lock, original 1200-second child process gate, all eleven unchanged original predicates in the same actual process, both complete streams, and full before/after custody. Their complete former source files and reversible transformations are retained here. The interpreter is read through the original complete package pins; no guessed interpreter or replacement provenance is used. The actual reference has not run merely because this source gate passes.

`driver.py` is a complete reversible adaptation of the earlier normal public RMSprop reference. Its old standalone main is retained only in the basis source and is not executed. The new driver receives the already proven Torch module after the original eleven predicates. The original fourteen reference tensor fields remain archived. A separate ordinary public native qualification can compare only its twelve exposed fields; is_view and raw storage_hex are reference evidence, not independently verified native fields. This package grants no legacy Owner, arbitrary-memory or complete PyTorch qualification.

The frozen comparison policy requires all finite F32/F64 words and public metadata exactly, including signed zero. No tolerance is added. Existing reference samples and earlier matrices remain unchanged.

Official semantics are fixed to https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/optim/adagrad.py and the corresponding optimizer.py. The inventory commit is recorded separately and is not used as the wheel build identity.

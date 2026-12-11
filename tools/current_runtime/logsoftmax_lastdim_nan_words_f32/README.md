# Last-axis LogSoftmax NaN words

This independent layer has 1,257 functions and changes only softmax_group and softmax_forward_group above the fully recovered 1,255-function mathematical draft ec1122ce. Two private helpers preserve the fixed last-axis NaN maximum and subtraction word behavior. Other axes call the unchanged inherited operations; no shared arithmetic helper is modified.

The complete original 345-case source interpretation passed all raw word comparisons, including the previous 210 NaN-only failures. The original 135 exact cases remain exact. An initial draft passed the row length instead of the dimension to the final subtraction helper; its actual failure and complete inverse remain in the fixed evidence. The corrected source has separately passed the original parser, all 1,257 whole-function SSA checks and call ABI checks. These results do not qualify native execution.

The original observe_native.py, fixture.py and native_driver.hepta are copied byte for byte from the fixed published 345-case record. They exercise direct group, forward without grad, and forward with grad kernels over real descriptor/storage fixtures and the middle row of 3-by-N tensors. Their outer-row, framing, exact words and input-immutability checks are unchanged. The reference and all 51,134,976 original request bytes remain fixed; no Torch reference is regenerated.

A separate fresh native build and the original driver replay must be recorded independently. A full compiled runtime image is build evidence only until its actual runtime gates execute. This layer does not claim whole800 source sealing, full Tensor/Owner or autograd qualification, a two-cold runtime qualification, or universal NaN-payload coverage. Original failures and prior source trees remain immutable.

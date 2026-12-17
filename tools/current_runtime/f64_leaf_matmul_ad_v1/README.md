# F64 leaf matmul autograd increment

This source composer extends the exact 2,806-function parent with HIA implementations of low-rank F64 matmul leaf VJPs, broadcast reduction, saved F64 values, retained gradients and graph lifetime handling. It adds 26 native functions and changes five original bodies, preserving the remaining 2,801 bodies byte for byte with a complete inverse. Python only emits/builds source; the tested arithmetic and graph operations execute in HIA.

The current source is 9,435,844 bytes, SHA256 `1fa8033c0189f666650dc70f06ec7301ae298179f224ac188a1037956244d812`. Two actual cold builds produced 54 units and 169 identical products, ELF SHA256 `eaba15977cd3b6931e4e41ad0428bc967425eaa5536d5abe7be068e133aa8277`.

The 48-case native suite passed exact finite integer forward/VJP observations, three backward calls per case, retained gradients, binding clear, held old gradients, shared operands, early input release, post-free refusal and complete final Owner reclamation. It recorded 3,224 protocol frames and 6,448 complete Owner endpoints. The original failed 48-case suite is retained separately, including the two lifecycle defects corrected in the current source.

Actual fixed-PyTorch48 gradient/metadata collection has been launched; its strict whole-field join and complete physical archive remain open at this checkpoint. No prior runtime qualification transfers to this source. F64 operand graphs beyond original leaves, high-rank F64 matmul autograd and Half/BFloat16 matmul autograd remain open. The complete PyTorch rewrite remains HOLD.

Reproduction uses `build.py --project <pinned-project> --parent <exact-parent2806> --compiler <pinned-compiler> --linker-image16 <pinned-linker> --output <new-directory>`. The eight project inputs and compiler/linker hashes are fixed by `build-dependencies.json`. The native observer is `tests/f64_leaf_matmul_ad48_native_v1/native48.py`; its complete unchanged original protocol, Owner reader and lifetime checker are adjacent. This package does not change the default profile.

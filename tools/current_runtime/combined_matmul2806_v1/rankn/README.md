# Native rank-N F32/F64 matmul source

This exact successor starts from the complete low-rank F64 2781 parent, source 7e705dbbde2821c274bb280577ad750c7591ca08ab553cd59b6b193468550147. It preserves every byte of the seven previous F64 functions and 2779 other existing functions, retaining the two replaced public entry functions as whole declaration-only aliases.

The additional path is forward matmul with at least one rank above four, dtype F32 or F64, and ranks at most 64. It uses original full rank-N descriptor/view validation, original batch-broadcast geometry and storage-bound offset helpers, and separately checks each matrix coordinate multiplication before arithmetic. Vector promotion, unequal batch ranks, batch singleton broadcasting, transposed/offset inputs, zero inner dimension and empty outputs have explicit native routes. The output uses the original owned rank-N descriptor factory and complete public-lifetime machinery. There are no new opcodes or descriptor fields. New high-rank autograd remains unsupported.

The numerical kernel runs native HIA mulf/addf or mul64/add64 in sequential contraction order. No universal equality with every BLAS reduction strategy is claimed. Work remains bounded at 16777216 products and output elements. The low-rank original F32/AD and F64 paths are delegated unchanged.

The full original paired builder is retained with a counted inverse for only parent pins, function counts and labels. It retains all compiler, fixed Image16 linker, original partition parser, exact product census, two cold builds and complete product equality predicates. Source completion, actual cold build and numerical qualification are separate results.

## Explicit v3 production successor

The exact2791 actual52 result remains FAIL (16 pass,36 fail). This source adds one opcode32 result-publication helper and changes precisely its single call site in the whole original command. The original global valid(), publish_tensor(), all seven f64matmul2781 functions, all ten preceding rankN functions, original rankN constructor and physical validators remain unchanged. High-rank output is already published by the original rankN constructor. The new helper rechecks its full descriptor, live row, exact fresh-output zero fields, public count, ready state, dtype, retained flags and public token back-reference; it returns that existing public token. Every other opcode and low-rank result still calls the original publish_tensor. No native or numerical success is transferred to this new2792 source.

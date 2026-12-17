# Exact recovery of the 2812 donor source

The actual source-only process recovered the entire 9,219,023-byte donor with SHA256 `768bf8f6e6c88e9be4d520dd11cd3f6aa0e2d548b41877d1ab216335a6e89a7b`. The complete 2805 and 2812 original composers, dependency checks, structural checks, full-parent inverses, and corruption refusals ran. No native or Torch process ran.

## Exact starting point and scope

The preserved 2788 input was read in full from `/workspace/scratch/d5c0a953b5f8/typed-inplace-integration-v1/donor2788.hepta`: 9,143,371 bytes, SHA256 `c532fc9227d24e823c919991cfc90987540f92f28e16f6f47e42caad3d20024c`.

The 31 source files in `fixed-inputs.json` were read from immutable commit `35c7298f15507b15ea5d8cd1de30c9e94a587b0f`. Twenty-five existing local copies matched their entire fixed identities. Six remaining original 2805 files were restored unchanged from that commit. Every complete file and its physical identity was checked before and after execution.

| Recovered source | Complete bytes | SHA256 |
| --- | ---: | --- |
| 2789 | 9,145,425 | b12572ac9b6c9ba8c9e36247c3343ef99c9a2a11bbd4a00f31c20d8139d7fec9 |
| 2805 | 9,197,173 | a7a5169c2285ad407f4c327297cb9f859de9e17dcc748fdca02757ff9756b9fd |
| 2812 | 9,219,023 | 768bf8f6e6c88e9be4d520dd11cd3f6aa0e2d548b41877d1ab216335a6e89a7b |

For 2789, the unchanged original lookup composer's complete `assemble`, `validate`, and `structural` functions ran on the fixed full 2788 bytes. Its historical eight-ancestor `compose` entry did not run. The report explicitly records that boundary. The 2805 and 2812 complete original `compose_bytes` entries then ran, including the latter's repeated full original 2805 admission. Their full source reports are preserved under `evidence/`.

The source-only process finished in 32.29296987999987 seconds with exit code 0, empty stderr, and observed peak RSS 191,820 KiB. Its explicit transport/source profile capped address space at 512 MiB, output at 128 MiB, CPU at 240 seconds and total source execution at 300 seconds, with 512 MiB disk and memory floors. No existing numerical resource profile was changed.

## Original local files

The actual process root was `/tmp/HeptaTorch-donor2812-byte-recovery-v1`. The recovered donor is `source2812/aggregate.hepta` beneath that root. The script is preserved exactly as executed; its inputs and actual absolute paths are recorded in the plan and complete report. The full 9 MB aggregate is not duplicated in this Git evidence directory. It is reproduced by the retained script and fixed source inputs, and its entire identity is independently fixed by the original 2812 source lock.

Two historical H input archives were inspected while locating the donor. They contain the 2914 source, not a full 2812 source, and were not used as the donor. The first historical v1 manifest parse encountered a literal trailing backslash-n; that failed read is retained. A separate publication-census command had a Python syntax error before reading files; that original tool result is also retained. Neither changed any original input or the successful source process.

This result establishes exact source recovery and the stated source predicates only. It grants no new cold-build, native, numerical, runtime-wide, or historical eight-ancestor qualification, and changes no default profile.

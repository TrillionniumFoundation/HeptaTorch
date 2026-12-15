# Complete original76 qualification with the existing grad_fn adapter

All four original suites pass on the exact same common2019 HIA source
`0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6` and native ELF
`babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c`.
The complete original aggregate qualifier and full retained raw reader pass.

| Original suite | Cases | Frames | Assertions |
| --- | ---: | ---: | ---: |
| View26 | 26 | 48,103 | 259,879 |
| Scalar32 | 32 | 6,912 | 47,808 |
| Direct view14 | 14 | 15,135 | 96,461 |
| Input boundaries4 | 4 | 12,353 | 77,432 |
| Total | 76 | 82,503 | 481,580 |

The completed run includes 66,165 exact word comparisons, 987 original
reference events, 3,067 frame refusals and four partial backward responses.
The original live predicates compare 11,295,104 RNG bytes and 2,143,906,608
cumulative rollback bytes. Full readback consumes 2,589 retained Owner blobs,
1,779,888,720 decompressed bytes, 5,193 ordered Owner records and all
337 retained input copies.

## The observer correction and preserved first failure

The first actual run passed 61 cases and failed 15. Its source, original
reports, actual process authority and complete raw archive remain intact.
The failure was traced to an omitted adapter already present in the
repository.

The existing opcode13 protocol distinguishes ordinary metadata mode0 from
explicit grad_fn getter mode1. A recorded grad_fn access must request mode1
to execute the existing view-history refresh and edge rebinding. Ordinary
metadata remains mode0.

The unchanged existing adapter
`tools/current_runtime/integrated_activation1177_gradfn_mode/observer_adapter.py`
(SHA256 `de17ccab84ee8367f9e0936b874c87da3ac02a9e3140d5bf0c066aa462331432`)
changes precisely five source call sites inside the original snapshot
observers to request the explicit getter. The complete five-reader inverse
checks all source bytes and corresponding support-reader hashes.
Original cases, order, references, expected values, numerical comparisons,
identity comparisons and metadata-only calls are unchanged. The native
HIA source and ELF are unchanged.

All complete derived and original reader files, their manifests and actual
executed argv are checked again by the strict reader. The independently
reviewed actual2019 getter bodies are retained in the archive.

## Actual execution

H job `1a278fd928e-10ced-1ce41` authoritatively exited 0 with complete
durable output, finalized terminal publication and no timeout. Its quiet H
stdout and stderr have complete zero-byte EOFs. The native wrapper, strict
reader and outer supervisor all exited 0 with complete EOFs, empty stderr
and no forced cleanup. All six saved supervised output streams were
independently read and matched against their persisted hashes and byte counts.
All 365 staged source files remained unchanged.

Native execution took 632.161 seconds; full strict readback took
293.826 seconds; the outer operation took 926.660 seconds.

## Complete original evidence

Archive job `1a279103cb3-10ced-1cf09` exited 0 with 2,085 bytes of
complete stdout, empty stderr and durable terminal authority.
The packet retains 3,766 original files / 311,036,132 bytes plus its
manifest. All 3,767 tar members were read back with exact names, modes,
complete contents and hashes, and the input inventory remained unchanged.

`complete.tar.xz`: 27,733,416 bytes, SHA256
`cd6439ad2351bd6d21c51095ac08cdfcf312ea2e620ca2908719830da3803bf3`.

It contains every actual run and staged source file, original and adapted
observers, frozen references and probes, raw frames, compressed Owner blobs,
all process receipts and streams, source review, and the prior failure's
terminal receipts. The separate complete first-failure archive remains bound
by SHA256 `c353c45a566218a7679046fd33b4094590fdb6a72804bd2d63cf332d03f10546`;
its bytes are not duplicated in this packet. External 117-artifact build
binaries are bound through their exact actual admission rather than duplicated.

The corrected complete raw packet is published in [evidence/common2019-original76-gradfn-complete](../../evidence/common2019-original76-gradfn-complete) at the original prepared commit `50c647cf28144cb90dbbed4fb90eef1dc0524f5b`. Its [publication authority](../common2019-original76-gradfn-publication/README.md) retains the first transport failure and the successful recovery of that same commit, with all ten Git processes and all twenty complete streams. The [complete first native failure packet](../../evidence/common2019-original76-first-failure-complete) remains separately published at `72df4c187842bc58cf8c12aadf2cca90d1c68b4c`. Root independently checked publisher reports, terminal authority and remote blob identities; it did not perform a second complete remote archive download.

## Scope

The original live numerical and structural Owner predicates execute unchanged.
The additional reader checks all complete frames and every retained Owner byte;
it does not claim independent semantic replay of every internal Owner transition.
The actual run uses the original frozen references. It does not claim a fresh
Torch reference execution.

Corrected independent CI run
[49505800914](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49505800914)
remains unqualified. The complete 35-group / 16,365-case corpus and separate
F64-view gate remain open on this image; newer images require their own runs.
The canonical runtime is unchanged. Complete contract closure remains
0 / 2,590 native declarations, 0 / 688 derivative contracts and
0 / 17 complete subsystems.

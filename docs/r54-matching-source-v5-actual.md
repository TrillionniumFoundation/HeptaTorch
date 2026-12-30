# Matching SOURCE v5: complete actual execution

The matching client endpoint is 199,341 bytes, SHA256 `71dff499c6218fca7ae4c9e7afa3d1e4481c8249e270894fef8ab9791d30686d`. The actual complete SOURCE job `1a2c731b52c-49c7-22e11` passed with exit 0, no timeout, durable terminal status, and complete stdout and stderr. Its inner execution took 57.78789548802888 seconds. The final status is `PASS_ACTUAL_CURRENT_C8FD_COMPLETE_SOURCE_AND_ORIGINAL_POPULATIONS`, with admission `PASS_ORIGINAL64_14_CURRENT4470_CLIENT_OWNER_ADJOINT_ALL_QUERY`.

## Repair and retained computation

The preceding v4 attempt rejected the whole frozen matching revision contract because a shared helper still named the v3 revision digest. The v5 repair replaces that one 64-character digest in the shared helper with the complete current revision digest. The helper's functions and its three original consumers remain byte-identical apart from that fixed identity. All 116 current control-row identities and all 238 function relations are verified. The previous explicit Graph Core request adapter remains part of this endpoint.

The Query materialization, SOURCE preload, SOURCE installation, and complete SOURCE execution were four separate real jobs. Their complete original launch arguments, START/STATUS/STREAMS responses, reports, and bounded file-read responses are included. Query job `1a2c712a27a-49c7-22916`, preload job `1a2c71a63b1-49c7-22ab1`, and installation job `1a2c730c178-49c7-22dde` each passed before the complete SOURCE job started.

The installation preserved 605 fixed inputs totaling 92,140,702 bytes. Its actual report records 1,218 reads: eight preload reads plus before/after whole reads of all 605 inputs. Root independently checked every length and digest, all five POSIX version fields, the full read order, all 27 outputs, and all 16 Python ASTs. The installation's 21 complete inverse relations preserve the original computational programs. Its report is 1,297,537 bytes with SHA256 `458aa17855c4b90e9e823e86dea8d14171c08cb714ba19f020c0e3692e4c2f93`. All twenty original fixed-version report pages and before/after file information are included under `install_actual/`.

The original installation CPU/alarm/outer/memory bounds remain 15 seconds / 30 seconds / 35 seconds / 256 MiB. The complete SOURCE inner/outer bounds remain 180 seconds / 420 seconds, with 2 GiB memory and Nice 19. The installer retains all 28 original functions unchanged; its explicit derivation adds validation for the new materialization identities. Fifty-seven local negative controls passed, including all 36 previous controls and 21 new controls. The first local missing-child raw-fixture mismatch and its exact repair remain in the preparation artifacts.

## Actual SOURCE results

The complete original semantic Core and all original model populations were actually reexecuted. The final 10,188-byte report has SHA256 `61614769bfd11ffa67f9ee208f243e88a768f473492190c1961fe397cdc3c540`. The actual receipt is 4,284 bytes with SHA256 `b1e46a265e99087a363eed37060a4bb79547cfa2534396e231db1746f46244ad`.

The nested SOURCE report (28,350 bytes, `dd2bc3747e707812bd255086914050b9069caf78a0bf6550789322f5317dc007`) and handoff (18,136 bytes, `4c144867559298813e0b22ddf66e50223bb1b0c9a90db72ab7ff6d6560ed5b39`) are included. They bind the actual complete Core output (22,070 bytes, `a75ce2f5fd7de7082d6362aefa21f739d26e33515797e02309ba7cb9012b7d09`) and Query output (125,053 bytes, `4fcdae23f8b1c7b0493bba84b6076c24f55f3a4ebd508a07ee50077b4603be51`). Archival of the full nested model payloads is tracked separately; this commit does not claim that every large nested output is present in this directory.

## Included files and remaining endpoint work

All files are under `tools/current_runtime/r54_matching_source_v5/`: twelve Query preparation files, twenty-four preload files, twenty-five installation files, the complete twenty-seven-file installation report archive, and the original root execution/readback records. The archive preserves raw integer tokens instead of round-tripping filesystem timestamps through JavaScript numbers. A display-name mismatch in the independent local archive checker was corrected by a complete recorded inverse; production code and acceptance predicates were unchanged.

This actual PASS belongs to the matching 199,341-byte client. The separately composed 199,374-byte matching-plus-copy client and the newer physical copy/phase64 endpoint still require their own full combined SOURCE execution. Native numerical/resource qualification and full PyTorch replacement remain distinct open requirements. No elapsed forty-hour or global rewrite completion claim follows from this result.

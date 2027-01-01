# Install the 88f4da16 HIA runtime

This self-contained Linux x86-64 release contains the complete **113-file HIA source package**, the tested **14-file Python client**, the exact **16,769,024-byte native executable**, and the repository's license and notice. Installation uses the Python standard library and the checked-in transport parts. It needs no historical Actions artifact or network request.

From the repository root, use new output directories:

```sh
python3 -I -S -B runtime/current88f4_release_v1/INSTALL.py --output "$PWD/.heptatorch-88f4"
python3 -I -S -B runtime/current88f4_release_v1/ENTRY.py --package "$PWD/.heptatorch-88f4/package" check
python3 -I -S -B tools/current_runtime/current88f4_release_v1/CHECK_INSTALL.py --installed "$PWD/.heptatorch-88f4" --entry "$PWD/runtime/current88f4_release_v1/ENTRY.py" --output "$PWD/.heptatorch-88f4-smoke"
```

The installer checks all 47 transport parts, the whole archive, all 130 member bodies, permissions, CRC values and compression EOF before creating the destination. It refuses existing output paths. The installed files occupy **50,679,842 payload bytes**, plus two installation records. The frozen source package's original clients remain part of that package; applications use the tested client in the separate `client/` directory.

The source command runs the original complete source reader. The smoke command reads all installed inputs, records the full source result, and executes one real F32 and one real BF16 rank-5 SGD update through the installed native image. Its complete request/response frames, original stdout/stderr and final report go into the new smoke directory. The installed image SHA256 is `f221ad192bc40b4372f731dad5306c2da67ff8ae4a36e8b14a7226d83dc87665`.

## Actual recorded installation

The release was built in **4.805993 CPU /4.905073 wall seconds** and actually installed in **2.138755 CPU /2.152236 wall seconds**. The separate installed smoke completed in **2.876961 child CPU /2.909267 wall seconds**, with both native processes reaped and all 64 request/response frame pairs complete. Parameter and momentum bytes matched the fixed expected values exactly. The whole source check and all 130 installed payload checks passed.

[The root review](../../reports/checkpoint199-root-review/ROOT_REVIEW.json) links the complete original records. [ORIGINAL_FILES.json](../../reports/current88f4-release-install-v1/ORIGINAL_FILES.json) retains every byte of all 27 original process, smoke and installation records in individually pinned base64 members. Each member's complete bytes can be recovered with Python's `base64.b64decode(member["base64"], validate=True)`. The separate earlier source CLI response was truncated by the executor; that available response is preserved as such. The later installed smoke retains its own complete source result.

## Acceptance scope

The exact image's original cold build, complete 64-object machine reader and finite F32/F64/Half/BF16 public cohorts are recorded in checkpoints 196–198. The new formal runner path is under integration. Full PyTorch acceptance remains open: **0/2,590 default schemas, 0/688 derivatives and 0/17 complete subsystems** are fully qualified. These counters measure the complete target contracts, not the number of implemented functions or passing finite cases.

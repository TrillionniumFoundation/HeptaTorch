# Complete combined216 build checkpoint

This checkpoint preserves both final source-cold builds and both earlier failed outer build attempts. The two final builds have authoritative exit 0, complete stdout/stderr and the same HIA source and native ELF. Each complete build declares all 37 units and 117 artifacts. The original 36-unit outer assertion failures remain failed; they are not retroactively qualified.

The archive contains 721 complete files (252,790,102 uncompressed bytes). Every source file was hashed before and after packing, and every archive member was read back and compared in full. The 1,799,588-byte archive SHA256 is `fcb883df4dbe8463f419a0d15e167c5dc158211605b9433742d096e36860cd8b`; the complete Git blob SHA1 was independently computed on the execution host and matched after upload: `57260299aaf36f3ec3636830eaa5b06826f0a358`.

Source and frozen profiles: `126eec811c1bd44dfda083722333d72d56f3fbda`.

HIA source: `0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6`.

ELF: `babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c`.

At checkpoint creation, the complete final cold-pair and five original24 entry matrices were still running. This checkpoint claims no native numerical qualification, no automatic backward and no complete PyTorch rewrite. Later qualification belongs in separate actual reports, preserving this historical checkpoint.

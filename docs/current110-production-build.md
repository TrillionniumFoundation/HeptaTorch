# Current110 production entry and independent cold build

The current110 entry connects the complete compact8 HIA source profile to ordinary production paths and a supervised CI build. The profile binds 110 source files and 32,967,803 bytes. Its source-origin index has SHA-256 b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c. The aggregate contains 4,470 functions, 44,441 blocks and 210,404 instructions across 64 compilation units.

## Source integration

The initial integration commit contains the profile, builder, inspector, full recovery plan and four already available ordinary source members. The materializer restores the remaining members from the committed R54 archive. It verifies every original file, executes all 58 exact forward and reverse edits, and checks every final identity. Thirteen files change relative to that archive; 97 remain byte-identical. Existing files must match before missing files are created.

~~~sh
python3 -I -S -B tools/current_runtime/materialize_current110.py \
  --output /absolute/fresh/current110-source --install-missing
make current110-source
make test-current110-entry
~~~

The optional native target uses the explicitly supplied, fixed compiler and linker. The original Makefile remains a complete byte-identical prefix.

## Complete build execution

The toolchain directory supplies the original six build/source files and fixed bootstrap capsule. Original admission checks all 12 capsule members. Four fresh native processes reproduce the previous linker and build the current page-rounded-stack linker. The retained compiler is 729,088 bytes with SHA-256 b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f. The resulting linker must be 450,560 bytes with SHA-256 9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322.

CI runs full restoration, syntax checks, 15 entry regression tests, both whole supervisor inverses and 13 audit refusal controls. Independent systemd services then check the source, rebuild the toolchain and compile all 64 objects plus one native link.

Each build service has a 4-GiB aggregate memory cap and 600-second runtime limit. Toolchain Nice is 19; native-build Nice is 0. The driver reads actual service properties, cgroup memory and CPU ancestry. The service adds no CPU quota. All original 14 compiler/linker limits, 120-second tool deadlines and the 16-MiB image cap remain in force.

The supervisor checks all 70 builder inputs, all 110 canonical source files, all 65 actual tool records, complete object bytes, the original HIACGS01 request and final native bytes. The original HIA model independently checks the full 4,096-byte startup header and stack/guard configuration.

The driver compares checkout controls with exact commit blobs. It requires no child cgroups and only its own PID in the service cgroup before reporting stream EOF. Artifacts retain all source, object, tool, stream and report files, including failures. Job logs additionally carry complete hashed gzip report bytes.

A separate source-publication step uses only this repository's Git blob API. It verifies all 110 files and fully reads every new or existing blob back. Its token is confined to that step. Root performs the subsequent main-branch commit with an expected-head lease.

## Acceptance state

New Python checks and CI native execution are pending at publication. The previously observed local four-process run is separate; the disconnected H cold-start request remains unknown.

PROFILE.json.expected_native_sha256 remains null until an actual new image is read back. Machine replay, public API, numerical, ownership and the remaining project acceptance contracts follow the cold build. Runtime qualification and whole-PyTorch completion remain false.

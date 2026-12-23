# Private probe serialization capacity

Status: complete source preparation; actual CPython/native qualification is pending.

## Evidence and scope

The complete original setup/session.json receipts from both cold sides of run 51152276160 contain the same frozen Owner length, 699,024 bytes, and the same successful Owner before gradient-handle publication, 1,223,312 bytes with SHA-256 e472fe531c5f2142f821842cd4be4edbc462c0c076b564bdf092ca22cf8eb5cc. The recovered complete diagnostic is Git blob de0e1aabb3839b4d7c259b133106f0605cbe334a, 83,749 bytes, SHA-256 180b694e7239a6b2ea2c2a02268b805793fd114689d802e2fff26ec6e2920cdf.

The private probe serializes a 24-byte envelope, all 64 response-capacity bytes, and the entire returned Owner. The actual successful Owner therefore requires 1,223,400 output bytes. The original launcher provides 1,048,576 bytes, a shortfall of 174,824 bytes. The original 699,152-byte input fits its separate native input limit. Both original initial private processes exited with SIGILL before protocol decode. Their precise failing instruction has not been observed; this preparation proves the output-capacity defect without claiming an instruction-level diagnosis or replaying either recovered executable.

The pinned HIA support/compiler source has no buffer.resize opcode. The probe receives o:mutbuf as a borrowed pointer/length pair. A locally allocated Owner cannot rebind the launcher's retained output pointer. The correction is a separate constructor parameter for the private serialization output.

| Quantity | Original | Private capacity variant |
| --- | ---: | ---: |
| Native input bytes | 1,048,576 | 1,048,576 |
| Serialization output bytes | 1,048,576 | 16,777,304 |
| Inner protocol response capacity | 64 | 64 |
| Maximum whole Owner bytes | 16,777,216 | 16,777,216 |
| Workspace bytes | 1,048,576 | 1,048,576 |
| Guarded stack bytes | 8,388,608 | 8,388,608 |
| High RLIMIT_AS bytes | 536,870,912 | 536,870,912 |
| Private allocation processes / per-process seconds / total seconds | 48 / 120 / 600 | 48 / 120 / 600 |

The private I/O mapping becomes 18,878,552 bytes. The 674-byte constructor and its entry-call relocation at offset 478 keep their lengths. Five literal constants in HIA function f6 change; all other 43 functions remain byte identical. The complete literal edits and full source inverse are in hosted-source-replay.json. No executable is patched, no production linker contract changes, and no tested Owner growth is reduced to fit the old output buffer.

The original driver's 32 MiB input admission also exceeds the native launcher's 1 MiB input capacity. This is a separate issue; the actual 699,152-byte original request is below that native limit. This correction keeps the original native input capacity, including a fresh negative control at 1 MiB + 1.

## Files and admission

prepare_private_probe.py derives the explicit constructor from the complete pinned startup.py and native-filter template sources. It reproduces the original constructor, verifies the five-literal forward/inverse, and compares the entire private HIA source to its independently published pin. It performs no native execution.

build_private_probe.py compiles the private HIA runtime with the unchanged compiler and links it using the freshly built original bootstrap bridge. Before its first native child, it compiles every Python file in this private package, all three original follow-up Python programs, and every generated Python authoring file in the preparation directory. It records complete source identities and requires zero preceding native children. The enclosing workflow must additionally compile all other Python files it generates before the first native operation in that workflow.

The native capacity controls are freshly compiled HIA programs using owned buffers and the same buffer.copy_range serialization operation. They compare every output byte at the old exact output boundary, one byte beyond that boundary, and the maximum declared 16 MiB Owner. Fresh generic-constructor programs provide the old boundary success and expected one-byte-overrun SIGILL control. These synthetic serialization controls do not grant project numerical or allocation3 qualification.

With --project-build, the builder relinks the freshly built original 63 candidate objects plus the unchanged joint Owner-probe object into a separate entry-probe. It verifies the complete ELF body after the constructor is byte identical and leaves the original build directory untouched. It does not execute the project entry probe.

admit_private_probe.py independently rereads the complete constructor sources, source admission, all 17 native preparation/control processes and streams, and the original object population. It checks the complete new ELF body and exact original entry target. The optional --private-probe-build argument wires this admission into both the allocation parent and child. Their original numerical expectations, whole-Owner equality, classification, bounded search, independent raw triple reparse, and 600-second outer supervisor are unchanged. Without this explicit argument, the prior behavior remains available.

The original main27 fixture, its native build, production Owners, and generic runtime toolchain remain unchanged. The current original follow-up roster is a historical source snapshot; this directory's roster is the complete publication set for the separate capacity correction.

## CI order

Stage the complete pinned source files and the normal fixed upstream inputs. First run actual CPython compile on every static/generated Python source. Run prepare_private_probe.py with Python 3.12 -I -S -B and these arguments:

- --startup: the pinned fixed startup.py (SHA-256 89e57b1da4b00e239a456595d88d7bd9a83cfad22ff4d2584a5ea584f3cb460a).
- --native-filter: fixed/upstream/tools/generate_hia_native_filter.py (SHA-256 28ab8964f5ff1531cdf035abdc1eae1466b7297a563931f2925b602ca0aec480).
- --reference-runtime: this directory's reference-runtime-linker.hepta.
- --expected-private-runtime: this directory's private-runtime-linker.hepta.
- --output: a fresh preparation directory.

Compile every newly generated Python source before any native process. Produce the unchanged fresh generic runtime and original project build. Run build_private_probe.py with Python 3.12 -I -S -B, passing --prepared, --compiler, --runtime-linker, --runtime-tool-report, --bootstrap-linker (the fresh runtime build's processes/04-link-bootstrap/tool), --project-build (the unchanged fresh original project build), and --output (a separate fresh private build directory).

Run the unchanged run_source_controls.py against allocation-input.json SHA-256 963c567bcfd95facd288eca40b36fdd4258f0d754da207927aba99de3079f06c. Then run gate_allocation.py for each cold side with that same input digest, the original --build, the source-controls report, and --private-probe-build pointing to the separate private build directory. The complete original high57 / same-low98 / low57 triples and exact Owner bytes remain mandatory. Root owns workflow publication and actual-run evidence capture.

## Claims still pending

This package records hosted JavaScript source construction and whole-body Git verification only. Actual CPython compilation/constructor replay, fresh native boundary results, and both unchanged allocation reruns must be captured before qualification. No Torch result, full rewrite completion, allocation3 success, or original instruction-level fault observation is claimed here.

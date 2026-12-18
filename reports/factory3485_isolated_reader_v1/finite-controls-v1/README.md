# Isolated complete 3485 cold reader

This adapter executes the caller-fixed complete cold binding in a separate Python process. The original source producer installs permanent audit hooks; they remain in the reader child. A caller can run its next authorized workload after the reader exits without weakening or removing those hooks.

The four source inputs are fixed by `inputs.json` (SHA256 `2605431eb0923bd0c6ac2a0ab8e1658b49e751ece6587417ebe054d72f6e433d`). `basis-stage.py` and `basis-custody.py` are whole unchanged originals. The stage preserves the 1,200-second deadline, 15-second bounded cleanup, 4 GiB address-space limit, one CPU, explicit creation umask 022, original request, terminal and complete stdout/stderr.

The caller must explicitly fix the current cold consumer lock, source and build report hashes, full source identity, actual native image identity, expected profile and binding status. The adapter reads every selected consumer input, the entire actual build report and image before and after the child. The complete binding JSON is retained without reduction. The adapter only accepts 3,485 functions, 30 units, 31 compile/link processes, all 77 source files and all 33 original direct roles. It does not claim a numerical result or historical physical qualification.

## Interface

Run `reader.py` with Python `-I -S -B`. Required paths are `--consumer`, `--build`, `--binary`, `--source-package` and fresh `--output`. Required pins are `--expected-reader-lock-sha256`, `--expected-consumer-lock-sha256`, `--expected-build-report-sha256`, `--expected-source-report-sha256`, `--expected-successor-report-sha256`, `--expected-source-sha256`, `--expected-source-bytes`, `--expected-native-sha256`, `--expected-native-bytes`, `--expected-profile` and `--expected-binding-status`.

The source and native pins must describe the actual candidate. The 97bb source, the subsequent FE source and the final parameter-domain successor have distinct identities. No final successor source, cold or native run is asserted by this adapter publication.

`source_paths()` returns all four adapter files. A numerical runner must also fix the complete selected cold consumer and its expected arguments in its own source admission. The full binding stays in a dedicated child; callers must not subsequently invoke `binding.bind` or source `verify` inside the process that will launch their numerical workload.

## Executed finite controls

`controls-v1/report.json` records 7 positive controls and 21 rejection controls, with two actual ordinary Python children. The first child installs a permanent source-only audit hook and rejects an attempted inner child before creation. The parent then starts a second ordinary Python child successfully. Both original complete process receipts, original output streams, and source identities are preserved.

The remaining controls validate explicitly synthetic result objects, strict integer and Boolean fields, complete expected command arguments, whole identities and refusal of qualification transfer. The controls did not execute HIA, Torch, a compiler, a complete source replay or an actual cold binding. A later actual full reader run must produce its own evidence.


# Generator ABI linkers with a 16 MiB application image

This package cold-builds the two original HIA Generator ABI probe linkers with
32 MiB input and a 16 MiB application image limit. The exact2350 executable is
8,925,184 bytes, which exceeds the original 8 MiB application limit. The
application startup, ABI signatures, workspace layout and relocation bitmap
remain unchanged.

For each complete44-function linker, the source derivation changes four
capacity instructions in two functions. The other42 function bodies are
byte-identical. The original runtime and session tools are also freshly
reproduced as part of each build. The Python programs perform source derivation,
native-tool invocation and raw verification; the compiled linkers execute HIA.

## Actual result

Two distinct cold builds completed20 native compiler/linker processes.
The complete pair reader verified423 input files, all108 original artifact
files and53 byte-identical non-report artifact pairs. It checks full source
inverses, distinct artifact inodes, both complete streams, actual exit status,
ELF headers, producer identities and unchanged inputs. The input count is
422 original files plus one new whole producer wrapper.

The complete491,704-byte pair report is committed at
[reports/generator_abi_image16_v1/native-pair.json](../../../reports/generator_abi_image16_v1/native-pair.json).
Its SHA256 is
2dd379ede637127b245786bc1de9a9ccbf57963c7be751e73791ca21f310f69d.
The sibling execution record preserves the actual supervisor observations.
The first attempted second-build launch had an unknown outcome; its original
identity was durably fenced before a separate fresh build was started. It is
not counted as a successful native build.

These results qualify the tool construction and complete artifact readback.
The original59 ABI cases and complete Generator131 application suite must run
on the new application objects before their own qualification can be recorded.

## Reproduction

Use the pinned Hepta source and original stack inputs required by
generator_abi_linkers32_v1. Create two distinct output directories:

~~~bash
python3.12 -I -S -B tools/current_runtime/generator_abi_image16_v1/build.py \
  --upstream "$upstream" --stack-build "$stack" --support-root "$support" \
  --output "$first"

python3.12 -I -S -B tools/current_runtime/generator_abi_image16_v1/build.py \
  --upstream "$upstream" --stack-build "$stack" --support-root "$support" \
  --output "$second"

python3.12 -I -S -B tools/current_runtime/generator_abi_image16_v1/pair.py \
  --first "$first" --second "$second" \
  --producer tools/current_runtime/generator_abi_image16_v1/build.py \
  --upstream "$upstream" --stack "$stack" --support "$support" \
  --output "$pair_report"
~~~

The pair reader retains the whole original reader and a counted, reversible
adaptation in pair-edits.json. Every original process, file, ELF and stream
helper remains unchanged. Capacity and producer identities are explicit in
native-lock.json. The full raw cold-build trees remain retained with their
recorded source inputs on the execution host.

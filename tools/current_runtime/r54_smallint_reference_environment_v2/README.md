# Explicit read-only subprocess stdin repair: actual v2 result

The v2 controller changes only the declared child stdin boundary to a context-managed read-only /dev/null handle and a fresh output destination. Root independently reconstructed all five cumulative source edits, checked that the original three are retained and verified that the mutation audit and all other functions are unchanged. A real local regression reproduces the v1 refusal before any child, executes both corrected child roles with EOF/zero exit/empty stderr, and still rejects writes outside the fresh root.

Actual job `1a2c639d8b3-49c7-1fdc6` passed that boundary and launched pip. It failed after 71.76036603294779 seconds when pip rejected the copied uv managed environment under PEP 668. The actual pip process exited 1 after 0.5350560690276325 seconds with empty stdout and 434 bytes of stderr; all complete original records are retained here.

The next fresh version must name its isolated installation prefix explicitly and retain the original managed source prefix. No original source file, environment marker, numerical population, wheel hash or mode check is weakened. Reference and native numerical qualification remain pending.

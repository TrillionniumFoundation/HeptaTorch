#!/usr/bin/env python3
"""Original full reference process capture with installation input arguments."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_logical_not_v2/collect_reference.py"
ORIGINAL_SHA256 = "65b7936231464bc1027aeebba36e51db9421fc69c2bade53a21a8aaf3380435e"
EDITS = (
    ('    parser.add_argument("--output", type=Path, required=True)\n',
     '    parser.add_argument("--output", type=Path, required=True)\n'
     '    parser.add_argument("--wheel", type=Path)\n'
     '    parser.add_argument("--pip-install", type=Path)\n'),
    ('    argv = [str(args.python.absolute()), "-I", "-B", str(source), "--output", str(output)]\n',
     '    argv = [str(args.python.absolute()), "-I", "-B", str(source), "--output", str(output)]\n'
     '    if args.wheel is not None:\n'
     '        argv += ["--wheel", str(args.wheel.absolute())]\n'
     '    if args.pip_install is not None:\n'
     '        argv += ["--pip-install", str(args.pip_install.absolute())]\n'),
)
raw = ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
    raise ValueError("complete original process and EOF capture")
source = raw.decode()
for before, after in EDITS:
    if source.count(before) != 1 or after in source:
        raise ValueError("only installation CLI inputs change")
    source = source.replace(before, after)
inverse = source
for before, after in reversed(EDITS):
    if inverse.count(after) != 1:
        raise ValueError("complete process capture inverse site")
    inverse = inverse.replace(after, before)
if inverse.encode() != raw:
    raise ValueError("entire original process capture restored")
scope = dict(__name__="typed_classify_reference_process", __file__=str(Path(__file__).resolve()))
exec(compile(source, str(HERE / "derived-reference-capture.py"), "exec"), scope)
DERIVATION = dict(original_sha256=ORIGINAL_SHA256,
                  derived_sha256=hashlib.sha256(source.encode()).hexdigest(),
                  complete_original_inverse=True, process_stream_status_and_EOF_predicates_unchanged=True,
                  edits=[dict(before=a, after=b, occurrences=1) for a, b in EDITS])
main = scope["main"]
if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Run all frozen public-write protocol probes on the exact combined native image."""
import ast
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/triangle_write_public_v1/probe.py"
ORIGINAL_SHA = "102ac9fd444d8ead1aa6185941e3466f6adc085926f0ceb7bb9f84869dfe183d"
READER = ROOT / "tools/current_runtime/triangle_write_with_views_v1/recheck.py"
READER_SHA = "cbbf0104cfa9f2474470d5b14d65e82d5c0fb3b382fe89c5ff5d3aa86708b905"

EDITS = (
    ('ELF = "0b48430055a63780ecadce8044844615ce7b2c7cad200f950c1c761e203826aa"',
     'ELF = ""'),
    ('SOURCE = "86a3f784a62bce204292550267720ae9ab2077222bc7ee89ec3398ad13c6a6f3"',
     'SOURCE = ""'),
    ('    args = parser.parse_args()\n',
     '    parser.add_argument("--source-sha256", required=True)\n'
     '    parser.add_argument("--native-sha256", required=True)\n'
     '    args = parser.parse_args()\n'
     '    global ELF, SOURCE\n'
     '    ELF, SOURCE = args.native_sha256, args.source_sha256\n'
     '    need(all(len(value) == 64 and all(c in "0123456789abcdef" for c in value)\n'
     '             for value in (ELF, SOURCE)), "explicit complete new source and native identities")\n'),
    ('    inputs = {str(Path(__file__).resolve()): identity(__file__)}\n',
     '    inputs = {str(Path(__file__).resolve()): identity(__file__)}\n'
     '    inputs[str(PUBLIC_ORIGINAL)] = identity(PUBLIC_ORIGINAL)\n'
     '    inputs[str(PUBLIC_READER)] = identity(PUBLIC_READER)\n'
     '    need(inputs[str(PUBLIC_ORIGINAL)]["sha256"] == PUBLIC_ORIGINAL_SHA\n'
     '         and inputs[str(PUBLIC_READER)]["sha256"] == PUBLIC_READER_SHA,\n'
     '         "whole frozen public probe and complete combined-image reader")\n'),
    ('tools/current_runtime/rankn_triangle_write_v1/recheck.py',
     'tools/current_runtime/triangle_write_with_views_v1/recheck.py'),
    ('               "--build-report", str(build_path), "--output", str(output / "build-read.json")]\n',
     '               "--build-report", str(build_path), "--source-sha256", SOURCE,\n'
     '               "--native-sha256", ELF, "--output", str(output / "build-read.json")]\n'),
    ('    need(checked.returncode == 0, "complete unchanged paired native build readback")\n',
     '    need(checked.returncode == 0 and not checked.stderr, "complete unchanged paired native build readback")\n'
     '    proof = json.loads((output / "build-read.json").read_bytes())\n'
     '    need(proof["status"] == "PASS_COMPLETE_TRIANGLE_WRITE_WITH_VIEWS_BUILD_RECORD_RECHECK"\n'
     '         and proof["source_sha256"] == SOURCE and proof["native_sha256"] == ELF\n'
     '         and proof["source_inverse_regenerated"] is True\n'
     '         and proof["original_reports_modified"] is False\n'
     '         and proof["complete_files_rechecked"] == len(proof["inputs"])\n'
     '         and proof["complete_reports_rechecked"] == len(proof["reports"])\n'
     '         and proof["counts"]["native_products"] == 266\n'
     '         and proof["counts"]["native_processes"] == 86,\n'
     '         "all actual paired new-image source, product and process records")\n'),
    ('    need(build["source"]["sha256"] == SOURCE, "exact initial write source")\n',
     '    need(build["source"]["sha256"] == SOURCE, "exact initial write source")\n'
     '    need(build["status"] == "PASS_TRIANGLE_WRITE_WITH_VIEWS_PAIRED_COLD_BUILD_ONLY"\n'
     '         and build["functions"] == 2350\n'
     '         and runtime == (Path(build["builds"]["native-first"]["path"]) / "heptatorch").resolve(strict=True),\n'
     '         "public calls select the same exact first cold native image")\n'),
    ('        numerical_differential_qualified=False, full_pytorch_rewrite_complete=False, cases=[])\n',
     '        numerical_differential_qualified=False, full_pytorch_rewrite_complete=False, cases=[],\n'
     '        source_derivation=PUBLIC_DERIVATION)\n'),
)


def derive():
    original = ORIGINAL.read_bytes()
    if hashlib.sha256(original).hexdigest() != ORIGINAL_SHA:
        raise ValueError("complete fixed original public protocol probe")
    if hashlib.sha256(READER.read_bytes()).hexdigest() != READER_SHA:
        raise ValueError("complete fixed combined-image reader")
    source = original
    for before, after in EDITS:
        before, after = before.encode(), after.encode()
        if source.count(before) != 1 or after in source:
            raise ValueError("complete counted public probe derivation")
        source = source.replace(before, after)
    inverse = source
    for before, after in reversed(EDITS):
        before, after = before.encode(), after.encode()
        if inverse.count(after) != 1:
            raise ValueError("complete counted public probe inverse")
        inverse = inverse.replace(after, before)
    if inverse != original or ORIGINAL.read_bytes() != original:
        raise ValueError("every original public probe byte recovered")
    start, end = b"        for row in selected:\n", b"        need(all(identity(path)"
    if original.split(start, 1)[1].split(end, 1)[0] != source.split(start, 1)[1].split(end, 1)[0]:
        raise ValueError("entire original public call, identity, version, ownership and stale loop unchanged")
    def helpers(raw):
        parsed = ast.parse(raw)
        return {node.name: ast.dump(node, include_attributes=False) for node in parsed.body
                if isinstance(node, ast.FunctionDef) and node.name != "main"}
    if helpers(original) != helpers(source):
        raise ValueError("all complete original helper functions unchanged")
    proof = dict(original_sha256=ORIGINAL_SHA,
        derived_sha256=hashlib.sha256(source).hexdigest(),
        edits=[dict(before=before, after=after, count=1) for before, after in EDITS],
        complete_original_inverse=True, entire_original_case_loop_byte_identical=True,
        all_original_helpers_unchanged=True, original_population_modified=False,
        numerical_oracle_added=False, original_client_modified=False)
    return source, proof


_source, _proof = derive()
_namespace = dict(__name__="heptatorch_write_with_views_public48",
    __file__=str(HERE / "public.py"), PUBLIC_ORIGINAL=ORIGINAL,
    PUBLIC_ORIGINAL_SHA=ORIGINAL_SHA, PUBLIC_READER=READER, PUBLIC_READER_SHA=READER_SHA,
    PUBLIC_DERIVATION=_proof)
exec(compile(_source, str(HERE / "derived-public.py"), "exec"), _namespace)
main = _namespace["main"]

if __name__ == "__main__":
    main()

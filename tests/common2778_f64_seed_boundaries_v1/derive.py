"""Whole original direct10 driver, with explicit eight-build and capture plumbing."""
import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/"tests/common2764_f64_seed_boundaries_v1/run.py"
SHA="2e039185afcbabf6bfc0780f57a9e97b570d1396f4fe14e45aa2ce9b37ced25c"
EDITS=(
 ('"layout-build-report"):', '"layout-build-report","previous-build-report"):'),
 ('a=arguments();started=time.monotonic()', 'a=_SUCCESSOR_ARGS;started=time.monotonic()'),
 ('driver,driver_inverse=adapter.load();b=driver.binding', 'driver,driver_inverse=_SUCCESSOR_DRIVER();b=driver.binding'),
 ('    b.need(a.temporary_root.is_dir()', '    _SUCCESSOR_BINDING.set_capture_paths(paths)\n    b.need(a.temporary_root.is_dir()'),
 ('relative=path.relative_to(ROOT)', 'relative=b.capture_name(path)'),
 ('(ROOT/relative).read_bytes()', 'b.capture_path(relative).read_bytes()'),
 ('heptatorch.common2764.f64-direct-layout-boundaries.', 'heptatorch.common2778.f64-direct-layout-boundaries.'),
 ('entire seven-build/source admission unchanged', 'entire eight-build/source admission unchanged'),
 ('complete_seven_build_source_reference_before_after_equal', 'complete_eight_build_source_reference_before_after_equal'),
)
COUNTS=(1,1,1,1,1,2,2,1,1)

def need(value,message):
    if not value:raise ValueError(message)

def derive(raw=None):
    raw=ORIGINAL.read_bytes() if raw is None else raw
    need(hashlib.sha256(raw).hexdigest()==SHA,"whole exact original direct10 native/pure driver")
    text=raw.decode();source=text
    for (before,after),count in zip(EDITS,COUNTS):
        need(source.count(before)==count and after not in source,"exact original whole-driver replacement")
        source=source.replace(before,after)
    inverse=source
    for (before,after),count in reversed(list(zip(EDITS,COUNTS))):
        need(inverse.count(after)==count,"whole original driver inverse cardinality")
        inverse=inverse.replace(after,before)
    need(inverse.encode()==raw,"every original byte recovered")
    compile(source,str(ORIGINAL)+":same-full-direct10","exec",dont_inherit=True,optimize=0)
    proof=dict(schema="heptatorch.common2778.direct10.whole-driver-inverse.v1",
        original=dict(path=str(ORIGINAL),bytes=len(raw),sha256=SHA),
        effective=dict(bytes=len(source.encode()),sha256=hashlib.sha256(source.encode()).hexdigest()),
        complete_original_file_inverse=True,
        all_original_numerical_Owner_Version_lifetime_rollback_and_reference_predicates_unchanged=True,
        actual_native_and_full_pure_still_required=True,
        changed_functions=["arguments","main"],
        edits=[dict(before=a,after=b,occurrences=n) for (a,b),n in zip(EDITS,COUNTS)])
    return source,proof

def arguments_function(source):
    tree=ast.parse(source);lines=source.splitlines(keepends=True)
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="arguments"]
    need(len(nodes)==1,"one whole original arguments function")
    n=nodes[0]
    return "".join(lines[n.lineno-1:n.end_lineno])

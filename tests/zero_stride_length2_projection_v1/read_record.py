#!/usr/bin/env python3
"""Read the frozen boundary record with per-lane widened NaN accounting.

The original collector and reader files remain unchanged. The first actual reader
failure is retained: explicit Half-to-Float32 conversion can change NaN words in
scalar/tail lanes, so a uniform-widening assumption was not a valid raw-record
predicate. This adapter changes only that assumption and the corresponding NaN
histogram's source-lane lookup. All custody, input16, result-population and original
state checks remain byte-identical.
"""
import argparse
import ast
import json
from pathlib import Path
import sys
import types

HERE=Path(__file__).resolve().parent
FROZEN=HERE.parent/"zero_stride_length2_reference_v1"
sys.path.insert(0,str(FROZEN))
from support import identity,need,read,save,sha

ORIGINAL_READER_SHA="f54a7b2f02a3e099804b2b2ca4d35afb5632d450dac7936b1c097ba9f2017e24"
EDITS=[
    ('''                a32,b32=(widened[0],widened[1]) if z==4 else (widened[0],widened[g])
                need(widened==([a32,b32]*g if z==4 else [a32]*g+[b32]*g),"all widened identical pair inputs")
''', '''                sources32=[(widened[2*lane],widened[2*lane+1]) if z==4
                           else (widened[lane],widened[g+lane]) for lane in range(g)]
'''),
    ('''                        for value in values:
                            first=nan32(a32) and value==(a32|0x00400000)
''', '''                        for value,(a32,b32) in zip(values,sources32):
                            first=nan32(a32) and value==(a32|0x00400000)
'''),
]


def adapted_reader():
    path=FROZEN/"read_record.py"
    original=read(path)
    need(sha(original)==ORIGINAL_READER_SHA,"entire original frozen reader")
    adapted=original.decode()
    for before,after in EDITS:
        need(adapted.count(before)==1,"one exact per-lane analysis correction")
        adapted=adapted.replace(before,after)
    inverse=adapted
    for before,after in reversed(EDITS):
        need(inverse.count(after)==1,"unambiguous correction inverse")
        inverse=inverse.replace(after,before)
    need(inverse.encode()==original,"whole original reader inverse")

    def other_definitions(source):
        return [ast.dump(node,include_attributes=False) for node in ast.parse(source).body
            if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name!="analyze"]

    need(other_definitions(original)==other_definitions(adapted),"all other original functions unchanged")
    module=types.ModuleType("length2_original_reader_per_lane")
    module.__file__=str(path)
    exec(compile(adapted,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module,dict(original=identity(path),adapted_sha256=sha(adapted.encode()),
        complete_original_inverse=True,all_other_original_functions_unchanged=True,
        original_custody_function_unchanged=True,original_raw_input16_checks_unchanged=True,
        substitutions=[dict(before=a,after=b,occurrences=1) for a,b in EDITS],
        reason="Explicit conversion can change Half NaN words in scalar/tail lanes; use each actual source lane.")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collection",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         "isolated no-site complete record reader")
    self_before=identity(Path(__file__).resolve())
    reader,adaptation=adapted_reader()
    result=reader.analyze(args.collection)
    need(identity(Path(__file__).resolve())==self_before,"complete per-lane reader unchanged")
    result["reader_correction"]=dict(adapter=self_before,**adaptation)
    result["nan_priority32_basis"]="Each lane of the recorded explicitly widened seed; direct dtype32 sum may use a different conversion path."
    save(args.output,result)
    print(json.dumps(dict(status=result["status"],observations=result["observations_count"],
        cross_layout_gradient_differences=len(result["cross_layout_gradient_differences"]),
        complete_private_custody=True,original_reference_modified=False,
        per_lane_analysis_correction=True),sort_keys=True),flush=True)


if __name__=="__main__":
    main()

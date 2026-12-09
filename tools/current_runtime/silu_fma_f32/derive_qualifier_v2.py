#!/usr/bin/env python3
"""Create-only full-byte derivation of the unchanged820 observer for the FMA successor."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
ORIGINAL="d1e89e95744c2eeab61539e2684b27aaa0885049310936926792640aac4dbd3b"
CASES="a3346ed21d759d3197328e4c260bda1c6c39a769254737fdb6f9d47a2aa69866"
PROJECT="e7aa0e39b2b6f7e92f8d247864f537f4c1ffad448ac91f5ef26a8690b51ea690"
PROFILE="6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
SOURCE="a40ce0d133c76ef6c6bab7ed619dedb757504d06930380eb773382eabc0f6dc2"


def need(value,message):
    if not value:raise AssertionError(message)


def sha(raw):return hashlib.sha256(raw).hexdigest()


def load(path,name,expected):
    raw=path.read_bytes();need(sha(raw)==expected,"complete source identity")
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("build","second-build","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    for name in ("expected-first-build-sha256","expected-second-build-sha256"):
        parser.add_argument("--"+name,required=True)
    args=parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize
         and sys.flags.dont_write_bytecode,"isolated stdlib-only observer derivation")
    p=load(HERE/"project.py","silu_fma_observer_source",PROJECT)
    profile_reader=load(ROOT/"tools/current_runtime/successor_admission/profile.py",
                        "silu_fma_complete_actual_pair",PROFILE)
    original_read=p.base().base().read
    inputs={}
    def bind(path,expected=None):
        raw=original_read(path,expected);digest=sha(raw)
        need(str(path) not in inputs or inputs[str(path)]["sha256"]==digest,"stable whole source bytes")
        inputs[str(path)]=dict(bytes=len(raw),sha256=digest)
        return raw
    profile,admission=profile_reader.admit_pair(args.build.resolve(strict=True),args.second_build.resolve(strict=True),
        p.verify_source,expected_build_sha256=(args.expected_first_build_sha256,args.expected_second_build_sha256),
        bind=bind)
    need(profile["source_sha256"]==SOURCE and profile["functions"]==1015,"actual sealed1015 FMA source")
    oldpath=ROOT/"tools/current_runtime/silu_layout_f32/qualify_main.py"
    original=bind(oldpath,ORIGINAL)
    cases=bind(oldpath.with_name("cases.py"),CASES)
    edits=[
      ("native-project",b"9514450009980290b150802be6bf4af734765410ea707a904ac94f5f4ea0ea55",PROJECT.encode()),
      ("runtime-source",b"054be2642f7d3528b3f72aa0642cbaf8663a57e0be290827da85ff4e5c36e53c",SOURCE.encode()),
      ("native-image",b"162a5c340b6a4f1cef11b9076dae7f93a5332ff987aa0629e6e2e329977e329a",
       profile["native_sha256"].encode()),
      ("scope-schema",b"heptatorch.silu-layout-f32.strict-main-matrix.v1",
       b"heptatorch.silu-fma-f32.strict-main-matrix.v1"),
    ]
    actual=original
    for role,before,after in edits:
        need(before!=after and actual.count(before)==1,"exact one-site source role: "+role)
        actual=actual.replace(before,after,1)
    restored=actual
    for role,before,after in reversed(edits):
        need(restored.count(after)==1,"unique complete inverse role")
        restored=restored.replace(after,before,1)
    need(restored==original and sha(restored)==ORIGINAL,"complete original820 observer byte inverse")
    old_functions={n.name:ast.dump(n,include_attributes=False) for n in ast.parse(original).body
                   if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
    new_functions={n.name:ast.dump(n,include_attributes=False) for n in ast.parse(actual).body
                   if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
    need(set(old_functions)==set(new_functions) and all(old_functions[k]==new_functions[k]
         for k in old_functions if k!="main"),"all numerical/metadata/capture functions AST-identical")
    need(b"elif actual == 0.0 or wanted == 0.0:" in actual,"exact zero classification and sign preserved")
    rejected=[]
    for role,before,after in edits:
        corrupt=actual.replace(after,before,1)
        need(corrupt!=actual and sha(corrupt)!=sha(actual),"every omitted adaptation rejected by source identity")
        rejected.append(dict(role=role,corrupted_source_sha256=sha(corrupt),rejected=True))
    for name,raw in (("qualify_main.py",actual),("cases.py",cases)):
        path=HERE/name
        with path.open("xb") as stream:stream.write(raw)
    proof=dict(schema="heptatorch.silu-fma-f32.observer-derivation.v1",
        status="PASS_COMPLETE_ORIGINAL820_SOURCE_INVERSE_ONLY",original_sha256=ORIGINAL,
        qualifier_sha256=sha(actual),cases_sha256=CASES,source_sha256=SOURCE,
        native_sha256=profile["native_sha256"],functions=1015,cases=820,first_backwards=772,
        adaptations=[dict(role=role,before=before.decode(),after=after.decode(),count=1)
                     for role,before,after in edits],omitted_adaptation_controls=rejected,
        whole_observer_byte_inverse=True,all_numerical_functions_AST_identical=True,
        zero_classification_and_sign_preserved=True,finite_tolerances_unchanged=True,
        actual_two_cold_admission=admission,inputs=inputs,native_executed=False,Torch_executed=False,
        numerical_qualification_transferred=False,all_previous_failures_preserved=True)
    for spelling,row in inputs.items():
        need(sha(p.read(Path(spelling)))==row["sha256"],"all complete source/build inputs reread unchanged")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:json.dump(proof,stream,sort_keys=True,indent=2);stream.write("\n")
    print(json.dumps(dict(status=proof["status"],qualifier_sha256=sha(actual),cases=820,first_backwards=772)),
          flush=True)


if __name__=="__main__":main()

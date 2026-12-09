#!/usr/bin/env python3
"""Derive the full820 successor runner without changing its original cases or finite test."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ORIGINAL=HERE.parent/"silu_f32"
ORIGINAL_QUALIFIER="3fe0c4e2dc7c185da0ecf939cf3bfa4318ac90b32a39ae064b37f3ed4e7dc08c"
ORIGINAL_CASES="a3346ed21d759d3197328e4c260bda1c6c39a769254737fdb6f9d47a2aa69866"
OLD_PROJECT="ae4e4d8b7271ee20692adfcd9e0f34c3207d8375eed1dd8ace40b8548a200f1c"
OLD_SOURCE="ee25a2e9fff673068d3446cc9474c2eed06b6b2387ed39665e2b6318a51d2cbe"
OLD_IMAGE="19b81ef278dd2bc7afbc688b8e884a907f7ce20877d00f4b9cc36460d86dcb1f"


def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
    if not value:raise ValueError(message)


def derive(project,source,image):
    original=(ORIGINAL/"qualify_main.py").read_bytes()
    need(sha(original)==ORIGINAL_QUALIFIER,"entire original820 qualifier")
    edits=[
        ("actual-successor-project",OLD_PROJECT,project),
        ("actual-successor-source",OLD_SOURCE,source),
        ("actual-successor-ELF",OLD_IMAGE,image),
        ("stronger-zero-classification","actual == 0.0 and wanted == 0.0","actual == 0.0 or wanted == 0.0"),
        ("zero-diagnostic",'"zero sign"','"zero classification and sign"'),
        ("explicit-successor-schema","heptatorch.silu-f32.strict-main-matrix.v1",
         "heptatorch.silu-layout-f32.strict-main-matrix.v1"),
        ("bounded-successor-claims","NaN_payload_bitwise_identity_claimed=False,",
         "original_failed_matrix_reclassified=False,zero_classification_and_sign_required=True,\n"
         "                NaN_payload_bitwise_identity_claimed=False,"),
    ]
    actual=original
    for name,before,after in edits:
        a,b=before.encode(),after.encode()
        need(a!=b and actual.count(a)==1,"one full-source adaptation: "+name)
        actual=actual.replace(a,b,1)
    restored=actual
    for name,before,after in reversed(edits):
        a,b=before.encode(),after.encode()
        need(restored.count(b)==1,"one complete inverse adaptation: "+name)
        restored=restored.replace(b,a,1)
    need(restored==original,"complete original qualifier byte inverse")
    old_ast,new_ast=ast.parse(original),ast.parse(actual)
    old_asserts=[ast.dump(node,include_attributes=False) for node in ast.walk(old_ast) if isinstance(node,ast.Assert)]
    new_asserts=[ast.dump(node,include_attributes=False) for node in ast.walk(new_ast) if isinstance(node,ast.Assert)]
    need(old_asserts==new_asserts,"all original Assert AST nodes unchanged")
    old_defs={node.name:ast.get_source_segment(original.decode(),node)
              for node in old_ast.body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef))}
    new_defs={node.name:ast.get_source_segment(actual.decode(),node)
              for node in new_ast.body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef))}
    need(set(old_defs)==set(new_defs) and
         {name for name in old_defs if old_defs[name]!=new_defs[name]}=={"compare","main"},
         "all original admission, reference, tensor and actual native execution definitions preserved")
    compare_old=old_defs["compare"]
    compare_new=new_defs["compare"].replace("actual == 0.0 or wanted == 0.0",
                                           "actual == 0.0 and wanted == 0.0",1)
    compare_new=compare_new.replace('"zero classification and sign"','"zero sign"',1)
    need(compare_new==compare_old,"original complete finite comparator restored by two explicit zero changes")
    proof=dict(schema="heptatorch.silu-layout-f32.qualifier-derivation.v1",
        status="PASS_SOURCE_DERIVATION_ONLY",original_sha256=sha(original),candidate_sha256=sha(actual),
        complete_original_byte_inverse=True,changes=[dict(role=name,before=before,after=after)
         for name,before,after in edits],original_assert_AST_nodes_unchanged=True,
        changed_definitions=["compare","main"],original820_cases_unchanged=True,
        original772_backward_matrix_unchanged=True,finite_tolerances_unchanged=True,
        original_zero_case_preserved=True,additional_zero_nonzero_rejection=True,
        reference_custody_and_all_physical_predicates_unchanged=True,
        original_failed_matrix_reclassified=False,native_execution_performed=False)
    return actual,proof


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first",type=Path,required=True)
    parser.add_argument("--second",type=Path,required=True)
    parser.add_argument("--expected-first-build-sha256",required=True)
    parser.add_argument("--expected-second-build-sha256",required=True)
    args=parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize,
         "stdlib-only isolated source preparation")
    c=json.loads((HERE/"source-contract.json").read_bytes())
    records=[]
    for directory,digest in ((args.first,args.expected_first_build_sha256),
                             (args.second,args.expected_second_build_sha256)):
        raw=(directory/"build.json").read_bytes()
        need(sha(raw)==digest,"explicit actual build receipt identity")
        build=json.loads(raw)
        need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["functions"]==1015
             and build["source_sha256"]==c["source_sha256"]
             and sha((directory/"runtime.hepta").read_bytes())==build["source_sha256"]
             and sha((directory/"heptatorch").read_bytes())==build["native_sha256"],
             "complete source/ELF bytes for actual candidate")
        records.append(build)
    need(records[0]["native_sha256"]==records[1]["native_sha256"]
         and args.first.resolve()!=args.second.resolve(),"two actual image identities")
    actual,proof=derive(sha((HERE/"project.py").read_bytes()),c["source_sha256"],records[0]["native_sha256"])
    case_raw=(ORIGINAL/"cases.py").read_bytes()
    need(sha(case_raw)==ORIGINAL_CASES,"entire original820 case generator")
    for name,raw in (("qualify_main.py",actual),("cases.py",case_raw),
                     ("qualifier-derivation.json",(json.dumps(proof,sort_keys=True,indent=2)+"\n").encode())):
        with (HERE/name).open("xb") as stream:stream.write(raw)
    print(json.dumps(dict(status=proof["status"],qualifier_sha256=sha(actual),
        cases_sha256=sha(case_raw),source_sha256=c["source_sha256"],
        native_sha256=records[0]["native_sha256"])),flush=True)


if __name__=="__main__":main()

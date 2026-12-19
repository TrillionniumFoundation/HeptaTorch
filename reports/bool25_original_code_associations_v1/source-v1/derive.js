function deriveBool25CodeAssociationCandidate(subject, U) {
 "use strict";
 const need=(ok,message)=>{if(!ok)throw Error("Bool25 code association source: "+message);};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const roles=["failure.py","reference-helper.py","original-process.py","original-reference.py"];
 const originals={
 "failure.py":{bytes:12598,sha256:"10ccb4f2746890099b41ba3839b05faaa097929bfb55bec2b9ad667b5d50b84f"},
 "reference-helper.py":{bytes:52536,sha256:"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"},
 "original-process.py":{bytes:9586,sha256:"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},
 "original-reference.py":{bytes:7706,sha256:"4c637ebc27844669e9325a97647e63c651cca61270f203d8e53399d32df45528"}
 };
 const basisExpected={bytes:9237,sha256:"ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"};
 const semanticExpected={bytes:347283,sha256:"b3a4e46c0bef37b2292fa7be8a8e1ff318563a259a6653de0609a325388d5f50"};
 need(same(U.identity(subject.complete_basis_source),basisExpected),"whole original serializer parent");
 need(same(U.identity(subject.complete_semantic_receipt),semanticExpected),"whole passed original116 source binding receipt");
 const semantic=JSON.parse(subject.complete_semantic_receipt);
 need(semantic.status==="PASS_FINITE_ORIGINAL_BOOL25_NUMERICAL_OWNER_PROTOCOL_BYTES_ONLY","exact finite status not full qualification");
 const bindings=semantic.complete_source_code_associations.complete_source_bindings;
 const fieldsText=subject.complete_basis_source.slice(subject.complete_basis_source.indexOf("CODE_FIELDS = "),subject.complete_basis_source.indexOf("\n\n\ndef need"));
 need(fieldsText.startsWith("CODE_FIELDS = (")&&fieldsText.endsWith('\"co_cellvars\")'),"complete original nineteen fields tuple");
 const codeStart=subject.complete_basis_source.indexOf("def code_value(value):");
 const codeEnd=subject.complete_basis_source.indexOf("\ndef ",codeStart+1);
 const serializer=subject.complete_basis_source.slice(codeStart,codeEnd+1);
 need(codeStart>=0&&codeEnd>codeStart&&serializer.endsWith("\n\n"),"entire unmodified original code_value function");
 const expectedDefinitions={
 "failure.py":{functions:["fact","write","row","locate_session","launch_facts","capture"],classes:{}},
 "reference-helper.py":{functions:["require","sha","identity","actual_process","normalized_absolute","source_files","stable_bytes","wheel_anchor","immutable_members","installed_mode","_publish_snapshot","prepare_installed","_installation_observation","capture_wheel_entities","finish_wheel_entities","_verify_mapped_torch_entities","read_wheel_entities","checks_from_original","begin_torch_capture","finish_torch_capture","_installed_record","_observed_base","_version_values","record_reference","read_reference","begin","finish_capture","capture","finish_reference","supervise","read","main"],classes:{}},
 "original-process.py":{functions:["process_row","process_table","execute"],classes:{ProcessTree:["__init__","track","running","signal_exact","stop"]}},
 "original-reference.py":{functions:["sha","tensor","trajectory","main"],classes:{}}
 };
 const roleRows=[],inputFiles=[];
 for(const role of roles){
  const row=subject.complete_sources[role];
  need(row&&same(U.identity(row.complete_source),originals[role]),"whole original source "+role);
  const matches=bindings.filter(x=>x.role===role);
  need(matches.length===1&&same(matches[0].identity,originals[role])&&matches[0].original_path===subject.original_stage_root+"/"+row.path,"source-owned exact actual filename "+role);
  const item={role,input:"originals/"+role,original_relative_path:row.path,original_filename:matches[0].original_path,identity:originals[role],expected_definitions:expectedDefinitions[role]};
  roleRows.push(item);inputFiles.push({path:item.input,blob_sha:row.blob,...item.identity,original_source_path:row.path});
 }
 const reportRows={
 native:{input:"reports/native-report.json",identity:{bytes:919623,sha256:"e27f6478f7a815cfd2e9c41bbb64f233443f2a1fc652454504a0f869ab0a66b2"},blob_sha:"eafd6e04d6b84787162583526673458e3be62023"},
 reference:{input:"reports/reference-report.json",identity:{bytes:743807,sha256:"f77fa8326df7056aa56fdc4fa6ee9d0ff1ee495d98b4c764dd391fa572628bff"},blob_sha:"7cd610da2767332df9d3d21af639dd0645123807"},
 context:{input:"reports/reference-context.json",identity:{bytes:4210,sha256:"41e13395f9284f619a1ff80b21ec0b65b6e6a614982d2f3a09f1238faa19dd5c"},blob_sha:"b9edfc3846b5e6fefebe8b9ec96c73da553d0059"},
 semantic:{input:"reports/finite-semantic-v2.json",identity:semanticExpected,blob_sha:"4686a2757f1e66e7710a833e8a0bd73c8242f2f2"}
 };
 for(const row of Object.values(reportRows))inputFiles.push({path:row.input,blob_sha:row.blob_sha,...row.identity});
 inputFiles.push({path:"originals/basis-common.py",blob_sha:"f44fd9c828a35282d80af7c3e08fdf2eaf5b0cd9",...basisExpected});
 const outer={input:"reports/application-report.json",identity:{bytes:68518546,sha256:"b3ec02728fd704450aa56929f8f9abad29aab41e892b83b8eae3bdfdb08cc9cb"},original_name:"application/report.json",available_from_existing_window1_file_ordinal:199,original_report_parts:77,whole_plaintext_Git_locator:null};
 const constants={roles:roleRows,reports:reportRows,basis:{input:"originals/basis-common.py",identity:basisExpected},outer};
 const embedded=JSON.stringify(constants);
 let program=String.raw`#!/usr/bin/env python3
"""Compile four fixed Bool25 sources without importing or executing their code.

The three already preserved report associations are checked independently.
The fourth source and ProcessTree methods are compiled in every invocation.
Its historical comparison requires the exact optional whole outer report.
No numerical/Owner replay, wheel import, archive decode, or child is started.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

__CODE_FIELDS__
FIXED = json.loads(__FIXED_JSON__)
PHYSICAL_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise ValueError("Bool25 compile-only source association: " + message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON object key")
        result[key] = value
    return result


def bad_constant(value):
    raise ValueError("non-finite JSON constant: " + value)


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique_object, parse_constant=bad_constant)


def read_fixed(path, expected):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1,
         "ordinary whole single-link fixed input " + str(path))
    need(before.st_size == expected["bytes"], "fixed whole byte size " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    physical = {name: getattr(before, name) for name in PHYSICAL_FIELDS}
    need(physical == {name: getattr(after, name) for name in PHYSICAL_FIELDS}
         and identity(raw) == expected, "unchanged exact whole input " + str(path))
    return raw, physical


__ORIGINAL_CODE_VALUE__
def compile_original(raw, row):
    """Original complete compilation inventory, with no loader execution."""
    filename = row["original_filename"]
    tree = ast.parse(raw, filename=filename)
    kinds = (ast.FunctionDef, ast.AsyncFunctionDef)
    definitions = [node for node in tree.body if isinstance(node, kinds + (ast.ClassDef,))]
    need(len({node.name for node in definitions}) == len(definitions)
         and all(not node.decorator_list for node in definitions),
         "complete unique undecorated source definition inventory")
    functions = [node.name for node in definitions if isinstance(node, kinds)]
    classes = {node.name: node for node in definitions if isinstance(node, ast.ClassDef)}
    need(functions == row["expected_definitions"]["functions"]
         and set(classes) == set(row["expected_definitions"]["classes"]),
         "all original top-level functions and classes")
    need(not any(isinstance(node, (ast.Assign, ast.AnnAssign)) and isinstance(node.value, ast.Lambda)
                 for node in tree.body), "no unverified top-level lambda")
    compiled = compile(raw, filename, "exec", dont_inherit=True, optimize=0)
    code_list = [part for part in compiled.co_consts if isinstance(part, types.CodeType)]
    codes = {part.co_name: part for part in code_list}
    need(len(codes) == len(code_list) and set(codes) == set(functions) | set(classes),
         "whole compiled module definition census")
    proof = {name: code_value(codes[name]) for name in functions}
    for class_name, node in classes.items():
        need(not node.bases and not node.keywords, "unchanged original plain class")
        methods = [part for part in node.body if isinstance(part, kinds)]
        need([part.name for part in methods] == row["expected_definitions"]["classes"][class_name]
             and len({part.name for part in methods}) == len(methods)
             and all(not part.decorator_list for part in methods), "all original class methods")
        method_list = [part for part in codes[class_name].co_consts if isinstance(part, types.CodeType)]
        method_codes = {part.co_name: part for part in method_list}
        need(len(method_codes) == len(method_list)
             and set(method_codes) == {part.name for part in methods}, "all compiled original class methods")
        for part in methods:
            proof[class_name + "." + part.name] = code_value(method_codes[part.name])
    return proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--outer-report")
    args = parser.parse_args()
    root = Path(args.inputs).resolve(strict=True)
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=False)
    result = {
        "schema": "heptatorch.bool25.independent-original-code-associations.v1",
        "status": "STARTED_COMPILE_ONLY",
        "compiled_code_maps": {},
        "complete_original_source_bindings": [],
        "complete_association_checks": [],
        "complete_current_input_reads": [],
        "original_archive_code_executed": False,
        "original_HIA_or_native_executed": False,
        "Torch_imported_or_executed": False,
        "original116_semantics_replayed": False,
        "original_private_environment_reconstructed": False,
        "original_filename_values_rewritten": False,
        "full_original_qualification": False
    }
    cache = {}
    def take(label, fixed, explicit=None):
        path = Path(explicit) if explicit is not None else root / fixed["input"]
        raw, physical = read_fixed(path, fixed["identity"])
        cache[label] = (path, fixed["identity"], raw, physical)
        result["complete_current_input_reads"].append({
            "label": label, "current_path": str(path.resolve(strict=True)),
            "identity": fixed["identity"], "current_physical": physical
        })
        return raw
    try:
        need(sys.implementation.name == "cpython" and tuple(sys.version_info[:3]) == (3, 12, 3)
             and sys.flags.optimize == 0, "independent exact CPython 3.12.3 non-optimized compiler")
        result["actual_compiler"] = {
            "implementation": sys.implementation.name, "version": list(sys.version_info[:3]),
            "full_version": sys.version, "executable": str(Path(sys.executable).resolve(strict=True)),
            "optimize": sys.flags.optimize
        }
        basis = take("basis", FIXED["basis"])
        need(basis.decode("utf-8").count("def code_value(value):") == 1,
             "whole unchanged source of original nineteen-field serializer")
        semantic = parse(take("semantic", FIXED["reports"]["semantic"]))
        need(semantic["status"] == "PASS_FINITE_ORIGINAL_BOOL25_NUMERICAL_OWNER_PROTOCOL_BYTES_ONLY"
             and semantic["complete_source_code_associations"]["independent_CPython_compilation_executed"] is False,
             "original finite semantic receipt does not already claim this compilation")
        bindings = semantic["complete_source_code_associations"]["complete_source_bindings"]
        context = parse(take("context", FIXED["reports"]["context"]))
        need(context["initial_process"]["python_runtime"]["implementation"] == "cpython"
             and context["initial_process"]["python_runtime"]["version"] == [3, 12]
             and context["initial_process"]["python_runtime"]["full_version"].startswith("3.12.3 "),
             "exact historical compiler family and patch provenance")
        native = parse(take("native", FIXED["reports"]["native"]))
        reference = parse(take("reference", FIXED["reports"]["reference"]))
        for row in FIXED["roles"]:
            original = [item for item in bindings if item["role"] == row["role"]]
            need(len(original) == 1 and original[0]["original_path"] == row["original_filename"]
                 and original[0]["identity"] == row["identity"],
                 "one source-owned historical filename and full original source identity")
            raw = take(row["role"], row)
            result["compiled_code_maps"][row["role"]] = compile_original(raw, row)
            result["complete_original_source_bindings"].append(original[0])
        comparisons = [
            ("failure.py", "application/native/report.json", ["complete_actual_code", "failure"],
             native["complete_actual_code"]["failure"]),
            ("reference-helper.py", "application/reference/report.json", ["complete_actual_code", "helper"],
             reference["complete_actual_code"]["helper"]),
            ("original-reference.py", "application/reference/report.json", ["complete_original_observer_code"],
             reference["complete_original_observer_code"])
        ]
        if args.outer_report is not None:
            outer = parse(take("outer", FIXED["outer"], args.outer_report))
            comparisons.extend([
                ("original-process.py", "application/report.json", ["complete_actual_original_code", "supervisor"],
                 outer["complete_actual_original_code"]["supervisor"]),
                ("reference-helper.py", "application/report.json", ["complete_actual_original_code", "helper"],
                 outer["complete_actual_original_code"]["helper"])
            ])
        for role, original_file, field, recorded in comparisons:
            compiled = result["compiled_code_maps"][role]
            need(compiled == recorded and canonical(compiled) == canonical(recorded),
                 "entire independent original19-field CodeType association " + role + " " + original_file)
            result["complete_association_checks"].append({
                "source": role, "original_report": original_file, "complete_field_path": field,
                "top_level_functions_and_methods": len(compiled),
                "entire_recursive_nineteen_fields_equal": True,
                "exact_original_co_filename_preserved": True
            })
        for label, (path, expected, raw, physical) in cache.items():
            need(read_fixed(path, expected) == (raw, physical), "complete final fixed input readback " + label)
        result["four_complete_sources_compiled"] = True
        result["all_four_original_source_associations_verified"] = args.outer_report is not None
        result["complete_duplicate_outer_helper_association_verified"] = args.outer_report is not None
        result["original_outer_report_received"] = args.outer_report is not None
        result["status"] = ("PASS_FOUR_ORIGINAL_CODE_ASSOCIATIONS_ONLY" if args.outer_report is not None
                            else "PASS_THREE_STORED_CODE_ASSOCIATIONS_FOUR_COMPILE_ORACLES_ONLY")
        result["remaining_qualification"] = (
            "HOLD_OUTER_OWNER_PRIVATE_WHEEL_RAW_SNAPSHOTS_AND_FULL_OUTER_JOIN" if args.outer_report is not None
            else "HOLD_SUPERVISOR_AND_DUPLICATE_OUTER_HELPER_MAP_OUTER_OWNER_PRIVATE_WHEEL_RAW_SNAPSHOTS_AND_FULL_OUTER_JOIN")
    except BaseException as error:
        result["status"] = "FAIL_INDEPENDENT_ORIGINAL_CODE_ASSOCIATION"
        result["error"] = {"type": type(error).__name__, "message": str(error)}
        raise
    finally:
        raw = (json.dumps(result, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n").encode()
        need(len(raw) <= 8388608, "complete compile-only result bounded at 8 MiB")
        with (output / "result.json").open("xb") as stream:
            stream.write(raw)
        print(json.dumps({"status": result["status"], "complete_result": identity(raw),
                          "full_original_qualification": False}, sort_keys=True))


if __name__ == "__main__":
    main()
`;
 const inject=(token,value)=>{need(program.split(token).length===2,"one exact program insertion "+token);program=program.replace(token,value);};
 inject("__CODE_FIELDS__",fieldsText);inject("__FIXED_JSON__",JSON.stringify(embedded));inject("__ORIGINAL_CODE_VALUE__",serializer);
 const contract={schema:"heptatorch.bool25.original-code-association.contract.v1",status:"SOURCE_ONLY_NOT_EXECUTED",
 original_application:subject.original_application,scope:"Four complete fixed source compilations; three available original report associations, fourth and duplicated helper require exact outer report.",actual_CPython_executed:false,actual_associations_verified:false,original116_semantics_replayed:false,archived_code_executed:false,raw_private_wheel_received:false,full_original_qualification:false,
 original_serializer:{parent:basisExpected,complete_function:U.identity(serializer),complete_tuple:U.identity(fieldsText),changed:false},
 exact_source_owned_filename_bindings:roleRows,
 required_input_files:inputFiles,
 optional_original_outer_report:outer,
 interpreter:{implementation:"cpython",version:[3,12,3],optimize:0,original_executable_reexecuted:false},
 output:{path:"result.json",maximum_bytes:8388608,all_original_fields_retained:true},
 program:U.identity(program)};
 const readme="# Bool25 independent original CodeType associations\n\nThis is a source-only compile-only candidate. It imports no archived module and does not run native code or Torch. The existing finite 116-member result remains unchanged.\n\nStage the nine exact files listed in contract.json beneath an input directory and invoke:\n\n    python3.12 -I -S -B compile_associations.py --inputs INPUTS --output NEW_OUTPUT\n\nThe implementation compiles all four original sources using their exact original source-owned filename labels, including every ProcessTree method, and copies the original 19-field code serializer without changes. It compares the complete failure, reference-helper and original-reference maps against the already saved original native/reference reports. It keeps every nested constant and filename.\n\nThe default invocation leaves the supervisor association and duplicate outer helper association pending. Once the exact 68,518,546-byte original application/report.json has been restored from the existing window1 log, provide --outer-report FILE to compare those two complete maps as well. Only that exact full file is admitted; a caller-supplied summary or replacement map is rejected by its full byte/hash pin.\n\nThese filenames are historical compile labels. Current input files and their physical readbacks are recorded separately. Reconstructing inputs does not recreate the original processes, private wheel installation, or physical state. Even a successful four-source result keeps the outer Owner, private-wheel/raw snapshots and complete outer-report join qualification pending. Actual compilation has not been executed in this preparation.\n";
 return {schema:"heptatorch.bool25.original-code-association.source-derivation.v1",status:"PASS_COMPLETE_FIXED_SOURCE_DERIVATION_ONLY",
 complete_files:{"compile_associations.py":program,"contract.json":JSON.stringify(contract,null,2)+"\n","README.md":readme},
 complete_original_serializer_function:serializer,complete_original_fields_tuple:fieldsText,
 complete_input_file_roster:inputFiles,all_four_original_source_bodies_unchanged:true,
 actual_CPython_executed:false,original_ZIP_reads:0,original116_semantics_replayed:false};
}

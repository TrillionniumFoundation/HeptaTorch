#!/usr/bin/env python3
"""Rebind all2043 artifacts, both complete input images, and both whole-source inverses."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

SOURCE_SHA = "d2dcab4179fcd712bcffe687687920227e40cc482f738e9a5e70043dc639518b"
NATIVE_SHA = "0fb77e7ed6e2f275782da4ccffc0aa83522c798171a8069f72bc188527e0b6fd"
FUNCTIONS = 2043
UNITS = 37
PREFIX = "hiatbackcombined220"
BUILDER_SHA = "d5fb3fcc74b19ee5628fc7ec959ce0e6097a87d40a70a7548059b67b4209a4ee"
COMPOSER_SHA = "1247aef5243e4be49f7fa555c3c4f1052fd90cdcda177424a49e9d52ccbe753b"
ARTIFACT_SHA = "780c5256e33b4755d4c39007a0c36618b8e3663af3e25f369fe93d87c657d378"
SHARED = (
    "gradient_binding", "gradient_reference_retain", "gradient_reference_release",
    "dtype_original_gradient_audit", "u1542_rankn_adview_base_valid",
    "u1542_rankn_adview_or_original_descriptor_valid", "command",
)

def need(ok, message):
    if not ok:
        raise ValueError(message)

def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary single-link complete bound file")
    raw = path.read_bytes()
    fields = lambda s: (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(fields(before) == fields(path.lstat()) and len(raw) == before.st_size,
         "stable entire bound file")
    return raw

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def load(path,pin,name):
    path = Path(path)
    raw = read(path)
    need(identity(raw)["sha256"] == pin, "complete fixed source: " + str(path))
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module

def inputs(outer):
    need(set(outer["input_images"]) == {"parent2019","backward2012","common_parent"},
         "all and only both complete source-image inputs")
    roles = ("parent2019","backward2012")
    readers = {k:Path(outer["input_images"][k]["reader"]).resolve(strict=True) for k in roles}
    sources = {k:Path(outer["input_images"][k]["source"]).resolve(strict=True) for k in roles}
    return sources,readers

def declared_builder(outer):
    paths = [Path(p) for p in outer["source_files"]
             if p.endswith("/tools/current_runtime/typed_backward_combined_v1/build.py")]
    need(len(paths) == 1, "one fixed whole2043 cold builder")
    builder = load(paths[0],BUILDER_SHA,"complete2043_fixed_cold_builder")
    need(builder.SOURCE_SHA == SOURCE_SHA and builder.FUNCTIONS == FUNCTIONS
         and builder.UNITS == UNITS and builder.PREFIX == PREFIX
         and builder.COMPOSER_SHA == COMPOSER_SHA and builder.ARTIFACT_SHA == ARTIFACT_SHA,
         "one exact complete declared2043 image")
    return paths[0],builder

def current_inventory(report_path):
    """Return the complete actual builder input census for this explicit build."""
    report_path = Path(report_path).resolve(strict=True)
    need(report_path.name == "build.json" and report_path.parent.name == "native",
         "explicit current complete native build")
    outer = json.loads(read(report_path.parent.parent/"candidate.json"))
    _,builder = declared_builder(outer)
    _,readers = inputs(outer)
    return builder.current_inventory(Path(outer["repository"]).resolve(strict=True),readers)

def bind_current(report_path,binary):
    need(all(len(p) == 64 for p in (SOURCE_SHA,NATIVE_SHA,BUILDER_SHA,COMPOSER_SHA,ARTIFACT_SHA)),
         "actual complete source/native and producer identities")
    report_path,binary = Path(report_path).resolve(strict=True),Path(binary).resolve(strict=True)
    directory = report_path.parent
    need(report_path.name == "build.json" and directory.name == "native"
         and binary == directory/"heptatorch", "one complete exact native output")
    outer_path = directory.parent/"candidate.json"
    outer_raw,report_raw,self_raw = read(outer_path),read(report_path),read(Path(__file__))
    outer = json.loads(outer_raw)
    need(outer["schema"] == "heptatorch.typed-backward-combined.cold-build.v1"
         and outer["status"] == "PASS_NATIVE_BUILD_ONLY" and outer["functions"] == FUNCTIONS
         and outer["units"] == UNITS and outer["source_sha256"] == SOURCE_SHA
         and outer["native_sha256"] == NATIVE_SHA and outer["runtime_qualified"] is False
         and outer["automatic_backward"] is False
         and outer["input_native_acceptance_inherited"] is False
         and outer["full_pytorch_rewrite_complete"] is False,
         "fixed complete2043 cold-build scope without inherited numerical acceptance")
    repository = Path(outer["repository"]).resolve(strict=True)
    builder_path,builder = declared_builder(outer)
    sources,readers = inputs(outer)
    inventory = builder.current_inventory(repository,readers)
    need(inventory == outer["source_files"], "all and only complete actual source inputs")
    actual_inputs = builder.bind_inputs(sources,readers)
    need(actual_inputs == outer["input_images"],
         "both complete2019/2012 input images and every bound ancestor physically rechecked")
    common = Path(actual_inputs["common_parent"]["source"]).resolve(strict=True)
    composer = load(builder_path.parent/"compose.py",COMPOSER_SHA,"complete2043_source_inverse")
    candidate,admission = composer.compose(sources["parent2019"],common,sources["backward2012"])
    need(candidate == read(directory/"runtime.hepta")
         == read(directory.parent/"composed/aggregate.hepta")
         and identity(candidate)["sha256"] == SOURCE_SHA
         and admission == outer["source_admission"]
         == json.loads(read(directory.parent/"composed/source-admission.json")),
         "every complete actual source byte and both entire independent source inverses")
    need(admission["status"] == "PASS_COMPLETE_2019_AND_2012_SOURCE_INVERSES"
         and admission["functions"] == FUNCTIONS and admission["unchanged_parent_functions"] == 2012
         and admission["changed_parent_functions"] == list(SHARED)
         and len(admission["imported_functions"]) == 24 and admission["unchanged_imported_functions"] == 23
         and all(admission[k] is True for k in ("complete_parent_inverse",
             "complete_original_backward_inverse","complete_retained_dispatcher_inverse",
             "all_retained_VJP_non_dispatch_bodies_unchanged","all23_imported_nonalias_bodies_unchanged",
             "no_new_external_dependencies","upstream_admission_and_tensor_callees_unchanged"))
         and admission["opcode"] == 220 and admission["retained_opcodes"] == [212,213,214,215,216]
         and admission["automatic_backward_uses_combined216"] is False
         and admission["upstream_runtime_acceptance_inherited"] is False,
         "exact seven shared changes and complete retained explicit and bounded automatic contracts")
    need(set(admission["shared_call_closures"]) == set(SHARED)
         and len(admission["retained_entry_call_closures"]) == 5
         and len(admission["parent_function_identities"]) == 2019,
         "all shared call closures and every2019 function identity")
    artifact = load(builder_path.parent/"artifact_binding.py",ARTIFACT_SHA,"complete2043_all_artifacts")
    actual = artifact.bind(directory,FUNCTIONS,PREFIX,repository)
    derivation = artifact.proof(repository)
    need(actual == outer["complete_native_artifacts"] and len(actual["artifacts"]) == 117
         and actual["source_sha256"] == SOURCE_SHA and actual["native_sha256"] == NATIVE_SHA
         and derivation == outer["native_artifact_reader_full_inverse"],
         "all117 actual source/object/tool files and complete compiler/linker streams")
    need(builder.current_inventory(repository,readers) == inventory
         and read(outer_path) == outer_raw and read(report_path) == report_raw
         and read(Path(__file__)) == self_raw,
         "all whole current receipts, reader and producer source inputs unchanged")
    need(builder.bind_inputs(sources,readers) == actual_inputs,
         "both whole input images and every original ancestor unchanged after reconstruction")
    need(artifact.bind(directory,FUNCTIONS,PREFIX,repository) == actual,
         "every current native artifact unchanged after all complete ancestry reads")
    need(read(outer_path) == outer_raw and read(report_path) == report_raw
         and builder.current_inventory(repository,readers) == inventory
         and read(Path(__file__)) == self_raw, "entire final read custody unchanged")
    return dict(source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,functions=FUNCTIONS,units=UNITS,
        candidate=identity(outer_raw),build_report=identity(report_raw),build_reader=identity(self_raw),
        complete_native_artifacts=actual,source_files=inventory,source_admission=admission,
        input_bindings=actual_inputs,parent_binding=actual_inputs["parent2019"]["binding"],
        backward_binding=actual_inputs["backward2012"]["binding"],
        native_artifact_reader_full_inverse=derivation,
        complete_build_custody_rechecked=True,all_external_build_inputs_rechecked=True,
        complete_parent_and_original_source_inverses_rechecked=True,
        complete_both_input_images_and_ancestry_rechecked=True,
        all_seven_changed_shared_closures_reconstructed=True,native_executed=False,
        runtime_qualified=False,automatic_backward=False,full_pytorch_rewrite_complete=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("first","second","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated complete2043 cold-pair verification")
    first,second = args.first.resolve(strict=True),args.second.resolve(strict=True)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    try:
        a = bind_current(first/"build.json",first/"heptatorch")
        b = bind_current(second/"build.json",second/"heptatorch")
        outer = json.loads(read(first.parent/"candidate.json"))
        repository = Path(outer["repository"]).resolve(strict=True)
        path,_ = declared_builder(outer)
        artifact = load(path.parent/"artifact_binding.py",ARTIFACT_SHA,"complete2043_actual_cold_pair")
        pair = artifact.check(first,second,FUNCTIONS,PREFIX,repository)
        need(pair["compared_files"] == 117 and pair["actual_artifacts_compared_byte_for_byte"]
             and pair["shared_artifact_inodes_rejected"], "all117 complete separate physical artifacts")
        need(bind_current(first/"build.json",first/"heptatorch") == a
             and bind_current(second/"build.json",second/"heptatorch") == b,
             "both current images and all complete input-image ancestries unchanged")
        result = dict(schema="heptatorch.typed-backward-combined.cold-pair.v1",
            status="PASS_COMPLETE2043_COLD_PAIR_AND_BOTH_INPUT_ANCESTRIES",
            first_binding=a,second_binding=b,pair=pair,
            native_executed=False,runtime_qualified=False,automatic_backward=False,
            full_pytorch_rewrite_complete=False)
    except BaseException as error:
        result = dict(status="FAIL_COMPLETE2043_COLD_PAIR",error_type=type(error).__name__,error=str(error))
        with args.output.open("x") as stream:
            stream.write(json.dumps(result,sort_keys=True,indent=2)+"\n")
        raise
    with args.output.open("x") as stream:
        stream.write(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=result["status"],compared_files=117,source_sha256=SOURCE_SHA,
        native_sha256=NATIVE_SHA,native_executed=False),sort_keys=True),flush=True)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Bind all combined216 cold artifacts, all three complete children and exact1988 ancestry."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

SOURCE_SHA = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
NATIVE_SHA = "babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
FUNCTIONS = 2019
BUILDER_SHA = "2717e80b4e6c045f05b86c65aa9956a815ae7d7c62ab147a872582e3482ee7e0"
COMPOSER_SHA = "b6c57bccd64540e227ee6c0d4cdc8ced3a1eec65a7bfdc31d17ab05401396d21"
PARENT_READER_SHA = "34cc4ec4e7174a19bad1eadeb16ccb7903347c057f43a091d6cba49ce3c66a3e"
ARTIFACT_READER_SHA = "60c932253ddcb7e983f1fcdfd2afd8a6b251a1a43ab893723502526160981e38"
PREFIX = "hiatvjp216"

def need(ok, message):
    if not ok:
        raise ValueError(message)

def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary entire bound file")
    raw = path.read_bytes()
    fields = lambda s: (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(fields(before) == fields(path.lstat()) and len(raw) == before.st_size, "stable entire bound file")
    return raw

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def load(path, pin, name):
    path = Path(path)
    raw = read(path)
    need(identity(raw)["sha256"] == pin, "entire unchanged reader: " + str(path))
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module

def bind_current(report_path, binary):
    need(len(SOURCE_SHA) == len(NATIVE_SHA) == len(BUILDER_SHA) == 64 and FUNCTIONS > 1988,
         "actual final combined source, builder and ELF identities are required")
    report_path, binary = Path(report_path).resolve(strict=True), Path(binary).resolve(strict=True)
    directory = report_path.parent
    need(report_path.name == "build.json" and directory.name == "native"
         and binary == directory / "heptatorch", "exact complete native build paths")
    outer_path = directory.parent / "candidate.json"
    outer_raw, report_raw = read(outer_path), read(report_path)
    outer, report = json.loads(outer_raw), json.loads(report_raw)
    need(outer["schema"] == "heptatorch.common-typed-view-combined.cold-build.v1"
         and outer["status"] == "PASS_NATIVE_BUILD_ONLY" and outer["functions"] == FUNCTIONS
         and outer["units"] == 37 and outer["source_sha256"] == SOURCE_SHA
         and outer["native_sha256"] == NATIVE_SHA and outer["runtime_qualified"] is False
         and outer["automatic_backward"] is False
         and outer["parent_or_child_native_acceptance_inherited"] is False,
         "complete bounded combined cold-build scope")
    repository = Path(outer["repository"]).resolve(strict=True)
    builders = [Path(p) for p in outer["source_files"]
                if p.endswith("/tools/current_runtime/typed_view_vjp_combined_v1/build.py")]
    need(len(builders) == 1, "one complete fixed combined builder")
    builder = load(builders[0], BUILDER_SHA, "whole_combined216_builder")
    need(builder.SOURCE_SHA == SOURCE_SHA and builder.FUNCTIONS == FUNCTIONS
         and builder.COMPOSER_SHA == COMPOSER_SHA, "same complete declared build identity")
    need(set(outer["child_builds"]) == {"213","214","215"}, "all three complete retained child bindings")
    readers = {k: Path(v["reader"]).resolve(strict=True) for k, v in outer["child_builds"].items()}
    sources = {k: Path(v["source"]).resolve(strict=True) for k, v in outer["child_builds"].items()}
    input_files = builder.current_inventory(repository, readers)
    need(input_files == outer["source_files"], "all and only complete build source inputs")
    parent_directory = Path(outer["parent_build_directory"]).resolve(strict=True)
    parent_reader = load(builder.PARENT_READER, PARENT_READER_SHA, "whole_common1988_parent_reader")
    parent = parent_reader.bind_current(parent_directory / "build.json", parent_directory / "heptatorch")
    need(parent == outer["parent_binding"] and parent["functions"] == 1988
         and parent["source_sha256"] == "c6c9880b122da65632044173336de67908994b665be27f54fa2862b37c6f2da9",
         "all actual1988/1972/1952/1923 ancestors and external tools rechecked")
    composer = load(builders[0].parent / "compose.py", COMPOSER_SHA, "whole_combined216_composer")
    manifest, _ = composer.specification()
    children = builder.bind_children(sources, readers, manifest)
    need(children == outer["child_builds"], "all three complete child images and full ancestries rechecked")
    artifacts_reader = load(builders[0].parent / "artifacts37.py",
                            ARTIFACT_READER_SHA, "whole37_unit_artifact_reader")
    artifacts = artifacts_reader.bind(directory, FUNCTIONS, PREFIX, repository)
    need(artifacts == outer["complete_native_artifacts"] and len(artifacts["artifacts"]) == 117
         and artifacts["source_sha256"] == SOURCE_SHA and artifacts["native_sha256"] == NATIVE_SHA,
         "every actual source/object/tool and full compiler/linker stream")
    need(artifacts_reader.proof(repository) == outer["native_artifact_reader_full_inverse"],
         "whole original36-unit reader inverse and every additional current unit")
    candidate, admission = composer.compose(parent_directory / "runtime.hepta", sources)
    need(read(directory / "runtime.hepta") == candidate
         == read(directory.parent / "composed/aggregate.hepta")
         and identity(candidate)["sha256"] == SOURCE_SHA
         and admission == outer["source_admission"]
         == json.loads(read(directory.parent / "composed/source-admission.json")),
         "entire actual combined source and every whole child and parent inverse")
    need(admission["unchanged_parent_functions"] == 1987
         and admission["changed_parent_functions"] == ["command"]
         and admission["complete_parent_inverse"] and admission["complete_child_source_inverses"]
         and admission["every_child_non_dispatch_body_preserved"]
         and admission["complete_admission_prefix_and_seed_inverse"]
         and admission["complete_command_inverse"] and admission["complete_emitter_inverse"]
         and admission["each_child_full_admission_preserved"] and admission["selector_readonly_closure"]
         and admission["shared_gc_unchanged"]
         and admission["original_ad_fields_modified"] is False
         and admission["failed_child_retry_or_status_reset"] is False,
         "unchanged full child contracts, private seed lookup and shared ownership route")
    need(admission["original24_new_supported_indices"] == [6,7,8,9,10,18,19,20,21,22]
         and admission["inherited_opcodes"] == [212,213,214,215]
         and admission["opcode"] == 216,
         "exact bounded combined source declaration, without inheriting numeric acceptance")
    need(builder.current_inventory(repository, readers) == input_files
         and read(outer_path) == outer_raw and read(report_path) == report_raw,
         "whole outer receipts and complete source inputs unchanged")
    need(parent_reader.bind_current(parent_directory / "build.json", parent_directory / "heptatorch") == parent
         and builder.bind_children(sources, readers, manifest) == children,
         "all actual ancestors and all three child images unchanged after reconstruction")
    need(artifacts_reader.bind(directory, FUNCTIONS, PREFIX, repository) == artifacts,
         "every current native artifact unchanged after complete binding")
    return dict(source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,functions=FUNCTIONS,units=37,
        candidate=identity(outer_raw),build_report=identity(report_raw),parent_binding=parent,
        child_bindings=children,complete_native_artifacts=artifacts,source_files=input_files,
        source_admission=admission,complete_build_custody_rechecked=True,
        all_external_build_inputs_rechecked=True,complete_parent_and_original_source_inverses_rechecked=True,
        complete_child_source_inverses_rechecked=True,native_executed=False,
        runtime_qualified=False,automatic_backward=False)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("first","second","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated full cold-pair reader")
    first,second=args.first.resolve(strict=True),args.second.resolve(strict=True)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    try:
        a=bind_current(first/"build.json",first/"heptatorch")
        b=bind_current(second/"build.json",second/"heptatorch")
        repository=Path(json.loads(read(first.parent/"candidate.json"))["repository"])
        outer=json.loads(read(first.parent/"candidate.json"))
        adapter_paths=[Path(p) for p in outer["source_files"] if p.endswith("/typed_view_vjp_combined_v1/artifacts37.py")]
        need(len(adapter_paths)==1,"one complete fixed37-unit adapter")
        reader=load(adapter_paths[0],ARTIFACT_READER_SHA,"full_inverse37_unit_cold_pair")
        pair=reader.check(first,second,FUNCTIONS,PREFIX,repository)
        need(pair["compared_files"]==117 and pair["actual_artifacts_compared_byte_for_byte"],
             "all117 artifacts fully compared and separate physical inodes checked")
        need(bind_current(first/"build.json",first/"heptatorch")==a
             and bind_current(second/"build.json",second/"heptatorch")==b,
             "all current, parent and three child artifacts unchanged after both full reads")
        result=dict(schema="heptatorch.typed-view-vjp-combined.cold-pair.v1",
            status="PASS_COMPLETE_COMBINED216_COLD_PAIR_AND_ALL_CHILD_ANCESTRY",
            first_binding=a,second_binding=b,pair=pair,native_executed=False,
            runtime_qualified=False,automatic_backward=False,full_pytorch_rewrite_complete=False)
    except BaseException as error:
        result=dict(status="FAIL_COMPLETE_COMBINED216_COLD_PAIR",error_type=type(error).__name__,error=str(error))
        with args.output.open("x") as stream:
            stream.write(json.dumps(result,sort_keys=True,indent=2)+"\n")
        raise
    with args.output.open("x") as stream:
        stream.write(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=result["status"],compared_files=117,source_sha256=SOURCE_SHA,
                         native_sha256=NATIVE_SHA,native_executed=False),sort_keys=True))

if __name__=="__main__":
    main()

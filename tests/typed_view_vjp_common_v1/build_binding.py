#!/usr/bin/env python3
"""Bind every common1988 cold artifact, whole source inverse and complete1972 ancestry."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

SOURCE_SHA = "c6c9880b122da65632044173336de67908994b665be27f54fa2862b37c6f2da9"
NATIVE_SHA = "ae1a016f6e356ad330fc0fb95876585026561da8d16fcc98d80c5e347ca4198a"
BUILDER_SHA = "ec68438d3a66ec75da58136ceac7d0509d0d1ef9b722e90f4ea296699aa2d049"
COMPOSER_SHA = "aec3ad903d95dbd6e5e2bf8b0e02de4f1c6b87ff021441471ef665b4e1a44df6"
PARENT_READER_SHA = "d877a17477bd8f268bfcdb31e03127f327934d6cbf537e2c11c2bce54bc336fd"
ARTIFACT_READER_SHA = "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"
PREFIX = "hiatvjp212"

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
    report_path, binary = Path(report_path).resolve(strict=True), Path(binary).resolve(strict=True)
    directory = report_path.parent
    need(report_path.name == "build.json" and directory.name == "native"
         and binary == directory / "heptatorch", "exact complete native build paths")
    outer_path = directory.parent / "candidate.json"
    outer_raw, report_raw = read(outer_path), read(report_path)
    outer, report = json.loads(outer_raw), json.loads(report_raw)
    need(outer["schema"] == "heptatorch.common-typed-vjp.cold-build.v1"
         and outer["status"] == "PASS_NATIVE_BUILD_ONLY" and outer["functions"] == 1988
         and outer["units"] == 36 and outer["source_sha256"] == SOURCE_SHA
         and outer["native_sha256"] == NATIVE_SHA
         and outer["runtime_qualified"] is False and outer["automatic_backward"] is False,
         "complete bounded new cold-build scope")
    repository = Path(outer["repository"]).resolve(strict=True)
    builders = [Path(p) for p in outer["source_files"]
                if p.endswith("/tools/current_runtime/typed_view_vjp_common_v1/build.py")]
    need(len(builders) == 1, "one complete fixed new builder")
    builder = load(builders[0], BUILDER_SHA, "whole_common1988_builder")
    input_files = builder.current_inventory(repository)
    need(input_files == outer["source_files"], "all and only actual complete build source inputs")
    parent_directory = Path(outer["parent_build_directory"]).resolve(strict=True)
    parent_reader = load(repository / "tests/rankn_adview_common_v1/build_binding.py",
                         PARENT_READER_SHA, "whole_common1972_parent_reader")
    parent = parent_reader.bind_current(parent_directory / "build.json", parent_directory / "heptatorch")
    need(parent == outer["parent_binding"] and parent["functions"] == 1972
         and parent["source_sha256"] == "958c40ceb7b00375969383b07f8d493b83082687b0a1926989bd3376f91f834a",
         "all actual1972/1952/1923 ancestors and external tools rechecked")
    artifacts_reader = load(repository / "tests/native_extensions_v3/cold_pair.py",
                            ARTIFACT_READER_SHA, "whole_unchanged_native_artifact_reader")
    artifacts = artifacts_reader.bind(directory, 1988, PREFIX)
    need(artifacts == outer["complete_native_artifacts"] and len(artifacts["artifacts"]) == 114
         and artifacts["source_sha256"] == SOURCE_SHA and artifacts["native_sha256"] == NATIVE_SHA,
         "every actual source/object/tool and complete compiler/linker stream")
    composer = load(builders[0].parent / "compose.py", COMPOSER_SHA, "whole_common1988_composer")
    candidate, admission = composer.compose(parent_directory / "runtime.hepta",
        adview_composer=repository / "tools/current_runtime/rankn_adview_common_v1/compose.py")
    need(read(directory / "runtime.hepta") == candidate
         == read(directory.parent / "composed/aggregate.hepta")
         and identity(candidate)["sha256"] == SOURCE_SHA
         and admission == outer["source_admission"]
         == json.loads(read(directory.parent / "composed/source-admission.json")),
         "entire actual1988 source and exact full1972/original1555 inverses")
    need(admission["unchanged_parent_functions"] == 1971
         and admission["changed_parent_functions"] == ["command"]
         and admission["complete_parent_inverse"] and admission["complete_original1555_reconstruction"]
         and admission["seed_early_lookup_and_descriptor_refusals_preserved"]
         and admission["current_shared_GC_and_private_base_gateway_preserved"],
         "complete unchanged parent, original seed refusal and shared ownership route")
    need(builder.current_inventory(repository) == input_files
         and read(outer_path) == outer_raw and read(report_path) == report_raw,
         "whole outer receipts and all source inputs remain unchanged")
    need(parent_reader.bind_current(parent_directory / "build.json", parent_directory / "heptatorch") == parent,
         "entire parent ancestry unchanged after full source reconstruction")
    need(artifacts_reader.bind(directory, 1988, PREFIX) == artifacts,
         "every current native artifact unchanged after complete binding")
    return dict(source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,functions=1988,units=36,
        candidate=identity(outer_raw),build_report=identity(report_raw),parent_binding=parent,
        complete_native_artifacts=artifacts,source_files=input_files,source_admission=admission,
        complete_build_custody_rechecked=True,all_external_build_inputs_rechecked=True,
        complete_parent_and_original_source_inverses_rechecked=True,
        native_executed=False,runtime_qualified=False,automatic_backward=False)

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
        reader=load(repository/"tests/native_extensions_v3/cold_pair.py",ARTIFACT_READER_SHA,
                    "original_byte_for_byte_cold_pair")
        pair=reader.check(first,second,1988,PREFIX)
        need(pair["compared_files"]==114 and pair["actual_artifacts_compared_byte_for_byte"],
             "all114 artifacts fully compared and separate physical inodes checked")
        need(bind_current(first/"build.json",first/"heptatorch")==a
             and bind_current(second/"build.json",second/"heptatorch")==b,
             "all external sources and ancestry unchanged after the two full reads")
        result=dict(schema="heptatorch.typed-view-vjp-common.cold-pair.v1",
            status="PASS_COMPLETE_COMMON1988_COLD_PAIR_AND_ANCESTRY",
            first_binding=a,second_binding=b,pair=pair,native_executed=False,
            runtime_qualified=False,automatic_backward=False,full_pytorch_rewrite_complete=False)
    except BaseException as error:
        result=dict(status="FAIL_COMPLETE_COMMON1988_COLD_PAIR",error_type=type(error).__name__,error=str(error))
        with args.output.open("x") as stream:
            stream.write(json.dumps(result,sort_keys=True,indent=2)+"\n")
        raise
    with args.output.open("x") as stream:
        stream.write(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=result["status"],compared_files=114,source_sha256=SOURCE_SHA,
                         native_sha256=NATIVE_SHA,native_executed=False),sort_keys=True))

if __name__=="__main__":
    main()

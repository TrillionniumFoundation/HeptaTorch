#!/usr/bin/env python3
"""Complete2230 build, parent527, source inverse and double artifact binding."""
import json
from pathlib import Path
import artifact_adapter,custody,support
SOURCE_SHA="16a403eb229abe0663c7f04af34319eb0cf736fb00fdaf9702860498208a0a9c"
NATIVE_SHA="440b1cbb10b07503a9975d3bcf76681c84ca2159b3fdef428fa270501b0b36b5"
COMPOSER_SHA="aebbdc5d5a79764127e999f8c44522d8f4a190ff050ea74fbfe10ff1e2c8c418"
INVENTORY_SHA="499e9ac4f78af56889bbcdba01ad7ea414d2d8a9401df22b703ad10be655e825"
need=support.need
def bind_current(report_path,binary):
    report_path=Path(report_path).resolve(strict=True);binary=Path(binary).resolve(strict=True)
    need(report_path==binary.parent/"build.json","exact current native build report and image")
    current=binary.parent;root=current.parents[1]
    need(current==root/"cold-a/native","explicit independently built first image")
    other=root/"cold-b/native";reader,derivation=artifact_adapter.module()
    pair=reader.check(current,other,2230,"hiacrossview")
    need(pair["source_sha256"]==SOURCE_SHA and pair["native_sha256"]==NATIVE_SHA and pair["compared_files"]==126,
         "all126 independently compiled current artifacts and exact image")
    native_reports={};outer_reports={};all_inputs={};parents=[]
    for native in(current,other):
        receipt=json.loads((native/"build.json").read_bytes());outer=native.parent
        need(receipt["limits"]["image_bytes"]==16777216 and receipt["limits"]["link_bytes"]==33554432
             and receipt["linker_image16_derivation"]["complete_original_source_inverse"],
             "explicit exact image16 capacity profile")
        for name,wanted in receipt["inputs"].items():
            actual=custody.identity(name);need(actual==wanted,"every complete native input "+name)
            all_inputs[name]=actual
        full=json.loads((outer/"report.json").read_bytes())
        need(full["status"]=="PASS_CURRENT_NATIVE_BUILD_ONLY"and full["source_sha256"]==SOURCE_SHA
             and full["native"]["sha256"]==NATIVE_SHA and full["functions"]==2230 and full["units"]==40
             and full["whole527_parent_unchanged"]and full["all_inputs_unchanged"]and not full["objects_reused"]
             and full["gradient_role_adapter"]["complete_original_image16_builder_inverse"]
             and full["image16_adapter"]["complete_original_source_inverse"],"whole original cold builder and all complete adapters")
        for name,wanted in full["inputs"].items():
            need(custody.builder_record(name)==wanted,"every original whole physical build input "+name)
            all_inputs[name]=wanted
        before_raw=(outer/"parent-before.json").read_bytes();after_raw=(outer/"parent-after.json").read_bytes()
        need(before_raw==after_raw,"complete527 original before and after bytes")
        before=json.loads(before_raw)
        inventory_paths=[Path(n)for n,w in full["inputs"].items()if w["sha256"]==INVENTORY_SHA]
        need(len(inventory_paths)==1,"one fixed original527 manifest")
        expected=json.loads(inventory_paths[0].read_bytes())
        need(len(before)==len(expected)==527 and set(before)==set(expected),"complete original527 population")
        source_paths=[Path(n)for n in full["inputs"]if n.endswith("/cross_family_views_v2/compose.py")]
        need(len(source_paths)==1 and custody.identity(source_paths[0])["sha256"]==COMPOSER_SHA,"whole actual2230 composer")
        source_admission=current.parents[1]/"composed/source-admission.json"
        admission=json.loads(source_admission.read_bytes())
        parent_source=Path(admission["original2191_source_admission"]["parent"]["path"])
        parent_root=parent_source.parents[1]
        actual=custody.census(parent_root)
        need(set(actual)==set(before),"no missing or extra original527 member")
        for name,wanted in before.items():
            need(custody.builder_record(parent_root/name)==wanted,"every complete original parent physical member")
            need({k:actual[name][k]for k in("bytes","mode","sha256")}==expected[name],"original parent manifest bytes and modes")
        parents.append(dict(parent_root=str(parent_root),inventory=custody.identity(inventory_paths[0]),
                            before=custody.identity(outer/"parent-before.json"),after=custody.identity(outer/"parent-after.json"),
                            complete_members=before))
        native_reports[str(native)]=custody.identity(native/"build.json")
        outer_reports[str(outer)]=custody.identity(outer/"report.json")
    compose=support.load(source_paths[0],"cross2230_exact_source_recomposition")
    reconstructed,source_proof=compose.compose(parent_source,Path(admission["parent"]["path"]))
    need(reconstructed==(current/"runtime.hepta").read_bytes()and source_proof==admission,
         "whole actual2230 source and complete2228 plus2191 inverses reexecuted")
    for name,wanted in all_inputs.items():
        actual=custody.builder_record(name)if"physical"in wanted else custody.identity(name)
        need(actual==wanted,"all external build inputs stable after complete inverse")
    return dict(schema="heptatorch.cross-family2230.complete-build-binding.v1",functions=2230,units=40,
        source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,build_reports=native_reports,outer_reports=outer_reports,
        cold_pair=pair,artifact_reader_derivation=derivation,all_inputs=all_inputs,complete_parent_bindings=parents,
        source_admission=custody.identity(source_admission),complete_build_custody_rechecked=True,
        all_external_build_inputs_rechecked=True,complete_parent_and_original_source_inverses_rechecked=True,
        runtime_qualified=False,previous_native_failure_retained=True)

"""Full admission of the actual ordinary207 copy, preserving its explicit provenance."""
import json
from pathlib import Path

LOADER="09daca0a7861278b273d483e3d5f7833bd476c57ad3ed08176e8de5aba7932dd"
COPY_SOURCE_INDEX="c39cfe977187023e7d318bbb83797c6672019edd29cc2a2d34c9a5510d2672e7"
COPY_PROVENANCE="b89f58c3a8f2dcc234dac73729c8e46e6ca337358dfe96177c6425f86153a938"
COPY_ADMISSION="5221f8477cf438141a58a34d6ed3dcc4d5ab10d7f75c7c278a616ddd090df610"
MATERIALIZATION="8b494c1cc86ca89ca72d6f15e63bdabb10a7e298aed286a6752e7934e3002ad9"

def rebind_physical(S,inputs,path,expected):
    path=Path(path).resolve(strict=True)
    raw=inputs.bind(path,expected["sha256"])
    row=inputs.rows[str(path)];p=row["physical"]
    actual=dict(path=str(path),bytes=len(raw),sha256=row["sha256"],mode=row["mode"],nlink=p["st_nlink"],
       identity=[p[k] for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")])
    S.need(actual==expected,"entire actual ordinary-copy physical input identity")
    return raw

def admit(S,root,inputs):
    root=Path(root).resolve(strict=True);capsule=root.parent;producer=capsule.parent
    S.need(root.name=="restored" and capsule.name=="capsule","explicit ordinary-copy layout")
    manifest_path=capsule/"capsule-manifest.json"
    raw=inputs.bind(manifest_path,S.CAPSULE);manifest=json.loads(raw)
    S.need(len(raw)==86221 and len(manifest["members"])==207 and manifest["functions"]==2662
           and manifest["units"]==51,"all original207 fixed manifest inputs")
    S.fixed_members(root,manifest["members"],inputs)
    provenance_raw=inputs.bind(capsule/"copy-provenance.json",COPY_PROVENANCE)
    admission_raw=inputs.bind(capsule/"complete-admission.json",COPY_ADMISSION)
    material_raw=inputs.bind(producer/"materialization/report.json",MATERIALIZATION)
    provenance=json.loads(provenance_raw);stored=json.loads(admission_raw);material=json.loads(material_raw)
    S.need(provenance["old_inputs_unchanged"] is True and provenance["qualification_transferred"] is False
       and set(provenance["copies"])==set(manifest["members"])
       and set(provenance["original_inputs"])=={r["original_path"] for r in manifest["members"].values()},
       "all207 actual ordinary copies and206 complete original source observations")
    S.need(material["status"]=="PASS_SOURCE22_WHOLE_INVERSES_CAPSULE207_AND_TWO_ACTUAL_CLI_BOOTSTRAPS"
       and material["new_source_manifest_sha256"]==COPY_SOURCE_INDEX
       and material["complete_original_source_inverses_executed"] is True
       and material["old_byte_identical_capsule_restored_as_new_regular_copies"] is True
       and material["source_qualification_only"] is True and material["native_executed"] is False
       and material["Torch_executed"] is False and material["original47_qualified"] is False
       and material["original239_qualified"] is False and material["fresh_twenty_layer_build_replayed_here"] is False
       and material["original_inputs"]==provenance["original_inputs"],"complete original copy materialization scope")
    S.need(len(material["source_inputs"])==22,"all actual copy-reader source inputs")
    for path,row in material["source_inputs"].items():rebind_physical(S,inputs,path,row)
    loader=S.module(producer/"source/loader.py","complete_original207_copy_reader",inputs,LOADER)
    bound=loader.setup(COPY_SOURCE_INDEX)
    S.need(bound.inputs==material["source_inputs"],"fresh all22 original source reads and complete inverses")
    current=loader.capsule(bound,root,manifest_path)
    S.need(current==stored==material["capsule_admission"]
       and current["files"]==207 and current["bytes"]==84266020 and len(current["inputs"])==208
       and current["fresh_twenty_layer_build_replayed_here"] is False
       and current["old_capsule_runtime_PASS_transferred"] is False,"fresh complete original208-input admission")
    for path,row in current["inputs"].items():rebind_physical(S,inputs,path,row)
    for name,wanted in manifest["members"].items():
        copied=provenance["copies"][name];original=provenance["original_inputs"][wanted["original_path"]]
        S.need(copied==current["inputs"][str(root/name)],"all copied physical identities equal fresh admission")
        for row in (original,copied):
            S.need({k:row[k] for k in ("bytes","sha256","mode")}==
                   {k:wanted[k] for k in ("bytes","sha256","mode")} and row["nlink"]==1,
                   "whole original and copied byte hashes and original modes")
        S.need(original["path"]==wanted["original_path"] and copied["path"]==str(root/name)
               and original["identity"][:2]!=copied["identity"][:2],"ordinary separate source and copy inodes")
    receipt=material["bootstrap_process"]
    S.need(receipt["started"] and receipt["exit_code"]==0 and receipt["pid"]>0
        and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0
        and not receipt["forced_cleanup"] and not receipt["cleanup_errors"]
        and not receipt["terminated_process_groups"] and not receipt["running_descendants_after_cleanup"]
        and not receipt.get("timed_out") and not receipt.get("execution_error"),
        "complete original materialization bootstrap terminal recorded")
    build=root/"native"
    for leaf,expected in (("runtime.hepta",S.SOURCE),("heptatorch",S.IMAGE),("build.json",S.BUILD),
          ("manifest.json",S.MANIFEST),("toolchain/stack-module-compiler",S.COMPILER),
          ("toolchain/stack-linker-session",S.LINKER)):
        inputs.bind(build/leaf,expected)
    return dict(manifest=S.pin(raw),original_members=207,common_source_sha256=S.SOURCE,
       common_native_sha256=S.IMAGE,actual_materialization="ordinary complete copies; original files retained",
       copy_provenance=S.pin(provenance_raw),complete_copy_admission=S.pin(admission_raw),
       materialization_report=S.pin(material_raw),fresh_complete_copy_inputs=208,fresh_copy_reader_sources=22,
       original_copy_source_observations=206,old_source_paths_reopened_here=False,
       historical_bootstrap_streams_reexecuted_or_replayed_here=False,
       historical_full20_source_lineage_replayed=False,original35_admission_complete=False,
       full_pytorch_rewrite_complete=False)

def install(S,inputs,root):
    original=S.capsule
    S.need(original.__module__==S.__name__,"replace only the original strict capsule admission slot")
    def actual_copy(candidate,actual_inputs):
        S.need(Path(candidate).resolve(strict=True)==Path(root).resolve(strict=True),
               "same explicit ordinary-copy root on every original source recheck")
        return admit(S,candidate,actual_inputs)
    S.capsule=actual_copy
    return actual_copy

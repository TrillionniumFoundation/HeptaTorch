"""Pure readers for the actual bounded13 reference, native frames and original rank-N16 comparisons."""
import importlib
import json
from pathlib import Path
import sys

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)

def modules(C,env):
    G=env["G"];c=env["config"]
    sys.path.insert(0,str(env["producer"]/"tests"))
    base=importlib.import_module("numeric_predicates.native")
    forward=importlib.import_module("forward_nograd.native")
    activation=G.module(env["producer"]/"tools/current_runtime/integrated_activation_f32/qualify_silu.py",
        "remaining13_original_activation_comparator",
        c["original_inputs"]["tools/current_runtime/integrated_activation_f32/qualify_silu.py"])
    native=G.module(C.HERE/"native.py","remaining13_complete_native_observer",c["local_inputs"]["native.py"])
    rankn=G.module(C.HERE/"rankn-native/probe.py","remaining13_unchanged_rankn_observer",
                   c["local_inputs"]["rankn-native/probe.py"])
    comparison=G.module(C.HERE/"rankn_compare.py","remaining13_original_rankn_comparisons",
                       c["local_inputs"]["rankn_compare.py"])
    Observer=native.make_observer(base,forward,activation,env["M"],base.Memory)
    return dict(base=base,Observer=Observer,native=native,rankn=rankn,comparison=comparison,
                wire=base.load_wire(env["producer"],env["inputs"].bind))

def reference(C,env,directory,execution):
    G=env["G"];inputs=env["inputs"];c=env["config"]
    raw=inputs.bind(directory/"report.json");report=G.decode(raw)
    C.need(report["schema"]=="heptatorch.main3908.exp.remaining13.actual-reference.v1"
           and report["status"]=="OBSERVED_ALL_BOUNDED108_AND_ORIGINAL_RANKN16_FIXED_TORCH"
           and report["source"]==C.SOURCE and report["fixture"]==C.identity(env["fixture_raw"])
           and report["rankn_fixture"]==C.identity(env["rankn_raw"])
           and report["lowrank_cases"]==len(report["lowrank_rows"])==108
           and report["rankn_cases"]==len(report["rankn_rows"])==16
           and report["failures"]==[],"whole actual independent reference and complete populations")
    for key in ("Torch_executed","production_oracle_qualified","inputs_unchanged",
                "rng_unchanged","all_observed_blobs_unchanged"):
        C.need(report[key] is True,"actual reference required fact "+key)
    for key in ("native_executed","compiler_executed","host_expected_values_computed",
                "original_complete_exhaustive_suites_qualified","all17site_qualification"):
        C.need(report[key] is False,"explicit reference qualification boundary "+key)
    C.need(report["cpu_capability"]=="AVX2" and report["torch_threads"]==1,
           "original independently pinned reference CPU mode")
    custody=G.module(env["producer"]/"tests/pinned_reference_custody.py","remaining13_original_custody_reader",
                     c["original_inputs"]["tests/pinned_reference_custody.py"])
    proof=custody.read(env["producer"],directory,execution,report,inputs.bind,
                       "tests/main3908_exp_callers13_v1/reference.py",False)
    C.need(set(report["oracle_provenance"]["checks"])==set(custody.CHECK_NAMES)
           and all(v is True for v in report["oracle_provenance"]["checks"].values()),
           "all11 exact original installation predicates")
    for path,fact in report["complete_source_and_runtime_inputs"].items():
        _,actual=G.read(Path(path),fact["identity"])
        C.need(actual==fact,"entire original reference source/runtime physical identity")
    def blob(item):
        C.need(set(item)=={"path","bytes","sha256"} and item["path"]=="blobs/"+item["sha256"]+".bin",
               "complete observed reference blob identity and role")
        return inputs.bind(G.relative(directory,item["path"]),item)
    for spec,row in zip(env["M"].cases(env["fixture"]),report["lowrank_rows"],strict=True):
        C.need(row["spec"]==spec and row["index"]==spec["index"] and row["accepted"] is True
               and row["fresh_tensor"] is True and row["fresh_storage"] is True
               and row["inputs_unchanged"] is True and row["rng_unchanged"] is True,
               "actual exact low-rank input and independent observed output")
        C.need(G.decode(inputs.bind(directory/("lowrank-%03d.json"%spec["index"])))==row,
               "entire reference row equals individually persisted original")
        for field in ("input","result","seed","gradient"):
            if field in row:
                for role in ("logical","storage"):blob(row[field][role])
        C.need(("seed" in row)==("gradient" in row)==spec["source"]["requires_grad"],
               "exact complete first-order reference population")
    for index,(spec,row) in enumerate(zip(env["rankn"]["cases"],report["rankn_rows"],strict=True)):
        C.need(row["spec"]==spec and row["name"]==spec["name"]
               and row["status"]=="OBSERVED_ACTUAL_FIXED_TORCH_RANKN_F32_CHAIN"
               and G.decode(inputs.bind(directory/("rankn-%03d.json"%index)))==row,
               "all original rank-N16 reference rows unchanged")
    return dict(report=report,root=directory,blob=blob,custody=proof,identity=C.identity(raw))

def side(C,env,bound,side_name,directory,fixed,loaded):
    G=env["G"];inputs=env["inputs"];raw=inputs.bind(directory/"report.json");report=G.decode(raw)
    image=Path(bound["images"][side_name]["path"])
    C.need(report["schema"]=="heptatorch.remaining13.actual-side.v1" and report["status"]=="PASS"
           and report["side"]==side_name and report["source"]==C.SOURCE
           and report["image"]==bound["images"][side_name] and report["reference"]==fixed["identity"]
           and report["failures"]==[] and len(report["lowrank_results"])==108
           and len(report["rankn_observation"]["rows"])==16,
           "entire current image's actual bounded observation population")
    C.image(env,bound,side_name)
    totals=dict(frames=0,owner_reads=0,mapping_reads=0,checks=0)
    for index,(row,saved) in enumerate(zip(fixed["report"]["lowrank_rows"],report["lowrank_results"],strict=True)):
        path=directory/("lowrank-%03d"%index)
        C.need(saved==G.decode(inputs.bind(path/"observation.json")) and saved["status"]=="PASS"
               and saved["index"]==index,"complete persisted per-case original observation")
        session=loaded["base"].Replay(image,loaded["wire"],path,inputs.bind)
        observer=loaded["Observer"](session,loaded["wire"],fixed)
        result=loaded["native"].execute_case(observer,row,env["M"],loaded["base"].Memory)
        finish=session.finish()
        C.need(canonical(result)==canonical(saved["result"]) and finish==saved["finish"]
               and observer.checks==saved["checks"],"all original numerical/Owner/frame predicates replayed")
        for key in totals:totals[key]+=observer.checks if key=="checks" else finish[key]
    C.need(totals==report["lowrank_totals"],"complete original physical replay census")
    rankn=loaded["comparison"].compare_original16(env["rankn"],report["rankn_observation"],
        {"rows":fixed["report"]["rankn_rows"]},
        lambda index:G.decode(inputs.bind(directory/"rankn"/("%03d"%index)/"report.json")))
    C.need(rankn==report["rankn_comparison"] and rankn["status"]=="PASS_EXACT_F32_NONLEAF16",
           "all unchanged exact rank-N fields, retained/freeing rounds and rollback comparisons")
    return dict(status="PASS_BOUNDED108_PHYSICAL_REPLAY_AND_ORIGINAL_RANKN16_COMPARISON",
        side=side_name,lowrank_cases=108,rankn_cases=16,lowrank_complete_physical_replay=totals,
        complete_rankn_original_comparison=rankn,rankn_original_native_observer_unchanged=True,
        rankn_owner_assertions_reexecuted_by_reader=False,
        original_full_exhaustive_suites_qualified=False,all17site_qualification=False,
        native_executed_by_reader=False,Torch_executed_by_reader=False)

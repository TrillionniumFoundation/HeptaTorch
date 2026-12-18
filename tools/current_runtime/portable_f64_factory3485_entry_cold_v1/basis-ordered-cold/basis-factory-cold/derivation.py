"""Explicit extra source inverses over the complete fixed e891 cold derivations."""
import ast
import hashlib
import importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASIS={"bytes":10594,"sha256":"72070237e331733819df02ea96470fa45405c027ac4a892e43c2149d6ebd8725"}
ORIGINAL_BUILDER={"bytes":16789,"sha256":"d445eaf1649f5f4ae49640bc11ea7d8fba5f8d02a7999bef13b9d92eb5ed1d05"}
PREVIOUS_ADAPTER={"bytes":6895,"sha256":"7cdb65d63fb463eb598105fe726b90095112f3a38a7c3be2638d80becbcab1b3"}
PREVIOUS_BINDING={"bytes":26182,"sha256":"3969ca2cc801effd29472575e7c75b63e4bc6e499f9ab4e4f52e34293cbe1b5a"}
PREVIOUS_CUSTODY={"bytes":6107,"sha256":"901d687e8a4a3497fad72facb038eae0d049c83ff2eaf191a9811e1dde609917"}
BASE={"bytes":11522765,"sha256":"a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1"}
PARENT={"bytes":11523263,"sha256":"e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921"}
SOURCE={"bytes":11574785,"sha256":"97bb8f85f8a969287740d79619f76ae28a9ddccd8d38ecb53111063a59b5585c"}
PROFILE="SOURCE_DERIVED_FRESH_COLD_3485_F64_FACTORY60029"
OUTER_ORIGINALS={
 "build.py":{"bytes":22928,"sha256":"769855ab84c131efc8f758b7de440626a12e2651c88e9533881474656db8825f"},
 "binding.py":{"bytes":23569,"sha256":"a614c2255a0f523e4b90435d4ef1beaa1604ac5bfedcb36129f864212c441304"}}
OUTER_CHANGED={
 "build.py":{"sources","source_namespace","source_command","command_plan","source_check","preflight","execute","main"},
 "binding.py":{"artifact_bind","context_from_top","bind","pair"}}

def need(value,message):
    if not value:raise AssertionError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def basis():
    p=HERE/"basis-e891-derivation.py";raw=p.read_bytes()
    need(pin(raw)==BASIS and not p.is_symlink(),"whole unchanged e891 derivation producer")
    spec=importlib.util.spec_from_file_location("factory3485_exact_e891_derivations",p);m=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__)
    need(p.read_bytes()==raw,"whole derivation producer unchanged")
    return m
def derive_custody(original):
    old=basis();previous,ancestry=old.derive_custody(original)
    current,inverse=old.transform(previous,[
      ('SOURCE = {"bytes": 11523263, "sha256": "e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921"}',
       'E891_SOURCE = {"bytes": 11523263, "sha256": "e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921"}\nSOURCE = {"bytes": 11574785, "sha256": "97bb8f85f8a969287740d79619f76ae28a9ddccd8d38ecb53111063a59b5585c"}',1),
      ('SUCCESSOR_SOURCE_LOCK = "2d340982d5728954448d6bcba73c882a38ed605c60d112e52b4669e0d377f828"',
       'SUCCESSOR_SOURCE_LOCK = "1d60bd3a227cbb10bb788a2e5e4ac151a219868c0e9081f2bc3c9a9d724caad8"',1),
      ('SOURCE_DERIVED_FRESH_COLD_3478_INT64_ARGUMENT',PROFILE,1),
      ('CODE_FILES = {"build.py", "custody.py", "derivation.py", "binding.py", "custody-inverse.json"}',
       'CODE_FILES = {"build.py", "custody.py", "derivation.py", "basis-e891-derivation.py", "binding.py", "custody-inverse.json", "producer-inverses.json"}',1),
      ('heptatorch.portable3478-int64.cold-consumer-inputs.v1','heptatorch.factory3485.cold-consumer-inputs.v1',1)])
    a,b=old.definitions(previous),old.definitions(current)
    need(set(a)==set(b) and [n for n in a if a[n]!=b[n]]==["bootstrap"],"all original read/save/mode/physical predicates unchanged")
    return current,{"schema":"heptatorch.factory3485.custody-complete-inverse.v1","complete_original_a7_to_e891_inverse":ancestry,"complete_e891_to_factory_inverse":inverse,"unchanged_complete_original_helpers":sorted(set(a)-{"bootstrap"}),"only_bootstrap_schema_and_source_lock_changed":True,"historical_binding_executed":False}
def derive_backend(original,previous_adapter):
    old=basis();previous,ancestry=old.derive_backend(original,previous_adapter)
    current,inverse=old.transform(previous,[
      ('Fresh e891 successor cold: complete a7 reconstruction plus independent Int64 source admission.','Fresh factory3485 cold: complete a7/e891 ancestry and five original source gates.',1),
      ('_E891_APPLY_SOURCE','_FACTORY3485_APPLY_SOURCE',1),
      ('_E891_SUPPORT','_FACTORY3485_SUPPORT',1),
      ('"typed-leaf-overlap3478-v1"','"f64-autograd-factory3485-v1"',1),
      ('"hiaoverlap3478"','"hiafactory3485"',1),
      ('native["functions"] == 3478','native["functions"] == 3485',1),
      ('"functions": 3478','"functions": 3485',1),
      ('heptatorch.portable3478-int64.source-derived-cold.build.v1','heptatorch.factory3485.source-derived-cold.build.v1',1),
      ('PASS_SOURCE_DERIVED_E891_FRESH_COLD_BUILD_ONLY','PASS_SOURCE_DERIVED_FACTORY3485_FRESH_COLD_BUILD_ONLY',1),
      ('FAIL_SOURCE_DERIVED_E891_FRESH_COLD3478_BUILD','FAIL_SOURCE_DERIVED_FACTORY3485_FRESH_COLD_BUILD',1)])
    a,b=old.definitions(original),old.definitions(current)
    need(set(a)==set(b) and all(a[n]==b[n] for n in a if n!="main"),"six entire original helpers and historical parent gate remain unchanged")
    main=next(n for n in ast.parse(current).body if isinstance(n,ast.FunctionDef) and n.name=="main")
    calls=[n.func.id for n in ast.walk(main) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name)]
    need("parent_binding" not in calls and calls.count("_PORTABLE_SOURCE_BINDING")==2 and calls.count("_FACTORY3485_APPLY_SOURCE")==1 and calls.count("_FACTORY3485_SUPPORT")==1,"same source-only boundaries and one complete successor handoff")
    return current,{"schema":"heptatorch.factory3485.complete-builder-chain-inverse.v1","profile":PROFILE,"original":pin(original),"derived":pin(current),"complete_original_e891_builder_chain":ancestry,"complete_factory_additional_inverse":inverse,"unchanged_complete_original_helpers":sorted(set(a)-{"main"}),"all_original_stages_budgets_and_artifact_predicates_retained":True,"historical_parent_binding_executed":False,"qualification_transferred":False}
def derive_artifact_reader(original):
    old=basis();previous,ancestry=old.derive_artifact_reader(original)
    current,inverse=old.transform(previous,[
      ('exact_int(K, native["functions"], 3478, "all 3478 actual functions")','exact_int(K, native["functions"], 3485, "all 3485 actual functions")',1),
      ('exact_int(K, native["complete_core_bodies_matched"], 3478, "all actual core bodies")','exact_int(K, native["complete_core_bodies_matched"], 3485, "all actual core bodies")',1),
      ('profile = "portable3478_int64_source_derived_cold"','profile = "factory3485_source_derived_cold"',1),
      ('reader.PROFILES[profile] = dict(functions=3478, units=30, prefix="hiaoverlap3478", source=K.SOURCE["sha256"], linker=K.LINKER)',
       'reader.PROFILES[profile] = dict(functions=3485, units=30, prefix="hiafactory3485", source=K.SOURCE["sha256"], linker=K.LINKER)',1),
      ('heptatorch.portable3478-int64.actual-native-artifact-binding.v1','heptatorch.factory3485.actual-native-artifact-binding.v1',1),
      ('PASS_COMPLETE_FRESH3478_INT64_NATIVE_ARTIFACTS_ONLY','PASS_COMPLETE_FRESH3485_FACTORY_NATIVE_ARTIFACTS_ONLY',1)])
    a,b=old.definitions(original),old.definitions(current)
    need(set(a)==set(b) and [n for n in a if a[n]!=b[n]]==["artifact_bind"],"only complete artifact entry receives explicit source/function profile")
    return current,{"schema":"heptatorch.factory3485.complete-artifact-reader-inverse.v1","complete_original_e891_reader_inverse":ancestry,"complete_factory_additional_inverse":inverse,"unchanged_complete_original_helpers":sorted(set(a)-{"artifact_bind"}),"all96_artifacts_and38_actual_inputs_retained":True,"original_f91c_and_original_pair_unmodified":True}

def verify_outer(K,directory):
    """Recompute both full producer inverses; no inherited execution is claimed."""
    directory=Path(directory)
    value=K.parse_json(K.read(directory/"producer-inverses.json",mode=0o644)[0])
    need(set(value)=={"schema","files","scope"} and value["schema"]=="heptatorch.factory3485.outer-producer-inverses.v1" and value["scope"]=="COMPLETE_SOURCE_BYTES_ONLY_NO_EXECUTION_TRANSFER","explicit producer inverse scope")
    need(set(value["files"])==set(OUTER_ORIGINALS),"both complete outer producers")
    old=basis()
    for name,expected in OUTER_ORIGINALS.items():
        row=value["files"][name]
        need(set(row)=={"inverse","unchanged_complete_functions","changed_complete_functions"},"entire producer proof fields")
        proof=row["inverse"]
        need(set(proof)=={"original","derived","stages","whole_inverse_exact","whole_forward_exact"} and K.same(proof["original"],expected) and proof["whole_inverse_exact"] is True and proof["whole_forward_exact"] is True,"fixed whole predecessor producer pin")
        current=K.read(directory/name,mode=0o644)[0]
        need(K.same(pin(current),proof["derived"]) and type(proof["stages"]) is list and proof["stages"],"whole current producer pin")
        recovered=current
        for stage in reversed(proof["stages"]):
            need(set(stage)=={"before","after","count","input_positions","output_positions"},"exact inverse stage fields")
            need(type(stage["before"]) is str and type(stage["after"]) is str and stage["before"] and stage["after"] and stage["before"]!=stage["after"],"nonempty complete source replacement")
            need(type(stage["count"]) is int and stage["count"]>0 and type(stage["input_positions"]) is list and type(stage["output_positions"]) is list and len(stage["input_positions"])==len(stage["output_positions"])==stage["count"],"strict full edit population")
            left,right=stage["before"].encode(),stage["after"].encode()
            positions=stage["output_positions"]
            need(all(type(p) is int and p>=0 for p in positions) and positions==sorted(set(positions)),"strict inverse offsets")
            for at in reversed(positions):
                need(recovered[at:at+len(right)]==right,"whole inverse bytes at original output offset")
                recovered=recovered[:at]+left+recovered[at+len(right):]
        need(K.same(pin(recovered),expected),"entire fixed e891 producer restored")
        forward,recomputed=old.transform(recovered,[(s["before"],s["after"],s["count"]) for s in proof["stages"]])
        need(forward==current and K.same(recomputed,proof),"all forward and inverse positions independently recomputed")
        before,after=old.definitions(recovered),old.definitions(current)
        need(set(before)==set(after),"complete original function population unchanged")
        changed={n for n in before if before[n]!=after[n]}
        need(changed==OUTER_CHANGED[name] and row["changed_complete_functions"]==sorted(changed) and row["unchanged_complete_functions"]==sorted(set(before)-changed),"all retained complete original helpers and exact changed functions")
    return value


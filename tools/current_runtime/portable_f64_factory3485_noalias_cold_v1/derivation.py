"""Noalias cold provenance retaining the complete rejected BF and all earlier predecessors."""
import ast
import hashlib
import importlib.util
import os
from pathlib import Path
import stat
HERE=Path(__file__).resolve().parent
BASIS_FILES={'basis-e891-derivation.py': {'bytes': 10594, 'sha256': '72070237e331733819df02ea96470fa45405c027ac4a892e43c2149d6ebd8725'}, 'binding.py': {'bytes': 24845, 'sha256': '36e4805a90863f602ad3794a60b98ea6f371e42aa9fe0643c04a4af3aabe088f'}, 'build.py': {'bytes': 24916, 'sha256': '47cc7da24eb2d262d3ea52a71fe03340910f2cd172bfda578dcd8ef1794b4e66'}, 'custody-inverse.json': {'bytes': 5712, 'sha256': '72157ed477cf5af108db4084bc43f42a04912ffe32f5435dfbbddf5aac24a7bf'}, 'custody.py': {'bytes': 6757, 'sha256': 'c770e95c36b5a021f65716a9e27b50e80fbf3aad0d6c3f22241f7777a1a39b58'}, 'derivation.py': {'bytes': 10832, 'sha256': '0fed4af81d129f99ecd52ef7f277eee53cf8cb6d4b7a94b1b8e3ae460e41f43c'}, 'inputs.json': {'bytes': 1400, 'sha256': 'c500c1b194a72fc5f08c3579c6db3ef72e8665a645d60955e4a1761b8f37efa0'}, 'producer-inverses.json': {'bytes': 41428, 'sha256': 'a4a213ee23892149e94f2f5a6af3e3b38dd15e0d29bbee60ff37f443ccede723'}}
ORIGINAL_BUILDER={'bytes': 16789, 'sha256': 'd445eaf1649f5f4ae49640bc11ea7d8fba5f8d02a7999bef13b9d92eb5ed1d05'}
PREVIOUS_ADAPTER={'bytes': 6895, 'sha256': '7cdb65d63fb463eb598105fe726b90095112f3a38a7c3be2638d80becbcab1b3'}
PREVIOUS_BINDING={'bytes': 26182, 'sha256': '3969ca2cc801effd29472575e7c75b63e4bc6e499f9ab4e4f52e34293cbe1b5a'}
PREVIOUS_CUSTODY={'bytes': 6107, 'sha256': '901d687e8a4a3497fad72facb038eae0d049c83ff2eaf191a9811e1dde609917'}
BASE={'bytes': 11522765, 'sha256': 'a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1'}
PARENT={'bytes': 11523263, 'sha256': 'e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921'}
FACTORY={'bytes': 11574785, 'sha256': '97bb8f85f8a969287740d79619f76ae28a9ddccd8d38ecb53111063a59b5585c'}
FE={'bytes': 11581825, 'sha256': 'd21a92777d4be709d05872a6d7d838bc8c2016c4106ab634923ce6bcb4b15787'}
ARGUMENT={'bytes': 11582508, 'sha256': '8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f'}
ENTRY={'bytes': 11582524, 'sha256': 'bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8'}
SOURCE={'bytes': 11598882, 'sha256': 'e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d'}
PROFILE='SOURCE_DERIVED_FRESH_COLD_3485_NOALIAS'
SOURCE_LOCK='94c0fbec0348bc0b62af12ba026b379af3cc6b12828fecddbec8213686f36ab5'
CODE_FILES = ['basis-entry-cold/basis-factory-cold/basis-e891-derivation.py', 'basis-entry-cold/basis-factory-cold/binding.py', 'basis-entry-cold/basis-factory-cold/build.py', 'basis-entry-cold/basis-factory-cold/custody-inverse.json', 'basis-entry-cold/basis-factory-cold/custody.py', 'basis-entry-cold/basis-factory-cold/derivation.py', 'basis-entry-cold/basis-factory-cold/inputs.json', 'basis-entry-cold/basis-factory-cold/producer-inverses.json', 'basis-entry-cold/basis-ordered-cold/basis-factory-cold/basis-e891-derivation.py', 'basis-entry-cold/basis-ordered-cold/basis-factory-cold/binding.py', 'basis-entry-cold/basis-ordered-cold/basis-factory-cold/build.py', 'basis-entry-cold/basis-ordered-cold/basis-factory-cold/custody-inverse.json', 'basis-entry-cold/basis-ordered-cold/basis-factory-cold/custody.py', 'basis-entry-cold/basis-ordered-cold/basis-factory-cold/derivation.py', 'basis-entry-cold/basis-ordered-cold/basis-factory-cold/inputs.json', 'basis-entry-cold/basis-ordered-cold/basis-factory-cold/producer-inverses.json', 'basis-entry-cold/basis-ordered-cold/binding.py', 'basis-entry-cold/basis-ordered-cold/build.py', 'basis-entry-cold/basis-ordered-cold/custody-inverse.json', 'basis-entry-cold/basis-ordered-cold/custody.py', 'basis-entry-cold/basis-ordered-cold/derivation.py', 'basis-entry-cold/basis-ordered-cold/inputs.json', 'basis-entry-cold/basis-ordered-cold/producer-inverses.json', 'basis-entry-cold/binding.py', 'basis-entry-cold/build.py', 'basis-entry-cold/custody-inverse.json', 'basis-entry-cold/custody.py', 'basis-entry-cold/derivation.py', 'basis-entry-cold/entry-consumer-inverse.json', 'basis-entry-cold/entry_inverse.py', 'basis-entry-cold/inputs.json', 'basis-entry-cold/producer-inverses.json', 'basis-factory-cold/basis-e891-derivation.py', 'basis-factory-cold/binding.py', 'basis-factory-cold/build.py', 'basis-factory-cold/custody-inverse.json', 'basis-factory-cold/custody.py', 'basis-factory-cold/derivation.py', 'basis-factory-cold/inputs.json', 'basis-factory-cold/producer-inverses.json', 'basis-ordered-cold/basis-factory-cold/basis-e891-derivation.py', 'basis-ordered-cold/basis-factory-cold/binding.py', 'basis-ordered-cold/basis-factory-cold/build.py', 'basis-ordered-cold/basis-factory-cold/custody-inverse.json', 'basis-ordered-cold/basis-factory-cold/custody.py', 'basis-ordered-cold/basis-factory-cold/derivation.py', 'basis-ordered-cold/basis-factory-cold/inputs.json', 'basis-ordered-cold/basis-factory-cold/producer-inverses.json', 'basis-ordered-cold/binding.py', 'basis-ordered-cold/build.py', 'basis-ordered-cold/custody-inverse.json', 'basis-ordered-cold/custody.py', 'basis-ordered-cold/derivation.py', 'basis-ordered-cold/inputs.json', 'basis-ordered-cold/producer-inverses.json', 'binding.py', 'build.py', 'custody-inverse.json', 'custody.py', 'derivation.py', 'entry-consumer-inverse.json', 'entry_inverse.py', 'noalias-consumer-inverse.json', 'noalias_inverse.py', 'producer-inverses.json']
OUTER_ORIGINALS={'build.py': {'bytes': 24916, 'sha256': '47cc7da24eb2d262d3ea52a71fe03340910f2cd172bfda578dcd8ef1794b4e66'}, 'binding.py': {'bytes': 24845, 'sha256': '36e4805a90863f602ad3794a60b98ea6f371e42aa9fe0643c04a4af3aabe088f'}}
OUTER_CHANGED={'build.py': {'main', 'sources', 'preflight', 'source_namespace', 'source_check', 'source_command', 'command_plan', 'execute'}, 'binding.py': {'artifact_bind', 'context_from_top', 'pair', 'bind'}}

def need(value,message):
    if not value:raise AssertionError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def basis():
    directory=HERE/"basis-factory-cold";before={};raws={}
    fields=("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")
    need(directory.resolve(strict=True)==directory,"canonical original factory producer root")
    for name,want in BASIS_FILES.items():
        path=directory/name;a=path.lstat()
        need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and stat.S_IMODE(a.st_mode)==0o644,"original full source mode and independent file")
        before[name]={f:getattr(a,f) for f in fields};raw=path.read_bytes();b=path.lstat()
        need(before[name]=={f:getattr(b,f) for f in fields} and pin(raw)==want,"whole fixed original factory producer")
        raws[name]=raw
    need({p.name for p in directory.iterdir()}==set(BASIS_FILES),"entire original eight-file producer closure")
    path=directory/"derivation.py"
    spec=importlib.util.spec_from_file_location("_final3485_original_factory_derivations",path)
    old=importlib.util.module_from_spec(spec)
    exec(compile(raws["derivation.py"],str(path),"exec",dont_inherit=True,optimize=0),old.__dict__)
    for name,raw in raws.items():
        path=directory/name;a=path.lstat()
        need(path.read_bytes()==raw and before[name]=={f:getattr(a,f) for f in fields},"all complete original source identities unchanged")
    return old

def derive_custody(original):
    old=basis();previous,ancestry=old.derive_custody(original)
    current,inverse=old.basis().transform(previous,[
        ('SOURCE = '+__import__('json').dumps(old.SOURCE),'FACTORY_SOURCE = '+repr(old.SOURCE)+'\nFE_SOURCE = '+repr(FE)+'\nARGUMENT_SOURCE = '+repr(ARGUMENT)+'\nENTRY_SOURCE = '+repr(ENTRY)+'\nSOURCE = '+repr(SOURCE),1),
        ('SUCCESSOR_SOURCE_LOCK = "1d60bd3a227cbb10bb788a2e5e4ac151a219868c0e9081f2bc3c9a9d724caad8"','SUCCESSOR_SOURCE_LOCK = '+repr(SOURCE_LOCK),1),
        (old.PROFILE,PROFILE,1),
        ('CODE_FILES = {"build.py", "custody.py", "derivation.py", "basis-e891-derivation.py", "binding.py", "custody-inverse.json", "producer-inverses.json"}','CODE_FILES = set('+repr(CODE_FILES)+')',1),
        ('heptatorch.factory3485.cold-consumer-inputs.v1','heptatorch.noalias3485.cold-consumer-inputs.v1',1)])
    a,b=old.basis().definitions(previous),old.basis().definitions(current)
    need(set(a)==set(b) and [n for n in a if a[n]!=b[n]]==["bootstrap"],"all original physical custody helper bodies retained")
    return current,{"schema":"heptatorch.noalias3485.custody-complete-inverse.v1","complete_original_factory_custody_inverse":ancestry,"complete_factory_to_final_inverse":inverse,"unchanged_complete_original_helpers":sorted(set(a)-{"bootstrap"}),"only_bootstrap_schema_and_source_lock_changed":True,"historical_binding_executed":False}

def derive_backend(original,previous_adapter):
    old=basis();previous,ancestry=old.derive_backend(original,previous_adapter)
    current,inverse=old.basis().transform(previous,[
        ('Fresh factory3485 cold: complete a7/e891 ancestry and five original source gates.','Fresh final3485 cold: original ancestry plus all complete FE and argument source gates.',1),
        ('"f64-autograd-factory3485-v1"','"f64-autograd-factory3485-noalias-v1"',1),
        ('"hiafactory3485"','"hiafactory3485noalias"',1),
        ('heptatorch.factory3485.source-derived-cold.build.v1','heptatorch.noalias3485.source-derived-cold.build.v1',1),
        ('PASS_SOURCE_DERIVED_FACTORY3485_FRESH_COLD_BUILD_ONLY','PASS_SOURCE_DERIVED_NOALIAS3485_FRESH_COLD_BUILD_ONLY',1),
        ('FAIL_SOURCE_DERIVED_FACTORY3485_FRESH_COLD_BUILD','FAIL_SOURCE_DERIVED_NOALIAS3485_FRESH_COLD_BUILD',1)])
    a,b=old.basis().definitions(original),old.basis().definitions(current)
    need(set(a)==set(b) and all(a[n]==b[n] for n in a if n!="main"),"six complete original helpers and historical parent gate remain unchanged")
    main=next(n for n in ast.parse(current).body if isinstance(n,ast.FunctionDef) and n.name=="main")
    calls=[n.func.id for n in ast.walk(main) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name)]
    need("parent_binding" not in calls and calls.count("_PORTABLE_SOURCE_BINDING")==2 and calls.count("_FACTORY3485_APPLY_SOURCE")==1 and calls.count("_FACTORY3485_SUPPORT")==1,"same original stage sequence and source boundaries")
    return current,{"schema":"heptatorch.noalias3485.complete-builder-chain-inverse.v1","profile":PROFILE,"original":pin(original),"derived":pin(current),"complete_original_factory_builder_chain":ancestry,"complete_final_additional_inverse":inverse,"unchanged_complete_original_helpers":sorted(set(a)-{"main"}),"all_original_stages_budgets_and_artifact_predicates_retained":True,"historical_parent_binding_executed":False,"qualification_transferred":False}

def derive_artifact_reader(original):
    old=basis();previous,ancestry=old.derive_artifact_reader(original)
    current,inverse=old.basis().transform(previous,[
        ('profile = "factory3485_source_derived_cold"','profile = "factory3485_noalias_source_derived_cold"',1),
        ('prefix="hiafactory3485"','prefix="hiafactory3485noalias"',1),
        ('heptatorch.factory3485.actual-native-artifact-binding.v1','heptatorch.noalias3485.actual-native-artifact-binding.v1',1),
        ('PASS_COMPLETE_FRESH3485_FACTORY_NATIVE_ARTIFACTS_ONLY','PASS_COMPLETE_FRESH3485_NOALIAS_NATIVE_ARTIFACTS_ONLY',1)])
    a,b=old.basis().definitions(original),old.basis().definitions(current)
    need(set(a)==set(b) and [n for n in a if a[n]!=b[n]]==["artifact_bind"],"only artifact entry receives explicit final source profile")
    return current,{"schema":"heptatorch.noalias3485.complete-artifact-reader-inverse.v1","complete_original_factory_reader_inverse":ancestry,"complete_final_additional_inverse":inverse,"unchanged_complete_original_helpers":sorted(set(a)-{"artifact_bind"}),"all96_artifacts_and38_actual_inputs_retained":True,"original_f91c_and_original_pair_unmodified":True}

def verify_local_outer(K,directory):
    """Recompute both full producer inverses; no inherited execution is claimed."""
    directory=Path(directory)
    value=K.parse_json(K.read(directory/"producer-inverses.json",mode=0o644)[0])
    need(set(value)=={"schema","files","scope"} and value["schema"]=="heptatorch.noalias3485.outer-producer-inverses.v1" and value["scope"]=="COMPLETE_SOURCE_BYTES_ONLY_NO_EXECUTION_TRANSFER","explicit producer inverse scope")
    need(set(value["files"])==set(OUTER_ORIGINALS),"both complete outer producers")
    old=basis().basis()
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
        need(K.same(pin(recovered),expected),"entire fixed factory producer restored")
        forward,recomputed=old.transform(recovered,[(s["before"],s["after"],s["count"]) for s in proof["stages"]])
        need(forward==current and K.same(recomputed,proof),"all forward and inverse positions independently recomputed")
        before,after=old.definitions(recovered),old.definitions(current)
        need(set(before)==set(after),"complete original function population unchanged")
        changed={n for n in before if before[n]!=after[n]}
        need(changed==OUTER_CHANGED[name] and row["changed_complete_functions"]==sorted(changed) and row["unchanged_complete_functions"]==sorted(set(before)-changed),"all retained complete original helpers and exact changed functions")
    return value

def verify_outer(K,directory):
    directory=Path(directory)
    old=basis()
    original=old.verify_outer(K,directory/"basis-factory-cold")
    current=verify_local_outer(K,directory)
    E=K.load(directory/"noalias_inverse.py","noalias3485_exact_BF_cold_predecessor")
    ordered=E.verify(K,directory)
    return {"complete_entry_predecessor_inverse":ordered,"schema":"heptatorch.noalias3485.complete-outer-producer-chain.v1","complete_original_factory_outer_inverses":original,"complete_final_outer_inverses":current,"qualification_transferred":False}

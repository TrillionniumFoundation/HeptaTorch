#!/usr/bin/env python3
"""Create a separate final-source cold consumer with complete literal inverses."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent
OLD=Path('/workspace/scratch/c10d27f434b9/heptatorch-final3485-source-recovery-c10d-v2/fixed/oldcold')
A7=Path('/workspace/scratch/c10d27f434b9/heptatorch-factory3485-source-c10d-v2/fixed-a7-cold')
SOURCE=Path('/workspace/scratch/c10d27f434b9/heptatorch-final3485-source-recovery-c10d-v2/repository/tools/current_runtime/portable_f64_factory3485_final_source_v1')
OUT=ROOT/'repository/tools/current_runtime/portable_f64_factory3485_final_cold_v1'
PROFILE='SOURCE_DERIVED_FRESH_COLD_3485_FINAL_FE_AND_ARGUMENT'
FINAL={'bytes':11582508,'sha256':'8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f'}
FE={'bytes':11581825,'sha256':'d21a92777d4be709d05872a6d7d838bc8c2016c4106ab634923ce6bcb4b15787'}
FACTORY={'bytes':11574785,'sha256':'97bb8f85f8a969287740d79619f76ae28a9ddccd8d38ecb53111063a59b5585c'}

def need(v,m):
    if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(p,v):
    raw=v if isinstance(v,bytes) else (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)
    p.chmod(0o644);need(p.read_bytes()==raw,'whole output')
def load(p,n):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m
    exec(compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def body(raw,name):
    text=raw.decode();nodes=[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name==name]
    need(len(nodes)==1,'unique full function '+name)
    return ast.get_source_segment(text,nodes[0])

need(not OUT.exists(),'fresh derived consumer')
OUT.mkdir(parents=True)
old=load(OLD/'derivation.py','_final_cold_original_derivation')
trans=old.basis().transform
basis={p.name:pin(p.read_bytes()) for p in sorted(OLD.iterdir())}
need(len(basis)==8,'entire original factory cold closure')
for n in basis:dump(OUT/'basis-factory-cold'/n,(OLD/n).read_bytes())
codefiles={'build.py','binding.py','custody.py','derivation.py','custody-inverse.json','producer-inverses.json'}|{'basis-factory-cold/'+n for n in basis}
source_lock=hashlib.sha256((SOURCE/'inputs.json').read_bytes()).hexdigest()
need(source_lock=='0f67fce8f1a53ed69eeed9e745cb9ade2789508ef473bd267870a78ba66028e7','fixed complete final source consumer')

derivation_header='''"""Final8c cold provenance layered over the unchanged complete factory reader."""
import ast
import hashlib
import importlib.util
import os
from pathlib import Path
import stat
HERE=Path(__file__).resolve().parent
'''
derivation_header+='BASIS_FILES='+repr(basis)+'\n'
for n in ('ORIGINAL_BUILDER','PREVIOUS_ADAPTER','PREVIOUS_BINDING','PREVIOUS_CUSTODY','BASE','PARENT'):
    derivation_header+=n+'='+repr(getattr(old,n))+'\n'
derivation_header+='FACTORY='+repr(FACTORY)+'\nFE='+repr(FE)+'\nSOURCE='+repr(FINAL)+'\nPROFILE='+repr(PROFILE)+'\n'
derivation_header+='SOURCE_LOCK='+repr(source_lock)+'\nCODE_FILES='+repr(sorted(codefiles))+'\n'
derivation_header+='OUTER_ORIGINALS='+repr({n:pin((OLD/n).read_bytes()) for n in ('build.py','binding.py')})+'\n'
derivation_header+='OUTER_CHANGED='+repr({'build.py':{'sources','source_namespace','source_command','command_plan','source_check','preflight','execute','main'},'binding.py':{'artifact_bind','context_from_top','bind','pair'}})+'\n'

derivation_body='''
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
        ('SOURCE = '+repr(old.SOURCE),'FACTORY_SOURCE = '+repr(old.SOURCE)+'\\nFE_SOURCE = '+repr(FE)+'\\nSOURCE = '+repr(SOURCE),1),
        ('SUCCESSOR_SOURCE_LOCK = "1d60bd3a227cbb10bb788a2e5e4ac151a219868c0e9081f2bc3c9a9d724caad8"','SUCCESSOR_SOURCE_LOCK = '+repr(SOURCE_LOCK),1),
        (old.PROFILE,PROFILE,1),
        ('CODE_FILES = {"build.py", "custody.py", "derivation.py", "basis-e891-derivation.py", "binding.py", "custody-inverse.json", "producer-inverses.json"}','CODE_FILES = set('+repr(CODE_FILES)+')',1),
        ('heptatorch.factory3485.cold-consumer-inputs.v1','heptatorch.final3485.cold-consumer-inputs.v1',1)])
    a,b=old.basis().definitions(previous),old.basis().definitions(current)
    need(set(a)==set(b) and [n for n in a if a[n]!=b[n]]==["bootstrap"],"all original physical custody helper bodies retained")
    return current,{"schema":"heptatorch.final3485.custody-complete-inverse.v1","complete_original_factory_custody_inverse":ancestry,"complete_factory_to_final_inverse":inverse,"unchanged_complete_original_helpers":sorted(set(a)-{"bootstrap"}),"only_bootstrap_schema_and_source_lock_changed":True,"historical_binding_executed":False}

def derive_backend(original,previous_adapter):
    old=basis();previous,ancestry=old.derive_backend(original,previous_adapter)
    current,inverse=old.basis().transform(previous,[
        ('Fresh factory3485 cold: complete a7/e891 ancestry and five original source gates.','Fresh final3485 cold: original ancestry plus all complete FE and argument source gates.',1),
        ('"f64-autograd-factory3485-v1"','"f64-autograd-factory3485-final-v1"',1),
        ('"hiafactory3485"','"hiafactory3485final"',1),
        ('heptatorch.factory3485.source-derived-cold.build.v1','heptatorch.final3485.source-derived-cold.build.v1',1),
        ('PASS_SOURCE_DERIVED_FACTORY3485_FRESH_COLD_BUILD_ONLY','PASS_SOURCE_DERIVED_FINAL3485_FRESH_COLD_BUILD_ONLY',1),
        ('FAIL_SOURCE_DERIVED_FACTORY3485_FRESH_COLD_BUILD','FAIL_SOURCE_DERIVED_FINAL3485_FRESH_COLD_BUILD',1)])
    a,b=old.basis().definitions(original),old.basis().definitions(current)
    need(set(a)==set(b) and all(a[n]==b[n] for n in a if n!="main"),"six complete original helpers and historical parent gate remain unchanged")
    main=next(n for n in ast.parse(current).body if isinstance(n,ast.FunctionDef) and n.name=="main")
    calls=[n.func.id for n in ast.walk(main) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name)]
    need("parent_binding" not in calls and calls.count("_PORTABLE_SOURCE_BINDING")==2 and calls.count("_FACTORY3485_APPLY_SOURCE")==1 and calls.count("_FACTORY3485_SUPPORT")==1,"same original stage sequence and source boundaries")
    return current,{"schema":"heptatorch.final3485.complete-builder-chain-inverse.v1","profile":PROFILE,"original":pin(original),"derived":pin(current),"complete_original_factory_builder_chain":ancestry,"complete_final_additional_inverse":inverse,"unchanged_complete_original_helpers":sorted(set(a)-{"main"}),"all_original_stages_budgets_and_artifact_predicates_retained":True,"historical_parent_binding_executed":False,"qualification_transferred":False}

def derive_artifact_reader(original):
    old=basis();previous,ancestry=old.derive_artifact_reader(original)
    current,inverse=old.basis().transform(previous,[
        ('profile = "factory3485_source_derived_cold"','profile = "factory3485_final_source_derived_cold"',1),
        ('prefix="hiafactory3485"','prefix="hiafactory3485final"',1),
        ('heptatorch.factory3485.actual-native-artifact-binding.v1','heptatorch.final3485.actual-native-artifact-binding.v1',1),
        ('PASS_COMPLETE_FRESH3485_FACTORY_NATIVE_ARTIFACTS_ONLY','PASS_COMPLETE_FRESH3485_FINAL_NATIVE_ARTIFACTS_ONLY',1)])
    a,b=old.basis().definitions(original),old.basis().definitions(current)
    need(set(a)==set(b) and [n for n in a if a[n]!=b[n]]==["artifact_bind"],"only artifact entry receives explicit final source profile")
    return current,{"schema":"heptatorch.final3485.complete-artifact-reader-inverse.v1","complete_original_factory_reader_inverse":ancestry,"complete_final_additional_inverse":inverse,"unchanged_complete_original_helpers":sorted(set(a)-{"artifact_bind"}),"all96_artifacts_and38_actual_inputs_retained":True,"original_f91c_and_original_pair_unmodified":True}

'''
# Dict literals in the original custody use JSON quoting. This anchor is exact.
derivation_body=derivation_body.replace("'SOURCE = '+repr(old.SOURCE)","'SOURCE = '+__import__('json').dumps(old.SOURCE)")
verify=body((OLD/'derivation.py').read_bytes(),'verify_outer')
verify=verify.replace('def verify_outer(', 'def verify_local_outer(').replace('heptatorch.factory3485.outer-producer-inverses.v1','heptatorch.final3485.outer-producer-inverses.v1')
verify=verify.replace('old=basis()','old=basis().basis()').replace('entire fixed e891 producer restored','entire fixed factory producer restored')
derivation_body+=verify+'\n\n'+'''def verify_outer(K,directory):
    directory=Path(directory)
    old=basis()
    original=old.verify_outer(K,directory/"basis-factory-cold")
    current=verify_local_outer(K,directory)
    return {"schema":"heptatorch.final3485.complete-outer-producer-chain.v1","complete_original_factory_outer_inverses":original,"complete_final_outer_inverses":current,"qualification_transferred":False}
'''
dump(OUT/'derivation.py',(derivation_header+derivation_body).encode())
D=load(OUT/'derivation.py','_final3485_generated_derivations')
custody,custody_proof=D.derive_custody((A7/'custody.py').read_bytes())
dump(OUT/'custody.py',custody);dump(OUT/'custody-inverse.json',custody_proof)

# The following blocks supply explicit complete function replacements.
edits={'build.py':[],'binding.py':[]}
current={n:(OLD/n).read_bytes() for n in edits}
def edit(name,before,after,count=1):
    global current
    current[name],_=trans(current[name],[(before,after,count)])
    edits[name].append((before,after,count))
def function(name,which,replacement):edit(name,body(current[name],which),replacement.rstrip())

function('build.py','sources','''def sources(parent_consumer, source_package, prepared, successor_consumer, successor_prepared, successor_module, parent_report_sha256, successor_report_sha256, expected_lock_sha256):
    """Read all fixed source ancestry without executing a permanent audit hook."""
    K=custody()
    paths={n:canonical(K,p) for n,p in (("parent_consumer",parent_consumer),("source_package",source_package),("prepared",prepared),("successor_consumer",successor_consumer),("successor_prepared",successor_prepared),("successor_module",successor_module))}
    _,own=K.bootstrap(HERE,expected_lock_sha256)
    D=K.load(HERE/"derivation.py","final3485_complete_cold_derivations")
    original_custody=K.read(paths["parent_consumer"]/"custody.py",D.PREVIOUS_CUSTODY,0o644)[0]
    derived_custody,custody_inverse=D.derive_custody(original_custody)
    K.need(K.read(HERE/"custody.py")[0]==derived_custody and K.same(K.parse_json(K.read(HERE/"custody-inverse.json")[0]),custody_inverse),"whole a7/e891/factory/final custody inverse")
    outer_inverses=D.verify_outer(K,HERE)
    raw,report_record=K.read(paths["successor_prepared"]/"report.json",mode=0o644)
    K.need(type(successor_report_sha256) is str and len(successor_report_sha256)==64 and K.pin(raw)["sha256"]==successor_report_sha256,"caller-pinned actual complete final3485 source report")
    report=K.parse_json(raw)
    K.read(paths["successor_consumer"]/"common.py",SUCCESSOR_COMMON,0o644)
    C=K.load(paths["successor_consumer"]/"common.py","final3485_fixed_source_common")
    K.need(report["schema"]==C.SCHEMA and report["status"]==C.STATUS and report["profile"]==C.PROFILE and report["successor_cold_profile"]==K.PROFILE,"complete actual final3485 source profile")
    for name,want in (("source",K.SOURCE),("fe_source",K.FE_SOURCE),("factory_source",K.FACTORY_SOURCE),("parent_source",K.E891_SOURCE),("base_source",K.PARENT_SOURCE)):
        K.need(K.same(report[name],want),"all five independent whole-source roles: "+name)
    for name,want in (("functions",3485),("units",30),("complete_base_source_input_count",77),("original_direct_source_roles",33),("inherited_admission_callees",193),("complete_factory_source_gates",5),("fixed_factory_producer_files",9),("original_writer_files",4),("complete_final_source_stages",8),("complete_final_cli_readbacks_required",7),("fixed_added_source_files",54)):
        K.need(type(report[name]) is int and report[name]==want,"complete original and added source population "+name)
    for name in C.FALSE_FLAGS:K.need(report[name] is False,"no source-to-native qualification transfer")
    for name,p in (("parent_consumer",paths["parent_consumer"]),("parent_source_package",paths["source_package"]),("parent_prepared",paths["prepared"]),("successor_module",paths["successor_module"]),("consumer_package",paths["successor_consumer"])):
        K.need(report[name]==str(p),"exact caller source role "+name)
    K.need(report["expected_parent_report_sha256"]==parent_report_sha256 and report["consumer_lock_sha256"]==K.SUCCESSOR_SOURCE_LOCK,"actual original and successor source locks")
    for name in ("e891_consumer","e891_prepared","e891_module","writer_basis","factory_consumer","fe_module","fe_basis","argument_module","compatibility_module"):
        paths[name]=canonical(K,Path(report[name]))
    paths["argument_controls"]=Path(report["argument_controls"])
    K.read(paths["argument_controls"],mode=0o644)
    parent_K,F,original_source,source_consumers=C.bootstrap(paths["parent_consumer"],paths["factory_consumer"],K.SUCCESSOR_SOURCE_LOCK)
    S=K.load(paths["successor_consumer"]/"source.py","final3485_fixed_complete_source_interface")
    e891_report_sha256=report["expected_e891_report_sha256"]
    namespace={n:paths[n] for n in ("parent_consumer","e891_consumer","e891_prepared","e891_module","successor_module","writer_basis","factory_consumer","fe_module","fe_basis","argument_module","argument_controls","compatibility_module")}
    source_args=types.SimpleNamespace(**namespace,parent_source_package=paths["source_package"],parent_prepared=paths["prepared"],expected_parent_report_sha256=parent_report_sha256,expected_e891_report_sha256=e891_report_sha256,expected_inputs_sha256=K.SUCCESSOR_SOURCE_LOCK,expected_report_sha256=successor_report_sha256,output=paths["successor_prepared"],verify=True,result_output=None)
    complete_inputs,e891_report=S.snapshots(C,parent_K,F,original_source,source_args,source_consumers)
    K.need(K.same(complete_inputs,report["inputs_before"]) and K.same(complete_inputs,report["inputs_after"]),"all77 base inputs, e89118, factory9, writers4 and all54 final source inputs")
    copied=S.copied_inputs(C,parent_K,F,paths["successor_prepared"])
    K.need(K.same(copied,report["copied_inputs"]),"all original and added physical source copies")
    factory,factory_record=S.original_result(C,parent_K,F,original_source,source_args)
    K.need(K.same(factory,report["complete_original_factory_result"]) and K.same(factory_record,report["original_factory_report"]),"complete original factory admission unchanged inside final source profile")
    output_census=K.census(paths["successor_prepared"])
    K.need(set(output_census)==set(report["output_census_before_report"])|{"report.json"} and K.same({n:r for n,r in output_census.items() if n!="report.json"},report["output_census_before_report"]),"entire final source output population and original physical identities")
    original_path=paths["prepared"]/"source/repository/tools/current_runtime/typed_overlap_training3476_v1/build.py"
    original_raw=K.read(original_path,D.ORIGINAL_BUILDER,0o644)[0]
    adapter_raw=K.read(paths["parent_consumer"]/"builder_adapter.py",D.PREVIOUS_ADAPTER,0o644)[0]
    derived,inverse=D.derive_backend(original_raw,adapter_raw)
    _,artifact_inverse=D.derive_artifact_reader(K.read(paths["parent_consumer"]/"binding.py",D.PREVIOUS_BINDING,0o644)[0])
    return {"paths":{n:str(p) for n,p in paths.items()},"parent_report_sha256":parent_report_sha256,"e891_report_sha256":e891_report_sha256,"successor_report_sha256":successor_report_sha256,"consumer_lock_sha256":expected_lock_sha256,"consumer_inputs":own,"source_consumers":source_consumers,"complete_source_inputs":complete_inputs,"complete_e891_report":e891_report,"complete_original_factory_report":factory,"copied_source_inputs":copied,"successor_report_record":report_record,"successor_report":report,"successor_output_census":output_census,"whole_builder_inverse":inverse,"whole_custody_inverse":custody_inverse,"whole_artifact_reader_inverse":artifact_inverse,"whole_outer_producer_inverses":outer_inverses},derived,original_raw
''')

function('build.py','source_namespace','''def source_namespace(context):
    p=context["paths"]
    values={name:Path(p[name]) for name in ("parent_consumer","e891_consumer","e891_prepared","e891_module","successor_module","writer_basis","factory_consumer","fe_module","fe_basis","argument_module","argument_controls","compatibility_module")}
    return types.SimpleNamespace(**values,parent_source_package=Path(p["source_package"]),parent_prepared=Path(p["prepared"]),expected_parent_report_sha256=context["parent_report_sha256"],expected_e891_report_sha256=context["e891_report_sha256"],expected_inputs_sha256=custody().SUCCESSOR_SOURCE_LOCK,expected_report_sha256=context["successor_report_sha256"],output=Path(p["successor_prepared"]),verify=True,result_output=None)
''')

function('build.py','source_command','''def source_command(context, python, result_path):
    a=source_namespace(context)
    argv=[python,"-I","-S","-B",str(Path(context["paths"]["successor_consumer"])/"source.py")]
    for name in ("parent_consumer","parent_source_package","parent_prepared","e891_consumer","e891_prepared","e891_module","successor_module","writer_basis","factory_consumer","fe_module","fe_basis","argument_module","argument_controls","compatibility_module","expected_parent_report_sha256","expected_e891_report_sha256","expected_inputs_sha256","expected_report_sha256","output"):
        argv.extend(["--"+name.replace("_","-"),str(getattr(a,name))])
    return argv+["--verify","--result-output",str(result_path)]
''')

function('build.py','source_check','''def source_check(K, context, value):
    K.need(value["schema"]=="heptatorch.final3485.complete-source-replay.v2" and value["status"]=="PASS_COMPLETE_FINAL3485_SOURCE_REPLAY_ONLY" and value["profile"]=="SOURCE_DERIVED3485_FINAL_FE_AND_ARGUMENT_SOURCE_ONLY","actual complete independent final source replay")
    for name,want in (("source",K.SOURCE),("fe_source",K.FE_SOURCE),("factory_source",K.FACTORY_SOURCE),("parent_source",K.E891_SOURCE),("base_source",K.PARENT_SOURCE)):
        K.need(K.same(value[name],want),"all complete five-source boundaries: "+name)
    K.need(value["all_original_fields_and_physical_identities_equal"] is True and K.same(value["complete_original_result"],context["successor_report"]),"every actual source-admission field independently recomputed")
    for name in ("compiler_executed","native_application_executed","Torch_executed","historical_parent_binding_executed","historical_qualification_transferred","runtime_qualified","full_argument_domain_qualification","full_pytorch_rewrite_complete"):
        K.need(value[name] is False,"source replay scope "+name)
    original=value["complete_original_factory_replay"]
    K.need(original["status"]=="PASS_COMPLETE_FACTORY3485_SOURCE_REPLAY_ONLY" and original["all_original_fields_and_physical_identities_equal"] is True and K.same(original["complete_original_result"],context["complete_original_factory_report"]),"entire original factory and ancestor replay retained")
    K.need(set(original["all_five_original_cli_readbacks"])=={"source","writer-routes","source-relations","writer-controls","dispatch-domain"},"all five original factory CLI readbacks")
    final=value["all_final_source_cli_readbacks"]
    K.need(set(final["original_cli_readbacks"])=={"fe-source","fe-relations","fe-domain","fe-controls","argument-source","argument-controls","final-fe-domain"},"all seven complete final original CLI readbacks")
    K.need(final["complete_version_inverse"]["status"]=="PASS_COMPLETE_ARGUMENT_VERSION_DERIVATION_REPLAY_ONLY","full original version compatibility readback")
    return value
''')

# Schema/profile/prefix changes are independent explicit literal stages.
for name in ('build.py','binding.py'):
    edit(name,'CUSTODY_SHA256 = "'+pin((OLD/'custody.py').read_bytes())['sha256']+'"','CUSTODY_SHA256 = '+repr(pin(custody)['sha256']))
    replacements=[('heptatorch.factory3485.','heptatorch.final3485.'),('PASS_SOURCE_DERIVED_FACTORY3485_','PASS_SOURCE_DERIVED_FINAL3485_'),('FAIL_SOURCE_DERIVED_FACTORY3485_','FAIL_SOURCE_DERIVED_FINAL3485_'),('PASS_COMPLETE_SOURCE_DERIVED_FACTORY3485_','PASS_COMPLETE_SOURCE_DERIVED_FINAL3485_'),('PASS_COMPLETE_FACTORY3485_NATIVE_ARTIFACTS_ONLY','PASS_COMPLETE_FINAL3485_NATIVE_ARTIFACTS_ONLY'),('PASS_COMPLETE_FRESH3485_FACTORY_NATIVE_ARTIFACTS_ONLY','PASS_COMPLETE_FRESH3485_FINAL_NATIVE_ARTIFACTS_ONLY'),('"factory3485_source_derived_cold"','"factory3485_final_source_derived_cold"'),('"f64-autograd-factory3485-v1"','"f64-autograd-factory3485-final-v1"'),('"hiafactory3485"','"hiafactory3485final"')]
    for left,right in replacements:
        count=current[name].count(left.encode())
        if count:edit(name,left,right,count)
edit('build.py','SUCCESSOR_COMMON = '+repr(old.PARENT) if False else 'SUCCESSOR_COMMON = {"bytes": 9765, "sha256": "dd4d6f6143ce06b35de0f8661c4714a5e05a0ac505ce86daf242f94d89b84c15"}', 'SUCCESSOR_COMMON = '+repr(pin((SOURCE/'common.py').read_bytes())))
edit('build.py','Build factory3485 after isolated complete77, e891 and five original factory source gates.','Build final3485 after the complete original ancestry and all FE/rank source gates.')
edit('binding.py','Complete factory3485 binding; its permanent source audit hooks require a dedicated reader process.','Complete final3485 binding; full source replay requires a dedicated reader process.')

# The original a7 composition is validated by the unchanged factory helper.
edit('build.py','S = K.load(Path(p["successor_consumer"]) / "source.py", "e891_cold_composition_interface")','S = K.load(Path(p["factory_consumer"]) / "source.py", "final3485_original_factory_composition_interface")')
edit('build.py','C = K.load(Path(p["successor_consumer"]) / "common.py", "e891_cold_composition_common")','C = K.load(Path(p["factory_consumer"]) / "common.py", "final3485_original_factory_composition_common")')
edit('build.py','"all current consumers, original77, e89118, factory9, writers4 and complete source results unchanged"','"all current consumers, original77, e89118, factory9, writers4 and additional54 complete source results unchanged"')

role_fields=[('original_factory_consumer_package','factory_consumer'),('fe_module_root','fe_module'),('fe_basis_root','fe_basis'),('argument_module_root','argument_module'),('argument_controls_source','argument_controls'),('compatibility_module_root','compatibility_module')]
insert=', '.join(repr(field)+': p['+repr(role)+']' for field,role in role_fields)
edit('build.py','"original_writer_basis_root": p["writer_basis"],','"original_writer_basis_root": p["writer_basis"], '+insert+',')
edit('build.py','"actual_successor_admission_callees": 193,','"actual_successor_admission_callees": 193, "complete_final_source_stages": 8, "complete_final_cli_readbacks": 7, "additional_final_source_files": 54, "factory_source": K.FACTORY_SOURCE, "fe_source": K.FE_SOURCE,')
edit('binding.py','("original_writer_basis_root","writer_basis")):', '("original_writer_basis_root","writer_basis"),'+','.join(repr(pair) for pair in role_fields)+'):')
edit('binding.py','("actual_successor_admission_callees", 193)):', '("actual_successor_admission_callees", 193), ("complete_final_source_stages", 8), ("complete_final_cli_readbacks", 7), ("additional_final_source_files", 54)):')
edit('binding.py','    K.need(top["historical_parent_native_binding"]', '    K.need(K.same(top["factory_source"], K.FACTORY_SOURCE) and K.same(top["fe_source"], K.FE_SOURCE), "entire original factory and FE source identities")\n    K.need(top["historical_parent_native_binding"]')
edit('binding.py','"actual_successor_admission_callees": 193,','"actual_successor_admission_callees": 193, "complete_final_source_stages": 8, "complete_final_cli_readbacks": 7, "additional_final_source_files": 54, "factory_source": K.FACTORY_SOURCE, "fe_source": K.FE_SOURCE,')

# Keep every API, helper, budget, object and process predicate of the old reader.
proofs={}
for name,changes in edits.items():
    output,proof=trans((OLD/name).read_bytes(),changes)
    need(output==current[name],'whole repeated forward construction')
    a,b=old.basis().definitions((OLD/name).read_bytes()),old.basis().definitions(output)
    changed={n for n in a if a[n]!=b[n]}
    need(set(a)==set(b) and changed==D.OUTER_CHANGED[name], 'only declared complete functions changed: '+name+' '+repr(changed))
    proofs[name]=dict(inverse=proof,unchanged_complete_functions=sorted(set(a)-changed),changed_complete_functions=sorted(changed))
    dump(OUT/name,output)
dump(OUT/'producer-inverses.json',dict(schema='heptatorch.final3485.outer-producer-inverses.v1',files=proofs,scope='COMPLETE_SOURCE_BYTES_ONLY_NO_EXECUTION_TRANSFER'))
K=load(OUT/'custody.py','_final3485_actual_custody')
lock=dict(schema='heptatorch.final3485.cold-consumer-inputs.v1',profile=PROFILE,
    source_lock_sha256=K.SOURCE_LOCK,parent_consumer_lock_sha256=K.PARENT_CONSUMER_LOCK,
    successor_source_lock_sha256=K.SUCCESSOR_SOURCE_LOCK,
    files={n:pin((OUT/n).read_bytes()) for n in sorted(codefiles)})
dump(OUT/'inputs.json',lock)
K.bootstrap(OUT,pin((OUT/'inputs.json').read_bytes())['sha256'])
D.verify_outer(K,OUT)
for p in OUT.rglob('*.py'):ast.parse(p.read_bytes(),str(p))
dump(ROOT/'generation.json',dict(status='PASS_COMPLETE_FINAL_COLD_PRODUCER_INVERSES_SOURCE_ONLY',files={p.relative_to(OUT).as_posix():pin(p.read_bytes()) for p in sorted(OUT.rglob('*')) if p.is_file()},original_factory_profile_unchanged=True,compiler_executed=False,native_application_executed=False,Torch_executed=False,complete_final_source_preparation_executed=False))
print(json.dumps({'status':'PASS_COMPLETE_FINAL_COLD_PRODUCER_INVERSES_SOURCE_ONLY','output':str(OUT),'lock':pin((OUT/'inputs.json').read_bytes())},sort_keys=True))


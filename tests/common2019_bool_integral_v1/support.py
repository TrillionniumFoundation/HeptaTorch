"""Current2019 build/source admission around unchanged Bool27 and Integral24."""
import ast
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import sys
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
FILES=("README.md","gate.py","profile.py","read_record.py","run.py","source-proof.json","support.py")
SUM_ADAPTER_SHA="05a3c1cae7f173da0407216a2071f5e7aaf4160609dfaf5a60f1a7f33e51f278"
QUALIFIER_SHA="fbf7fb0eef2d0436cce8a0ba01113b8ae5bede307c2c059dbf6ef722c6514b61"
_captures=[]
_capture_errors=[]

def need(ok,message):
    if not ok: raise ValueError(message)

def sha(raw): return hashlib.sha256(raw).hexdigest()

def read(path,pin=None):
    path=Path(path)
    need(path.is_file() and not path.is_symlink(),"regular input")
    before=path.stat();raw=path.read_bytes();after=path.stat()
    fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
    need(fields(before)==fields(after) and (pin is None or sha(raw)==pin),"stable entire input:"+str(path))
    return raw

def load(path,name,pin=None,raw=None):
    path=Path(path);raw=read(path,pin) if raw is None else raw
    module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module

def dump(path,value):
    with Path(path).open("x") as stream:
        json.dump(value,stream,indent=2,sort_keys=True,allow_nan=False);stream.write("\n")

def inventory():
    need({x.name for x in HERE.iterdir() if x.is_file()}==set(FILES),"entire independent producer census")
    return {n:dict(bytes=len(raw),sha256=sha(raw)) for n in FILES for raw in (read(HERE/n),)}

def sum_adapter():
    a=load(ROOT/"tests/common2019_sum_f32_v1/adapter.py","historical2019_sum_adapter",SUM_ADAPTER_SHA)
    proof=json.loads(read(HERE/"source-proof.json"))
    need(a.inventory()==proof["sum_producer_files"],"all seven frozen Sum source adapters")
    return a

def current_profile():
    a=sum_adapter()
    return a.load(ROOT/"tests/common2019_sum_f32_v1/profile.py","historical2019_actual_build_profile")

def source_binding():
    a=sum_adapter()
    return a.load(ROOT/"tests/common2019_sum_f32_v1/source_binding.py","historical2019_actual_source_binding")

def verify_sources():
    proof=json.loads(read(HERE/"source-proof.json"))
    for name,row in proof["derived_sources"].items():
        actual=read(HERE/name,row["derived_sha256"])
        original=read(ROOT/row["original_path"],row["original_sha256"])
        inverse=actual
        for edit in reversed(row["edits"]):
            before,after=edit["before"].encode(),edit["after"].encode()
            need(inverse.count(after)==1,"single declared whole-source inverse")
            inverse=inverse.replace(after,before,1)
        need(inverse==original,"entire unchanged historical source reconstructed")
        a,b=ast.parse(original),ast.parse(actual)
        need(len(a.body)==len(b.body),"complete original AST population")
        changed=[]
        for x,y in zip(a.body,b.body):
            if ast.dump(x,include_attributes=False)==ast.dump(y,include_attributes=False):continue
            if isinstance(x,ast.FunctionDef) and isinstance(y,ast.FunctionDef):
                need(x.name==y.name,"same adapted definition");changed.append(x.name)
            elif isinstance(x,ast.Assign) and isinstance(y,ast.Assign):
                need(ast.dump(x.targets[0])==ast.dump(y.targets[0]),"same profile assignment")
                changed.append("assignment:"+x.targets[0].id)
            else:raise ValueError("undeclared historical top-level change")
        need(sorted(changed)==sorted(row["changed_AST"]),"only exact dependency/identity definitions changed")
    return proof

def fusion():
    a=sum_adapter();binding=source_binding()
    original=a.read(ROOT/"tests/sum_f32_review/fusion_support.py",a.SUPPORT_SHA)
    edits=[
        ("complete actual build","return load(ROOT / 'tools/current_runtime/qualification.py', 'fusion_current_profile')",
         "return load(ROOT / 'tests/common2019_sum_f32_v1/profile.py', 'fusion_current_profile')"),
        ("actual population","profile.FUNCTIONS == 800 and profile.UNITS == 15","profile.FUNCTIONS == 2019 and profile.UNITS == 37"),
        ("complete source inverse","    historical700, outer_proof = outer.restore_source(source, inputs.bind)\n",
         "    canonical, actual_current_inverse = current_source_binding.restore_canonical(source, inputs.bind)\n"
         "    historical700, outer_proof = outer.restore_source(canonical, inputs.bind)\n"),
        ("separate actual identity","        actual_functions=800, historical_functions=700, historical_count_binding_separated=True,\n",
         "        actual_functions=2019, historical_functions=700, actual_current_source_inverse=actual_current_inverse, historical_count_binding_separated=True,\n")]
    derived,proof=a.derive(original,edits,{"current_profile","source_inverse"})
    module=types.ModuleType("historical2019_fusion_support")
    module.__file__=str(ROOT/"tests/sum_f32_review/fusion_support.py")
    module.current_source_binding=binding
    exec(compile(derived,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
    module.current2019_whole_source_proof=proof
    return module

def observe(observer,owner,config):
    binding=source_binding()
    original=observer.Native.capture_owner
    def capture(instance,label):
        snapshot,reference,raw=original(instance,label)
        try:
            domain=binding.verify_observed_domain(snapshot)
        except BaseException as failure:
            _capture_errors.append(dict(label=label,type=type(failure).__name__,message=str(failure)))
            raise
        _captures.append(dict(index=len(_captures),label=label,owner_reference=reference,
            record_directory=str(instance.observation_output.resolve()),raw_bytes=len(raw),
            raw_sha256=sha(raw),domain=domain))
        return snapshot,reference,raw
    observer.Native.capture_owner=capture

def finish(config,code,error):
    dump(Path(config["original_output"]).parent/"current-source-captures.json",
         dict(schema="heptatorch.common2019.bool-integral.observed-source-domain.v1",
              producer_files=inventory(),suite=config["suite"],original_worker_exit=code,
              captures=_captures,capture_errors=_capture_errors,error=error,
              original_full_Owner_called_first=True,original_64bit_numeric_predicates_unchanged=True))

def original_reader(inputs=None):
    if inputs is not None:
        for n in FILES:inputs.bind(HERE/n)
    profile=load(HERE/"profile.py","historical2019_qualified_profile")
    old=sys.modules.get("profile")
    sys.modules["profile"]=profile
    try:return load(HERE/"run.py","historical2019_original_report_reader")
    finally:
        if old is None:sys.modules.pop("profile",None)
        else:sys.modules["profile"]=old

def qualifier():
    original=read(ROOT/"tests/current_runtime_admission.py",QUALIFIER_SHA)
    tree=ast.parse(original)
    names=("require","sha","historical_reader","complete_exit","complete_runner","qualify_historical")
    found={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names}
    need(set(found)==set(names),"all original historical qualifier definitions")
    text="\n\n".join(ast.get_source_segment(original.decode(),found[n]) for n in names)+"\n"
    a=sum_adapter()
    derived,proof=a.derive(text.encode(),[("exact independent actual reader",
        "directory = Path(repository) / 'tests/current_runtime_historical'",
        "directory = Path(repository) / 'tests/common2019_bool_integral_v1'")],{"historical_reader"})
    p=current_profile()
    mod=types.ModuleType("historical2019_complete_original_qualifier")
    mod.__file__=str(ROOT/"tests/current_runtime_admission.py")
    mod.__dict__.update(json=json,hashlib=hashlib,Path=Path,sys=sys,importlib=__import__("importlib"),
        SOURCE=p.SOURCE,IMAGE=p.IMAGE,FUNCTIONS=p.FUNCTIONS,UNITS=p.UNITS if hasattr(p,"UNITS") else 37)
    exec(compile(derived,mod.__file__,"exec",dont_inherit=True,optimize=0),mod.__dict__)
    proof.update(whole_original_file_sha256=QUALIFIER_SHA,selected_definitions=list(names),
                 all_original_numerical_Owner_denominator_and_failure_predicates_unchanged=True)
    return mod,proof

def inputs():
    a=sum_adapter()
    c=a.load(ROOT/"tests/sum_f32_review/common.py","historical2019_inputs",
        "7784ea8a57ea02adac975a69f0aeccb825b87a51989608dfac710e97e223f2c7")
    return c.Inputs()

def source_proof(source,custody):
    b=source_binding();raw=custody.bind(source,b.SOURCE)
    restored,proof=b.restore_canonical(raw,custody.bind)
    _,actual=b.functions(raw,2019);_,original=b.functions(restored,800)
    changed={n for n in original if original[n]!=actual[n]};added=set(actual)-set(original)
    roots=json.loads(read(HERE/"source-proof.json"))["numeric_roots"]
    rows={}
    for name,expected in roots.items():
        old=b.closure(original,name);current=b.closure(actual,name)
        row=dict(original_dependencies=len(old),current_dependencies=len(current),
                 changed=sorted(current&changed),added=sorted(current&added),
                 whole_numeric_root_unchanged=original[name]==actual[name])
        need(row==expected,"complete Bool/Integral current dependency census")
        need(set(row["changed"])<=b.CHANGED_CLOSURE,"all changed routes covered by exact bounded proof")
        need(row["whole_numeric_root_unchanged"],"whole original Bool/Integral numerical root")
        rows[name]=row
    return dict(current2019_inverse=proof,original_numeric_roots=rows)

def replay_owner(record,config,custody):
    captures=json.loads(custody.bind(record/"current-source-captures.json"))
    need(captures["producer_files"]==inventory() and captures["suite"]==config["suite"]
         and captures["original_worker_exit"]==1 and captures["capture_errors"]==[]
         and captures["error"] is None and captures["captures"],"all actual Owner source observations")
    profile=load(HERE/"profile.py","historical2019_replay_profile")
    folder=Path(config["profile_directory"])
    proof=json.loads(custody.bind(folder/"source-proof.json",config["source_proof_sha256"]))
    for name,row in proof["files"].items():custody.bind(folder/name,row["derived_sha256"])
    sys.path.insert(0,str(folder/"bool"))
    native=profile.load_module(folder/"bool/native.py","native")
    original_adapter=sys.modules["owner_adapter"]
    observer,owner,_=original_adapter.make_observer(ROOT,custody,profile.SOURCE,profile.IMAGE)
    binding=source_binding();cache={};seen=set()
    for i,row in enumerate(captures["captures"]):
        need(row["index"]==i and row["raw_bytes"]>=0,"complete ordered original Owner observations")
        ref=row["owner_reference"]
        need(set(ref)=={"label","frame","pointer","length","sha256","verified_summary"}
             and ref["label"]==row["label"] and ref["length"]==row["raw_bytes"]
             and ref["sha256"]==row["raw_sha256"],"whole original Owner reference")
        session=Path(row["record_directory"]).resolve(strict=True)
        session.relative_to(record/"original")
        path=session/"complete-owner"/(row["raw_sha256"]+".bin.xz")
        seen.add(path);key=(path,ref["pointer"])
        if key not in cache:
            packed=custody.bind(path);decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
            raw=decoder.decompress(packed)
            need(decoder.eof and not decoder.unused_data and len(raw)==row["raw_bytes"]
                 and sha(raw)==row["raw_sha256"],"full original Owner bytes/CRC/EOF")
            snapshot=owner.decode_owner(raw,ref["pointer"])
            cache[key]=(owner.verify_snapshot(snapshot),binding.verify_observed_domain(snapshot))
        summary,domain=cache[key]
        need(summary==ref["verified_summary"] and domain==row["domain"],"original complete Owner verifier independently reexecuted")
        need((row["raw_bytes"]==0) is domain["empty_owner"],"original initial empty Owner retained")
    need(seen==set((record/"original").rglob("complete-owner/*.bin.xz")),"all original Owner CAS consumed")
    return dict(observations=len(captures["captures"]),unique_blobs=len(seen),
        original_snapshot_verifier_reexecuted=True,full_transition_recomputed_claim_changed=False)

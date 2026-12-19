"""Complete immutable source/function and actual3845 admission bindings."""
import ast,hashlib,importlib.util,json,math,os,stat,struct,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=12613081,sha256="096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6")
NATIVE=dict(bytes=13402112,sha256="033efae27a773e81c8e939431571ad4e92be5ac0e37767a89297a016ff463d67")
def need(x,m):
    if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(v if isinstance(v,bytes)else encode(v))
    p.chmod(0o644)
def ident(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    sys.modules[name]=m;spec.loader.exec_module(m);return m
def successor_original_check():
    original=load(HERE/"basis3844-original/support.py","complete_original3844_support")
    original_gate=original.source_check()
    records=json.loads((HERE/"successor-whole-inverse.json").read_bytes())
    need(set(records)=={"support.py","run_join_controls.py","source_check.py","README.md"},"exact successor file set")
    for name,row in records.items():
        before=(HERE/"basis3844-original"/name).read_bytes();after=(HERE/name).read_bytes()
        need(pin(before)==row["original"] and pin(after)==row["current"],"whole original/current source pins")
        forward=before.decode();reverse=after.decode()
        for e in row["edits"]:
            need(forward.count(e["before"])==e["occurrences"],"whole successor forward occurrence")
            forward=forward.replace(e["before"],e["after"])
        for e in reversed(row["edits"]):
            need(reverse.count(e["after"])==e["occurrences"],"whole successor inverse occurrence")
            reverse=reverse.replace(e["after"],e["before"])
        need(forward.encode()==after and reverse.encode()==before,"both complete source directions")
    return dict(original_gate=original_gate,whole_file_inverses=sorted(records),
        original_resource_address_limit_bytes=24<<20,original_session_timeout_seconds=120,
        original_mathematical_and_transaction_functions_unchanged=True)
def source_check():
    successor=successor_original_check()
    raw=(HERE/"source-index.json").read_bytes();index=json.loads(raw)
    actual={p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}
    need(actual==set(index["files"])|{"source-index.json"},"entire frozen source population")
    for name,want in index["files"].items():
        p=HERE/name;s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()and stat.S_IMODE(s.st_mode)==0o644,"ordinary frozen source")
        need(pin(p.read_bytes())==want,"entire frozen source "+name)
    inverse=json.loads((HERE/"gate-wire-inverse.json").read_bytes())
    old=(HERE/"basis1437/gate.py").read_text();current=(HERE/"gate194.py").read_text();restored=current
    for e in reversed(inverse["edits"]):
        need(restored.count(e["after"])==e["count"],"complete inverse occurrence")
        restored=restored.replace(e["after"],e["before"])
    need(restored==old,"entire1437 gate recovered")
    for e in inverse["edits"]:
        need(old.count(e["before"])==e["count"],"complete forward occurrence");old=old.replace(e["before"],e["after"])
    need(old==current,"entire194 gate independently rederived")
    return dict(status="PASS_COMPLETE_SOURCE_AND_ORIGINAL_GATE_INVERSE",source_index=pin(raw),files=len(index["files"]),successor=successor,native_executed=False,Torch_executed=False)
def functions(path,names,namespace):
    raw=Path(path).read_text();tree=ast.parse(raw)
    chosen=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names]
    need({n.name for n in chosen}==set(names),"all requested complete definitions")
    exec(compile(ast.Module(body=chosen,type_ignores=[]),str(path),"exec",dont_inherit=True,optimize=0),namespace)
    return {n.name:pin(ast.get_source_segment(raw,n).encode())for n in chosen}
def framework():
    N=load(HERE/"basis1437/native.py","cumprod3844_original_native")
    A=load(HERE/"basis1437/arena.py","cumprod3844_original_arena")
    wire,observe=N.framework()
    raw=(HERE/"gate194.py").read_text();tree=ast.parse(raw)
    selected=[n for n in tree.body if isinstance(n,ast.FunctionDef)or(isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id in{"ACTIONS","SNAPSHOT_FIELDS","MASK"}for t in n.targets))]
    scope=dict(native=N,arena=A,need=N.need,sha=N.sha,digest=N.digest,math=math,struct=struct,HERE=HERE)
    exec(compile(ast.Module(body=selected,type_ignores=[]),str(HERE/"gate194.py"),"exec",dont_inherit=True,optimize=0),scope)
    return N,A,wire,observe,types.SimpleNamespace(**scope)
def bind(a):
    proof=source_check()
    p=Path(a.admission).resolve(strict=True);raw=p.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==a.admission_sha256,"whole actual standalone3845 admission")
    admission=json.loads(raw)
    need(admission["schema"]=="heptatorch.storagegrowth3845.complete-read-only-physical-admission.v1"
         and admission["status"]=="PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION"
         and admission["source"]==SOURCE and admission["native"]==NATIVE,"same whole3845 source and image")
    need(admission["units"]==31 and admission["products_per_side"]==66 and admission["processes"]==64
         and admission["external_call_sites"]==30961 and admission["original_global_patch_capacity"]==32768
         and admission["original_phase_timeout_seconds"]==1200,"all unchanged actual build capacities")
    for key in("all_actual_modes_and_executable_bits_verified","full_original_linker_frames_reconstructed","whole_object_stack_recomputed","all_inputs_whole_bytes_and_identity_rechecked","whole_parent_source_inverse"):
        need(admission[key]is True,"whole admission predicate "+key)
    need(admission.get("audit")==dict(process_attempts=0,Torch_import_attempts=0),"standalone pure admission audit")
    limits=admission["original_limits"]
    need(limits["image_bytes"]==16777216 and limits["link_bytes"]==33554432
         and limits["source_bytes"]==1048576 and limits["object_bytes"]==1048576
         and limits["functions"]==256 and limits["instructions"]==8192
         and limits["blocks"]==2560 and limits["blocks_per_function"]==256
         and limits["parameters"]==16 and limits["results"]==3 and limits["objects"]==64
         and limits["stack_bytes"]==8388608 and limits["stack_path_bytes"]==8384512
         and limits["stack_reserve_bytes"]==4096 and len(limits)==14,"all14 complete original limits")
    binary=Path(a.binary).resolve(strict=True);need(str(binary)in admission["inputs"],"actual binary belongs to complete admission")
    need({k:admission["inputs"][str(binary)][k]for k in("bytes","sha256")}==NATIVE,"whole current image ledger")
    recheck(admission["inputs"])
    return dict(source_gate=proof,admission=pin(raw),admission_path=str(p),inputs=admission["inputs"],native=NATIVE,source=SOURCE)
def recheck(ledger):
    for name,row in ledger.items():
        p=Path(name);before=p.lstat()
        need(stat.S_ISREG(before.st_mode)and not p.is_symlink()and before.st_nlink==1
             and stat.S_IMODE(before.st_mode)==row["mode"]and ident(before)==row["physical"],"actual physical input "+name)
        h=hashlib.sha256();size=0
        with p.open("rb")as stream:
            while True:
                b=stream.read(1<<20)
                if not b:break
                h.update(b);size+=len(b)
        need(size==row["bytes"]and h.hexdigest()==row["sha256"]and ident(before)==ident(p.lstat()),"whole actual stable input "+name)
def arguments(description):
    import argparse
    p=argparse.ArgumentParser(description=description)
    for name in("binary","admission","admission-sha256","output"):p.add_argument("--"+name,required=True)
    return p
def process_record(run,name):
    need(run.session.exit_code==0,"complete actual clean exit")
    return dict(name=name,frames=run.session.frames,exit_code=run.session.exit_code,
        owner_observations=len(run.owners),owner_objects=len(run.owner_objects),
        rollback_bytes=run.rollback_bytes,readonly_bytes=run.readonly_bytes,
        native_sha256=run.session.binary_sha256)

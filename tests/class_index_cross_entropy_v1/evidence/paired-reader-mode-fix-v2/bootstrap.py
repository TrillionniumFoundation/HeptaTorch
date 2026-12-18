"""Execute the complete new read-only class-index paired admission on actual H products."""
import ast,hashlib,importlib.util,json,os,pathlib,stat,sys,gzip
P=payload
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=pathlib.Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary complete physical input")
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete physical input");return b
def write(p,b):
    with pathlib.Path(p).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(read(p)==b,"complete create-only output")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete paired reader")
root=pathlib.Path(P["root"]);root.mkdir(parents=True,exist_ok=False)
write(root/"run.py",P["bootstrap"].encode());source=root/"source";source.mkdir()
for name,row in P["files"].items():
    need(pathlib.PurePosixPath(name).name==name,"whole flat reader source")
    raw=row["content"].encode();need(pin(raw)==row["pin"],"exact entire reader input");write(source/name,raw)
old=read(source/"basis-paired-admission3410.py").decode();new=read(source/"paired_admission.py").decode();inv=json.loads(read(source/"paired-inverse.json"))
need(pin(old.encode())==dict(bytes=39098,sha256="53c2d61e0abee0b0ebc7075999bcbd94a9f659b16fe4f06ff3520e7fa36b1ee7") and pin(old.encode())==inv["original"] and pin(new.encode())==inv["derived"],"entire original qualified paired reader")
forward=old
for e in inv["edits"]:
    need(forward.count(e["before"])==e["count"],"whole reader forward cardinality");forward=forward.replace(e["before"],e["after"])
back=new
for e in reversed(inv["edits"]):
    need(back.count(e["after"])==e["count"],"whole reader reverse cardinality");back=back.replace(e["after"],e["before"])
need(forward==new and back==old and inv["whole_original_inverse"] is True and len(inv["edits"])==28,"whole original39KB reader restored")
def functions(s):
    return {n.name:ast.get_source_segment(s,n) for n in ast.walk(ast.parse(s)) if isinstance(n,ast.FunctionDef)}
a,b=functions(old),functions(new)
need(all(a[k]==b[k] for k in ("_process","bind","load","inventory")),"all original process and complete physical read gates unchanged")
need(b["_triple_controller_inverse"].replace("_triple_controller_inverse","_controller_inverse").replace("TRIPLE_COLD_FILES","COLD_FILES")==a["_controller_inverse"],"whole original controller inverse helper retained")
sp=importlib.util.spec_from_file_location("complete_class_index_ce_actual_paired",source/"paired_admission.py")
M=importlib.util.module_from_spec(sp);sp.loader.exec_module(M)
proof=M.admit(pathlib.Path(P["paired"]),P["native"],read,pin,need,expected_pair=P["pair"])
need(proof["status"]=="PASS_COMPLETE_ACTUAL_CLASS_INDEX_CE_PAIRED_ADMISSION" and proof["source"]==P["source"] and proof["native"]==P["native"] and proof["functions"]==3427 and proof["units_per_build"]==30 and proof["products_per_build"]==97,"whole actual new paired admission")
for name,row in P["files"].items():need(read(source/name)==row["content"].encode(),"all exact executing reader inputs unchanged")
raw=(json.dumps(proof,sort_keys=True,indent=2)+"\n").encode();write(root/"report.json",raw)
packed=gzip.compress(raw,compresslevel=9,mtime=0);need(gzip.decompress(packed)==raw,"complete deterministic proof transport");write(root/"report.json.gz",packed)
summary=dict(status=proof["status"],proof=pin(raw),gzip=pin(packed),source=proof["source"],native=proof["native"],inputs=len(proof["inputs"]),units_per_build=30,products_per_build=97,native_application_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
write(root/"summary.json",(json.dumps(summary,sort_keys=True,indent=2)+"\n").encode());print(json.dumps(summary),flush=True)

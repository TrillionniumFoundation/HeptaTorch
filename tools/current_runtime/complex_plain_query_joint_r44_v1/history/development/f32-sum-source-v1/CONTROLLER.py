import copy,hashlib,json,os,stat,sys,types
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");seen={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents))
 ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 row=dict(**pin(b),physical=ph);assert str(p)not in seen or seen[str(p)]==row,str(p);seen[str(p)]=row;return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def members(p):return sorted(x.relative_to(p).as_posix()for x in p.rglob("*")if x.is_file())
put(O/"CONTROLLER.py",q["controller"].encode());put(O/"REQUEST.json",enc(q))
S=json.loads(read(q["parent_source"]["path"],q["parent_source"]));assert S["status"]=="PASS_COMPLEX_QUERY_THREE_WAY_SOURCE"and S["complete60_inverse"]and S["whole_function_inverse"]and S["all_owner_positions_retained"]and S["all_exports_and_imports_unchanged"]
parent=Path(S["candidate"]);before={n:read(parent/n,e)for n,e in S["source60"].items()};assert len(before)==60 and members(parent)==sorted(before)
raw=read(q["composition"]["path"],q["composition"]);m=types.ModuleType("whole_source");m.__file__=q["composition"]["path"];exec(compile(raw,m.__file__,"exec"),m.__dict__)
c=m.Composition(parent);assert len(c.old)==4048 and len(c.rows)==42
p=q["patch"];name=p["name"];unit=p["owner"];old=c.old[name];assert old==p["before"].encode()and pin(old)==p["parent_pin"]and c.ownership[name]==unit=="scan3920v1_27"
new=old
for e in p["edits"]:
 a=e["before"].encode();b=e["after"].encode();assert new.count(a)==1;new=new.replace(a,b,1)
assert new==p["after"].encode()
inv=new
for e in reversed(p["edits"]):assert inv.count(e["after"].encode())==1;inv=inv.replace(e["after"].encode(),e["before"].encode(),1)
assert inv==old and c.builder.HEADER.match(old).groups()==c.builder.HEADER.match(new).groups()
assert c.builder.CALL.findall(new)==c.builder.CALL.findall(old)
c.definitions[name]=new;assert c.ownership==c.original_ownership
c.write(O/"producer","_f32_sum_gradfn_r44_v1",dict(parent_proof=q["parent_source"],scope="F32 dtype0 kind7 scalar SumBackward0 metadata only"))
candidate=O/"producer/basis"
for rel,b in before.items():
 if not(candidate/rel).exists():put(candidate/rel,b)
assert members(candidate)==sorted(before)
after={n:read(candidate/n)for n in before};R="tools/current_runtime/source/runtime.hepta";M="tools/current_runtime/source/manifest.json";U="tools/current_runtime/source/units/"+unit+".hepta"
assert {n for n in before if before[n]!=after[n]}=={R,M,U}
for rel in(R,U):assert before[rel].count(old)==1 and before[rel].replace(old,new,1)==after[rel]and after[rel].replace(new,old,1)==before[rel]
man0=json.loads(before[M]);man1=json.loads(after[M]);assert enc(man0)==before[M]and enc(man1)==after[M]
assert {k:v for k,v in man0.items()if k not in("name","runtime","units")}=={k:v for k,v in man1.items()if k not in("name","runtime","units")}
assert man0["runtime"]["path"]==man1["runtime"]["path"]and man0["runtime"]["functions"]==man1["runtime"]["functions"]==4048
for a,b in zip(man0["units"],man1["units"]):
 if a["name"]==unit:assert {k:v for k,v in a.items()if k not in("sha256","expected_object_sha256")}=={k:v for k,v in b.items()if k not in("sha256","expected_object_sha256")}
 else:assert a==b
rev=dict(after);rev[M]=before[M]
for rel in(R,U):rev[rel]=rev[rel].replace(new,old,1)
assert rev==before
for rel,b in rev.items():put(O/"reverse-to-complex3"/rel,b)
runtime,rows,summary=c.builder.check_sources(man1,candidate/"tools/current_runtime/source",read)
external=sum(sum(call.decode()in parsed["imports"]for call in c.builder.CALL.findall(raw))for _,raw,parsed in rows);assert external==S["source_external_calls"]==20487 and summary["functions"]==4048 and len(rows)==42 and c.builder.LIMITS==S["limits"]
for entry,raw,parsed in rows:assert parsed["imports"]==c.rows[entry["name"]][2]["imports"]and parsed["exports"]==c.rows[entry["name"]][2]["exports"]
owners={n:entry["name"]for entry,raw,parsed in rows if entry["name"]not in c.builder.SUPPORT for n in parsed["definitions"]};assert owners==c.original_ownership
B=json.loads(read(S["parent_source"]["path"],S["parent_source"]));assert B["status"]=="PASS_SOURCE_ONLY"and B["functions"]==4048 and B["external_calls_after"]==20484 and B["complete60_inverse"]and B["whole_function_inverse"]and B["all_original_owner_positions_unchanged"]
basis=Path(q["capacity_parent"]);base={n:read(basis/n,e)for n,e in B["after"].items()};assert len(base)==60 and members(basis)==sorted(base)
complete=dict(rev)
for fname,delta in S["functions_changed"].items():
 fb=read(delta["before"]["path"],delta["before"]);fa=read(delta["after"]["path"],delta["after"])
 for rel in(R,"tools/current_runtime/source/units/"+delta["owner"]+".hepta"):
  assert complete[rel].count(fa)==1;complete[rel]=complete[rel].replace(fa,fb,1)
complete[M]=base[M];assert complete==base
for rel,b in complete.items():put(O/"reverse-to-capacity-parent"/rel,b)
basis_comp=m.Composition(basis);assert basis_comp.ownership==c.ownership
changed={n for n in basis_comp.old if basis_comp.old[n]!=c.definitions[n]};assert changed==set(S["functions_changed"])|{name}and len(changed)==4
assert all(c.builder.HEADER.match(basis_comp.old[n]).groups()==c.builder.HEADER.match(c.definitions[n]).groups()for n in changed)
cp0=json.loads(read(S["client14_proof"]["path"],S["client14_proof"]));client=Path(S["client14"]);assert cp0["status"]=="PASS_EXACT14_INVERSE"and cp0["whole14_inverse"]and cp0["all14_modules_unchanged"]and len(cp0["modules"])==14
assert members(client)==sorted(cp0["modules"]);modules={};cb={}
for rel,e in cp0["modules"].items():
 b=read(client/rel,e);cb[rel]=pin(b);modules[rel]=put(O/"client14"/rel,b)
cp=put(O/"CLIENT14_PROOF.json",enc(dict(status="PASS_EXACT14_INVERSE",whole14_inverse=True,before=cb,modules=modules,all14_modules_unchanged=True,changes=[],parent=S["client14_proof"])))
fnb=put(O/"functions"/(name+".before.hepta"),old);fna=put(O/"functions"/(name+".after.hepta"),new)
put(O/"FUNCTION_DERIVATION.json",enc(dict(function=name,before=fnb,after=fna,edits=p["edits"],whole_inverse=True,public_header_unchanged=True,all_call_sites_byte_identical=True,all_old_classifications_preserved=True,new_domain="dtype=0, kind=7, rank=0 after existing complete lookup and birth/epoch identity checks",no_frontend_change=True,no_ownership_or_import_change=True)))
put(O/"unit.before.hepta",before[U]);put(O/"unit.after.hepta",after[U]);put(O/"manifest.before.json",before[M]);put(O/"manifest.after.json",after[M])
for path,e in list(seen.items()):read(path,e);assert seen[path]==e
result=dict(schema="heptatorch.cumulative-complex-query-and-f32-sum.r44.v1",status="PASS_CUMULATIVE_COMPLEX_QUERY_AND_F32_SUM_SOURCE",candidate=str(candidate),client14=str(O/"client14"),client14_proof=cp,functions=4048,units=42,source_external_calls=20487,headroom=12281,source60={n:dict(path=str(candidate/n),**pin(b))for n,b in after.items()},runtime=dict(path=str(candidate/R),**pin(runtime)),manifest=dict(path=str(candidate/M),**pin(after[M])),summary=summary,limits=c.builder.LIMITS,inputs=seen,parent_source=q["parent_source"],capacity_parent_source=S["parent_source"],whole_function_inverse=True,whole_runtime_inverse=True,complete60_inverse=True,direct60_inverse=True,capacity_parent60_inverse=True,source_inverse_directory=str(O/"reverse-to-capacity-parent"),direct_inverse_directory=str(O/"reverse-to-complex3"),all_owner_positions_retained=True,other_root_owner_positions_retained=True,original934_positions_retained=True,all_exports_and_imports_unchanged=True,owner_moves=[],all4044_other_functions_unchanged=True,all14_client_modules_unchanged=True,changed_functions=sorted(changed),new_delta=dict(name=name,before=fnb,after=fna,edits=p["edits"]),native_executed=False,full_pytorch_rewrite_complete=False)
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,candidate=str(candidate),client14=str(O/"client14"),clientproof=cp,functions=4048,external_calls=external,changed_functions=sorted(changed))),flush=True)

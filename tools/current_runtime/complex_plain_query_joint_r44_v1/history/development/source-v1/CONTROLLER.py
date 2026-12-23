import copy,difflib,hashlib,json,os,pathlib,re,stat,sys,types
q=json.load(sys.stdin);P=pathlib.Path;O=P(q["output"]);O.mkdir(parents=True,exist_ok=False);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");seen={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=P(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents));v={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert v=={k:str(getattr(p.lstat(),k))for k in F}
 if e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 row=dict(**pin(b),physical=v);assert str(p)not in seen or seen[str(p)]==row;seen[str(p)]=row;return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def members(p):return sorted(x.relative_to(p).as_posix()for x in p.rglob("*")if x.is_file())
put(O/"CONTROLLER.py",q["controller"].encode());put(O/"REQUEST.json",enc(q))
parent=P(q["parent"]);S=json.loads(read(q["parent_source"]["path"],q["parent_source"]));assert S["status"]=="PASS_SOURCE_ONLY"and S["functions"]==4048 and S["external_calls_after"]==20484 and S["complete60_inverse"]and S["whole_function_inverse"]and S["all14_limits_unchanged"]and S["all_original_owner_positions_unchanged"]
before={n:read(parent/n,e)for n,e in S["after"].items()};assert len(before)==60 and members(parent)==sorted(before)
raw=read(q["composition"]["path"],q["composition"]);m=types.ModuleType("c");m.__file__=q["composition"]["path"];exec(compile(raw,m.__file__,"exec"),m.__dict__);c=m.Composition(parent);assert len(c.old)==4048
D=P(q["donor"]);patch=json.loads(read(D/"PATCH.json",q["donor_patch"]));ud=json.loads(read(D/"UNIT_DERIVATIONS.json",q["donor_units"]));assert set(patch["functions"])==set(q["functions"])and patch["all_functions"]==3950 and patch["external_calls_after"]-patch["external_calls_before"]==3
aliases={}
for name,b in c.old.items():
 if b.replace(("fn "+name+"(").encode(),b"fn getw(",1)==c.old["getw"]:aliases[name]=dict(owner=c.ownership[name],**pin(b))
assert len(aliases)==36 and "getw"in aliases
def normalize(b):
 for name in aliases:b=b.replace(('"function":"'+name+'"').encode(),b'"function":"getw"')
 return b
unit="scan3920v1_28";oldunit=c.rows[unit][1];oldparsed=c.rows[unit][2];assert len(oldparsed["definitions"])==97 and len(oldparsed["imports"])==159 and unit not in {x["owner"]for x in aliases.values()}
assert all(n in oldparsed["imports"]for n in("tensor_dtype","complex_same_dtype_view_state_v1"))
functions={};new={}
for name in q["functions"]:
 d=patch["functions"][name];db=read(D/"whole-functions"/(name+".before.hepta"),d["before_pin"]);da=read(D/"whole-functions"/(name+".after.hepta"),d["after_pin"]);assert db==d["before"].encode()and da==d["after"].encode()
 current=c.old[name];assert c.ownership[name]==unit and normalize(current)==current
 check=db
 for e in d["edits"]:
  a=e["before"].encode();b=e["after"].encode();assert check.count(a)==e["count"]==1;check=check.replace(a,b,1)
 assert check==da
 x=current
 for e in d["edits"]:
  a=e["before"].encode();b=e["after"].encode();assert x.count(a)==e["count"]==1;x=x.replace(a,b,1)
 inv=x
 for e in reversed(d["edits"]):
  a=e["after"].encode();b=e["before"].encode();assert inv.count(a)==1;inv=inv.replace(a,b,1)
 assert inv==current and c.builder.HEADER.match(current).groups()==c.builder.HEADER.match(x).groups()
 legacy=difflib.SequenceMatcher(a=db.decode().splitlines(True),b=current.decode().splitlines(True),autojunk=False);preserved=[]
 for tag,a0,a1,b0,b1 in legacy.get_opcodes():
  if tag!="equal":
   old="".join(db.decode().splitlines(True)[a0:a1]);actual="".join(current.decode().splitlines(True)[b0:b1]);assert actual and actual.encode()in x;preserved.append(dict(donor=old,current=actual,preserved_in_merged=True))
 if name=="complex_command_refusal_v1":assert current==db and x==da
 else:assert preserved and any("r41_selfmul"in p["current"]for p in preserved)
 c.definitions[name]=x;new[name]=x
 functions[name]=dict(before=put(O/"functions"/(name+".before.hepta"),current),after=put(O/"functions"/(name+".after.hepta"),x),donor_before=put(O/"donor-functions"/(name+".before.hepta"),db),donor_after=put(O/"donor-functions"/(name+".after.hepta"),da),edits=d["edits"],whole_current_inverse=True,owner=unit,header_abi_unchanged=True,preserved_cumulative_delta=preserved)
assert c.ownership==c.original_ownership and {n for n in c.old if c.definitions[n]!=c.old[n]}==set(q["functions"])
report=c.write(O/"producer","_complex_plain_queries_r44_v1",dict(patch_scope="Three exact plain-complex query edits; cumulative selfmul branches preserved",parent_proof=q["parent_source"]))
candidate=O/"producer/basis"
for name,b in before.items():
 p=candidate/name
 if not p.exists():put(p,b)
assert members(candidate)==sorted(before)
after={n:read(candidate/n)for n in before};changed=[n for n in before if before[n]!=after[n]]
assert set(changed)=={"tools/current_runtime/source/runtime.hepta","tools/current_runtime/source/manifest.json","tools/current_runtime/source/units/"+unit+".hepta"}
runtime_key="tools/current_runtime/source/runtime.hepta";unit_key="tools/current_runtime/source/units/"+unit+".hepta";manifest_key="tools/current_runtime/source/manifest.json"
for key in(runtime_key,unit_key):
 x=before[key]
 for name in q["functions"]:
  assert x.count(c.old[name])==1;x=x.replace(c.old[name],new[name],1)
 assert x==after[key],"No undeclared runtime/unit regeneration"
 inv=after[key]
 for name in reversed(q["functions"]):assert inv.count(new[name])==1;inv=inv.replace(new[name],c.old[name],1)
 assert inv==before[key]
man0=json.loads(before[manifest_key]);man1=json.loads(after[manifest_key]);assert enc(man0)==before[manifest_key]and enc(man1)==after[manifest_key]
assert {k:v for k,v in man0.items()if k not in("name","runtime","units")}=={k:v for k,v in man1.items()if k not in("name","runtime","units")}
assert man0["runtime"]["path"]==man1["runtime"]["path"]and man0["runtime"]["functions"]==man1["runtime"]["functions"]==4048
assert [e["name"]for e in man0["units"]]==[e["name"]for e in man1["units"]]
for a,b in zip(man0["units"],man1["units"]):
 if a["name"]==unit:assert {k:v for k,v in a.items()if k not in("sha256","expected_object_sha256")}=={k:v for k,v in b.items()if k not in("sha256","expected_object_sha256")}
 else:assert a==b
reversed_files=dict(after);reversed_files[manifest_key]=enc(man0)
for key in(runtime_key,unit_key):
 x=after[key]
 for name in reversed(q["functions"]):x=x.replace(new[name],c.old[name],1)
 reversed_files[key]=x
assert reversed_files==before
for name,b in reversed_files.items():put(O/"reverse-source"/name,b)
assert members(O/"reverse-source")==sorted(before)and all(read(O/"reverse-source"/n)==b for n,b in before.items())
runtime,rows,summary=c.builder.check_sources(man1,candidate/"tools/current_runtime/source",read)
external=sum(sum(call.decode()in parsed["imports"]for call in c.builder.CALL.findall(raw))for _,raw,parsed in rows)
assert external==20487 and summary["functions"]==4048 and len(rows)==42 and c.builder.LIMITS==patch["limits"]
r28=next(parsed for entry,raw,parsed in rows if entry["name"]==unit)
assert r28["imports"]==oldparsed["imports"]and r28["exports"]==oldparsed["exports"]and len(r28["definitions"])==97 and len(r28["imports"])==159
owned={name:entry["name"]for entry,raw,parsed in rows if entry["name"]not in c.builder.SUPPORT for name in parsed["definitions"]};assert owned==c.original_ownership
oldcp=json.loads(read(q["parent_client_proof"]["path"],q["parent_client_proof"]));client=P(q["client"]);assert oldcp["status"]=="PASS_ALL14_UNCHANGED"and oldcp["whole14_inverse"]and oldcp["after"]==oldcp["before"]and len(oldcp["after"])==14
client_bytes={n:read(client/n,e)for n,e in oldcp["after"].items()};assert members(client)==sorted(client_bytes)
modules={}
for n,b in client_bytes.items():modules[n]=put(O/"client14"/n,b)
cp=put(O/"CLIENT14_PROOF.json",enc(dict(status="PASS_EXACT14_INVERSE",whole14_inverse=True,before={n:pin(b)for n,b in client_bytes.items()},modules=modules,all14_modules_unchanged=True,changes=[],parent=q["parent_client_proof"])))
put(O/"THREE_WAY.json",enc(dict(functions=functions,canonical_getw_family=aliases,aliases_excluding_canonical=35,donor_patch=q["donor_patch"],donor_unit_derivations=q["donor_units"],new_imports=[],new_exports=[],owner_moves=[],all4045_other_functions_unchanged=True,all36_reader_functions_unchanged=True)))
put(O/"donor-UNIT_DERIVATIONS.json",enc(ud))
for name,b in [("unit.before.hepta",oldunit),("unit.after.hepta",after[unit_key]),("manifest.before.json",before[manifest_key]),("manifest.after.json",after[manifest_key])]:put(O/name,b)
for p,row in list(seen.items()):assert read(p,row)==P(p).read_bytes()and seen[p]==row
source60={n:dict(path=str(candidate/n),**pin(b))for n,b in after.items()}
result=dict(schema="heptatorch.cumulative-complex-plain-threeway.r44.v1",status="PASS_COMPLEX_QUERY_THREE_WAY_SOURCE",candidate=str(candidate),client14=str(O/"client14"),client14_proof=cp,functions=4048,units=42,source_external_calls=20487,headroom=12281,source60=source60,runtime=dict(path=str(candidate/runtime_key),**pin(runtime)),manifest=dict(path=str(candidate/manifest_key),**pin(after[manifest_key])),summary=summary,limits=c.builder.LIMITS,inputs=seen,parent_source=q["parent_source"],donor_patch=q["donor_patch"],functions_changed=functions,whole_function_inverse=True,whole_runtime_inverse=True,complete60_inverse=True,source_inverse_directory=str(O/"reverse-source"),all_owner_positions_retained=True,other_root_owner_positions_retained=True,original934_positions_retained=True,all_exports_and_imports_unchanged=True,owner_moves=[],all4045_other_functions_unchanged=True,all14_client_modules_unchanged=True,native_executed=False,full_pytorch_rewrite_complete=False)
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,candidate=str(candidate),client14=str(O/"client14"),clientproof=cp,functions=4048,external_calls=20487,unit28=dict(definitions=97,imports=159,exports=97),changed_files=changed,changed_functions=list(functions))),flush=True)

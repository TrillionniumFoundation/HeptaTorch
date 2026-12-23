import ast,base64,copy,hashlib,io,json,lzma,os,pathlib,stat,sys,tarfile
q=json.load(sys.stdin);P=pathlib.Path;O=P(q["output"]);O.mkdir(parents=True,exist_ok=False);D=O/"package";A=D/"public";A.mkdir(parents=True);seen={};F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=P(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents));ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 row=dict(**pin(b),physical=ph);assert str(p)not in seen or seen[str(p)]==row;seen[str(p)]=row;return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b),git_blob=git(b))
def members(p):return sorted(x.relative_to(p).as_posix()for x in p.rglob("*")if x.is_file())
put(O/"CONTROLLER.py",q["controller"].encode());put(O/"REQUEST.json",enc(q));S=json.loads(read(q["source"]["path"],q["source"]));C=json.loads(read(q["cold"]["path"],q["cold"]));assert S["status"]=="PASS_COMPLETE_SOURCE_AND_DUAL60_INVERSE"and S["functions"]==4009 and S["source_external_calls"]==30974 and S["original934_positions_retained"]
assert C["status"]=="PASS_SGD_FRESH43_NATIVE_BUILD"and C["external_calls"]==30974 and C["functions"]==4009;cr=json.loads(read(C["cold_report"]["path"],C["cold_report"]));assert cr["status"]=="PASS_ONE_COLD_BUILD"and cr["native_compiler_and_linker_processes"]==43 and cr["actual_elf_external_calls"]==30974
B=P(S["candidate"]);raw={n:read(B/n,e)for n,e in S["source60"].items()};assert len(raw)==60 and members(B)==sorted(raw)
cp=json.loads(read(S["client14_proof"]["path"],S["client14_proof"]));client={n:read(e["path"],e)for n,e in cp["modules"].items()};assert cp["status"]=="PASS_EXACT14_INVERSE"and len(client)==14 and members(P(S["client14"]))==sorted(client)
Base=P(q["entry_basis"]);oldindex=json.loads(read(Base/"INPUTS.json",q["entry_inputs"]));oldcontract=json.loads(read(Base/"SOURCE_INPUTS.json",oldindex["files"]["SOURCE_INPUTS.json"]));oldbuild=read(Base/"build.py",oldindex["files"]["build.py"])
for name,e in oldindex["files"].items():
 if name in("cold.py","restore_tools.py")or name.startswith("support/"):put(A/name,read(Base/name,e))
allraw={"variants/group_capacity/"+n:b for n,b in raw.items()};allraw.update({"client/"+n:b for n,b in client.items()});assert len(allraw)==74
bio=io.BytesIO()
with tarfile.open(fileobj=bio,mode="w",format=tarfile.USTAR_FORMAT)as archive:
 for name,b in sorted(allraw.items()):
  t=tarfile.TarInfo(name);t.size=len(b);t.mode=0o600;t.uid=t.gid=t.mtime=0;t.uname=t.gname="";archive.addfile(t,io.BytesIO(b))
tar=bio.getvalue();compressed=lzma.compress(tar,format=lzma.FORMAT_XZ,preset=9);encoded=base64.b64encode(compressed);parts=[]
for start in range(0,len(encoded),49152):
 name="source/%04d.b64"%(start//49152);b=encoded[start:start+49152]+b"\n";put(A/name,b);parts.append(dict(path=name,**pin(b),git_blob=git(b)))
assert lzma.decompress(base64.b64decode(b"".join((A/e["path"]).read_bytes()[:-1]for e in parts)))==tar
products=C["products"]["cold1"]["whole_products"];assert len(products)==46 and products["heptatorch"]==q["image"]
for n,e in products.items():read(P(C["products"]["cold1"]["directory"])/n,e)
native=dict(expected_products=products,external_calls=30974,functions=4009,headroom=1794,limits=S["limits"],manifest={k:S["manifest"][k]for k in("bytes","sha256")},runtime={k:S["runtime"][k]for k in("bytes","sha256")},source_summary=S["summary"],units=42)
contract=dict(schema="heptatorch.cumulative.source74-capsule.r43.v1",source_files=74,source_bytes=sum(len(b)for b in allraw.values()),only_complete_source_files=True,history_rebuilt=False,tar_format="USTAR",tar=pin(tar),compressed=pin(compressed),parts=parts,members={n:dict(**pin(b),git_blob=git(b),mode=0o600)for n,b in sorted(allraw.items())},client14={n:pin(b)for n,b in client.items()},variants={"group_capacity":dict(members={n:pin(b)for n,b in raw.items()},native=native,source_proof={k:q["source"][k]for k in("bytes","sha256")},cold_proof={k:q["cold"][k]for k in("bytes","sha256")})},tools=oldcontract["tools"],support=oldcontract["support"])
sourcepin=put(A/"SOURCE_INPUTS.json",enc(contract));changes=[]
def replacement(x,a,b):
 count=x.count(a);assert count>0,(a,count);changes.append(dict(before=a,after=b,count=count));return x.replace(a,b)
build=oldbuild.decode()
for a,b in [
("Restore either complete cumulative source60 and its exact public client14","Restore the qualified cumulative source60 and its exact public client14"),
(oldindex["source_inputs"]["sha256"],sourcepin["sha256"]),
('contract["source_files"]==len(wanted)==134','contract["source_files"]==len(wanted)==74'),
('"two exact source60 variants plus one exact client14"','"one exact source60 plus one exact public client14"'),
('{"selection20fd","copy3d1"}','{"group_capacity"}'),
('len(entries)==134','len(entries)==74'),
('"complete134 restored source membership"','"complete74 restored source membership"'),
('choices=("selection20fd","copy3d1"),default="copy3d1"','choices=("group_capacity",),default="group_capacity"'),
('"heptatorch.cumulative.source134-capsule.r43.v1"','"heptatorch.cumulative.source74-capsule.r43.v1"'),
('"archive_files":134','"archive_files":74')
]:build=replacement(build,a,b)
reverse=build
for e in reversed(changes):assert reverse.count(e["after"])==e["count"];reverse=reverse.replace(e["after"],e["before"])
assert reverse.encode()==oldbuild;ast.parse(build);put(A/"build.py",build.encode());put(A/"derivation/build.before.py",oldbuild);put(A/"ENTRY_DERIVATION.json",enc(dict(before=pin(oldbuild),after=pin(build.encode()),edits=changes,complete_program_inverse=True,source_population=74,source60=60,public_client14=14,all43_process_predicates_and14_limits_unchanged=True,parent_entry=q["entry_inputs"])))
donor=P(q["group_basis"]);groupfiles={e["path"]:e for e in q["group_files"]};oldrun=read(donor/"tests/run.py",groupfiles["tests/run.py"]);oldexpected=read(donor/"EXPECTED.json",groupfiles["EXPECTED.json"])
for name,e in groupfiles.items():
 if name.startswith("tests/")and name!="tests/run.py":put(A/name,read(donor/name,e))
newrun=oldrun.decode();runedits=[]
def requal(a,b):
 global newrun
 assert newrun.count(a)==1,(a,newrun.count(a));newrun=newrun.replace(a,b,1);runedits.append(dict(before=a,after=b,count=1))
requal('for n,p in source_index["files"].items():bind(S/n,p)','for p in source_index["parts"]:bind(S/p["path"],p)\nneed(source_index["source_files"]==74 and len(source_index["members"])==74,"complete source74 capsule")')
requal('E=json.loads(bind(S/"EXPECTED.json"));cold=json.loads(bind(C/"REPORT.json"));need(cold["status"]=="PASS_PORTABLE_COLD"and cold["all42_objects_match_original_qualified_cold"]and cold["native"]==E["native"],"exact independent native cold")','E=json.loads(bind(S/"EXPECTED.json"));cold=json.loads(bind(C/"REPORT.json"));need(cold["status"]=="PASS_SOURCE60_CLIENT14_AUTOMATIC_TOOLS_COLD43"and cold["all42_objects_and_complete_products_byte_identical"]and cold["external_calls"]==E["external_calls"]and cold["native_processes"]==43,"exact independent cumulative native cold")\nartifacts=json.loads(bind(C/"ARTIFACTS.json",cold["artifacts"]));need(artifacts["binary_identity"]==E["native"]and artifacts["external_calls"]==E["external_calls"],"complete image binding")')
requal('image={"path":str(C/"native/heptatorch"),**E["native"]}','image={"path":str(C/"cold-qualification-v1/cold1/heptatorch"),**E["native"]}')
requal('client=C/"source/client14";','client=C/"client";')
requal('candidate=C/"source/candidate";','candidate=C/"candidate";')
requal('"source_proof":bound(C/"source/SOURCE_PROOF.json")','"source_proof":bound(S/"SOURCE_PROOF.json")')
requal('"build":bound(C/"native/build.json")','"build":bound(C/"cold-qualification-v1/cold1/build.json")')
reverse=newrun
for e in reversed(runedits):assert reverse.count(e["after"])==1;reverse=reverse.replace(e["after"],e["before"],1)
assert reverse.encode()==oldrun;ast.parse(newrun);put(A/"tests/run.py",newrun.encode());put(A/"derivation/group-run.before.py",oldrun);put(A/"derivation/group-EXPECTED.before.json",oldexpected)
E=json.loads(oldexpected);oldE=copy.deepcopy(E);E.update(source60={n:pin(b)for n,b in raw.items()},client14={n:pin(b)for n,b in client.items()},external_calls=30974,native=products["heptatorch"],objects42={n:e for n,e in products.items()if n.endswith(".o")});assert len(E["objects42"])==42
inverse=copy.deepcopy(E)
for k in("source60","client14","external_calls","native","objects42"):inverse[k]=oldE[k]
assert inverse==oldE
put(A/"EXPECTED.json",enc(E));put(A/"QUALIFICATION_DERIVATION.json",enc(dict(before=pin(oldrun),after=pin(newrun.encode()),edits=runedits,whole_program_inverse=True,expected_before=oldE,expected_after=E,expected_inverse_exact=True,all_original_workers_oracles_populations_numeric_owner_lifetime_wire_assertions_unchanged=True)))
coreproof=json.loads(read(S["capacity_proof"]["path"],S["capacity_proof"]));assert coreproof["complete60_inverse"]and coreproof["whole_function_inverse"]and coreproof["all_exports_unchanged"]and coreproof["all_owner_positions_unchanged"]
proof=dict(schema="heptatorch.cumulative-public-source-admission.r43.v1",status="PASS_SOURCE_ONLY",complete60_inverse=True,whole_function_inverse=True,whole_runtime_inverse=True,all_exports_unchanged=True,all_owner_positions_unchanged=True,original934_positions_retained=True,after={n:pin(b)for n,b in raw.items()},external_calls_after=30974,functions=4009,units=42,capacity_proof={k:S["capacity_proof"][k]for k in("bytes","sha256")},complete_source_proof={k:q["source"][k]for k in("bytes","sha256")},exact_local_aliases=coreproof["identical_local_aliases"],all14_limits_unchanged=True,native_executed=False)
put(A/"SOURCE_PROOF.json",enc(proof));put(A/"run.py",q["public_run"].encode());ast.parse(q["public_run"])
put(A/"README.md",q["public_readme"].encode())
qualfiles={name:pin(read(A/name))for name in members(A)if name.startswith("tests/")or name in("EXPECTED.json","SOURCE_PROOF.json","QUALIFICATION_DERIVATION.json","derivation/group-run.before.py","derivation/group-EXPECTED.before.json")}
qi=dict(schema="heptatorch.f64-group-gradfn.qualification-inputs.r43.v1",files=qualfiles,source_inputs={k:sourcepin[k]for k in("bytes","sha256")},full_pytorch_rewrite_complete=False);qp=put(A/"QUALIFICATION_INPUTS.json",enc(qi))
pi=dict(schema="heptatorch.cumulative.source-entry-inputs.r43.v1",files={name:dict(**pin(read(A/name)),git_blob=git(read(A/name)))for name in members(A)},source_inputs={k:sourcepin[k]for k in("bytes","sha256")},full_pytorch_rewrite_complete=False);pip=put(A/"INPUTS.json",enc(pi))
for path,row in list(seen.items()):assert read(path)==P(path).read_bytes()and seen[path]==row
files=[dict(path="public/"+name,host_path=str(A/name),**pin(read(A/name)),git_blob=git(read(A/name)),mode="100644")for name in members(A)]
put(O/"SOURCE_MANIFEST.json",enc(dict(files=files,file_count=len(files),total_bytes=sum(e["bytes"]for e in files))));prepared=dict(status="PASS_PORTABLE_SOURCE_AND_ORIGINAL103_PREPARED",namespace=q["namespace"],package=str(D),public=str(A),source_archive_files=74,source_bytes=contract["source_bytes"],source_inputs=sourcepin,entry_inputs=pip,qualification_inputs=qp,image=q["image"],files=len(files),total_bytes=sum(e["bytes"]for e in files),all_input_bytes_and_nine_fields_unchanged=True,native_executed=False)
rp=put(O/"PREPARED.json",enc(prepared));print(json.dumps(dict(prepared=rp,**prepared)),flush=True)

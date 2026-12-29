import ast, hashlib, importlib.util, io, json, os, resource, signal, stat, sys, time, zipfile
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(20,20))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(45)
started=time.monotonic(); cpu=time.process_time()
def need(v,m):
    if not v: raise ValueError(m)
def pin(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v): return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
observed={}
def read(path,w=None):
    p=Path(path);need(p.is_absolute() and not any(x.is_symlink() for x in (p,*p.parents)),"canonical ordinary input")
    a=p.stat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"regular unique input")
    b=p.read_bytes();z=p.stat()
    identity=lambda s:tuple(getattr(s,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
    need(identity(a)==identity(z) and len(b)==a.st_size,"stable entire input")
    got=pin(b)
    if w is not None:need(got=={k:w[k] for k in ("bytes","sha256")},"whole expected input: "+str(p))
    if str(p) in observed:need(observed[str(p)]==got,"repeated full input changed")
    observed[str(p)]=got
    return b
def put(path,b):
    p=Path(path);need(not p.exists() and not p.is_symlink(),"create-only output");p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:
        need(f.write(b)==len(b),"whole output");f.flush();os.fsync(f.fileno())
    need(read(p)==b,"whole written bytes");return dict(path=str(p),**pin(b))
q=json.load(sys.stdin);root=Path(q["root"]);out=root/"source-audit-v2"
need(not out.exists(),"new audit directory");out.mkdir(mode=0o700)
put(out/"REQUEST.json",enc(q))
for n,r in q["assets"].items():
    b=r["utf8"].encode();need(pin(b)==r["pin"],"whole fixed asset")
    if n.endswith(".py"):ast.parse(b.decode(),filename=n)
    put(out/n,b)
spec=importlib.util.spec_from_file_location("original_r138_puretype",out/"ORIGINAL_R138.py")
R=importlib.util.module_from_spec(spec);spec.loader.exec_module(R)
restore=root/"restored-r53-original-v1";candidate=restore/"candidate"
index=json.loads(read(restore/"SOURCE_INDEX.json",q["source_index"]))
need(set(index["files"])==set(q["r53_files"]),"exact R53 110 identities")
need(index["files"]==q["r53_files"],"original index complete rows")
for name,w in index["files"].items():read(candidate/name,w)
runtime=read(candidate/"source82/tools/current_runtime/source/runtime.hepta",q["runtime"])
current=R.current_source_functions(runtime)
need(len(current)==4463,"complete current function population")
archive_raw=read(q["old_source_archive"]["path"],q["old_source_archive"])
with zipfile.ZipFile(io.BytesIO(archive_raw)) as archive_source:
    infos=archive_source.infolist()
    need(len(infos)==len({i.filename for i in infos}) and "manifest.json" in archive_source.namelist(),"unique complete historical build archive directory")
    archive_manifest_raw=archive_source.read("manifest.json")
    archive_manifest=R.strict_json(archive_manifest_raw)
    need(archive_manifest["schema"]=="heptatorch.original48.finished-normal-physical-capture.v1","original whole-file archive schema")
    rows=archive_manifest["rows"]
    need(len(rows)==archive_manifest["files"] and set(archive_source.namelist())=={"manifest.json"}|{r["member"] for r in rows},"exact archive manifest members")
    matches=[r for r in rows if {k:r[k] for k in ("bytes","sha256")}=={k:q["old_source"][k] for k in ("bytes","sha256")}]
    need(matches,"exact historical source bytes are present in the actual archive")
    baseline=None;recovered=[]
    for row in matches:
        member=archive_source.getinfo(row["member"])
        need(not member.is_dir() and not member.flag_bits&1 and member.file_size==row["bytes"],"ordinary exact historical source member")
        raw=archive_source.read(member)
        need(pin(raw)=={k:q["old_source"][k] for k in ("bytes","sha256")} and stat.S_IMODE(member.external_attr>>16)==row["mode"],"whole historical source and mode")
        need(baseline is None or raw==baseline,"all duplicate original source aliases equal")
        baseline=raw;recovered.append(row)
del archive_raw
old_source_copy=put(Path(q["old_source"]["path"]),baseline)
source_recovery=put(out/"HISTORICAL_SOURCE_RECOVERY.json",enc(dict(archive=q["old_source_archive"],archive_manifest=pin(archive_manifest_raw),selected_complete_members=recovered,output=old_source_copy,complete_build_replayed=False)))
baseline=read(q["old_source"]["path"],q["old_source"]);old=R.current_source_functions(baseline)
need(len(old)==3335,"entire historical function population")
contracts=json.loads(read(out/"ORIGINAL_ENTRY_CONTRACTS.json"))
kernels=R.current_source_functions(read(out/"ORIGINAL_SCALAR_KERNELS.hepta"))
entry=[]
for name,body in contracts.items():
    b=body.encode();need(name in old and name in current,"original and current entry present")
    entry.append(dict(function=name,original_contract=dict(**pin(b),utf8=body),old3335=dict(**pin(old[name]),utf8=old[name].decode()),current_r53=dict(**pin(current[name]),utf8=current[name].decode()),contract_equals_old=b==old[name],contract_equals_current=b==current[name],old_equals_current=old[name]==current[name]))
scalar=[]
for name,b in kernels.items():
    need(name in current and name in old,"entire scalar function remains present")
    scalar.append(dict(function=name,original=dict(**pin(b),utf8=b.decode()),old3335=dict(**pin(old[name]),utf8=old[name].decode()),current_r53=dict(**pin(current[name]),utf8=current[name].decode()),old_equals_current=old[name]==current[name],original_equals_current=b==current[name]))
roots=["scalartype3294_can_cast","scalartype3294_promote_types"]
def closure(fs):
    seen=set();todo=list(roots)
    while todo:
        n=todo.pop()
        if n in seen:continue
        need(n in fs,"whole scalar callee present")
        seen.add(n);todo.extend(m[1].decode() for m in R.CURRENT_SOURCE_CALL.finditer(fs[n]))
    return sorted(seen)
oldcl=closure(old);newcl=closure(current)
closure_rows=[dict(function=n,before=pin(old[n]) if n in old else None,after=pin(current[n]) if n in current else None,whole_equal=n in old and n in current and old[n]==current[n]) for n in sorted(set(oldcl)|set(newcl))]
delta=[dict(function=n,before=pin(old[n]) if n in old else None,after=pin(current[n]) if n in current else None) for n in sorted(set(old)|set(current)) if old.get(n)!=current.get(n)]
relations=put(out/"COMPLETE_SOURCE_RELATIONS.json",enc(dict(schema="heptatorch.r53-puretype.full-byte-entry-scalar-audit.v1",source=q["runtime"],historical_source=q["old_source"],source_recovery=source_recovery,entry=entry,scalar=scalar,scalar_roots=roots,historical_scalar_closure=oldcl,current_scalar_closure=newcl,closure_rows=closure_rows,entire_function_delta=delta)))
refraw=read(q["reference"]["path"],q["reference"])
archive=R.Archive(refraw,R.LOCKS["reference"],True)
bundle=R.Bundle([archive]);provenance=R.check_reference_provenance(bundle)
matrix_raw=bundle.read(R.Q_LOCK["reference_matrix"],R.Q_LOCK["reference_matrix_pin"])
matrix=R.strict_json(matrix_raw);expected=R.expected_matrix(matrix)
need(pin(matrix_raw)==q["matrix"] and len(expected)==4608 and len(matrix["exceptions"])==1697,"entire fixed reference matrix")
reference_proof=put(out/"COMPLETE_REFERENCE_CUSTODY.json",enc(dict(schema="heptatorch.r53-puretype.original-reference-replay.v1",archive=q["reference"],members=len(archive.files),provenance=provenance,consumed=sorted(bundle.reads.items()),matrix=pin(matrix_raw),matrix_cases=len(expected),complete_exceptions=len(matrix["exceptions"]))))
archive_tool=read(root/"TOOLCHAIN_ORIGINAL.tar.xz",q["toolchain"])
toolcopy=put(root/"repository/artifacts/current_runtime/typed_leaf_hole2894_v1/parent2849-and-exact-toolchain.tar.xz",archive_tool)
for p,w in list(observed.items()):read(p,w)
report=dict(schema="heptatorch.r53-puretype.input-audit.v1",status="PASS_COMPLETE_INPUT_AUDIT",base_head=q["base_head"],source_files=110,current_functions=len(current),historical_functions=len(old),entry_same=[r["function"] for r in entry if r["old_equals_current"]],entry_changed=[r["function"] for r in entry if not r["old_equals_current"]],scalar_same=[r["function"] for r in scalar if r["old_equals_current"]],scalar_changed=[r["function"] for r in scalar if not r["old_equals_current"]],scalar_closure_whole_equal=oldcl==newcl and all(r["whole_equal"] for r in closure_rows),scalar_closure=closure_rows,relations=relations,reference_proof=reference_proof,toolchain_copy=toolcopy,all_inputs=observed,complete_final_reread=True,seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,native_executed=False,full_contract_qualified=False,registry_changed=False)
rr=put(out/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rr,entry_changed=report["entry_changed"],scalar_changed=report["scalar_changed"],scalar_closure_whole_equal=report["scalar_closure_whole_equal"],reference_members=len(archive.files)),sort_keys=True),flush=True)

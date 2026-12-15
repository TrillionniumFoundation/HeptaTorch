"""Restore two omitted namespace constants; retain both failed supplementary runs and every original gate byte."""
import ast,builtins,hashlib,json,os,stat,symtable,sys
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-half264-12-finite-offset-repair-v2")
def read(p,expected=None):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink();b=p.read_bytes();z=p.lstat()
 assert all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"))
 assert expected is None or hashlib.sha256(b).hexdigest()==expected,str(p);return b
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(p,v):p.open("x").write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def unwrap(v):return v.get("structuredContent")or json.loads(next(x["text"]for x in v["content"]if x["type"]=="text"))
def unresolved(raw):
 table=symtable.symtable(raw.decode(),"producer.py","exec")
 bound={s.get_name()for s in table.get_symbols()if s.is_assigned()or s.is_imported()or s.is_namespace()}|set(dir(builtins))|{"__file__","__name__"}
 missing=set()
 def walk(t):
  for s in t.get_symbols():
   if s.is_global()and s.is_referenced()and s.get_name()not in bound:missing.add(s.get_name())
  for child in t.get_children():walk(child)
 walk(table);return sorted(missing)
def bodies(raw):
 t=raw.decode();lines=t.splitlines(keepends=True)
 return {n.name:"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(t).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
os.umask(0o022);ROOT.mkdir(exist_ok=False);(ROOT/"stage.py").write_text(sys.argv[1]);payload_raw=sys.stdin.buffer.read();(ROOT/"authority.json").write_bytes(payload_raw);payload=json.loads(payload_raw)
results=[]
for group,count,source_hash,failed_hash,job in(
 ("264",272,"ee78e3ebe21d52fccdf410f47e5c2828762fc294a349e62269934a08f54bc0eb","8ee9f8666ed1c1dcdc8e6487f7836d8e80543dce5ddb5fbf7d1ac77cb03389d6","1a27bada007-10ced-1e969"),
 ("12",12,"732ec5c5ad05d0dc992452de3a1a76727ee714de6c2c89dc95d15e5bd16b6b14","48de1631e9cd3a0590ed95d7cd476ab4e9d2a0cf4c486eb3564aada7b662888e","1a27bb1bd24-10ced-1e989")):
 oldroot=Path("/home/qian-qi/heptatorch-1b03-half"+group+"-finite-offset-source-v1")
 newroot=Path("/home/qian-qi/heptatorch-1b03-half"+group+"-finite-offset-source-v2")
 old=read(oldroot/"producer.py",source_hash)
 failed=read(Path("/home/qian-qi/heptatorch-1b03-half"+group+"-offset-supplement-v1/report.json"),failed_hash)
 q=json.loads(failed);assert q["status"]=="FAIL_RETAINED"and q["error_type"]=="NameError"and q["error"]=="name 'SOURCE_SHA' is not defined"and not q["native_executed"]and not q["Torch_executed"]and not q["original_complete_physical_replay_reexecuted"]
 authority=payload["old_failures"][group];state=unwrap(authority["status"]);streams=unwrap(authority["streams"])
 assert state["job_id"]==job and state["state"]=="failed"and state["exit_code"]==1 and state["output_complete"]and state["output_durable"]and state["terminal_publication_confirmed"]and streams["job_id"]==job
 for ch in("stdout","stderr"):assert streams[ch]["offset"]==0 and streams[ch]["eof"]and streams[ch]["next_offset"]==streams[ch]["size"]==state["log_bytes"][ch]["stored"]
 edits=[
  dict(old='OUT=Path("/home/qian-qi/heptatorch-1b03-half'+group+'-offset-supplement-v1")',new='OUT=Path("/home/qian-qi/heptatorch-1b03-half'+group+'-offset-supplement-v2")',count=1,reason="fresh supplementary output; retain failed v1"),
  dict(old="LIMIT=1073741824\n",new="LIMIT=1073741824\nSOURCE_SHA=SOURCE\nSESSIONS="+str(count)+"\n",count=1,reason="provide unchanged source digest and exact original recipe-session count required by unchanged original helper bodies")]
 current=old.decode()
 for edit in edits:assert current.count(edit["old"])==edit["count"];current=current.replace(edit["old"],edit["new"])
 restored=current
 for edit in reversed(edits):assert restored.count(edit["new"])==edit["count"];restored=restored.replace(edit["new"],edit["old"])
 assert restored.encode()==old
 new=current.encode();assert bodies(new)==bodies(old);assert unresolved(old)==["SESSIONS","SOURCE_SHA"]and unresolved(new)==[]
 compile(new,"producer.py","exec",dont_inherit=True,optimize=0)
 newroot.mkdir(exist_ok=False);(newroot/"producer.py").write_bytes(new);(newroot/"upstream-failed-v1.py").write_bytes(old)
 (newroot/"old-failure-report.json").write_bytes(failed);dump(newroot/"old-failure-authority.json",authority)
 original_authority=read(oldroot/"authority.json");(newroot/"authority.json").write_bytes(original_authority)
 report=dict(status="PASS_SOURCE_ONLY_EXACT_NAMESPACE_REPAIR",group=group,original_source=pin(old),producer=pin(new),edits=edits,whole_v1_inverse_exact=True,all_functions_and_class_bodies_byte_identical=True,old_undefined_globals=unresolved(old),new_undefined_globals=unresolved(new),original_shared_reference_rows=264,original_recipe_sessions=count,original_numeric_and_Owner_gates_unchanged=True,original_failure_report=pin(failed),prior_failed_job=job,old_failure_relabelled=False,native_executed=False,Torch_executed=False,physical_replay_executed=False)
 dump(newroot/"derivation.json",report)
 results.append(dict(root=str(newroot),**report))
 assert read(oldroot/"producer.py")==old and read(Path("/home/qian-qi/heptatorch-1b03-half"+group+"-offset-supplement-v1/report.json"))==failed
dump(ROOT/"report.json",dict(status="PASS_TWO_EXACT_SUPPLEMENT_NAMESPACE_REPAIRS",results=results,native_executed=False,Torch_executed=False,physical_replay_executed=False))
print(json.dumps(dict(status="PASS_TWO_EXACT_SUPPLEMENT_NAMESPACE_REPAIRS",results=[dict(root=x["root"],producer=x["producer"],new_undefined_globals=x["new_undefined_globals"])for x in results]),sort_keys=True),flush=True)

"""Rebuild the fixed combined source and its SSA rename from pinned local inputs.
Both original source controllers execute within one caller-supplied 180s/2GiB stage.
The failed intermediate image is preserved; no native qualification is inherited.
"""
import argparse,base64,hashlib,json,os,pathlib,stat,sys,types,zlib
P=pathlib.Path
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(v):return {k:v[k]for k in("bytes","sha256")}
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def clean(p):
 p=P(os.path.abspath(p));need(not any(x.is_symlink()for x in(p,*p.parents)),"symbolic path");return p
def relative(n):
 p=P(n);need(n and str(p)==n and not p.is_absolute()and ".."not in p.parts and "\\"not in n,"relative path");return p
def read(p,expected=None):
 p=clean(p)
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link file");b=f.read();c=os.fstat(f.fileno())
 d=p.stat();need(all(getattr(a,k)==getattr(c,k)==getattr(d,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"changed input")
 if expected is not None:need(pin(b)==ident(expected),"input identity "+str(p))
 return b
def put(p,b):
 p=clean(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"written bytes");return dict(path=str(p),**pin(b))
def index_projection(actual,expected,assembly):
 need(set(actual)==set(expected),"index fields")
 groupnames={g for g,_,_ in GROUPS}
 for key in expected:
  if key not in groupnames|{"parent_index"}:need(actual[key]==expected[key],"index semantic field "+key)
 need(set(actual["parent_index"])==set(expected["parent_index"])and ident(actual["parent_index"])==ident(expected["parent_index"]),"parent provenance identity")
 need(P(actual["parent_index"]["path"]).is_absolute(),"parent provenance locator")
 projection=[dict(field="parent_index.path",before=expected["parent_index"]["path"],after=actual["parent_index"]["path"],role="recorded predecessor locator; not executed")]
 for g,d,count in GROUPS:
  need(set(actual[g])==set(expected[g])and len(actual[g])==count,"complete index group")
  root=assembly/d
  need({p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(expected[g]),"exact assembly members")
  for name,e in expected[g].items():
   x=actual[g][name];p=clean(root/relative(name))
   need(set(x)==set(e)and ident(x)==ident(e)and x["path"]==str(p),"exact relocated file identity")
   read(p,e);projection.append(dict(field=g+"/"+name+"/path",before=e["path"],after=str(p),bytes=e["bytes"],sha256=e["sha256"]))
 return projection
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--base-assembly",type=P,required=True);ap.add_argument("--base-index",type=P,required=True);ap.add_argument("--output",type=P,required=True);ap.add_argument("--source-history-root",type=P,required=True);args=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated interpreter")
 here=clean(__file__).parent;base=clean(args.base_assembly);ip=clean(args.base_index);out=clean(args.output)
 need(base.is_dir()and not out.exists()and out!=base and base not in out.parents and out not in base.parents and here not in out.parents,"fresh separate output")
 lock=parse(read(here/"LOCK.json"));manifest=parse(read(here/"MANIFEST.json",lock["manifest"]))
 members={p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}
 need(members==set(manifest["files"])|{"MANIFEST.json","LOCK.json"},"exact package membership")
 fixed={name:read(here/relative(name),e)for name,e in manifest["files"].items()}
 original_parent=fixed["EXPECTED_PARENT_INDEX.json"];original_result=parse(fixed["EXPECTED_SOURCE_INDEX.json"]);expected_parent=parse(original_parent)
 parent_bytes=read(ip);actual_parent=parse(parent_bytes)
 chain_entry=here/"PARENT_CHAIN.py";chain=types.ModuleType("_fixed_six_index_history");chain.__file__=str(chain_entry);sys.modules[chain.__name__]=chain
 exec(compile(fixed["PARENT_CHAIN.py"],str(chain_entry),"exec"),chain.__dict__)
 expected_history=[original_parent]+[fixed["history/INDEX_%02d.json"%d]for d in range(1,6)]
 history_root=clean(args.source_history_root)
 chain_proof=chain.verify(parent_bytes,ip,expected_history,history_root,read)
 check_entry=here/"PARENT_CHAIN_CONTROLS.py";checks=types.ModuleType("_fixed_history_rejections");checks.__file__=str(check_entry);sys.modules[checks.__name__]=checks
 exec(compile(fixed["PARENT_CHAIN_CONTROLS.py"],str(check_entry),"exec"),checks.__dict__)
 chain_controls=checks.run(chain,parent_bytes,ip,expected_history,history_root,read,chain_proof)
 # Only the proven parent edge is projected for the original strict reader.
 projected_parent=parse(encode(actual_parent))
 projected_parent["parent_index"]=dict(expected_parent["parent_index"],path=actual_parent["parent_index"]["path"])
 parent_edge_projection=dict(before=actual_parent["parent_index"],after=projected_parent["parent_index"],complete_six_level_binding=True)
 projection=index_projection(projected_parent,expected_parent,base)
 groups=parse(fixed["ORIGINAL_INPUTS.json"]);need({k:len(v)for k,v in groups.items()}=={"controls":19,"parent":111,"output":3,"external":72},"original205 inputs")
 ix=parse(fixed["EXTERNAL_INPUTS_INDEX.json"]);parts=[];offset=0
 for e in ix["parts"]:
  b=fixed[e["name"]];need(pin(b)==ident(e)and b.endswith(b"\n")and e["offset"]==offset,"external part");parts.append(b[:-1]);offset+=len(b)-1
 need(offset==ix["base64_bytes"],"complete external transport")
 packed=base64.b64decode(b"".join(parts),validate=True);need(pin(packed)==ix["compressed"],"external compressed identity")
 dz=zlib.decompressobj();raw=dz.decompress(packed)+dz.flush();need(dz.eof and not dz.unused_data and pin(raw)==ix["archive"],"external complete archive")
 arc=parse(raw);need(arc["files"]==ix["files"]and len(arc["files"])==72,"external complete set")
 pool={sha:base64.b64decode(b,validate=True)for sha,b in arc["payloads_base64"].items()}
 need(set(pool)=={e["sha256"]for e in ix["files"].values()}and len(pool)==ix["unique_payloads"],"external payload set")
 for e in ix["files"].values():need(pin(pool[e["sha256"]])==e,"external payload")
 out.mkdir(parents=True);inputs=out/"inputs";inputs.mkdir();aliases={};expected_aliases={}
 def alias(logical,physical,e):
  need(logical not in aliases,"unique logical locator");aliases[logical]=str(clean(physical));expected_aliases[logical]=ident(e)
 for sha,b in pool.items():put(inputs/sha,b)
 for name,e in ix["files"].items():alias(name,inputs/e["sha256"],e)
 for e in groups["controls"]:alias(e["path"],here/P(e["path"]).name,e)
 canonical=inputs/"EXPECTED_PARENT_INDEX.json";put(canonical,original_parent)
 parent_lookup={e["path"]:base/d/relative(name)for g,d,_ in GROUPS for name,e in expected_parent[g].items()}
 for e in groups["parent"]:alias(e["path"],parent_lookup.get(e["path"],canonical),e)
 proposal=out/"proposal"
 result_lookup={e["path"]:proposal/"candidate"/d/relative(name)for g,d,_ in GROUPS for name,e in original_result[g].items()}
 for e in groups["output"]:
  need(e["path"]in result_lookup,"known result locator");alias(e["path"],result_lookup[e["path"]],e)
 need(len(aliases)==205,"complete205 aliases")
 entry=here/"APPLY_SOURCE.py";module=types.ModuleType("_exact_recorded_composed_source");module.__file__=str(entry);sys.modules[module.__name__]=module
 exec(compile(fixed["APPLY_SOURCE.py"],str(entry),"exec"),module.__dict__)
 original_read=module.read;access={};allowed=(here,base,out)
 def relocated_read(path):
  logical=str(P(os.path.abspath(path)));physical=P(aliases.get(logical,logical))
  need(any(physical==p or p in physical.parents for p in allowed),"unmapped historical or external read "+logical)
  b=original_read(physical)
  if logical in expected_aliases:need(pin(b)==expected_aliases[logical],"logical input identity")
  rec=dict(logical=logical,physical=str(physical),**pin(b));need(logical not in access or access[logical]==rec,"repeated input changed");access[logical]=rec
  return b
 module.read=relocated_read
 argv=sys.argv;sys.argv=[str(entry),"--base-assembly",str(base),"--base-index",str(canonical),"--output",str(proposal)]
 try:status=module.main()
 finally:sys.argv=argv
 need(status==0,"recorded source gate")
 result_index_bytes=read(proposal/"STATIC_SOURCE_INDEX.json");result_index=parse(result_index_bytes)
 result_projection=index_projection(result_index,original_result,proposal/"candidate")
 # Execute the exact successor against the freshly reconstructed parent.
 repair_entry=here/"ssa"/"APPLY_SOURCE.py"
 repair=types.ModuleType("_exact_query_ssa_rename_source");repair.__file__=str(repair_entry);sys.modules[repair.__name__]=repair
 exec(compile(fixed["ssa/APPLY_SOURCE.py"],str(repair_entry),"exec"),repair.__dict__)
 repaired=out/"repaired";argv=sys.argv
 sys.argv=[str(repair_entry),"--base-assembly",str(proposal/"candidate"),"--base-index",str(here/"EXPECTED_SOURCE_INDEX.json"),"--output",str(repaired)]
 try:repair_status=repair.main()
 finally:sys.argv=argv
 need(repair_status==0,"exact SSA rename successor")
 final_index_bytes=read(repaired/"STATIC_SOURCE_INDEX.json");final_index=parse(final_index_bytes)
 final_expected=parse(fixed["EXPECTED_FINAL_INDEX.json"])
 final_projection=index_projection(final_index,final_expected,repaired/"candidate")
 source_report=parse(read(repaired/"REPORT.json"))
 need(source_report["status"]=="PASS_COMPOSED_HALF_QUERY_UNIQUE_SSA_SOURCE_ONLY"and source_report["all_declarations_unique"]and source_report["all28_clients_unchanged"],"complete corrected source gate")
 need(source_report["all64_original14_passed"]and source_report["all_functions_and64_native_ssa_passed"]and source_report["original_native_ssa_limit"]==2047,"original64/14 and native SSA capacity")
 need(source_report["counts_before"]==source_report["counts_after"]and source_report["unchanged_original_function_count"]==4454,"only exact alpha rename")
 second_reads=[]
 for logical,e in source_report["all_inputs"].items():
  p=clean(logical);need(any(p==r or r in p.parents for r in(here,out)),"successor must not read a historical source path")
  read(p,e);second_reads.append(dict(path=str(p),**ident(e)))
 for name,e in manifest["files"].items():read(here/relative(name),e)
 read(ip,pin(parent_bytes))
 for e in chain_proof["all_actual_inputs"]:read(P(e["path"]),e)
 chain_file=put(out/"COMPLETE_PARENT_CHAIN.json",encode(chain_proof));chain_controls_file=put(out/"PARENT_CHAIN_CONTROLS.json",encode(chain_controls))
 bindings=dict(schema="r47.composed-source-portable-physical-bindings.v3",complete_parent_chain=chain_file,parent_chain_controls=chain_controls_file,explicit_parent_edge_projection=parent_edge_projection,declared_aliases=[dict(logical=k,physical=aliases[k],**expected_aliases[k])for k in sorted(aliases)],actual_reads=[access[k]for k in sorted(access)],parent_projection=projection,intermediate_projection=result_projection,final_projection=final_projection,successor_actual_inputs=second_reads,all_historical_reads_bound=True)
 binding_file=put(out/"PHYSICAL_INPUT_BINDINGS.json",encode(bindings))
 reports=[dict(path=str(p/"REPORT.json"),**pin(read(p/"REPORT.json")))for p in(proposal,repaired)]
 summary=dict(schema="r47.composed-source-portable-complete-history.v1",status="PASS_PORTABLE_COMPOSED_QUERY_UNIQUE_SSA_COMPLETE_HISTORY_SOURCE_ONLY",
  source_index=dict(path=str(repaired/"STATIC_SOURCE_INDEX.json"),**pin(final_index_bytes)),assembly=str(repaired/"candidate"),
  bindings=binding_file,complete_parent_chain=chain_file,parent_chain_controls=chain_controls_file,original_parent_index=pin(original_parent),supplied_parent_index=dict(path=str(ip),**pin(parent_bytes)),
  expected_intermediate_index=pin(fixed["EXPECTED_SOURCE_INDEX.json"]),expected_final_index=pin(fixed["EXPECTED_FINAL_INDEX.json"]),
  original_source_gate_reports=reports,exact_original_controllers_executed=2,all110_final_files_identical=True,
  all64_original14_passed=True,all_declarations_unique=True,original_native_ssa_limit=2047,
  known_intermediate_8c_native_failure_preserved=True,new_cold_qualification=None,new_native_qualification=None,
  compiler_executed=False,native_executed=False,full_SOURCE_admission=None)
 report=put(out/"REPORT.json",encode(summary));handoff=put(out/"HANDOFF.json",encode(dict(summary,report=report)))
 print(json.dumps(dict(status=summary["status"],handoff=handoff),sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())

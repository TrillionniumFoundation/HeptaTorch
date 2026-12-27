"""Isolated F64 normalization graph-lease row-retention candidate; full-source proof."""
import hashlib,json,lzma,os,re,stat,struct,sys,traceback,types,zlib
from pathlib import Path
raw_stdin=sys.stdin.buffer.read()
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError("duplicate JSON key "+k)
  d[k]=v
 return d
q=json.loads(raw_stdin,object_pairs_hook=unique)
O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
inputs={};written={}
def need(x,m):
 if not x:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def purepin(b):return dict(bytes=len(b),sha256=sha(b))
def jb(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 path=Path(p["path"]);need(path.is_absolute()and not any(x.is_symlink()for x in(path,*path.parents)),"absolute regular input")
 with path.open("rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"regular single-link input")
  b=f.read();t=os.fstat(f.fileno())
 need(all(getattr(s,k)==getattr(t,k)==getattr(path.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"input changed")
 need(purepin(b)=={k:p[k]for k in("bytes","sha256")},"whole input pin "+str(path))
 reduced={k:p[k]for k in("path","bytes","sha256")}
 need(str(path)not in inputs or inputs[str(path)]==reduced,"conflicting input identity")
 inputs[str(path)]=reduced
 return b
def put(name,value):
 b=value if isinstance(value,bytes)else jb(value);p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"output readback "+str(p))
 result=dict(path=str(p),**purepin(b));written[name]=result
 return result
def obj(p):return json.loads(read(p),object_pairs_hook=unique)
def module(p,name):
 m=types.ModuleType(name);m.__file__=p["path"];sys.modules[name]=m
 exec(compile(read(p),p["path"],"exec"),m.__dict__);return m
def pinmap(rows):return {k:purepin(v)for k,v in sorted(rows.items())}
def bind_for(values,root):
 def bind(path,expected):
  rel="tools/current_runtime/source/"+path.relative_to(root).as_posix()
  b=values[rel];need(sha(b)==expected,"original builder binding "+rel);return b
 return bind
def external(M,units):
 return sum(sum(t.decode()not in p["definitions"]for t in M.CALL.findall(body))for e,raw,p in units for body in p["definitions"].values())
def unpack(p,expected):
 d=lzma.LZMADecompressor();b=d.decompress(read(p),max_length=expected["bytes"]+1)
 need(d.eof and not d.unused_data and purepin(b)==expected,"whole single-stream Owner")
 return b
try:
 put("REQUEST.raw.json",raw_stdin);put("CONTROLLER.py",read(q["controller"]))
 I=obj(q["parent_index"]);need(I["status"]==q["parent_status"],"fixed CDE static index")
 need(len(I["source82"])==82 and len(I["canonical_client14"])==len(I["client14"])==14,"full original82/two14")
 before={k:read(p)for k,p in I["source82"].items()}
 clients={side:{k:read(p)for k,p in I[key].items()}for side,key in(("canonical","canonical_client14"),("matching","client14"))}
 PH=obj(q["parent_handoff"]);need(PH["source_index"]==q["parent_index"],"exact CDE original producer index")
 PQ=obj(PH["request"]);CM=module(PH["compose"],"original_unmodified_CDE_compose")
 need(read(PH["compose"])==PQ["compose_code"].encode(),"original CDE compose whole source")
 CC=CM.compose(read,PQ["composition"])
 need(CC["source"]==before and CC["clients"]=={"canonical_client14":clients["canonical"],"client14":clients["matching"]},"complete parent CDE source82/two14 replay")
 zd=zlib.decompressobj();parent_proof=zd.decompress(read(PH["complete_proof"]["file"]))+zd.flush()
 need(zd.eof and not zd.unused_data and purepin(parent_proof)==PH["complete_proof"]["decoded"],"exact complete parent proof stream")
 need(json.loads(parent_proof,object_pairs_hook=unique)==CC["fact"],"whole parent CDE proof reproduced")
 need(CC["fact"]["original127_literal_proofs_reexecuted"]and CC["fact"]["additional140_literal_proofs_reexecuted"],"both original constant proofs preserved")
 parent_replay=put("PARENT_COMPLETE_COMPOSITION_REPLAY.json",dict(parent_handoff=q["parent_handoff"],original_compose=PH["compose"],original_request=PH["request"],complete_original_proof=PH["complete_proof"],source82_exact=True,two14_exact=True,original127_and140_proofs_reexecuted=True,original_D_E_orders_preserved=True,compiler_executed=False,native_executed=False))
 del CC,parent_proof
 M=module(I["source82"]["tools/current_runtime/build.py"],"original_f64_retention_builder")
 need(I["limits"]==q["limits"]==M.LIMITS and len(M.LIMITS)==14,"all fourteen original limits")
 need(I["source82"]["tools/current_runtime/build.py"]["sha256"]==q["builder_sha256"],"fixed original builder")
 T=module(q["transform"],"exact_normalization_retention_transform")
 V=module(q["verifier"],"independent_normalization_retention_verifier")
 OT=module(q["original_transform"],"original_feeb_retention_transform")
 OV=module(q["original_verifier"],"original_feeb_retention_verifier")
 DI=obj(q["donor_index"]);need({k:DI["source82"]["tools/current_runtime/build.py"][k]for k in("bytes","sha256")}==q["donor_builder"],"original donor builder bytes identity")
 DOP=M.parse_source(read(DI["source82"][OT.RUNTIME]));need(DOP["definitions"][OT.NAME]==OT.BEFORE,"full original feeb target retained")
 rt,ow,mk=T.RUNTIME,T.OWNER,T.MANIFEST;name=T.NAME
 manifest=json.loads(before[mk],object_pairs_hook=unique)
 oldroot=Path(I["source82"][rt]["path"]).parent
 _,oldunits,oldsummary=M.check_sources(manifest,oldroot,bind_for(before,oldroot))
 op=M.parse_source(before[rt]);counts={k:op[k]for k in("functions","blocks","instructions")}
 need(counts==q["parent_counts"]and len(oldunits)==I["unit_count"]==64,"fixed complete parent counts")
 need(external(M,oldunits)==I["external_calls"]==q["parent_external_calls"],"original complete CDE external-call count")
 oldfn=op["definitions"][name];need(oldfn==T.BEFORE,"complete original target")
 newfn=T.function(oldfn);need(newfn==T.AFTER and T.function(newfn,True)==oldfn,"whole function double inverse")
 proof=V.verify(oldfn,newfn,op["signatures"],OT.BEFORE,OT.AFTER,OV)
 negative={}
 for label,bad in {
  "wrong_first_kind":newfn.replace(b'norm_first_kind:u64 = const() {"value":20}',b'norm_first_kind:u64 = const() {"value":19}',1),
  "one_kind_only":newfn.replace(b"compare.le(norm_kind_distance,v28)",b"compare.lt(norm_kind_distance,v28)",1),
  "remove_requires_guard":newfn.replace(b"bool.and(v44,supported_kind)",b"bool.or(v44,supported_kind)",1)
 }.items():
  try:V.verify(oldfn,bad,op["signatures"],OT.BEFORE,OT.AFTER,OV)
  except(AssertionError,ValueError,KeyError)as e:negative[label]=dict(rejected=True,type=type(e).__name__,text=str(e),candidate=purepin(bad))
  else:raise AssertionError("negative verifier control accepted "+label)
 contracts={}
 for p in q["contract_snapshots"]:
  X=obj(p);need(X["source_index"]==q["donor_index"],"exact historical donor contract index")
  for fn,e in X["functions"].items():
   raw=read(e)if "path"in e else e["whole_utf8"].encode()
   need(purepin(raw)=={k:e[k]for k in("bytes","sha256")}and raw==e["whole_utf8"].encode()==DOP["definitions"][fn],"whole current source contract "+fn)
   contracts[fn]=({k:e[k]for k in("path","bytes","sha256")}if "path"in e else dict(container=p,member=fn,**purepin(raw)))
 required={"stridedchain2414_incoming_valid","f64ad_node_valid","f64norm_local_valid_r46_v1","f64history_release_v1","f64history_audit_v1","graph_collect_since",name}
 need(required<=set(contracts),"complete actual release and validator chain")
 current_contracts={fn:put("functions/current-parent-contracts/"+fn+".hepta",op["definitions"][fn])for fn in sorted(contracts)}
 intake=obj(q["original_four_groups"])
 need(len(intake["groups"])==4 and len(intake["records"])==20,"original four complete populations")
 for p,e in intake["records"].items():need(read(e)==e["whole_utf8"].encode(),"whole unchanged original input "+p)
 total=failed=0;baseline=[]
 for group in intake["groups"]:
  R=obj(group["comparison"]);rows=R["rows"]
  need(len(rows)==group["cases"]and sum(x["passed"]for x in rows)==group["passed"],"complete original comparison")
  need(all(x["differences"]==[]for x in rows),"all original numerical comparisons already equal")
  bad=[x for x in rows if not x["passed"]]
  need(len(bad)==group["failed"],"original failure count")
  for x in bad:
   er=x["runtime_errors"];need("-to-float64-"in x["id"],"actual F64 target")
   need(er["cleanup_error"]=={"type":"NativeError","message":"HIA request rejected with status 9: native object obligation inconsistency"},"original cleanup failure retained")
  total+=len(rows);failed+=len(bad)
  baseline.append(dict(group=group["directory"],cases=len(rows),passed=group["passed"],failed=len(bad),comparison=group["comparison"],inputs=group["inputs"],bad_ids=[x["id"]for x in bad],numerical_comparison_unchanged=True))
 need(total==384 and failed==112,"whole historical384/112 retained")
 R=obj(q["original_replay_report"])
 need(R["native"]==q["donor_native"]and R["frames"]==670 and R["all_original_request_response_bytes_equal"],"actual original full replay identity")
 captures={}
 for e in R["extra_complete_owner_captures"]:
  raw=unpack(e["packed"],e["owner"])
  for node,words in e["all_live_descriptors84_decimal"].items():
   need(len(words)==84,"full descriptor")
   b=struct.pack("<84Q",*[int(x)for x in words]);at=raw.find(b)
   need(at>=0 and raw.find(b,at+1)<0,"unique whole raw descriptor")
  captures[e["frame"]]=e
 def f(frame,node,offset):return int(captures[frame]["all_live_descriptors84_decimal"][str(node)][offset//8])
 need(f(661,7,40)==20 and f(661,7,576)==4 and f(661,7,200)==1 and f(661,7,208)==1 and f(661,7,240)==1,"actual retained normalization before public release")
 need(f(662,7,200)==0 and f(662,7,208)==1 and f(662,7,240)==0 and f(662,7,304)==1,"actual premature row release")
 need(f(662,8,40)==63325 and f(662,8,48)==7,"actual remaining graph lease")
 need(captures[666]["owner"]==captures[667]["owner"]and captures[669]["owner"]==captures[670]["owner"],"whole original refusal rollback")
 after=T.forward(before);need(T.inverse(after)==before and T.forward(T.inverse(after))==after,"complete82 transform and inverse")
 newmanifest=json.loads(after[mk],object_pairs_hook=unique);newroot=O/"assembly/source82/tools/current_runtime/source"
 _,units,summary=M.check_sources(newmanifest,newroot,bind_for(after,newroot));p=M.parse_source(after[rt])
 need(set(p["definitions"])==set(op["definitions"]),"all definitions preserved")
 changed_functions=[n for n in op["definitions"]if op["definitions"][n]!=p["definitions"][n]]
 need(changed_functions==[name],"one full function changed")
 need(op["signatures"]==p["signatures"]and op["calls"]==p["calls"],"full ABI and ordered call graph unchanged")
 need(p["functions"]==counts["functions"]and p["blocks"]==counts["blocks"]and p["instructions"]==counts["instructions"]+4,"four pure instructions only")
 unitfacts=[]
 for (oe,ob,oo),(ne,nb,nn)in zip(oldunits,units):
  need(oe["name"]==ne["name"],"64 original unit order")
  need(oo["signatures"]==nn["signatures"]and oo["imports"]==nn["imports"]and oo["exports"]==nn["exports"]and oo["calls"]==nn["calls"],"unit ABI/import/export/calls unchanged")
  if ne["name"]=="scan3920v1_04":
   need(T.function(ob)==nb and T.function(nb,True)==ob and nn["instructions"]==oo["instructions"]+4,"whole owner double inverse")
  else:need(ob==nb,"other63 owner bodies unchanged")
  unitfacts.append(dict(name=ne["name"],before=purepin(ob),after=purepin(nb),functions=nn["functions"],signatures=len(nn["signatures"]),blocks=nn["blocks"],instructions=nn["instructions"],unchanged=ob==nb))
 need(external(M,units)==I["external_calls"]and oldsummary["module_dependencies"]==summary["module_dependencies"],"original64 DAG unchanged")
 changed=[k for k in before if before[k]!=after[k]]
 need(set(changed)=={rt,ow,mk},"three source files only")
 inv=dict(schema="r47.none-DE-normalization-row-retention.complete82-client28-inverse.v1",parent_index=q["parent_index"],before82=pinmap(before),after82=pinmap(after),canonical14=pinmap(clients["canonical"]),matching14=pinmap(clients["matching"]),changed={k:dict(before=before[k].decode(),after=after[k].decode(),before_pin=purepin(before[k]),after_pin=purepin(after[k]))for k in changed},unchanged_source_files=[k for k in sorted(before)if k not in changed],clients_unchanged=True)
 ir=jb(inv);packed=zlib.compress(ir,9);d=zlib.decompressobj();restored=d.decompress(packed)+d.flush()
 need(d.eof and not d.unused_data and restored==ir,"lossless whole source inverse")
 ipack=put("COMPLETE_SOURCE82_CLIENT28_FORWARD_INVERSE.json.zlib",packed)
 functionpins={"before":put("functions/before/"+name+".hepta",oldfn),"after":put("functions/after/"+name+".hepta",newfn)}
 sourcepins={k:put("assembly/source82/"+k,v)for k,v in sorted(after.items())}
 clientpins={side:{k:put("assembly/"+("canonical-client14"if side=="canonical"else"client14")+"/"+k,v)for k,v in sorted(rows.items())}for side,rows in clients.items()}
 NI=dict(I);NI.update(schema="r47.none-DE-normalization-row-retention.source-index.v1",status="PASS_STATIC_SOURCE_CANDIDATE_NATIVE_NOT_RUN",parent_index=q["parent_index"],source82=sourcepins,canonical_client14=clientpins["canonical"],client14=clientpins["matching"],instructions=p["instructions"],actual_cold=None,actual_native=None,actual_source=None)
 index=put("STATIC_SOURCE_INDEX.json",NI)
 proof.update(negative_controls=negative,complete_contracts=contracts,original_four_groups=baseline,actual_original_replay=q["original_replay_report"],all_original_descriptors84_verified=True,full_original_refusal_rollback=True,parent_complete_composition=parent_replay,complete_current_contracts=current_contracts,donor_index=q["donor_index"])
 pp=put("INDEPENDENT_STATIC_PROOF.json",proof)
 for e in list(inputs.values()):read(e)
 R=dict(schema="r47.none-DE-normalization-row-retention.static-report.v1",status="PASS_STATIC_SOURCE_ONLY",parent_index=q["parent_index"],index=index,controller=q["controller"],transform=q["transform"],verifier=q["verifier"],functions=functionpins,changed_functions=changed_functions,changed_source_files=changed,counts_before=counts,counts_after={k:p[k]for k in("functions","blocks","instructions")},external_calls_before=I["external_calls"],external_calls_after=external(M,units),unit_count=64,limits=M.LIMITS,all_original_limits_enforced=True,complete64_builder_before=oldsummary,complete64_builder_after=summary,units=unitfacts,proof=pp,whole_inverse={"file":ipack,"decoded":purepin(ir)},complete82_forward_inverse=True,whole28_clients_unchanged=True,all_input_files_reread=list(inputs.values()),compiler_executed=False,native_executed=False,torch_executed=False,source_admission=None,behavior_result=None,scope="CDE parent plus only F64 kinds20/21 in the existing fully validated referenced-row retention family. All eight inherited target constant projections and original donor proof are replayed. Original field/range/liveness/reference/validator/census checks remain. Historical feeb evidence is not a CDE native result; native behavior has not run.")
 rp=put("REPORT.json",R)
 H=dict(schema="r47.none-DE-normalization-row-retention.static-handoff.v1",status=R["status"],report=rp,index=index,proof=pp,whole_inverse=R["whole_inverse"],functions=functionpins,controller=q["controller"],transform=q["transform"],verifier=q["verifier"],request=written["REQUEST.raw.json"],parent_index=q["parent_index"],parent_composition_replay=parent_replay,donor_index=q["donor_index"],counts=R["counts_after"]|{"external_calls":external(M,units),"units":64},compiler_executed=False,native_executed=False,actual_authority=None)
 hp=put("HANDOFF.json",H)
 print(json.dumps(dict(status=R["status"],handoff=hp,report=rp,index=index,counts=H["counts"],native_executed=False)),flush=True)
except Exception as e:
 put("FAILURE.json",dict(status="FAIL_STATIC_SOURCE_ONLY",error_type=type(e).__name__,error=str(e),inputs=list(inputs.values()),written=written,compiler_executed=False,native_executed=False))
 traceback.print_exc();raise SystemExit(1)

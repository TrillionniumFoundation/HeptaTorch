"""Default strict offline reader of getw25 literal110/proofs and existing machine records. It never reads old absolute paths."""
import argparse,ast,base64,hashlib,json,lzma,os,resource,signal,stat,sys,time,types,zlib
from pathlib import Path
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
COUNT_KEYS=("functions","blocks","instructions","external_calls","unit_count")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def unique(pairs):
 out={}
 for k,v in pairs:need(k not in out,"duplicate record key "+k);out[k]=v
 return out
def parse(b):return json.loads(b,object_pairs_hook=unique)
def module(read,e,name,expected=None):
 b=read(e)
 if expected is not None:need(pin(b)==ident(expected),"complete fixed module "+name)
 ast.parse(b);m=types.ModuleType(name);m.__file__=e["path"];sys.modules[name]=m
 exec(compile(b,e["path"],"exec"),m.__dict__);return m
NEW_PARENT={"bytes":38888,"sha256":"ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243"}
NEW_INDEX={"bytes":37677,"sha256":"f774b5acfd11bdeacd0eb37eca6d37406defb42797ec3ed778b4d1d5faff0d1d"}
NEW_SPEC={"bytes":53831,"sha256":"847b429953d39f41c3c14251696fd768827787e574e7711bdcec1bc8efa37cdc"}
NEW_TRANSFORM={"bytes":5632,"sha256":"e9db23e70ad94d322df6e0ecc5bdfdfcc70f439db96582e22ca2c8ac964cbe23"}
NEW_CONTROLLERS={"component":{"bytes":25753,"sha256":"294789cb849f472d01f1cc860d3cdca69effaf32aa0167153545db91a9dc042d"},"structure":{"bytes":12888,"sha256":"d9065ab8b5a7d58f039f774487ca15fee0791c219ca4d87ee9a9f3eec934d096"}}
NEW_RUNNERS={"component":{"bytes":2961,"sha256":"39fc3c9565581dab9139476a5f66096855ca48230cad602c9bd1f4c43e04d4a7"},"structure":{"bytes":2980,"sha256":"2662f4616da7f33c8b15bc4c70b29174528acd0a99f6f2a71ee0a9344ebc8836"}}
NEW_COUNTS={"functions":4459,"blocks":44249,"instructions":210876,"external_calls":25193,"unit_count":64}
NEW_TOOLS={"compiler":{"bytes":729088,"sha256":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"},"linker":{"bytes":450560,"sha256":"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"}}
NEW_ENV={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"}
NEW_RUNTIME="tools/current_runtime/source/runtime.hepta"
NEW_MANIFEST="tools/current_runtime/source/manifest.json"
NEW_BUILD="tools/current_runtime/build.py"
NEW_UNITS="tools/current_runtime/source/"
def component_plain(v):
 if isinstance(v,bytes):return v.decode("ascii")
 if isinstance(v,dict):return {k:component_plain(x)for k,x in sorted(v.items())}
 if isinstance(v,(set,frozenset)):return [component_plain(x)for x in sorted(v)]
 if isinstance(v,(tuple,list)):return [component_plain(x)for x in v]
 return v
def component_packed(read,e):
 need(e["codec"]=="zlib"and type(e["decoded"]["bytes"])is int and 0<e["decoded"]["bytes"]<200000000,"bounded complete zlib proof")
 packed=read(e["file"]);d=zlib.decompressobj();raw=d.decompress(packed,e["decoded"]["bytes"]+1)
 need(len(raw)<=e["decoded"]["bytes"]and d.eof and not d.unused_data and not d.unconsumed_tail,"single complete proof stream")
 raw+=d.flush();need(pin(raw)==ident(e["decoded"]),"whole decoded proof pin");return raw,parse(raw)

def package_read(path,expected):
 need(not any(p.is_symlink()for p in(path,*path.parents)),"ordinary archive input")
 with path.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link archive input");raw=f.read();b=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(b,k)==getattr(path.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable archive input")
 if expected is not None:need(pin(raw)==ident(expected),"whole archive input pin")
 return raw
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def verify(index_path):
 start=time.monotonic();rootdir=index_path.parent;indexraw=package_read(index_path,None);ix=parse(indexraw)
 need(ix["schema"]=="r47.getw25.offline-proof-transport-index.v1","transport schema")
 need(ident(ix["source_index"])==NEW_INDEX and ident(ix["parent_index"])==NEW_PARENT,"exact fixed candidate and parent")
 parts=[]
 for n,e in enumerate(ix["parts"]):
  rel=Path(e["file"]);need(str(rel)==e["file"]and not rel.is_absolute()and ".."not in rel.parts and rel.name==str(n).zfill(3)+".xz.b64","exact ordered parts")
  raw=package_read(rootdir/rel,e);need(raw.endswith(b"\n")and not raw.endswith(b"\n\n"),"one final transport LF");parts.append(raw[:-1])
 transport=b"".join(parts);compressed=base64.b64decode(transport,validate=True)
 need(base64.b64encode(compressed)==transport and pin(compressed)==ident(ix["archive"]["compressed"]),"whole canonical base64 and compressed stream")
 need(ix["archive"]["codec"]=="xz"and 0<ix["archive"]["decoded"]["bytes"]<500000000,"bounded decoded archive")
 d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=1073741824);raw=d.decompress(compressed,max_length=ix["archive"]["decoded"]["bytes"]+1)
 need(d.eof and not d.unused_data and pin(raw)==ident(ix["archive"]["decoded"]),"whole exact single XZ archive")
 archive_raw=raw;A=parse(raw);need(A["schema"]=="r47.getw25.complete110-proof-byte-archive.v1","literal archive schema")
 need(A["physical_records"]==ix["physical_files"]and len(A["physical_records"])==ix["physical_files_count"],"complete physical record manifest")
 payloads={}
 for key,e in A["payloads"].items():
  if e["encoding"]=="utf8":b=e["whole_utf8"].encode()
  elif e["encoding"]=="base64":
   b=base64.b64decode(e["data_base64"],validate=True);need(base64.b64encode(b).decode()==e["data_base64"],"canonical original binary")
  elif e["encoding"]=="exact-zlib9-of-utf8":
   v=e["whole_decoded_utf8"].encode();need(pin(v)==ident(e["decoded"]),"original decoded proof bytes")
   b=zlib.compress(v,9)
  else:raise ValueError("unknown exact payload encoding")
  need(pin(b)==e["pin"]and e["pin"]["sha256"]==key,"original complete payload bytes, including zlib regeneration")
  payloads[key]=b
 original={}
 for path,e in A["physical_records"].items():
  need(Path(path).is_absolute()and str(Path(path))==path and ".."not in Path(path).parts,"normalized archival original path")
  if "payload"in e:
   need(e["payload"]in payloads,"complete payload available");b=payloads[e["payload"]];need(pin(b)==e["pin"],"whole original record");original[path]=b
  else:need(set(e)=={"pin","from_complete_inverse"},"explicit inverse-derived current file")
 def read(e):
  need(e["path"]in original,"offline original available "+e["path"]);b=original[e["path"]];need(pin(b)==ident(e),"complete original byte pin");return b
 H=parse(read(A["component_handoff"]));Iraw=read(A["source_index"]);I=parse(Iraw);parent_raw=read(A["parent_index"]);parent=parse(parent_raw)
 need(pin(Iraw)==NEW_INDEX and pin(parent_raw)==NEW_PARENT and H["source_index"]==A["source_index"],"fixed source endpoints")
 _,inverse=component_packed(read,H["full_source_inverse"])
 need(inverse["schema"]=="r47.getw25.capacity-component.complete110-inverse.v1"and inverse["whole_forward_inverse"]is True,"full inverse schema")
 need(inverse["before_index"]==parent and inverse["after_index"]==I and inverse["before_index_utf8"].encode()==parent_raw and inverse["after_index_utf8"].encode()==Iraw,"both original index byte strings")
 groups={};before={};changed=[]
 for group,folder,count in GROUPS:
  need(len(inverse["groups"][group])==len(I[group])==len(parent[group])==count and set(inverse["groups"][group])==set(I[group])==set(parent[group]),"exact110 populations")
  groups[group]={};before[group]={}
  for name,e in inverse["groups"][group].items():
   rel=Path(name);need(str(rel)==name and not rel.is_absolute()and ".."not in rel.parts,"normalized full source member")
   a=e["before_utf8"].encode();b=e["after_utf8"].encode();need(pin(a)==ident(e["before"])==ident(parent[group][name])and pin(b)==ident(e["after"])==ident(I[group][name]),"literal full file forward/reverse")
   path=I[group][name]["path"];row=A["physical_records"][path]
   need(row["from_complete_inverse"]=={"group":group,"name":name,"side":"after"}and row["pin"]==pin(b),"complete physical-to-literal projection")
   original[path]=b;groups[group][name]=b;before[group][name]=a
   if a!=b:changed.append([group,name])
 need(len(changed)==27 and all(g=="source82"for g,n in changed),"27 changed and83 unchanged literal files")
 need(set(original)==set(A["physical_records"]),"all complete physical originals reconstructed")
 prefix=parse(read(A["prefix_report"]));need(len(prefix["watched_inputs"])==150,"frozen original150 direct read set")
 for e in prefix["watched_inputs"].values():read(e)
 q=parse(read(A["original_cold_request"]));CR=parse(read(H["report"]));cq=parse(read(CR["inputs"]));SH=parse(read(A["structure_handoff"]));SR=parse(read(SH["report"]))
 need(q["source_index"]==A["source_index"]and CR["after_counts"]==NEW_COUNTS and SR["counts"]==NEW_COUNTS,"actual component/structure identities")
 root=Path(H["assembly"])
 M=module(read,I["source82"][NEW_BUILD],"_getw25_original_cold_builder",BUILDER)
 need(q["builder"]==BUILDER and M.LIMITS==q["limits"]and M.SUPPORT==cq["support_sha256"],"unchanged original builder/limits and both supports")
 T=module(read,cq["transform"],"_getw25_frozen_typed_forwarding",NEW_TRANSFORM);S=T.validate_spec(read(cq["spec"]))
 need(S["parent_source_index"]==NEW_PARENT and S["original_limits"]==M.LIMITS,"exact component specification")
 old_manifest=parse(before["source82"][NEW_MANIFEST]);new_manifest=parse(groups["source82"][NEW_MANIFEST])
 old_paths={parent["source82"][n]["path"]:b for n,b in before["source82"].items()}
 new_paths={I["source82"][n]["path"]:b for n,b in groups["source82"].items()}
 def memory_bind(paths,p,digest=None):
  need(str(p)in paths,"builder complete-envelope read belongs to frozen82");raw=paths[str(p)]
  need(digest is None or pin(raw)["sha256"]==digest,"whole parser envelope SHA");return raw
 old_runtime,old_units,old_summary=M.check_sources(old_manifest,Path(parent["source82"][NEW_MANIFEST]["path"]).parent,lambda p,digest=None:memory_bind(old_paths,p,digest))
 runtime,units,summary=M.check_sources(new_manifest,root/"source82"/"tools/current_runtime/source",lambda p,digest=None:memory_bind(new_paths,p,digest))
 need(len(old_units)==len(units)==64 and old_runtime==before["source82"][NEW_RUNTIME]and runtime==groups["source82"][NEW_RUNTIME],"both complete64 original envelope gates")
 oldp=M.parse_source(old_runtime);newp=M.parse_source(runtime);need(oldp["signatures"]==newp["signatures"]and set(oldp["definitions"])==set(newp["definitions"]),"all original aggregate prototypes")
 expected_runtime,edits=T.apply_bodies(old_runtime,S);need(expected_runtime==runtime and inverse["body_edits"]["runtime"]==edits,"entire aggregate exact25 forward projection")
 old_by={e["name"]:(e,b,p)for e,b,p in old_units};new_by={e["name"]:(e,b,p)for e,b,p in units}
 external=S["canonical"]["whole_utf8"].encode().split(b"\n",1)[0].replace(b"entry(b0)",b"external()")+b"\n"
 changes={NEW_RUNTIME,NEW_MANIFEST};new_edges=[];unit_proof={};cross_before=cross_after=0
 need(set(inverse["body_edits"])=={"runtime",*S["owners"]},"only exact25 owner and aggregate edits")
 for owner in sorted(S["owners"]):
  e,old,p=old_by[owner];member=NEW_UNITS+e["path"];changes.add(member)
  need(pin(old)==S["owners"][owner]["before"]and len(p["signatures"])==S["owners"][owner]["signatures_before"],"complete selected owner preimage")
  expected,body=T.apply_bodies(old,S,owner=owner)
  if S["owners"][owner]["append_getw_import"]:expected+=external
  need(expected==new_by[owner][1]and body==inverse["body_edits"][owner],"full selected owner forward/inverse")
 need(len(changes)==27 and set(inverse["changed_source_files"])==set(CR["changed_source_files"])==changes,"all27 complete source edits")
 for group,folder,count in GROUPS:
  for name,raw in groups[group].items():
   if group!="source82"or name not in changes:need(raw==before[group][name],"all83 untouched source/client files")
 need(sum(groups["source82"][n]!=before["source82"][n]for n in groups["source82"])==27,"exact changed source population")
 for e in S["kept_aliases"]:
  need(oldp["definitions"][e["name"]]==newp["definitions"][e["name"]]and pin(oldp["definitions"][e["name"]])==e["before"],"all7 refused aliases retained")
  need(old_by[e["owner"]][1]==new_by[e["owner"]][1]and len(old_by[e["owner"]][2]["signatures"])==256 and e["conservative_signatures_after"]==257,"all7 original256 units retained")
 manifest=before["source82"][NEW_MANIFEST]
 for edit in inverse["manifest_edits"]:
  a=edit["before_utf8"].encode();b=edit["after_utf8"].encode()
  need(pin(a)==edit["before"]and pin(b)==edit["after"]and manifest.count(a)==1,"unique complete manifest forward edit");manifest=manifest.replace(a,b,1)
 need(manifest==groups["source82"][NEW_MANIFEST],"whole raw manifest forward equality")
 for edit in reversed(inverse["manifest_edits"]):
  a=edit["before_utf8"].encode();b=edit["after_utf8"].encode()
  need(manifest.count(b)==1,"unique complete manifest reverse edit");manifest=manifest.replace(b,a,1)
 need(manifest==before["source82"][NEW_MANIFEST],"whole raw manifest restored")
 target=parse(json.dumps(old_manifest).encode());target["runtime"].update(sha256=pin(runtime)["sha256"],**{k:NEW_COUNTS[k]for k in("functions","blocks","instructions")})
 for e in target["units"]:
  if e["name"]in S["owners"]:e["sha256"]=pin(groups["source82"][NEW_UNITS+e["path"]])["sha256"]
 need(target==new_manifest and "expected_native_sha256"not in new_manifest,"only frozen manifest fields; no inherited native pin")
 for owner,(e,old,p)in old_by.items():
  _,new,z=new_by[owner];added={"getw"}if owner in S["owners"]and S["owners"][owner]["append_getw_import"]else set()
  need(p["exports"]==z["exports"]and set(p["definitions"])==set(z["definitions"]),"all64 original exports/definitions")
  need(set(z["imports"])==set(p["imports"])|added and all(z["signatures"][n]==a for n,a in p["signatures"].items()),"all original import and prototype bytes/types retained")
  if added:need(z["imports"]["getw"]==oldp["signatures"]["getw"],"only exact canonical getw import")
  olddeps=set(old_summary["module_dependencies"][owner]);newdeps=set(summary["module_dependencies"][owner])
  need(olddeps<=newdeps and newdeps-olddeps<=({"scan3920v1_00"}if added else set()),"only original canonical provider edge")
  new_edges += [[owner,n]for n in sorted(newdeps-olddeps)]
  cross_before+=sum(1 for b in p["definitions"].values()for call in M.CALL.findall(b)if call.decode()in p["imports"])
  cross_after+=sum(1 for b in z["definitions"].values()for call in M.CALL.findall(b)if call.decode()in z["imports"])
  unit_proof[owner]={"before":pin(old),"after":pin(new),"definitions_before":{n:pin(b)for n,b in sorted(p["definitions"].items())},"definitions_after":{n:pin(b)for n,b in sorted(z["definitions"].items())},"exports":p["exports"],"original_signatures":component_plain(p["signatures"]),"final_signatures":component_plain(z["signatures"]),"imports_before":component_plain(p["imports"]),"imports_after":component_plain(z["imports"]),"counts_before":{k:p[k]for k in("functions","blocks","instructions")},"counts_after":{k:z[k]for k in("functions","blocks","instructions")}}
 need(cross_before==cross_after==NEW_COUNTS["external_calls"]and summary["global_exports"]==old_summary["global_exports"],"complete external call and global export counts")
 _,abi=component_packed(read,H["complete_unit_abi_dag_proof"])
 expected_abi={"schema":"r47.getw25.capacity-component.complete64-abi-dag.v1","before_summary":old_summary,"after_summary":summary,"all64":unit_proof,"new_edges":new_edges,"exact_two_support_units":{n:pin(old_by[n][1])for n in sorted(M.SUPPORT)},"all_original_exports_and_abis_preserved":True,"original_module_dag_check_executed":True,"original_limits":M.LIMITS}
 need(abi==expected_abi,"complete original64 ABI/DAG proof equality")
 refinement=T.structural_proof(S,runtime,old_runtime)
 need(parse(read(H["refinement"]))==refinement==parse(read(SR["proofs"]["refinement"])),"complete typed forwarding proof from both actual gates")
 need(parse(read(H["model_projection"]))==refinement["model_inline_projection"]and refinement["model_inline_projection"]["model_executed"]is False,"explicit exact model inline projection, no model execution")
 proof_status={"SSA":"PASS_ORIGINAL_NATIVE_SSA_CAPACITY","declarations":"PASS_COMPLETE_DECLARATION_UNIQUENESS","CFG":"PASS_ALL_NATIVE_CFG_REACHABILITY"}
 for name,status in proof_status.items():
  _,proof=component_packed(read,SR["proofs"][name])
  need(proof["status"]==status and not proof["violations"]and proof["aggregate_functions"]==4459 and proof["unit_function_instances"]==4487,"complete original native guard proof "+name)
  if name=="SSA":need(proof["maximum_highest_slot"]==SR["SSA_maximum_highest_slot"]and proof["maximum_highest_slot"]<=2047,"exact original native2047 limit")

 MH=parse(read(A["machine_handoff"]));MR=parse(read(MH["report"]));selected=parse(read(MH["selected25"]));complete64=parse(read(MH["complete64"]));coldfact=parse(read(MH["complete_cold_fact"]))
 need(MR["status"]==MH["status"]=="PASS_COMPLETE_ORIGINAL65_AND_SELECTED25_MACHINE_READBACK"and MR["source_index"]==A["source_index"],"complete machine readback record identity")
 need(len(selected["selected25"])==25 and len(complete64["units"])==64,"complete25/64 record populations")
 for row in selected["selected25"]:
  code=bytes.fromhex(row["new_complete_machine_code_hex"])
  need(pin(code)==row["new_complete_machine_code"]and len(code)==row["new_machine_record"]["size"]==162,"complete measured wrapper code")
  need(row["old_machine_record"]["size"]==942 and row["old_machine_record"]["decoded_frame"]==992 and row["new_machine_record"]["decoded_frame"]==640,"exact measured text/frame comparisons")
 need({k:v for k,v in complete64["complete_longest"].items()if k!="per_function_path_bytes"}==MR["current_stack"],"complete stack measurement metadata")
 need(coldfact["source"]["full_source_qualification"]is False and coldfact["source"]["candidate_machine_measurement_only"]is True,"machine-only qualification retained")
 result={"schema":"r47.getw25.offline-proof-reader-result.v1","status":"PASS_COMPLETE_OFFLINE_GETW25_ORIGINAL_BYTES_AND_INVERSES","index":pin(indexraw),"archive_compressed":pin(compressed),"archive_decoded":pin(archive_raw),"source_index":A["source_index"],"physical_originals":len(original),"current_source82_client28_files":110,"literal_parent_files":110,"changed_source_files":27,"unchanged_files":83,"complete64_ABI_DAG_recomputed":True,"complete_typed_forwarding_projection":True,"machine_metadata":{"selected_functions":25,"source_object_units":64,"image":MR["native"],"stack":MR["current_stack"],"selected_text_bytes_removed":19500,"selected_frame_bytes_removed":8800},"original_zlib_streams_reconstructed_byte_exact":True,"compiler_executed":False,"native_executed":False,"semantic_models_executed":False,"full_SOURCE_qualification":False,"elapsed_seconds":time.monotonic()-start}
 return result,original,I
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--index",type=Path,default=Path(__file__).resolve().parent/"INDEX.json");ap.add_argument("--report",type=Path);ap.add_argument("--materialize",type=Path);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(180)
 def audit(event,args):
  if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("offline reader never executes native or network")
 sys.addaudithook(audit)
 result,original,I=verify(a.index.absolute())
 if a.materialize:
  out=a.materialize.absolute();need(not out.exists()and not any(p.is_symlink()for p in(out,*out.parents)),"fresh ordinary materialization");out.mkdir(parents=True,exist_ok=False);mapping={}
  for group,folder,count in GROUPS:
   for name,e in I[group].items():
    p=out/folder/name;p.parent.mkdir(parents=True,exist_ok=True);b=original[e["path"]]
    with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,"whole materialized file");mapping[e["path"]]={"path":str(p),**pin(b)}
  with(out/"ORIGINAL_INDEX.json").open("xb")as f:f.write(original[result["source_index"]["path"]])
  with(out/"EXPLICIT_PATH_MAP.json").open("xb")as f:f.write(enc(mapping))
  result["materialized_current110"]=True
 if a.report:
  p=a.report.absolute();p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(enc(result));f.flush();os.fsync(f.fileno())
 print(json.dumps(result,sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())

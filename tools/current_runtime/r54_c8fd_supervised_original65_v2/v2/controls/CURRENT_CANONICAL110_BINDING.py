"""Complete current canonical110 identity and fresh original-parser relations.

This module reads complete current, original-candidate and prior-reference bytes.
It does not transfer any SOURCE, numerical or native execution qualification.
"""
import ast,hashlib,json,stat
from pathlib import Path
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def unique(pairs):
 out={}
 for key,value in pairs:
  need(key not in out,"unique JSON key");out[key]=value
 return out
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def ordinary_relative(name):
 p=Path(name);need(str(p)==name and not p.is_absolute()and bool(p.parts)and ".."not in p.parts,"ordinary exact relative member")
 return p
FROZEN=parse("{\"source_index\":{\"bytes\":41463,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/CANONICAL_SOURCE_INDEX.json\",\"sha256\":\"e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672\"},\"origin_index\":{\"bytes\":41460,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/ORIGIN_SOURCE_INDEX.json\",\"sha256\":\"0dd9e43aae796df57d0469b4817ad83385351ab8da82d34f75885e708214273e\"},\"member_path_map\":{\"bytes\":96385,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/MEMBER_PATH_MAP.json\",\"sha256\":\"60ccb3bdcd74ff4d55f79be3ac76faa6f442eaebb7916162557a890020f6a22d\"},\"original_source_index\":{\"bytes\":22939,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-candidate-source-v5b/SOURCE_INDEX.json\",\"sha256\":\"c8fd9ba14e923944698af07fe164892645bd7074c628b1cf19a483e5ead4e98a\"},\"complete_input_readback\":{\"bytes\":442499,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/COMPLETE_INPUT_READBACK.json\",\"sha256\":\"90531e27507aff5e0ffc249585c2e7349276f1e8fb215c7fde064cdd92cf0df9\"},\"normalization_report\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/REPORT.json\",\"bytes\":181723,\"sha256\":\"42d6195d3932b72c0886fa338bb12de8082507d940a3675dd8772b1b06893bdf\"},\"source_preparation_report\":{\"bytes\":118219,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-candidate-source-v5b/REPORT.json\",\"sha256\":\"d327ff20aac5722ad4e6e14aa29e1c37f1c0f9339f01a9fd024dc405843c0d93\"},\"prior_source_index\":{\"bytes\":41148,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/page-cursor-original65-actual-v1/DIAGNOSTIC_SOURCE_INDEX.json\",\"sha256\":\"38d66e1833ddf96197e2fd69e2da495cd771ce210c29102babdd801cc25d3b17\"},\"expected_source_counts\":{\"blocks\":44361,\"external_calls\":26478,\"functions\":4470,\"instructions\":211340,\"unit_count\":64},\"expected_native\":{\"bytes\":16773120,\"sha256\":\"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef\"},\"expected_source_bytes\":32993978,\"limits\":{\"blocks\":2560,\"blocks_per_function\":256,\"functions\":256,\"image_bytes\":16777216,\"instructions\":8192,\"link_bytes\":33554432,\"object_bytes\":1048576,\"objects\":64,\"parameters\":16,\"results\":3,\"source_bytes\":1048576,\"stack_bytes\":8388608,\"stack_path_bytes\":8384512,\"stack_reserve_bytes\":4096}}")

def verify(read,q):
 need({k:q[k]for k in FROZEN}==FROZEN,"entire fixed c8fd/e04b/0dd9/60ccb/a49 source endpoint")
 watched={}
 def whole(row):
  need(type(row)is dict and set(row)=={"path","bytes","sha256"}and type(row["bytes"])is int and row["bytes"]>=0,"full exact input row")
  raw=read(row);need(type(raw)is bytes and pin(raw)==ident(row),"whole source binding input "+row["path"])
  need(row["path"]not in watched or watched[row["path"]]==row,"one complete input identity")
  watched[row["path"]]=dict(row);return raw
 iraw=whole(q["source_index"]);I=parse(iraw);oraw=whole(q["origin_index"]);O=parse(oraw)
 P=parse(whole(q["member_path_map"]));D=parse(whole(q["complete_input_readback"]))
 N=parse(whole(q["normalization_report"]));S=parse(whole(q["source_preparation_report"]))
 araw=whole(q["original_source_index"]);A=parse(araw);B=parse(whole(q["prior_source_index"]))
 need(I["schema"]=="r54.canonical110.physical-source-input-index.v1"and O["schema"]=="r54.normalized110.original-source-input-index.v1","current canonical and origin schemas")
 need(A["schema"]=="heptatorch.integrated-compat.source110.r53.v1"and A["status"]=="PASS_INTEGRATED_SOURCE_ONLY"and A["actual_source"]is True,"original exact composition index")
 need(A["unit_count"]==64 and len(A["files"])==110 and A["limits"]==q["limits"],"original current all110 and all14")
 need(A["original_SOURCE_gate_qualified"]is False and A["runtime_qualified"]is False,"preserve source-candidate scope")
 need(S["status"]=="PASS_CURRENT110_ORIGINAL64_SOURCE_CANDIDATE_ONLY"and S["source_index"]==q["original_source_index"],"whole actual source preparation record")
 need(S["original_SOURCE_gate_executed"]is False and S["original_SOURCE_gate_qualified"]is False and S["compiler_executed"]is False and S["native_executed"]is False,"original preparation qualification remains false")
 need(N["schema"]=="r54.canonical-input-preparation.result.v1"and N["status"]=="PASS_COMPLETE_CANONICAL_INPUTS_SOURCE_PENDING","whole normalization record")
 need(N["current_endpoint"]==dict(source_index=q["source_index"],original_index=q["origin_index"],member_path_map=q["member_path_map"]),"all three canonical endpoint rows")
 need(N["canonical_source_index"]==q["source_index"]and N["original_index"]==q["origin_index"]and N["member_path_map"]==q["member_path_map"]and N["complete_input_readback"]==q["complete_input_readback"],"full normalization output bindings")
 need(N["counts"]==D["counts"]==q["expected_source_counts"]and N["source_bytes"]==D["source_bytes"]==q["expected_source_bytes"],"complete current counts")
 need(N["actual_SOURCE"]is False and N["actual_native"]is None and N["full_SOURCE_admission"]is None and N["native3043_qualification"]is None,"normalization does not provide SOURCE or native authority")
 need(D["schema"]=="r54.canonical-source110.complete-input-readback.v1"and D["status"]=="PASS_INPUT_MATERIALIZATION_AND_FULL_PHYSICAL_GATE_ONLY","whole original input readback")
 need(D["original_selected_index"]==q["original_source_index"]and D["original_preparation_report"]==q["source_preparation_report"]and D["comparison_baseline"]["canonical"]==q["prior_source_index"],"complete declared before/current source relation")
 need(D["comparison_baseline"]["local_copy"]==q["prior_source_index"],"exact present prior index without path substitution")
 need(D["original14_limits"]==q["limits"]and N["unit_function_instances"]==D["unit_function_instances"]==4498,"all fourteen and current physical unit population")
 need(D["SOURCE_executed"]is False and D["native_executed"]is False and D["compiler_executed"]is False and D["linker_executed"]is False and D["recorded_cold_qualification_transferred"]is False,"no recorded-cold qualification transfer")
 need(P["schema"]=="r54.canonical110.complete-path-identity-map.v1"and P["member_counts"]==dict(source82=82,client14=14,canonical_client14=14),"complete exact path map")
 need(P["original_source_index"]==P["original_index_bytes"]==q["source_index"]and P["original_origin_index"]==P["original_origin_index_bytes"]==q["origin_index"]and P["complete_input_readback"]==q["complete_input_readback"],"both full indexes and whole readback mapped")
 need(P["normalization_preserves_all110_member_bytes"]is True and P["actual_native"]is None and P["full_SOURCE_admission"]is None,"path map scope")
 need(len(P["members"])==110,"full path-map population")
 mapped={(x["group"],x["name"]):x for x in P["members"]};need(len(mapped)==110,"unique exact group/name path map")
 rows={};groups={};prior={};expected_before={};expected_restored={};expected_materialized={};member_relation=[];changes={};total=0
 candidate=Path(P["candidate"]);original_candidate=Path(q["original_source_index"]["path"]).parent/"candidate"
 need(candidate.is_absolute()and original_candidate.is_absolute(),"physical current roots")
 for group,count in(("source82",82),("client14",14),("canonical_client14",14)):
  physical_group="canonical-client14"if group=="canonical_client14"else group
  need(len(I[group])==len(O[group])==len(B[group])==count and set(I[group])==set(O[group])==set(B[group]),"complete source/client name population")
  rows[group]={};groups[group]={};prior[group]={};changes[group]=[]
  for name,row in I[group].items():
   rel=ordinary_relative(name);flat=physical_group+"/"+name;m=mapped[(group,name)]
   expected_row=dict(path=str(candidate/physical_group/rel),**ident(row))
   need(row==O[group][name]==m["original"]==m["desktop"]==expected_row,"complete canonical/origin/map actual row")
   need(set(m)=={"group","name","original","desktop","original_put_fsync_and_full_readback","whole_utf8_roundtrip"}and m["original_put_fsync_and_full_readback"]is True and m["whole_utf8_roundtrip"]is True,"full original map record")
   need(flat in A["files"]and ident(row)==A["files"][flat],"whole original composition member identity")
   source_row=dict(path=str(original_candidate/physical_group/rel),**A["files"][flat])
   current=whole(row);restored=whole(source_row);before=whole(B[group][name])
   need(current==restored and current.decode("utf-8").encode("utf-8")==current,"all original/materialized whole source bytes equal")
   need(before.decode("utf-8").encode("utf-8")==before,"whole prior UTF8 bytes")
   groups[group][name]=current;prior[group][name]=before;rows[group][name]=dict(row);total+=len(current)
   expected_before[flat]=B[group][name];expected_restored[flat]=source_row;expected_materialized[flat]=row
   same=before==current
   if not same:changes[group].append(name)
   if group!="source82"and name.endswith(".py"):ast.parse(current)
   member_relation.append(dict(group=group,name=name,before=B[group][name],original_current=source_row,canonical_current=row,whole_before_after_equal=same,whole_original_materialized_equal=True))
  changes[group].sort()
  for root in(candidate/physical_group,original_candidate/physical_group):
   need(root.is_dir()and not any(x.is_symlink()for x in(root,*root.parents)),"ordinary physical source tree")
   found=set()
   for f in root.rglob("*"):
    need(not f.is_symlink(),"no symbolic source member")
    st=f.lstat()
    if stat.S_ISREG(st.st_mode):
     need(st.st_nlink==1,"single-link source member");found.add(f.relative_to(root).as_posix())
    else:need(stat.S_ISDIR(st.st_mode),"only ordinary source files and directories")
   need(found==set(I[group]),"complete actual source directory membership")
 need(len(mapped)==len(member_relation)==110 and total==32993978,"whole110 current bytes and membership")
 need(D["before_members"]==expected_before and D["restored_members"]==expected_restored and D["materialized_members"]==expected_materialized,"every original full before/restored/materialized row")
 need(set(A["files"])==set(expected_materialized),"all original flat members exactly exhausted")
 need(changes==D["selected_target"]["changed_members_from_comparison_baseline"],"every changed and unchanged source file checked from actual bytes")
 need(sum(map(len,changes.values()))==67 and len(member_relation)-sum(map(len,changes.values()))==43,"all67 changed and43 unchanged members")
 client_changed=[];client_same=[]
 for group in("client14","canonical_client14"):
  for name in sorted(groups[group]):
   before,after=prior[group][name],groups[group][name]
   if before==after:client_same.append(dict(group=group,name=name,identity=pin(after)))
   else:client_changed.append(dict(group=group,name=name,before=pin(before),after=pin(after)))
 cr=D["client_input_relation"]
 need(client_changed==cr["changed_files"]and client_same==cr["unchanged_files"]and len(client_changed)==cr["changed_count"]==8 and len(client_same)==cr["unchanged_count"]==20,"all8 current client changes and20 whole unchanged files")
 need(cr["semantic_population_executed"]is False and cr["semantic_behavioral_equivalence"]is None,"byte relations do not infer client behavior")
 common=dict(parent_index=q["original_source_index"],composition=q["complete_input_readback"],**rows,**q["expected_source_counts"],limits=q["limits"],full_SOURCE_admission=None,actual_native=None,qualification=None)
 need(O==dict(schema="r54.normalized110.original-source-input-index.v1",original_index=q["original_source_index"],**common),"complete16-key original index reconstruction")
 need(I==dict(schema="r54.canonical110.physical-source-input-index.v1",original_index=q["origin_index"],**common),"complete16-key canonical index reconstruction")
 source=groups["source82"];runtime="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";manifest=parse(source[mr])
 need(len(manifest["units"])==64 and manifest["runtime"]==dict(path="runtime.hepta",sha256=pin(source[runtime])["sha256"],**{k:q["expected_source_counts"][k]for k in("functions","blocks","instructions")}),"complete current manifest/runtime binding")
 return dict(index=I,origin=O,prior_index=B,rows=rows,groups=groups,prior_groups=prior,manifest=manifest,input_readback=D,normalization=N,source_preparation=S,watched_inputs=watched,member_relation=member_relation,changed_members=changes,original_index_bytes=dict(canonical=pin(iraw),origin=pin(oraw),composition=pin(araw)))

def parsed_relation(M,P,current_runtime,current_units,current_summary):
 need(M.LIMITS==FROZEN["limits"],"unchanged original parser limits")
 runtime="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json"
 old_source=P["prior_groups"]["source82"];old_manifest=parse(old_source[mr]);root=Path(P["prior_index"]["source82"][mr]["path"]).parent
 def old_bind(path,expected):
  rel="tools/current_runtime/source/"+Path(path).relative_to(root).as_posix();raw=old_source[rel]
  need(pin(raw)["sha256"]==expected,"prior manifest binds full original source");return raw
 old_runtime,old_units,old_summary=M.check_sources(old_manifest,root,old_bind)
 need(old_runtime==old_source[runtime]and current_runtime==P["groups"]["source82"][runtime],"whole parsed current and prior aggregate")
 need(len(old_units)==len(current_units)==64 and current_summary==P["input_readback"]["complete64_original_builder"],"both complete64 original source checks")
 a=M.parse_source(old_runtime);b=M.parse_source(current_runtime);names_a=set(a["definitions"]);names_b=set(b["definitions"])
 changed=sorted(n for n in names_a&names_b if a["definitions"][n]!=b["definitions"][n]);unchanged=sorted(n for n in names_a&names_b if a["definitions"][n]==b["definitions"][n])
 added=sorted(names_b-names_a);removed=sorted(names_a-names_b)
 def calls(units):return sum(sum(t.decode()in u["imports"]for t in M.CALL.findall(raw))for e,raw,u in units)
 before_calls,after_calls=calls(old_units),calls(current_units)
 delta=dict(before_counts={k:a[k]for k in("functions","blocks","instructions")},after_counts={k:b[k]for k in("functions","blocks","instructions")},changed_functions=changed,unchanged_functions=unchanged,added_functions=added,removed_functions=removed,external_calls_before=before_calls,external_calls_after=after_calls,unit_function_instances_before=sum(u["functions"]for e,raw,u in old_units),unit_function_instances_after=sum(u["functions"]for e,raw,u in current_units))
 need(delta==P["input_readback"]["full_physical_relation"]==P["normalization"]["complete_function_delta"],"every current4470/prior4461 function and full64 occurrence relationship recomputed")
 need((len(changed),len(added),len(removed),len(unchanged))==(65,9,0,4396),"complete function delta population")
 def record(parsed,name):
  if name not in parsed["definitions"]:return None
  return dict(body=pin(parsed["definitions"][name]),signature=parsed["signatures"][name],calls=sorted(parsed["calls"][name]))
 functions=[dict(name=n,before=record(a,n),after=record(b,n),whole_body_equal=n in names_a&names_b and a["definitions"][n]==b["definitions"][n])for n in sorted(names_a|names_b)]
 units=[]
 for (e0,r0,u0),(e1,r1,u1)in zip(old_units,current_units):
  need(e0["name"]==e1["name"],"all64 original unit ordering")
  def unit(e,raw,u):return dict(name=e["name"],source=pin(raw),functions=u["functions"],blocks=u["blocks"],instructions=u["instructions"],exports=u["exports"],imports=u["imports"],signatures=u["signatures"],calls={n:sorted(v)for n,v in u["calls"].items()})
  units.append(dict(name=e1["name"],before=unit(e0,r0,u0),after=unit(e1,r1,u1),whole_unit_equal=r0==r1))
 return dict(schema="r54.c8fd.actual-supervised65.complete-source110-relation.v1",canonical_source_index=FROZEN["source_index"],origin_index=FROZEN["origin_index"],member_path_map=FROZEN["member_path_map"],original_source_index=FROZEN["original_source_index"],prior_source_index=FROZEN["prior_source_index"],original_index_bytes=P["original_index_bytes"],complete110_member_relation=P["member_relation"],changed_members=P["changed_members"],complete_function_delta=delta,complete_function_rows=functions,complete64_unit_relations=units,prior_summary=old_summary,current_summary=current_summary,all110_current_and_prior_whole_bytes_checked=True,all110_original_current_and_canonical_bytes_equal=True,all28_client_bytes_checked=True,all14_limits_unchanged=True,semantic_models_executed=False,native_executed=False,full_SOURCE_admission=None,numerical_qualification=None)


# Evidence transport only. Original parser values and every gate above stay intact.
import math,struct
EVIDENCE_SCHEMA="r54.c8fd.complete-source-relation.lossless-python-values.v1"
def _evidence_utf8(raw):
 try:text=raw.decode("utf-8")
 except UnicodeDecodeError:return None
 need(text.encode("utf-8")==raw,"complete evidence bytes UTF8 roundtrip")
 return text
def _evidence_pack(value):
 t=type(value)
 if t is type(None):return {"type":"none"}
 if t is bool:return {"type":"bool","value":value}
 if t is int:return {"type":"int","decimal":str(value)}
 if t is str:
  need(value.encode("utf-8").decode("utf-8")==value,"complete evidence string UTF8 roundtrip")
  return {"type":"str","utf8":value}
 if t is bytes:return {"type":"bytes","hex":value.hex(),"utf8":_evidence_utf8(value),**pin(value)}
 if t is float:
  need(math.isfinite(value),"finite original evidence float")
  return {"type":"float","hex":value.hex(),"ieee754_hex":struct.pack(">d",value).hex()}
 if t in(list,tuple):return {"type":t.__name__,"items":[_evidence_pack(x)for x in value]}
 if t is dict:return {"type":"dict","entries":[[_evidence_pack(k),_evidence_pack(v)]for k,v in value.items()]}
 if t in(set,frozenset):
  rows=[_evidence_pack(x)for x in value];rows.sort(key=lambda x:json.dumps(x,sort_keys=True,ensure_ascii=True,allow_nan=False))
  return {"type":t.__name__,"items":rows}
 raise TypeError("unsupported complete evidence value type: "+t.__name__)
def _evidence_unpack(node):
 need(type(node)is dict and type(node.get("type"))is str,"explicit evidence node tag")
 tag=node["type"]
 if tag=="none":
  need(set(node)=={"type"},"none evidence fields");return None
 if tag=="bool":
  need(set(node)=={"type","value"}and type(node["value"])is bool,"bool evidence fields");return node["value"]
 if tag=="int":
  need(set(node)=={"type","decimal"}and type(node["decimal"])is str,"integer evidence fields")
  value=int(node["decimal"]);need(str(value)==node["decimal"],"canonical complete integer decimal");return value
 if tag=="str":
  need(set(node)=={"type","utf8"}and type(node["utf8"])is str,"string evidence fields")
  value=node["utf8"];need(value.encode("utf-8").decode("utf-8")==value,"complete string UTF8 inverse");return value
 if tag=="bytes":
  need(set(node)=={"type","hex","utf8","bytes","sha256"}and type(node["hex"])is str and type(node["bytes"])is int and type(node["sha256"])is str,"byte evidence fields")
  value=bytes.fromhex(node["hex"]);need(value.hex()==node["hex"]and pin(value)=={k:node[k]for k in("bytes","sha256")},"complete byte hex and pin inverse")
  need(_evidence_utf8(value)==node["utf8"]and(node["utf8"]is None or type(node["utf8"])is str),"complete optional byte UTF8 inverse");return value
 if tag=="float":
  need(set(node)=={"type","hex","ieee754_hex"}and type(node["hex"])is str and type(node["ieee754_hex"])is str,"float evidence fields")
  value=float.fromhex(node["hex"]);need(math.isfinite(value)and value.hex()==node["hex"]and struct.pack(">d",value).hex()==node["ieee754_hex"],"complete finite IEEE754 inverse");return value
 if tag in("list","tuple","set","frozenset"):
  need(set(node)=={"type","items"}and type(node["items"])is list,"sequence evidence fields")
  rows=[_evidence_unpack(x)for x in node["items"]]
  if tag=="list":return rows
  if tag=="tuple":return tuple(rows)
  value=set(rows)if tag=="set"else frozenset(rows);need(len(value)==len(rows),"no duplicate unordered evidence item")
  need(_evidence_pack(value)==node,"canonical unordered complete evidence");return value
 if tag=="dict":
  need(set(node)=={"type","entries"}and type(node["entries"])is list,"ordered dictionary evidence fields")
  value={}
  for entry in node["entries"]:
   need(type(entry)is list and len(entry)==2,"complete dictionary key/value pair")
   key,item=map(_evidence_unpack,entry);need(key not in value,"no duplicate complete evidence key");value[key]=item
  return value
 raise AssertionError("unknown complete evidence type tag")
def _evidence_same(a,b):
 if type(a)is not type(b):return False
 if type(a)is dict:
  return len(a)==len(b)and all(_evidence_same(ka,kb)and _evidence_same(va,vb)for(ka,va),(kb,vb)in zip(a.items(),b.items()))
 if type(a)in(list,tuple):return len(a)==len(b)and all(_evidence_same(x,y)for x,y in zip(a,b))
 if type(a)in(set,frozenset):return _evidence_pack(a)==_evidence_pack(b)
 if type(a)is float:return struct.pack(">d",a)==struct.pack(">d",b)
 return a==b
def _evidence_census(value):
 counts={};total_byte_leaf_bytes=0
 def visit(x):
  nonlocal total_byte_leaf_bytes
  name=type(x).__name__;counts[name]=counts.get(name,0)+1
  if type(x)is bytes:total_byte_leaf_bytes+=len(x)
  elif type(x)is dict:
   for k,v in x.items():visit(k);visit(v)
  elif type(x)in(list,tuple,set,frozenset):
   for item in x:visit(item)
 visit(value)
 return dict(node_types=dict(sorted(counts.items())),total_nodes=sum(counts.values()),byte_leaf_bytes=total_byte_leaf_bytes)
def decode_evidence(raw):
 need(type(raw)is bytes and raw.decode("utf-8").encode("utf-8")==raw,"whole evidence UTF8 bytes")
 envelope=parse(raw)
 need(type(envelope)is dict and set(envelope)=={"schema","value","complete_type_census"}and envelope["schema"]==EVIDENCE_SCHEMA,"complete typed evidence envelope")
 value=_evidence_unpack(envelope["value"])
 need(_evidence_pack(value)==envelope["value"]and _evidence_census(value)==envelope["complete_type_census"],"all evidence leaves and types exhausted")
 return value
def encode_evidence(value):
 packed=_evidence_pack(value);inverse=_evidence_unpack(packed)
 need(_evidence_same(value,inverse),"every original evidence type/key/order/value retained")
 envelope=dict(schema=EVIDENCE_SCHEMA,value=packed,complete_type_census=_evidence_census(value))
 raw=(json.dumps(envelope,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8")
 need(_evidence_same(value,decode_evidence(raw)),"whole JSON transport preserves every original Python value")
 return raw
def evidence_codec_controls():
 cases=[
  ("signature_bytes",(b"(s:u64,node:u64)",b"u64",b"memory")),
  ("complete_integer_domain",[0,1,-1,2**64-1,-2**63,2**100+7]),
  ("all_leaf_encodings",[None,False,True,"x\x00\u4e2d",b"",b"\x00\xff\x80",b"\xe4\xb8\xad",0.0,-0.0,1.25]),
  ("ordered_keys_and_containers",{b"bytes-key":(1,b"x"),"1":[2,{}],1:{"nested":frozenset((b"x",b"y"))},None:{1,2,3}})
 ]
 positives=[]
 for name,value in cases:
  raw=encode_evidence(value);need(_evidence_same(value,decode_evidence(raw)),name);positives.append(dict(name=name,encoded=pin(raw),complete_type_census=_evidence_census(value)))
 invalid=[
  {"type":"bytes","hex":"00","utf8":"x","bytes":1,"sha256":hashlib.sha256(b"\x00").hexdigest()},
  {"type":"bytes","hex":"0","utf8":None,"bytes":1,"sha256":hashlib.sha256(b"\x00").hexdigest()},
  {"type":"bytes","hex":"ff","utf8":"","bytes":1,"sha256":hashlib.sha256(b"\xff").hexdigest()},
  {"type":"bytes","hex":"FF","utf8":None,"bytes":1,"sha256":hashlib.sha256(b"\xff").hexdigest()},
  {"type":"bytes","hex":"00","utf8":"\x00","bytes":2,"sha256":hashlib.sha256(b"\x00").hexdigest()},
  {"type":"int","decimal":"01"},
  {"type":"bool","value":1},
  {"type":"str","utf8":1},
  {"type":"tuple","items":[],"extra":0},
  {"type":"dict","entries":[[{"type":"int","decimal":"1"},{"type":"none"}],[{"type":"bool","value":True},{"type":"none"}]]},
  {"type":"float","hex":"-0x0.0p+0","ieee754_hex":"0000000000000000"},
  {"type":"unknown"}
 ]
 negatives=[]
 for number,node in enumerate(invalid):
  try:_evidence_unpack(node)
  except(AssertionError,TypeError,ValueError,UnicodeError)as exc:negatives.append(dict(number=number,type=type(exc).__name__,rejected=True))
  else:raise AssertionError("malformed evidence accepted: "+str(number))
 need(len(positives)==4 and len(negatives)==12,"full evidence codec control population")
 return dict(schema="r54.c8fd.lossless-evidence-codec-controls.v1",positive=positives,negative=negatives,all_complete_types_keys_order_and_values_retained=True,parser_and_source_predicates_changed=False)

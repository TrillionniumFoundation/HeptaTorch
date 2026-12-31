"""Construct complete current4470 semantic/Owner inputs without executing a semantic model.
Original33 projections, original4456 baseline, original70+5 and19+4 full edit
prefixes remain explicit. All current source and client bytes are real inputs.
"""
import ast,copy,hashlib,json,os,re,resource,signal,stat,sys,time,types,zlib
from pathlib import Path
RP="tools/current_runtime/source/runtime.hepta"
BP="tools/current_runtime/build.py"
TARGET="native_f32_graph_external_owner_r46_v1"
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def once(b,a,z):
 need(b.count(a)==1,"one complete source preimage")
 q=b.replace(a,z,1);need(q.count(z)==1 and q.replace(z,a,1)==b,"one complete source inverse");return q
def pairs(items):
 result={}
 for k,v in items:
  need(k not in result,"duplicate JSON key");result[k]=v
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def plain(v):
 if isinstance(v,bytes):return v.decode("ascii")
 if isinstance(v,dict):return {str(k):plain(x)for k,x in v.items()}
 if isinstance(v,(tuple,list)):return [plain(x)for x in v]
 if isinstance(v,set):return [plain(x)for x in sorted(v)]
 return v
def body_row(b):return dict(pin(b),text=b.decode())
def stamp(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
class Reader:
 def __init__(self):self.before={};self.after={}
 def __call__(self,row,final=False):
  need(type(row)is dict and {"path","bytes","sha256"}<=set(row),"complete pinned row")
  p=Path(row["path"]);need(p.is_absolute()and str(p)==row["path"]and".."not in p.parts,"normalized absolute input")
  a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular independent input")
  with p.open("rb")as f:
   need(stamp(os.fstat(f.fileno()))==stamp(a),"same opened input")
   raw=f.read(row["bytes"]+1);need(stamp(os.fstat(f.fileno()))==stamp(a),"unchanged entire input read")
  need(stamp(p.lstat())==stamp(a)and pin(raw)==ident(row),"exact complete input bytes")
  record=dict(row=dict(path=str(p),**pin(raw)),stat=list(stamp(a)))
  old=self.before.get(str(p));need(old is None or old==record,"one immutable physical input")
  if final:need(old==record,"full final input identity");self.after[str(p)]=record
  else:self.before[str(p)]=record
  return raw
 def finish(self):
  for record in list(self.before.values()):self(record["row"],True)
  need(self.after==self.before,"every complete original input re-read")
  return dict(before=self.before,after=self.after,all_complete_inputs_unchanged=True)
def put(path,raw):
 with Path(path).open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(Path(path).read_bytes()==raw,"full create-only output readback")
 return dict(path=str(path),**pin(raw))
def packed(path,value):
 raw=enc(value);return dict(compressed=put(path,zlib.compress(raw,9)),decoded=pin(raw))
def functions_record(M,parsed):
 rows={}
 for n,b in parsed["definitions"].items():
  calls=[c.decode()for c in M.CALL.findall(b)]
  need(set(calls)==parsed["calls"][n],"whole original parsed ordered calls")
  rows[n]=dict(body=pin(b),signature=plain(parsed["signatures"][n]),calls=calls,callees=sorted(parsed["calls"][n]))
 return rows
def apply_dictionary(base,spec):
 value=dict(base)
 for n,row in spec["functions"].items():
  a=row["before"]["text"].encode();b=row["after"]["text"].encode()
  need(value[n]==a and pin(a)==ident(row["before"])and pin(b)==ident(row["after"]),"all whole function endpoints")
  q=a
  for e in row["exact_edits"]:q=once(q,e["before"].encode(),e["after"].encode())
  need(q==b,"all exact function edits")
  for e in reversed(row["exact_edits"]):q=once(q,e["after"].encode(),e["before"].encode())
  need(q==a,"all exact function inverses");value[n]=b
 for n,row in spec.get("new_helpers",{}).items():
  b=row["text"].encode();need(n not in value and pin(b)==ident(row),"complete fresh helper");value[n]=b
 return value

def positioned_union_inverse(semantic,union,baseline,expected_functions,expected_helpers):
 need(len(union["functions"])==expected_functions and len(union["new_helpers"])==expected_helpers,"complete exact current functions and helpers")
 body=semantic;steps=[]
 for name,row in union["functions"].items():
  a,b=(row[key]["text"].encode()for key in("before","after"))
  need(pin(a)==ident(row["before"])and pin(b)==ident(row["after"]),"whole current union function endpoints")
  need(body.count(b)==1,"one complete current union after body")
  at=body.index(b);next_body=body[:at]+a+body[at+len(b):]
  steps.append(dict(kind="function",name=name,offset=at,before=pin(body),after=pin(next_body),removed=pin(b),inserted=pin(a)))
  body=next_body
 helpers=[]
 for name,row in union["new_helpers"].items():
  raw=row["text"].encode();need(pin(raw)==ident(row)and body.count(raw)==1,"one complete actual helper insertion")
  helpers.append((body.index(raw),name,raw))
 for at,name,raw in sorted(helpers,reverse=True):
  need(body[at:at+len(raw)]==raw,"complete helper at its real current position")
  next_body=body[:at]+body[at+len(raw):]
  steps.append(dict(kind="helper",name=name,offset=at,before=pin(body),after=pin(next_body),removed=pin(raw)))
  body=next_body
 need(body==baseline,"entire current semantic runtime inverses to the original4456 baseline")
 replay=body
 for step in reversed(steps):
  need(pin(replay)==step["after"],"complete inverse stage before positional replay")
  at=step["offset"];name=step["name"]
  if step["kind"]=="helper":
   raw=union["new_helpers"][name]["text"].encode();replay=replay[:at]+raw+replay[at:]
  else:
   a,b=(union["functions"][name][key]["text"].encode()for key in("before","after"))
   need(replay[at:at+len(a)]==a,"complete current union function replay preimage")
   replay=replay[:at]+b+replay[at+len(a):]
  need(pin(replay)==step["before"],"complete positional replay stage")
 need(replay==semantic,"every original function and all real helper insertion positions reconstruct current semantic bytes")
 return dict(steps=steps,whole_before=pin(baseline),whole_after=pin(semantic),
             full_forward_inverse=True,helper_positions_not_assumed_to_be_at_tail=True)


def derive(M,baseline,prior_physical,prior_semantic,current_physical,prior_union_raw,old19_raw,projection_raw,query_after_raw):
 old_union=parse(prior_union_raw);old19=parse(old19_raw);projection=parse(projection_raw)
 bp=M.parse_source(baseline);pp=M.parse_source(prior_physical);ps=M.parse_source(prior_semantic);cp=M.parse_source(current_physical)
 need(bp["functions"]==4456 and pp["functions"]==ps["functions"]==4461 and cp["functions"]==4470,"all full original/current function populations")
 need(old_union["parent_runtime"]==old19["parent_runtime"]==pin(baseline),"one complete original4456 Owner baseline")
 need(len(old_union["functions"])==70 and len(old_union["new_helpers"])==5 and len(old19["functions"])==19 and len(old19["new_helpers"])==4,"all original70+5 and19+4 rows")
 need(apply_dictionary(bp["definitions"],old_union)==ps["definitions"],"all prior4461 semantic definitions reconstructed from actual original70+5")
 prior_inverse=positioned_union_inverse(prior_semantic,old_union,baseline,70,5)
 need(len(projection["functions"])==33 and TARGET in projection["functions"]and projection["semantic"]==pin(prior_semantic),"all original33 source projections")
 semantic=current_physical;prior_rebuilt=prior_physical;projections=[]
 for name,row in projection["functions"].items():
  physical=row["physical"]["text"].encode();target=row["semantic"]["text"].encode()
  need(pin(physical)==ident(row["physical"])and pin(target)==ident(row["semantic"]),"entire original projection endpoint bodies")
  before=query_after_raw if name==TARGET else physical
  need(pp["definitions"][name]==cp["definitions"][name]==before,"all33 current projection roots unchanged against prior actual physical")
  semantic=once(semantic,before,target);prior_rebuilt=once(prior_rebuilt,before,target)
  projections.append(dict(function=name,actual_physical=body_row(before),semantic=body_row(target),prior_reference_physical=row["physical"]))
 need(prior_rebuilt==prior_semantic,"whole prior physical/semantic33 relation recomputed")
 reverse=semantic
 for row in reversed(projections):reverse=once(reverse,row["semantic"]["text"].encode(),row["actual_physical"]["text"].encode())
 need(reverse==current_physical,"complete current33 projection inverse")
 del reverse,prior_rebuilt
 sp=M.parse_source(semantic)
 need(sp["functions"]==4470 and sp["signatures"]==cp["signatures"]and set(sp["definitions"])==set(cp["definitions"]),"every complete current name and ABI preserved")
 ordinary=sorted(set(cp["definitions"])-set(projection["functions"]))
 need(len(ordinary)==4437 and all(sp["definitions"][n]==cp["definitions"][n]and sp["calls"][n]==cp["calls"][n]for n in ordinary),"all4437 ordinary complete bodies/calls unchanged by projection")
 need(set(bp["definitions"])<=set(sp["definitions"])and all(bp["signatures"][n]==sp["signatures"][n]for n in bp["definitions"]),"all original4456 ABI and effects retained")
 old_functions=old_union["functions"];new_functions={}
 changed=sorted(n for n in bp["definitions"]if bp["definitions"][n]!=sp["definitions"][n])
 row_names=sorted(set(changed)|set(old_functions))
 for name in row_names:
  a,b=bp["definitions"][name],sp["definitions"][name]
  if name in old_functions:
   row=copy.deepcopy(old_functions[name]);prior_after=row["after"]["text"].encode()
   need(row["before"]["text"].encode()==a and prior_after==ps["definitions"][name],"complete original70 row before/after")
   if b!=prior_after:row["exact_edits"].append(dict(before=prior_after.decode(),after=b.decode()))
   row["after"]=body_row(b)
  else:
   need(a!=b,"new row is an actual whole current difference")
   row=dict(before=body_row(a),after=body_row(b),exact_edits=[dict(before=a.decode(),after=b.decode())])
  value=a
  for edit in row["exact_edits"]:value=once(value,edit["before"].encode(),edit["after"].encode())
  need(value==b,"every current whole function edit chain")
  for edit in reversed(row["exact_edits"]):value=once(value,edit["after"].encode(),edit["before"].encode())
  need(value==a,"every current whole function edit inverse")
  if name in old_functions:need(row["exact_edits"][:len(old_functions[name]["exact_edits"])]==old_functions[name]["exact_edits"],"retain all complete original70 edit prefixes")
  new_functions[name]=row
 new_names=sorted(set(sp["definitions"])-set(bp["definitions"]))
 need(len(new_names)==14 and set(old_union["new_helpers"])<=set(new_names),"complete14 helpers contain every original5")
 helpers={name:body_row(sp["definitions"][name])for name in new_names}
 retained19=[]
 for name,row in old19["functions"].items():
  need(name in old_functions and old_functions[name]["before"]==row["before"]and old_functions[name]["exact_edits"][:len(row["exact_edits"])]==row["exact_edits"],"complete original19 is exact prior70 prefix")
  need(new_functions[name]["before"]==row["before"]and new_functions[name]["exact_edits"][:len(row["exact_edits"])]==row["exact_edits"],"complete current union retains each original19 prefix")
  retained19.append(name)
 need(len(retained19)==19 and set(old19["new_helpers"])<=set(helpers),"entire original19+4 source population retained")
 helper_changes=[]
 for name,row in old_union["new_helpers"].items():
  need(row["text"].encode()==ps["definitions"][name]and pin(row["text"].encode())==ident(row),"complete actual prior helper")
  helper_changes.append(dict(function=name,before=copy.deepcopy(row),after=helpers[name],whole_bytes_equal=row["text"]==helpers[name]["text"]))
 union=dict(schema="r54.current4470.original4456.complete-owner-union-spec.v1",parent_runtime=pin(baseline),functions=new_functions,new_helpers=helpers,
  original70_plus5=pin(prior_union_raw),original19_plus4=pin(old19_raw),current_semantic=pin(semantic),
  original_baseline_function_count=4456,current_function_count=4470,owner_function_rows=len(new_functions),owner_helper_rows=14,
  all_original70_function_prefixes_retained=True,all_original19_function_prefixes_retained=True,model_executed=False,full_SOURCE_admission=None)
 need(apply_dictionary(bp["definitions"],union)==sp["definitions"],"every current4470 semantic function rebuilt from original4456")
 whole_inverse=positioned_union_inverse(semantic,union,baseline,len(new_functions),14)
 delta_names=sorted(set(pp["definitions"])|set(cp["definitions"]))
 delta=[]
 for name in delta_names:
  a=pp["definitions"].get(name);b=cp["definitions"].get(name)
  delta.append(dict(function=name,before=pin(a)if a is not None else None,after=pin(b)if b is not None else None,
   ABI_before=plain(pp["signatures"][name])if a is not None else None,ABI_after=plain(cp["signatures"][name])if b is not None else None,
   calls_before=sorted(pp["calls"][name])if a is not None else None,calls_after=sorted(cp["calls"][name])if b is not None else None))
 counts=dict(changed=sum(x["before"]is not None and x["after"]is not None and x["before"]!=x["after"]for x in delta),
  added=sum(x["before"]is None for x in delta),removed=sum(x["after"]is None for x in delta),
  unchanged=sum(x["before"]==x["after"]for x in delta))
 need(counts==dict(changed=65,added=9,removed=0,unchanged=4396),"actual complete38d-to-c8fd population")
 proof=dict(schema="r54.c8fd.complete-current-semantic-original-owner-relation.v1",
  physical=pin(current_physical),prior_physical=pin(prior_physical),prior_semantic=pin(prior_semantic),semantic=pin(semantic),original4456_baseline=pin(baseline),
  prior70_union=pin(prior_union_raw),prior19_spec=pin(old19_raw),projection=pin(projection_raw),complete33_projections=projections,
  complete_prior70_positioned_inverse=prior_inverse,complete_current_positioned_inverse=whole_inverse,
  original19_prefix_names=sorted(retained19),original70_prefix_names=sorted(old_functions),all_prior5_helper_relations=helper_changes,
  whole_current_function_rows=functions_record(M,sp),complete_prior_to_current_physical_rows=delta,physical_delta_counts=counts,
  current_owner_union_counts=dict(functions=len(new_functions),helpers=14),all_current_ABI_and_ordinary4437_bodies_and_calls_preserved=True,
  all_original_population_execution_still_required=True,model_executed=False,native_executed=False,full_SOURCE_admission=None)
 return dict(semantic=semantic,union=union,proof=proof,parsed=sp,current_physical_parsed=cp,baseline_parsed=bp,prior_physical_parsed=pp)

def semantic_negative_controls(M,baseline_definitions,current_definitions,union):
 results=[];target=next(n for n,r in union["functions"].items()if r["before"]["text"]!=r["after"]["text"]);helper=next(iter(union["new_helpers"]))
 def check(label,mutate):
  candidate=copy.deepcopy(union);change=mutate(candidate);rejected=False;error=None
  try:
   observed=apply_dictionary(baseline_definitions,candidate)
   need(observed==current_definitions,"every current4470 definition must be reproduced")
  except Exception as e:rejected=True;error=dict(type=type(e).__name__,text=str(e))
  need(rejected,"full input mutation must reject: "+label)
  results.append(dict(label=label,rejected=True,error=error,complete_change=change,complete_mutated_specification=pin(enc(candidate))))
 def after_text(c):
  r=c["functions"][target];before=copy.deepcopy(r);r["after"]["text"]+="\n"
  return dict(path="/functions/"+target,before=before,after=copy.deepcopy(r))
 def consistent_after(c):
  r=c["functions"][target];before=copy.deepcopy(r);r["after"]=body_row((r["after"]["text"]+"\n").encode())
  return dict(path="/functions/"+target,before=before,after=copy.deepcopy(r))
 def missing_row(c):
  before=c["functions"].pop(target);return dict(path="/functions/"+target,before=before,after=None)
 def missing_edit(c):
  r=c["functions"][target];before=copy.deepcopy(r);r["exact_edits"]=[]
  return dict(path="/functions/"+target,before=before,after=copy.deepcopy(r))
 def helper_collision(c):
  old=c["new_helpers"].pop(helper);name=next(iter(baseline_definitions));c["new_helpers"][name]=old
  return dict(removed_helper=helper,inserted_name=name,whole_row=old)
 def helper_text(c):
  row=c["new_helpers"][helper];before=copy.deepcopy(row);row["text"]+="\n"
  return dict(path="/new_helpers/"+helper,before=before,after=copy.deepcopy(row))
 def helper_missing(c):
  before=c["new_helpers"].pop(helper);return dict(path="/new_helpers/"+helper,before=before,after=None)
 for name,fn in(("function-body-byte",after_text),("after-body-repinned-without-edits",consistent_after),("missing-current-function-row",missing_row),("removed-whole-edit-chain",missing_edit),("helper-collides-with-original",helper_collision),("helper-body-byte",helper_text),("missing-current-helper",helper_missing)):check(name,fn)
 duplicate=b'{"functions":{},"functions":{}}';rejected=False
 try:parse(duplicate)
 except Exception as e:rejected=True;error=dict(type=type(e).__name__,text=str(e))
 need(rejected,"duplicate JSON key rejected")
 results.append(dict(label="duplicate-json-key",rejected=True,error=error,complete_input_utf8=duplicate.decode(),complete_input=pin(duplicate)))
 need(len(results)==8 and all(r["rejected"]for r in results),"all8 complete construction mutation controls")
 return dict(schema="r54.c8fd.complete-semantic-construction-negative-controls.v1",controls=results,count=8,original_complete_union=pin(enc(union)),semantic_model_executed=False,native_executed=False)
def load_groups(index,read):
 result={}
 for group,directory,count in GROUPS:
  rows=index[group];need(type(rows)is dict and len(rows)==count,"complete original group")
  result[group]={}
  for name,row in rows.items():
   need(type(name)is str and not name.startswith("/")and".."not in Path(name).parts,"normalized member name")
   result[group][name]=read(row)
 return result
def main(q):
 wall=time.monotonic();cpu=time.process_time()
 need(q["schema"]=="r54.c8fd.complete-semantic-union-factory-request.v1","fixed request schema")
 need(q["resource"]==dict(cpu_seconds=60,wall_seconds=90,memory_bytes=2147483648),"original bounded preparation resource")
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
 out=Path(q["output"]);need(not out.exists(),"fresh isolated output");out.mkdir()
 read=Reader();controller=read(q["controller"])
 M=types.ModuleType("_original_full_hia_parser");M.__file__=q["builder"]["path"];builder=read(q["builder"])
 need(pin(builder)==dict(bytes=18797,sha256="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"),"whole unchanged original parser")
 exec(compile(builder,M.__file__,"exec"),M.__dict__)
 index_raw=read(q["current_endpoint"]["source_index"]);origin_raw=read(q["current_endpoint"]["original_index"]);map_raw=read(q["current_endpoint"]["member_path_map"])
 I,O,MP=(parse(raw)for raw in(index_raw,origin_raw,map_raw))
 selected_raw=read(q["selected_index"]);selected=parse(selected_raw);prior_index_raw=read(q["prior_index"]);PI=parse(prior_index_raw)
 need(set(I)==set(O)and len(I)==16 and len(selected)==18,"complete actual16/16 and original18 index roles")
 need(I["functions"]==O["functions"]==4470 and I["unit_count"]==O["unit_count"]==64 and I["limits"]==O["limits"]==PI["limits"]==M.LIMITS,"all current exact counts and original14 limits")
 need(ident(I["original_index"])==pin(origin_raw)and ident(O["original_index"])==pin(selected_raw),"whole canonical to origin to selected lineage")
 need(I["full_SOURCE_admission"]is O["full_SOURCE_admission"]is None and I["actual_native"]is O["actual_native"]is None,"no inherited SOURCE/native qualification")
 need(MP["original_source_index"]==q["current_endpoint"]["source_index"]and MP["original_origin_index"]==q["current_endpoint"]["original_index"],"all canonical endpoint rows exact")
 current=load_groups(I,read);prior=load_groups(PI,read);member_rows=[];seen=set()
 for row in MP["members"]:
  key=(row["group"],row["name"]);need(key not in seen,"unique exact normalized member mapping");seen.add(key)
  group,name=key;need(row["original"]==I[group][name]and row["desktop"]==I[group][name]and row["whole_utf8_roundtrip"]is True and row["original_put_fsync_and_full_readback"]is True,"whole normalized actual member map")
 need(len(seen)==110,"all110 members in exact path map")
 for group,directory,count in GROUPS:
  need(set(current[group])==set(prior[group])==set(O[group]),"all110 old/current member names")
  for name,b in current[group].items():
   need(pin(b)==ident(O[group][name])==selected["files"][directory+"/"+name],"all110 unchanged selected member bytes")
   member_rows.append(dict(group=group,name=name,before=pin(prior[group][name]),after=pin(b),whole_bytes_equal=prior[group][name]==b))
 need(pin(current["source82"][BP])==pin(builder)and pin(prior["source82"][BP])==pin(builder),"both actual original parser member identities")
 inputs={name:read(row)for name,row in q["fixed"].items()}
 product=derive(M,inputs["baseline"],prior["source82"][RP],inputs["prior_semantic"],current["source82"][RP],inputs["prior_union"],inputs["original19"],inputs["projection"],inputs["query_after"])
 semantic=product["semantic"];union=product["union"];sp=product["parsed"];proof=product["proof"]
 clients=[];unchanged_clients=[];syntax=[]
 for group in("client14","canonical_client14"):
  for name,b in current[group].items():
   old=prior[group][name]
   if name.endswith(".py"):
    ast.parse(old,filename="prior/"+group+"/"+name);ast.parse(b,filename="current/"+group+"/"+name)
    syntax.append(dict(group=group,name=name,before=pin(old),after=pin(b),both_complete_AST_parsed=True))
   if old==b:unchanged_clients.append(dict(group=group,name=name,identity=pin(b)))
   else:
    before=body_row(old);after=body_row(b)
    need(before["text"].encode()==old and after["text"].encode()==b,"complete strict client UTF8 roundtrip")
    clients.append(dict(group=group,name=name,before=before,after=after,whole_forward_inverse=True))
 need(len(clients)==8 and len(unchanged_clients)==20 and len(syntax)==28,"all28 complete clients, eight actual changes and twenty same")
 need({(r["group"],r["name"])for r in clients}=={(g,n)for g in("client14","canonical_client14")for n in("heptatorch/_rankn.py","heptatorch/_tensor.py","heptatorch/nn.py","heptatorch/optim.py")},"exact current client change population")
 negatives=semantic_negative_controls(M,product["baseline_parsed"]["definitions"],sp["definitions"],union)
 outputs={}
 outputs["semantic"]=put(out/"CURRENT_SEMANTIC_VIEW.hepta",semantic)
 union_raw=enc(union);outputs["union"]=put(out/"OWNER_CURRENT_UNION_SPEC.json",union_raw)
 outputs["source_relation"]=packed(out/"COMPLETE_CURRENT_SOURCE_RELATION.json.zlib",proof)
 outputs["client_relation"]=packed(out/"COMPLETE_CURRENT28_CLIENT_SOURCE_RELATION.json.zlib",dict(
  schema="r54.c8fd.complete-current28-client-source-byte-relation.v1",changed=clients,unchanged=unchanged_clients,syntax=syntax,
  original_current_index=pin(prior_index_raw),selected_current_index=pin(index_raw),all28_complete_forward_inverse=True,semantic_equivalence=None,semantic_model_executed=False))
 outputs["negative_controls"]=packed(out/"COMPLETE_SEMANTIC_CONSTRUCTION_NEGATIVES.json.zlib",negatives)
 index_binding=dict(schema="r54.c8fd.complete-current-source-original-index-binding.v1",
  current_canonical=dict(row=q["current_endpoint"]["source_index"],whole_utf8=index_raw.decode()),
  current_origin=dict(row=q["current_endpoint"]["original_index"],whole_utf8=origin_raw.decode()),
  selected_original18=dict(row=q["selected_index"],whole_utf8=selected_raw.decode()),
  prior_reference16=dict(row=q["prior_index"],whole_utf8=prior_index_raw.decode()),
  member_path_map=dict(row=q["current_endpoint"]["member_path_map"],whole_utf8=map_raw.decode()),
  all110_complete_members=member_rows,original_index_bytes_not_reserialized=True,all_qualification_fields_unmodified=True)
 outputs["index_binding"]=packed(out/"COMPLETE_SOURCE_INDEX_AND110_BINDING.json.zlib",index_binding)
 all_inputs=read.finish();outputs["complete_input_readback"]=put(out/"COMPLETE_INPUT_READBACK.json",enc(all_inputs))
 report=dict(schema="r54.c8fd.complete-semantic-owner-union-inputs-report.v1",status="PASS_CURRENT4470_COMPLETE_SOURCE_RELATION_INPUTS_ONLY",
  controller=q["controller"],request=pin(enc(q)),current_endpoint=q["current_endpoint"],selected_original_index=q["selected_index"],prior_reference_index=q["prior_index"],
  current_physical_runtime=pin(current["source82"][RP]),current_semantic_runtime=pin(semantic),
  original4456_baseline=q["fixed"]["baseline"],original70_plus5_union=q["fixed"]["prior_union"],original19_plus4_spec=q["fixed"]["original19"],
  counts=dict(physical={k:product["current_physical_parsed"][k]for k in("functions","blocks","instructions")},semantic={k:sp[k]for k in("functions","blocks","instructions")},
   owner_functions=len(union["functions"]),owner_helpers=len(union["new_helpers"]),original_baseline_functions=4456),
  full_current_function_names=list(sp["definitions"]),physical_delta=proof["physical_delta_counts"],
  complete_current_union_function_names=sorted(union["functions"]),complete_current_helper_names=sorted(union["new_helpers"]),
  all_original70_and19_full_edit_prefixes_retained=True,all33_complete_projection_roots_unchanged=True,
  all4437_other_complete_bodies_and_calls_identical=True,all_current_ABI_and_effects_unchanged=True,
  entire_original4456_to_current4470_positioned_forward_inverse=True,all110_current_member_bytes_bound=True,
  client_source_changes=8,client_source_unchanged=20,all28_complete_client_AST=True,negative_controls=8,outputs=outputs,
  resource=q["resource"],elapsed_seconds=time.monotonic()-wall,cpu_seconds=time.process_time()-cpu,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
  original64_gate_reexecuted=False,original_semantic_populations_executed=False,native_executed=False,full_SOURCE_admission=None,native3043_qualification=None,full_PyTorch_qualification=None)
 report_row=put(out/"REPORT.json",enc(report))
 handoff=dict(schema="r54.c8fd.current-semantic-union-inputs-handoff.v1",status=report["status"],report=report_row,semantic=outputs["semantic"],union=outputs["union"],counts=report["counts"],full_SOURCE_admission=None)
 handoff_row=put(out/"HANDOFF.json",enc(handoff))
 print(json.dumps(dict(status=report["status"],report=report_row,handoff=handoff_row,counts=report["counts"]),sort_keys=True),flush=True)
if __name__=="__main__":
 q=parse(sys.stdin.buffer.read());main(q)

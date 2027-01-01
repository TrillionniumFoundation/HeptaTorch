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

def derive_smallint_expected(M,baseline,prior_physical,prior_semantic,current_physical,prior_union_raw,old19_raw,projection_raw,query_after_raw,expected_delta_rows):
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
 need(delta==expected_delta_rows and counts==smallint_delta_counts(expected_delta_rows),"every exact original38d-to-smallint complete delta row")
 proof=dict(schema="r54.c8fd.complete-current-semantic-original-owner-relation.v1",
  physical=pin(current_physical),prior_physical=pin(prior_physical),prior_semantic=pin(prior_semantic),semantic=pin(semantic),original4456_baseline=pin(baseline),
  prior70_union=pin(prior_union_raw),prior19_spec=pin(old19_raw),projection=pin(projection_raw),complete33_projections=projections,
  complete_prior70_positioned_inverse=prior_inverse,complete_current_positioned_inverse=whole_inverse,
  original19_prefix_names=sorted(retained19),original70_prefix_names=sorted(old_functions),all_prior5_helper_relations=helper_changes,
  whole_current_function_rows=functions_record(M,sp),complete_prior_to_current_physical_rows=delta,physical_delta_counts=counts,
  current_owner_union_counts=dict(functions=len(new_functions),helpers=14),all_current_ABI_and_ordinary4437_bodies_and_calls_preserved=True,
  all_original_population_execution_still_required=True,model_executed=False,native_executed=False,full_SOURCE_admission=None)
 return dict(semantic=semantic,union=union,proof=proof,parsed=sp,current_physical_parsed=cp,baseline_parsed=bp,prior_physical_parsed=pp)


# The complete original 26,755-byte factory above is retained verbatim.
# This module is imported by a separately fixed preparation controller.
SMALLINT_ORIGINAL_FACTORY=dict(bytes=26755,sha256='8bbb3e0d7d30a474de9c5caa98d294fbaf0ee5f868c34f78e8e80ba85052f6ee')
SMALLINT_PHYSICAL_BINDER=dict(bytes=13335,sha256='3f0e70478900a8e884862e28235009c6c591c41ee406aebc810e391811b4f628')
SMALLINT_PREVIOUS_SEMANTIC=dict(bytes=15728856,sha256='901c73a26cd66327b16b2ca4f32d5ae9879d3f28e977ae5eb28c782777e75998')
SMALLINT_PREVIOUS_UNION=dict(bytes=4818497,sha256='4e0d8a46df1a40740c6559a3cfd10afd36eaff06434f4aeec4589c3fafd8779a')
SMALLINT_HISTORICAL={
 'baseline':dict(bytes=15614669,sha256='b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a'),
 'prior_physical':dict(bytes=15692695,sha256='25e2b5b38bb224baa356889c1b62d4b913039f251f3bec31cffb4e510a07962e'),
 'prior_semantic':dict(bytes=15708918,sha256='d259a9809f0d54988447bddcc6201d174a8b9d59226eda97e713bcf59051557c'),
 'prior_union':dict(bytes=2868798,sha256='aefd490a7ece665a32a89d56ad0771e4adf98ca902de5c8dcd44ae79c991a855'),
 'original19':dict(bytes=574748,sha256='18a0690d40af9f1f5f548c773cdf1355508164c7d56e3b670ecfeab08f96ddad'),
 'projection':dict(bytes=75067,sha256='31eca3aad42eab57fa1f98fcdcfe38659c6d9744e05850c810d7a8ef3ccb1103'),
 'query_after':dict(bytes=13750,sha256='ece5b2455037730992eb4599031d0ffb0fce0cb0d83ab2a205e0778cbe6022f6')}

def smallint_delta_counts(rows):
 return dict(changed=sum(r['before']is not None and r['after']is not None and r['before']!=r['after']for r in rows),
  added=sum(r['before']is None for r in rows),removed=sum(r['after']is None for r in rows),unchanged=sum(r['before']==r['after']for r in rows))

def derive_smallint(physical_binding_raw,parser_raw,prior_groups,current_groups,metadata,historical):
 """Construct current semantics from complete fixed bytes without model execution.

 The old factory is actually rerun first and must reproduce both published c8fd
 outputs.  The second full derivation changes its expected delta by exactly the
 two complete, source-bound classifier bodies.  Original70/19 prefixes and the
 full previous130 prefixes all remain independently replayable.
 """
 need(type(physical_binding_raw)is bytes and pin(physical_binding_raw)==SMALLINT_PHYSICAL_BINDER,'fixed entire smallint physical binder')
 need(type(historical)is dict and set(historical)==set(SMALLINT_HISTORICAL),'all seven complete original semantic inputs')
 for name,expected in SMALLINT_HISTORICAL.items():
  need(type(historical[name])is bytes and pin(historical[name])==expected,'whole original semantic input: '+name)
 B=types.ModuleType('_fixed_smallint_physical_source_binding');B.__file__='SMALLINT_PHYSICAL_SOURCE_BINDING.py'
 exec(compile(physical_binding_raw,B.__file__,'exec'),B.__dict__)
 bound=B.bind(parser_raw,prior_groups,current_groups,metadata)
 M=bound['parser'];P=bound['prior_parsed'];C=bound['current_parsed']
 old_physical=prior_groups['source82'][RP];new_physical=current_groups['source82'][RP]
 args=(historical['baseline'],historical['prior_physical'],historical['prior_semantic'])
 tail=(historical['prior_union'],historical['original19'],historical['projection'],historical['query_after'])
 previous=derive(M,*args,old_physical,*tail)
 previous_union_raw=enc(previous['union']);previous_semantic=previous['semantic']
 need(pin(previous_semantic)==SMALLINT_PREVIOUS_SEMANTIC and pin(previous_union_raw)==SMALLINT_PREVIOUS_UNION,'complete original c8fd semantic and130+14 union rederived exactly')
 previous_union=previous['union'];previous_proof=previous['proof']
 need(len(previous_union['functions'])==130 and len(previous_union['new_helpers'])==14,'every actual original130+14 union row')
 previous_negatives=semantic_negative_controls(M,previous['baseline_parsed']['definitions'],previous['parsed']['definitions'],previous_union)
 expected_rows=copy.deepcopy(previous_proof['complete_prior_to_current_physical_rows'])
 need(len(expected_rows)==4470 and [r['function']for r in expected_rows]==sorted(C['definitions']),'all complete predecessor delta rows in original order')
 need(smallint_delta_counts(expected_rows)==dict(changed=65,added=9,removed=0,unchanged=4396),'unmodified original38d-to-c8fd population')
 changed_names=tuple(B.CHANGED);projection=parse(historical['projection'])
 need(len(changed_names)==2 and set(changed_names).isdisjoint(projection['functions']),'both actual classifier edits outside all original33 projection roots')
 delta_edits=[]
 for row in expected_rows:
  name=row['function']
  need(row['after']==pin(P['definitions'][name])and row['ABI_after']==plain(P['signatures'][name])and row['calls_after']==sorted(P['calls'][name]),'every prior c8fd delta endpoint matches complete physical definitions')
  if name in changed_names:
   before=copy.deepcopy(row)
   row['after']=pin(C['definitions'][name]);row['ABI_after']=plain(C['signatures'][name]);row['calls_after']=sorted(C['calls'][name])
   need(before['before']==row['before']and before['ABI_before']==row['ABI_before']and before['calls_before']==row['calls_before'],'original4461 delta side retained')
   delta_edits.append(dict(function=name,before=before,after=copy.deepcopy(row)))
  else:need(P['definitions'][name]==C['definitions'][name]and P['signatures'][name]==C['signatures'][name]and P['calls'][name]==C['calls'][name],'all other4468 complete physical definitions and calls retained')
 need(sorted(e['function']for e in delta_edits)==list(changed_names),'exact two complete physical delta row edits')
 del previous
 current=derive_smallint_expected(M,*args,new_physical,*tail,expected_rows)
 need(current['proof']['complete_prior_to_current_physical_rows']==expected_rows,'every original/current4470 delta row exactly reconstructed')
 rebuilt=previous_semantic;semantic_steps=[]
 for name in changed_names:
  before=P['definitions'][name];after=C['definitions'][name]
  need(current['parsed']['definitions'][name]==after,'unprojected entire current classifier body')
  next_raw=once(rebuilt,before,after)
  semantic_steps.append(dict(function=name,whole_before=pin(rebuilt),whole_after=pin(next_raw),before=body_row(before),after=body_row(after)))
  rebuilt=next_raw
 need(rebuilt==current['semantic'],'entire semantic view changes only the two fixed complete classifier bodies')
 for step in reversed(semantic_steps):
  need(pin(rebuilt)==step['whole_after'],'complete semantic inverse stage')
  rebuilt=once(rebuilt,step['after']['text'].encode(),step['before']['text'].encode())
  need(pin(rebuilt)==step['whole_before'],'complete semantic inverse endpoint')
 need(rebuilt==previous_semantic,'entire smallint semantic view inverses to original c8fd')
 del rebuilt
 union=current['union'];prefix_relations=[]
 for name,old in previous_union['functions'].items():
  now=union['functions'].get(name)
  baseline_body=current['baseline_parsed']['definitions'][name]
  target=current['parsed']['definitions'][name]
  need(old['before']['text'].encode()==baseline_body,'whole original130 baseline function')
  row=copy.deepcopy(old);prior_after=old['after']['text'].encode()
  if prior_after!=target:
   need(name in changed_names,'only fixed classifier bodies may append to original130 chains')
   row['exact_edits'].append(dict(before=prior_after.decode(),after=target.decode()))
  row['after']=body_row(target)
  if now is not None:need(now['before']==row['before']and now['after']==row['after'],'independent fresh derivation has same whole endpoints')
  value=baseline_body
  for edit in row['exact_edits']:value=once(value,edit['before'].encode(),edit['after'].encode())
  need(value==target,'complete current original130 edit chain')
  for edit in reversed(row['exact_edits']):value=once(value,edit['after'].encode(),edit['before'].encode())
  need(value==baseline_body and row['exact_edits'][:len(old['exact_edits'])]==old['exact_edits'],'every complete original130 prefix and inverse retained')
  union['functions'][name]=row
  prefix_relations.append(dict(function=name,before=pin(enc(old)),after=pin(enc(row)),original_edit_count=len(old['exact_edits']),current_edit_count=len(row['exact_edits']),all_original_edits_preserved_as_prefix=True,entire_forward_inverse=True))
 need(set(previous_union['functions'])<=set(union['functions'])and len(prefix_relations)==130,'all original130 rows retained')
 need(union['new_helpers']==previous_union['new_helpers']and len(union['new_helpers'])==14,'all complete original14 helper rows byte-identical')
 union['owner_function_rows']=len(union['functions'])
 union['smallint_previous_current130_union']=SMALLINT_PREVIOUS_UNION
 union['all_previous130_function_prefixes_retained']=True
 union['smallint_complete_physical_binding']=pin(enc(bound['proof']))
 need(apply_dictionary(current['baseline_parsed']['definitions'],union)==current['parsed']['definitions'],'every full current4470 definition from original4456 and preserved union')
 whole_inverse=positioned_union_inverse(current['semantic'],union,historical['baseline'],len(union['functions']),14)
 new_negatives=semantic_negative_controls(M,current['baseline_parsed']['definitions'],current['parsed']['definitions'],union)
 proof=current['proof']
 proof['schema']='r54.smallint.complete-current-semantic-original-owner-relation.v1'
 proof['complete_current_positioned_inverse']=whole_inverse
 proof['current_owner_union_counts']=dict(functions=len(union['functions']),helpers=14)
 proof['smallint_relation']=dict(original_factory=SMALLINT_ORIGINAL_FACTORY,original_factory_whole_prefix_retained=True,physical_binder=SMALLINT_PHYSICAL_BINDER,
  full_before_current_physical_binding=bound['proof'],previous_semantic=SMALLINT_PREVIOUS_SEMANTIC,previous130_union=SMALLINT_PREVIOUS_UNION,
  previous_complete_construction=previous_proof,complete_physical_delta_row_edits=delta_edits,whole_semantic_forward_inverse=semantic_steps,
  previous130_complete_prefix_relations=prefix_relations,all14_complete_helpers_identical=True,complete_new_union=pin(enc(union)),
  previous8_negative_controls=previous_negatives,current8_negative_controls=new_negatives,
  changed_functions=list(changed_names),unchanged_function_count=4468,all33_projection_checks_reexecuted=True,
  all_original70_and19_checks_reexecuted=True,original64_gate_reexecuted=False,model_population_executed=False,native_executed=False,full_SOURCE_admission=None)
 current['smallint_physical_binding']=bound
 current['previous_union_raw']=previous_union_raw
 current['previous_semantic_raw']=previous_semantic
 current['negative_controls']=dict(previous=previous_negatives,current=new_negatives)
 return current


COPY_ORIGINAL_FACTORY={'bytes': 45725, 'sha256': 'eb14c45551da7ec22356ab4c005fde7e7e757d7fd38a1c25bdcf921d973c5a4d'}
COPY_PHASE64_PHYSICAL_BINDER={'bytes': 26716, 'sha256': '6300ed34105faf7716e4d900bae0b211f24744813e8cfc9a3ec994fb058f8d74'}
COPY_PREVIOUS_SEMANTIC={'bytes': 15730102, 'sha256': '40cb7bb1a8ca1835380926ff5229e9a6a01424d49a2ff745f36bdabc4752f949'}
COPY_PREVIOUS_UNION={'bytes': 4854109, 'sha256': 'e75c50615693171e5a9d54aaf856dd7d0dc5f63da8d0cdc21c6f7997a30208e8'}


# The complete45725-byte smallint factory and all original checks stay intact.
def derive_copy_phase64(binding_raw,parser_raw,prior_groups,smallint_groups,current_groups,smallint_metadata,metadata,historical):
 need(pin(binding_raw)==COPY_PHASE64_PHYSICAL_BINDER,'entire exact copy-phase64 physical binder')
 original_binding=binding_raw[:SMALLINT_PHYSICAL_BINDER['bytes']]
 need(pin(original_binding)==SMALLINT_PHYSICAL_BINDER,'entire original physical binder prefix')
 previous=derive_smallint(original_binding,parser_raw,prior_groups,smallint_groups,smallint_metadata,historical)
 previous_semantic=previous['semantic'];previous_union=previous['union'];previous_union_raw=enc(previous_union)
 need(pin(previous_semantic)==COPY_PREVIOUS_SEMANTIC and pin(previous_union_raw)==COPY_PREVIOUS_UNION,'whole actual previous smallint semantic and132+14 union rederived')
 need(len(previous_union['functions'])==132 and len(previous_union['new_helpers'])==14,'complete actual original132+14 population')
 previous_proof=previous['proof'];previous_negatives=previous['negative_controls']
 need(set(previous_negatives)=={'previous','current'}and all(x['count']==8 for x in previous_negatives.values()),'both original8 and previous8 negative groups retained')
 B=types.ModuleType('_copy_phase64_physical_binding');B.__file__='COPY_PHASE64_PHYSICAL_SOURCE_BINDING.py';exec(compile(binding_raw,B.__file__,'exec'),B.__dict__)
 bound=B.bind_copy_phase64(parser_raw,smallint_groups,current_groups,smallint_metadata['SOURCE_INDEX.json'],metadata)
 M=bound['parser'];P=bound['prior_parsed'];C=bound['current_parsed'];names=tuple(B.COPY_CHANGED)
 projection=parse(historical['projection']);need(set(names).isdisjoint(projection['functions']),'both exact new changes remain outside all33 projection roots')
 need(set(names).isdisjoint(previous_union['functions'])and set(names).isdisjoint(previous_union['new_helpers']),'both new changes are separate from entire previous132 and14 helper rows')
 expected=copy.deepcopy(previous_proof['complete_prior_to_current_physical_rows']);need(len(expected)==4470 and [r['function']for r in expected]==sorted(C['definitions']),'every entire prior delta row in original order')
 edits=[]
 for row in expected:
  name=row['function'];need(row['after']==pin(P['definitions'][name])and row['ABI_after']==plain(P['signatures'][name])and row['calls_after']==sorted(P['calls'][name]),'every actual previous smallint physical delta endpoint')
  if name in names:
   before=copy.deepcopy(row);row['after']=pin(C['definitions'][name]);row['ABI_after']=plain(C['signatures'][name]);row['calls_after']=sorted(C['calls'][name]);edits.append(dict(function=name,before=before,after=copy.deepcopy(row)))
  else:need(P['definitions'][name]==C['definitions'][name]and P['signatures'][name]==C['signatures'][name]and P['calls'][name]==C['calls'][name],'all other4468 whole physical definitions and calls unchanged')
 need([e['function']for e in edits]==list(names),'exact two entire delta row changes')
 del previous
 args=(historical['baseline'],historical['prior_physical'],historical['prior_semantic'])
 tail=(historical['prior_union'],historical['original19'],historical['projection'],historical['query_after'])
 current=derive_smallint_expected(M,*args,current_groups['source82'][RP],*tail,expected)
 need(current['proof']['complete_prior_to_current_physical_rows']==expected,'all4470 current physical delta rows fully rederived')
 semantic_steps=[];work=previous_semantic
 for name in names:
  a=P['definitions'][name];b=C['definitions'][name];need(current['parsed']['definitions'][name]==b,'entire new ordinary semantic function')
  updated=once(work,a,b);semantic_steps.append(dict(function=name,whole_before=pin(work),whole_after=pin(updated),before=body_row(a),after=body_row(b)));work=updated
 need(work==current['semantic'],'entire new semantic equals exactly two source-bound whole edits')
 for e in reversed(semantic_steps):
  need(pin(work)==e['whole_after'],'whole semantic inverse stage');work=once(work,e['after']['text'].encode(),e['before']['text'].encode());need(pin(work)==e['whole_before'],'whole semantic inverse endpoint')
 need(work==previous_semantic,'entire semantic inverse returns actual previous smallint bytes');del work
 union=current['union'];prefixes=[]
 for name,old in previous_union['functions'].items():
  need(old['before']['text'].encode()==current['baseline_parsed']['definitions'][name]and old['after']['text'].encode()==current['parsed']['definitions'][name],'every entire previous132 baseline and current body retained')
  fresh=union.get('functions',{}).get(name)
  if fresh is not None:need(fresh['before']==old['before']and fresh['after']==old['after'],'fresh complete derivation preserves previous132 endpoints')
  raw=old['before']['text'].encode()
  for e in old['exact_edits']:raw=once(raw,e['before'].encode(),e['after'].encode())
  need(raw==old['after']['text'].encode(),'every full previous132 forward chain')
  for e in reversed(old['exact_edits']):raw=once(raw,e['after'].encode(),e['before'].encode())
  need(raw==old['before']['text'].encode(),'every full previous132 inverse chain')
  union['functions'][name]=copy.deepcopy(old);prefixes.append(dict(function=name,previous=pin(enc(old)),current=pin(enc(union['functions'][name])),entire_row_byte_equal=True,complete_forward_inverse=True))
 need(set(union['functions'])==set(previous_union['functions'])|set(names),'entire previous132 plus exactly two source-bound functions')
 need(union['new_helpers']==previous_union['new_helpers']and len(union['new_helpers'])==14,'all14 complete helper rows byte-identical')
 for key in('smallint_previous_current130_union','all_previous130_function_prefixes_retained','smallint_complete_physical_binding'):union[key]=copy.deepcopy(previous_union[key])
 union['owner_function_rows']=len(union['functions']);union['copy_phase64_previous_smallint_union']=COPY_PREVIOUS_UNION;union['all_previous132_function_prefixes_retained']=True;union['copy_phase64_complete_physical_binding']=pin(enc(bound['proof']))
 need(apply_dictionary(current['baseline_parsed']['definitions'],union)==current['parsed']['definitions'],'all current4470 semantic definitions rebuilt from original4456 plus full union')
 inverse=positioned_union_inverse(current['semantic'],union,historical['baseline'],len(union['functions']),14)
 controls=semantic_negative_controls(M,current['baseline_parsed']['definitions'],current['parsed']['definitions'],union)
 proof=current['proof'];proof['schema']='r54.copy-phase64.complete-current-semantic-original-owner-relation.v1';proof['complete_current_positioned_inverse']=inverse;proof['current_owner_union_counts']=dict(functions=len(union['functions']),helpers=14)
 proof['copy_phase64_relation']=dict(original_smallint_factory=COPY_ORIGINAL_FACTORY,original_smallint_factory_whole_prefix_retained=True,physical_binder=COPY_PHASE64_PHYSICAL_BINDER,full_before_current_physical_binding=bound['proof'],previous_semantic=COPY_PREVIOUS_SEMANTIC,previous132_union=COPY_PREVIOUS_UNION,previous_complete_construction=previous_proof,complete_physical_delta_row_edits=edits,whole_semantic_forward_inverse=semantic_steps,previous132_complete_row_relations=prefixes,all14_complete_helpers_identical=True,complete_current_union=pin(enc(union)),previous16_negative_controls=previous_negatives,current8_negative_controls=controls,changed_functions=list(names),unchanged_function_count=4468,all33_projection_checks_reexecuted=True,all_original70_and19_and130_and132_checks_reexecuted=True,all64_original_source_parser_reexecuted=True,model_population_executed=False,native_executed=False,full_SOURCE_admission=None)
 current['copy_phase64_physical_binding']=bound;current['previous_union_raw']=previous_union_raw;current['previous_semantic_raw']=previous_semantic;current['previous_negative_controls']=previous_negatives;current['negative_controls']=dict(original_c8fd=previous_negatives['previous'],previous_smallint=previous_negatives['current'],current=controls)
 return current

# Current canonical endpoint extension. The complete original54235-byte factory
# above remains unchanged; original functions are executed with their original bodies.
CI_SEMANTIC_INPUT_PINS={
 "factory":dict(bytes=54235,sha256="7ee05dc5700c721f991f488abe0475c8f2f6db215016e09ad1167691cc6cc8ed"),
 "parser":dict(bytes=18797,sha256="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"),
 "baseline":dict(bytes=15614669,sha256="b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a"),
 "prior_physical":dict(bytes=15711275,sha256="1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755"),
 "prior_semantic":dict(bytes=15727498,sha256="d69640eab3b96bce0aa8ccb3cf5982c297485d90b451de8384590b298fcf4f12"),
 "current_physical":dict(bytes=15697409,sha256="38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6"),
 "prior_union":dict(bytes=4894889,sha256="d88a7f347054cc752fa92323960d557cc57266cb5adcc9c4fe6e45797006201d"),
 "projection":dict(bytes=75067,sha256="31eca3aad42eab57fa1f98fcdcfe38659c6d9744e05850c810d7a8ef3ccb1103"),
 "query_after":dict(bytes=13750,sha256="ece5b2455037730992eb4599031d0ffb0fce0cb0d83ab2a205e0778cbe6022f6")
}
CI_SEMANTIC_CHANGED=(
 "gradient_get_public","normalization_cast_capture_r46_v1","owned_rankn_adam_geometry",
 "r45_leaf_view_route","rankn_cast_ad_view_backward_r46_v1",
 "rankn_logical_not_common_tensor","rankn_logical_not_fill","rankn_logical_not_value",
 "rankn_views_geometry_valid","ranknf64suffix_geometry","retained_enable","retainedlayout_leaf_valid",
 "scanad3845_basic","tb220_grad_layout","tosgd_momentum_layout","typed_autograd217_gradient_structure",
 "u1524_rankn_leaf_geometry_valid","u1555_rankn_descriptor_valid")
CI_SEMANTIC_ORIGINAL_PIN=pin

class CIImmutablePinCache:
 """Two strongly held immutable byte objects; every unknown object is fully hashed."""
 def __init__(self,original):
  self.original=original;self.entries=[];self.hits=0;self.misses=0;self.bypasses=0
 def __call__(self,raw):
  if type(raw)is not bytes or not (1048576<=len(raw)<=33554432):
   self.bypasses+=1;return self.original(raw)
  for i,(saved,value)in enumerate(self.entries):
   if saved is raw:
    self.hits+=1;self.entries.append(self.entries.pop(i));return dict(value)
  self.misses+=1;value=self.original(raw);self.entries.append((raw,dict(value)))
  while len(self.entries)>2 or sum(len(x)for x,_ in self.entries)>67108864:self.entries.pop(0)
  return dict(value)

def ci_semantic_validate_inputs(inputs):
 need(type(inputs)is dict and set(inputs)==set(CI_SEMANTIC_INPUT_PINS),"exact nine original/current semantic inputs")
 for name,expected in CI_SEMANTIC_INPUT_PINS.items():
  raw=inputs[name];need(type(raw)is bytes and CI_SEMANTIC_ORIGINAL_PIN(raw)==expected,"complete fixed semantic input: "+name)
 return True

def ci_semantic_input_refusals(inputs):
 ci_semantic_validate_inputs(inputs);results=[]
 for name in CI_SEMANTIC_INPUT_PINS:
  before=inputs[name];changed=before[:-1]+bytes([before[-1]^1]);candidate=dict(inputs);candidate[name]=changed
  rejected=False;error=None
  try:ci_semantic_validate_inputs(candidate)
  except Exception as e:rejected=True;error=dict(type=type(e).__name__,text=str(e))
  need(rejected,"whole fixed input mutation must refuse "+name)
  results.append(dict(input=name,before=pin(before),after=pin(changed),rejected=True,error=error))
 return dict(count=9,controls=results,all_fixed_input_mutations_rejected=True)

def ci_semantic_cache_controls():
 rows=[]
 def run(label,fn):
  need(fn(),label);rows.append(dict(label=label,passed=True))
 def setup():
  calls=[]
  def original(raw):calls.append((type(raw).__name__,len(raw)));return CI_SEMANTIC_ORIGINAL_PIN(raw)
  return CIImmutablePinCache(original),calls
 x=b"x"*1048576;y=bytes(bytearray(x));z=b"z"*1048576
 def same():
  c,calls=setup();a=c(x);b=c(x);return a==b==CI_SEMANTIC_ORIGINAL_PIN(x)and len(calls)==1 and c.hits==1
 run("same immutable identity hashes once",same)
 def different():
  c,calls=setup();need(x==y and x is not y,"distinct same-content objects");return c(x)==c(y)and len(calls)==2
 run("equal bytes with distinct identity are independently hashed",different)
 def mutable():
  c,calls=setup();b=bytearray(x);a=c(b);b[-1]^=1;v=c(b);return a!=v and v==CI_SEMANTIC_ORIGINAL_PIN(b)and len(calls)==2 and c.bypasses==2
 run("mutable input always rehashes including mutation",mutable)
 def views():
  c,calls=setup();v=memoryview(x);return c(v)==c(v)==CI_SEMANTIC_ORIGINAL_PIN(x)and len(calls)==2 and c.bypasses==2
 run("memoryviews always bypass",views)
 def subclasses():
  class B(bytes):pass
  c,calls=setup();v=B(x);return c(v)==c(v)and len(calls)==2 and c.bypasses==2
 run("bytes subclasses always bypass",subclasses)
 def small():
  c,calls=setup();v=b"a"*1048575;return c(v)==c(v)and len(calls)==2 and c.bypasses==2
 run("below one MiB always bypasses",small)
 def large():
  c,calls=setup();v=b"a"*33554433;return c(v)==c(v)and len(calls)==2 and c.bypasses==2 and not c.entries
 run("above thirty-two MiB always bypasses",large)
 def returned():
  c,calls=setup();a=c(x);a["sha256"]="0"*64;return c(x)==CI_SEMANTIC_ORIGINAL_PIN(x)and len(calls)==1
 run("caller mutation cannot modify cached pin",returned)
 def evict():
  c,calls=setup();c(x);c(y);c(z);a=c(x);return a==CI_SEMANTIC_ORIGINAL_PIN(x)and len(calls)==4 and len(c.entries)==2
 run("evicted immutable object is hashed again",evict)
 def lru():
  c,calls=setup();c(x);c(y);c(x);c(z);c(x);return len(calls)==3 and c.hits==2 and any(a is x for a,b in c.entries)
 run("exact identity LRU retains recently verified object",lru)
 def bound():
  c,calls=setup();a=b"a"*33554432;b=b"b"*33554432;d=b"d"*33554432;c(a);c(b);c(d)
  return len(c.entries)==2 and sum(len(v)for v,p in c.entries)==67108864 and all(v is not a for v,p in c.entries)
 run("two entries and sixty-four MiB strong-reference bound",bound)
 def fresh():
  c,calls=setup();a=c(x);b=c(x);return a is not b and all(saved is x for saved,value in c.entries)and len(c.entries)==1
 run("fresh output dictionaries with strongly held byte identity",fresh)
 need(len(rows)==12,"complete twelve cache controls");return dict(count=12,controls=rows,all_passed=True)

def ci_derive_semantic_body(inputs):
 ci_semantic_validate_inputs(inputs)
 M=types.ModuleType("_current110_exact_source_parser")
 M.__file__="/fixed-source-input/source82/tools/current_runtime/build.py"
 exec(compile(inputs["parser"],M.__file__,"exec"),M.__dict__)
 baseline=inputs["baseline"];old_physical=inputs["prior_physical"];old_semantic=inputs["prior_semantic"];current_physical=inputs["current_physical"]
 old_union=parse(inputs["prior_union"]);projection=parse(inputs["projection"])
 bp=M.parse_source(baseline);pp=M.parse_source(old_physical);ps=M.parse_source(old_semantic);cp=M.parse_source(current_physical)
 need(bp["functions"]==4456 and pp["functions"]==ps["functions"]==cp["functions"]==4470,"all original4456 and current4470 functions")
 need(dict((k,cp[k])for k in("functions","blocks","instructions"))==dict(functions=4470,blocks=44441,instructions=210404),"complete canonical physical aggregate")
 need(set(pp["definitions"])==set(cp["definitions"])and pp["signatures"]==cp["signatures"],"every complete current physical name ABI and effect")
 changed=sorted(n for n in pp["definitions"]if pp["definitions"][n]!=cp["definitions"][n])
 need(changed==list(CI_SEMANTIC_CHANGED),"exact source-bound eighteen changed functions")
 for n in set(pp["definitions"])-set(changed):
  need(pp["definitions"][n]==cp["definitions"][n]and pp["calls"][n]==cp["calls"][n],"all4452 unchanged bodies and calls")
 need(len(old_union["functions"])==134 and len(old_union["new_helpers"])==14 and old_union["parent_runtime"]==pin(baseline),"complete original134/14 exact union")
 need(apply_dictionary(bp["definitions"],old_union)==ps["definitions"],"entire original134 plus14 reconstructs all4470 old semantic functions")
 original_inverse=positioned_union_inverse(old_semantic,old_union,baseline,134,14)
 need(len(projection["functions"])==33 and set(changed).isdisjoint(projection["functions"]),"all33 original projection roots remain outside eighteen edits")
 semantic=current_physical;prior_replay=old_physical;projections=[]
 for name,row in projection["functions"].items():
  physical=row["physical"]["text"].encode();target=row["semantic"]["text"].encode()
  need(pin(physical)==ident(row["physical"])and pin(target)==ident(row["semantic"]),"whole original projection endpoints")
  actual=inputs["query_after"]if name==TARGET else physical
  need(pp["definitions"][name]==cp["definitions"][name]==actual and ps["definitions"][name]==target,"all33 actual old/current physical and old semantic roots")
  prior_replay=once(prior_replay,actual,target);semantic=once(semantic,actual,target)
  projections.append(dict(function=name,actual_physical=body_row(actual),semantic=body_row(target),prior_reference_physical=row["physical"]))
 need(prior_replay==old_semantic,"whole original33 semantic reconstruction")
 reverse=semantic
 for row in reversed(projections):reverse=once(reverse,row["semantic"]["text"].encode(),row["actual_physical"]["text"].encode())
 need(reverse==current_physical,"entire new33 projection inverse")
 del reverse,prior_replay
 sp=M.parse_source(semantic)
 need(sp["functions"]==4470 and sp["signatures"]==cp["signatures"]and set(sp["definitions"])==set(cp["definitions"]),"all4470 semantic names ABIs and effects")
 ordinary=set(cp["definitions"])-set(projection["functions"])
 need(len(ordinary)==4437 and all(sp["definitions"][n]==cp["definitions"][n]and sp["calls"][n]==cp["calls"][n]for n in ordinary),"all4437 unprojected bodies/calls remain exact physical bytes")
 need(set(bp["definitions"])<=set(sp["definitions"])and all(bp["signatures"][n]==sp["signatures"][n]for n in bp["definitions"]),"all4456 original function ABIs/effects")
 union=copy.deepcopy(old_union);prefixes=[];extended=[]
 for name,old in old_union["functions"].items():
  a=bp["definitions"][name];old_after=ps["definitions"][name];b=sp["definitions"][name]
  need(old["before"]["text"].encode()==a and old["after"]["text"].encode()==old_after,"all original134 source endpoints")
  row=copy.deepcopy(old)
  if old_after!=b:
   need(name in changed,"only exact changed source function extends old134 chain")
   row["exact_edits"].append(dict(before=old_after.decode(),after=b.decode()));extended.append(name)
  row["after"]=body_row(b)
  v=a
  for edit in row["exact_edits"]:v=once(v,edit["before"].encode(),edit["after"].encode())
  need(v==b,"every complete134 extended forward chain")
  for edit in reversed(row["exact_edits"]):v=once(v,edit["after"].encode(),edit["before"].encode())
  need(v==a and row["exact_edits"][:len(old["exact_edits"])]==old["exact_edits"],"all original134 prefixes and complete inverses")
  union["functions"][name]=row
  prefixes.append(dict(function=name,before=pin(enc(old)),after=pin(enc(row)),original_edits=len(old["exact_edits"]),current_edits=len(row["exact_edits"]),full_original_prefix_retained=True))
 new_names=sorted(set(changed)-set(old_union["functions"]))
 need(len(new_names)==13 and len(extended)==5,"exact thirteen new and five extended union rows")
 for name in new_names:
  need(name in bp["definitions"]and name not in old_union["new_helpers"],"new changed function belongs to original4456")
  a,b=bp["definitions"][name],sp["definitions"][name];need(a!=b,"actual new semantic function difference")
  union["functions"][name]=dict(before=body_row(a),after=body_row(b),exact_edits=[dict(before=a.decode(),after=b.decode())])
 union["functions"]=dict(sorted(union["functions"].items()))
 need(len(union["functions"])==147 and union["new_helpers"]==old_union["new_helpers"],"all147 whole function rows and unchanged14 helpers")
 union["current_semantic"]=pin(semantic);union["owner_function_rows"]=147
 union["current110_previous_original134_union"]=pin(inputs["prior_union"])
 union["all_previous134_function_prefixes_retained"]=True
 union["current110_complete18_changed_functions"]=list(changed)
 need(apply_dictionary(bp["definitions"],union)==sp["definitions"],"every new4470 semantic definition rebuilt from complete4456 and147/14")
 whole_inverse=positioned_union_inverse(semantic,union,baseline,147,14)
 semantic_rows=[];replay=old_semantic
 for name in changed:
  a,b=pp["definitions"][name],cp["definitions"][name]
  need(ps["definitions"][name]==a and sp["definitions"][name]==b,"eighteen source edits are identical physical and semantic bodies")
  before=pin(replay);replay=once(replay,a,b)
  semantic_rows.append(dict(function=name,prior=body_row(a),current=body_row(b),whole_before=before,whole_after=pin(replay),ABI=plain(cp["signatures"][name]),prior_calls=sorted(pp["calls"][name]),current_calls=sorted(cp["calls"][name])))
 need(replay==semantic,"whole current semantic is exactly the eighteen complete source changes")
 for row in reversed(semantic_rows):
  need(pin(replay)==row["whole_after"],"whole eighteen-function inverse stage")
  replay=once(replay,row["current"]["text"].encode(),row["prior"]["text"].encode())
  need(pin(replay)==row["whole_before"],"whole eighteen-function inverse endpoint")
 need(replay==old_semantic,"complete semantic inverse returns actual original134 input")
 negatives=semantic_negative_controls(M,bp["definitions"],sp["definitions"],union)
 input_negatives=ci_semantic_input_refusals(inputs)
 proof=dict(schema="heptatorch.current110.complete-semantic-owner147-relation.v2",
  fixed_input_pins={name:pin(raw)for name,raw in inputs.items()},original_factory_whole_source_retained=True,
  current_physical=pin(current_physical),previous_physical=pin(old_physical),current_semantic=pin(semantic),previous_semantic=pin(old_semantic),
  original4456_baseline=pin(baseline),previous134_union=pin(inputs["prior_union"]),current147_union=pin(enc(union)),
  complete18_physical_and_semantic_rows=semantic_rows,complete33_projections=projections,
  complete_original134_positioned_inverse=original_inverse,complete_current147_positioned_inverse=whole_inverse,
  all134_original_prefix_relations=prefixes,extended_original_functions=sorted(extended),new_union_functions=new_names,
  all14_helper_rows_identical=True,all4452_unchanged_physical_functions=True,all4437_unprojected_semantic_functions=True,
  all4470_ABIs_and_effects_retained=True,current_physical_counts={k:cp[k]for k in("functions","blocks","instructions")},
  current_semantic_counts={k:sp[k]for k in("functions","blocks","instructions")},current_owner_union_counts=dict(functions=147,helpers=14),
  whole_current_function_rows=functions_record(M,sp),original8_construction_controls=negatives,nine_input_mutation_controls=input_negatives,
  model_executed=False,native_executed=False,full_SOURCE_admission=None,original32_admission=None)
 return dict(semantic=semantic,union=union,proof=proof,negative_controls=dict(original8=negatives,nine_fixed_inputs=input_negatives))

def ci_derive_semantic(inputs):
 global pin
 need(pin is CI_SEMANTIC_ORIGINAL_PIN,"fresh unmodified original pin callable")
 cache=CIImmutablePinCache(CI_SEMANTIC_ORIGINAL_PIN);pin=cache
 try:
  result=ci_derive_semantic_body(inputs)
  result["pin_cache_execution"]=dict(hits=cache.hits,misses=cache.misses,bypasses=cache.bypasses,entries=len(cache.entries),resident_bytes=sum(len(raw)for raw,row in cache.entries),all_unknown_identities_fully_hashed=True)
  return result
 finally:pin=CI_SEMANTIC_ORIGINAL_PIN

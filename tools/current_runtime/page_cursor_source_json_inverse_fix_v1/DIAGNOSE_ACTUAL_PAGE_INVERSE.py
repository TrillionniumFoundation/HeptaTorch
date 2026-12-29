"""Read-only actual SOURCE-v4 inverse diagnosis and complete-JSON comparison regression.
No SOURCE, HIA parser, VM, model, compiler, linker, native process or service control.
"""
import ast,copy,hashlib,json,os,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
MESSAGE="complete original12 edits, three member inverses and107 unchanged members independently recalculated"
OBSERVED={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 need(type(b)is bytes,"entire input bytes")
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pairs(rows):
 out={}
 for k,v in rows:need(k not in out,"unique JSON key");out[k]=v
 return out
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def entity(s):return {k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def read(row,remember=True):
 path=Path(row["path"]);a=path.lstat();need(stat.S_ISREG(a.st_mode),"ordinary complete input file")
 with path.open("rb")as f:
  b=os.fstat(f.fileno());raw=f.read();c=os.fstat(f.fileno())
 d=path.lstat();need(entity(a)==entity(b)==entity(c)==entity(d),"stable complete input entity")
 need(pin(raw)==ident(row),"entire input bytes and digest")
 if remember:
  old=OBSERVED.get(str(path));new=dict(row=dict(row),entity=entity(d))
  need(old is None or old==new,"same complete input and entity on every read");OBSERVED[str(path)]=new
 return raw
def put(path,value):
 raw=value if type(value)is bytes else enc(value)
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 row=dict(path=str(path),**pin(raw));need(read(row,False)==raw,"whole create-only output readback");return row
def module(raw,path,name):
 ast.parse(raw);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec"),m.__dict__);return m
def node_raw(raw,node):
 lines=raw.decode().splitlines(keepends=True)
 return "".join(lines[node.lineno-1:node.end_lineno]).encode()
def comparator(raw):
 tree=ast.parse(raw);fn=next(n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))and n.name=="verify_current_construction")
 calls=[n for n in ast.walk(fn)if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="need"and len(n.args)==2 and isinstance(n.args[1],ast.Constant)and n.args[1].value==MESSAGE]
 need(len(calls)==1,"one exact original comparison assertion")
 expression=ast.Expression(calls[0].args[0]);ast.fix_missing_locations(expression)
 return compile(expression,"<actual whole inverse comparison>","eval"),node_raw(raw,fn)
def differences(a,b,path=""):
 result=[]
 if type(a)is not type(b):result.append(dict(path=path,kind="type",recomputed_type=type(a).__name__,saved_type=type(b).__name__,recomputed_value=a,saved_value=b))
 if isinstance(a,dict)and isinstance(b,dict):
  if set(a)!=set(b):result.append(dict(path=path,kind="keys",recomputed_keys=sorted(a),saved_keys=sorted(b)))
  for key in sorted(set(a)&set(b)):result.extend(differences(a[key],b[key],path+"/"+str(key).replace("~","~0").replace("/","~1")))
 elif isinstance(a,(list,tuple))and isinstance(b,(list,tuple)):
  if len(a)!=len(b):result.append(dict(path=path,kind="length",recomputed_length=len(a),saved_length=len(b)))
  for i,(x,y)in enumerate(zip(a,b)):result.extend(differences(x,y,path+"/"+str(i)))
 elif a!=b:result.append(dict(path=path,kind="value",recomputed_value=a,saved_value=b))
 return result
def all_types(v,path=""):
 rows=[dict(path=path,type=type(v).__name__)]
 if isinstance(v,dict):
  for k in sorted(v):rows.extend(all_types(v[k],path+"/"+str(k).replace("~","~0").replace("/","~1")))
 elif isinstance(v,(tuple,list)):
  for i,x in enumerate(v):rows.extend(all_types(x,path+"/"+str(i)))
 return rows
def main():
 need(len(sys.argv)==5 and sys.argv[1]=="--request"and sys.argv[3]=="--request-sha256","explicit pinned request")
 request_path=Path(sys.argv[2]);qraw=request_path.read_bytes();need(hashlib.sha256(qraw).hexdigest()==sys.argv[4],"full frozen request")
 q=parse(qraw);need(q["schema"]=="r47.ai-source.actual-v4-complete-page-inverse-diagnostic.v1","explicit actual inverse diagnostic")
 need(q["resource"]==dict(cpu_seconds=15,alarm_seconds=30,memory_max_bytes=536870912,outer_seconds=35),"unchanged short diagnostic resource")
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
 out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
 started=time.monotonic();cpu=time.process_time();report=dict(schema=q["schema"],status="FAIL_ACTUAL_PAGE_INVERSE_DIAGNOSTIC",SOURCE_executed=False,models_executed=False,HIA_parser_executed=False,native_executed=False,full_SOURCE_admission=None,resource=q["resource"])
 try:
  read(dict(path=str(request_path),**pin(qraw)));read(q["controller"])
  aliases=parse(read(q["read_aliases"]));entries=aliases["aliases"]
  table={x["logical"]["path"]:x for x in entries};need(len(table)==len(entries)==1046,"whole original1046 unique alias domain")
  def alias_read(path,row=None):
   need(row is not None and str(path)==row["path"]and str(path)in table,"only exact pinned logical input")
   item=table[str(path)]
   need(item["complete_bytes_equal"]is True and ident(item["logical"])==ident(item["actual"])==ident(row),"whole original logical and actual input identity")
   return read(item["actual"])
  for key in("helper","static_request"):
   need(q[key]==table[q[key]["logical"]["path"]],"exact frozen original input alias")
  hraw=alias_read(q["helper"]["logical"]["path"],q["helper"]["logical"])
  H=module(hraw,q["helper"]["logical"]["path"],"_actual_page_inverse_original_helper")
  static=parse(alias_read(q["static_request"]["logical"]["path"],q["static_request"]["logical"]))
  F=H.fixed_files(static,alias_read)
  r=parse(read(q["report"]));need(r["status"]=="PASS_CURRENT47_PAGE_CURSOR_FULL_PHYSICAL_SOURCE_AND_ORIGINAL_POPULATIONS","actual successful original inner SOURCE")
  need(r["full_source_inverse"]==q["full_source_inverse"]and r["actual_local_source_index"]==q["local_index"],"complete original actual artifact bindings")
  I=parse(read(q["local_index"]));index=parse(read(q["source_index"]));origin=parse(read(q["original_index"]))
  current={}
  for g,d,count in H.GROUPS:
   need(set(I[g])==set(index[g])==set(origin[g])and len(I[g])==count,"entire current110 membership")
   current[g]={}
   for n,row in I[g].items():
    need(ident(row)==ident(index[g][n])==ident(origin[g][n]),"every original current member identity")
    current[g][n]=read(row)
  packed=q["full_source_inverse"];compressed=read(packed["compressed"]);decompressor=zlib.decompressobj()
  decoded=decompressor.decompress(compressed,packed["decoded"]["bytes"]+1)
  need(decompressor.eof and not decompressor.unused_data and not decompressor.unconsumed_tail and pin(decoded)==packed["decoded"],"complete actual proof zlib and exact decoded bytes")
  value=parse(decoded);saved=value["complete_current_page_cursor_inverse"]
  parent,prior,recomputed=H.inverse_page_cursor(current,origin,index,F)
  delta=differences(recomputed,saved)
  need(len(delta)==3 and {x["path"]for x in delta}=={"/changed/0","/changed/1","/changed/2"}
       and all(x["kind"]=="type"and x["recomputed_type"]=="tuple"and x["saved_type"]=="list"and list(x["recomputed_value"])==x["saved_value"]for x in delta),"entire typed object differences are exactly three tuple/list pairs")
  need(len(recomputed["all110"])==110 and len(recomputed["changed"])==3 and recomputed["unchanged"]==107
       and len(recomputed["whole_twelve_step_function_inverse"]["edits"])==12 and recomputed["whole_manifest_forward_inverse"]is True,"all original110,12,3,107 and complete manifest")
  original=read(q["original_runner"]);candidate=read(q["candidate_runner"]);inverse=parse(read(q["whole_inverse"]))
  need(original==inverse["before"]["whole_utf8"].encode()and candidate==inverse["after"]["whole_utf8"].encode()
       and pin(original)==ident(inverse["before"])and pin(candidate)==ident(inverse["after"])and len(inverse["edits"])==1,"both entire runner versions and one exact edit")
  edit=inverse["edits"][0];a,b=edit["before"].encode(),edit["after"].encode()
  need(original.count(a)==candidate.count(b)==1 and original.replace(a,b,1)==candidate and candidate.replace(b,a,1)==original,"whole runner forward and reverse")
  O=module(original,q["original_runner"]["path"],"_actual_inverse_original_runner")
  A=module(candidate,q["candidate_runner"]["path"],"_actual_inverse_candidate_runner")
  old_code,old_function=comparator(original);new_code,new_function=comparator(candidate)
  need(O.enc(recomputed)==A.enc(recomputed)==H.enc(recomputed)==H.enc(saved),"all original complete canonical JSON encoders agree")
  env=dict(page_inverse=recomputed,value=value,enc=O.enc)
  need(eval(old_code,env)is False,"actual original assertion deterministically rejects original tuple versus saved list")
  rejected=None
  try:O.need(eval(old_code,env),MESSAGE)
  except AssertionError as e:rejected=dict(type=type(e).__name__,message=str(e))
  need(rejected==dict(type="AssertionError",message=MESSAGE),"exact original failure type and text reproduced")
  need(eval(new_code,dict(env,enc=A.enc))is True,"one-edit full canonical comparison accepts exact actual source proof")
  negatives=[]
  def reject(name,mutate):
   changed=copy.deepcopy(saved);mutate(changed);v=dict(value);v["complete_current_page_cursor_inverse"]=changed
   need(A.enc(changed)!=A.enc(saved),"negative changes the complete saved representation")
   accepted=eval(new_code,dict(page_inverse=recomputed,value=v,enc=A.enc))
   need(accepted is False,"complete original comparison rejects "+name)
   negatives.append(dict(name=name,accepted=False,complete_mutated_json=pin(A.enc(changed))))
  for i in range(110):
   for side in("before","after"):
    def flip(v,i=i,side=side):
     old=v["all110"][i][side]["sha256"];v["all110"][i][side]["sha256"]=("0"if old[0]!="0"else"1")+old[1:]
    reject("member_%03d_%s_digest"%(i,side),flip)
  for i in range(12):
   reject("original_edit_%02d_full_after"%i,lambda v,i=i:v["whole_twelve_step_function_inverse"]["edits"][i].update(after=v["whole_twelve_step_function_inverse"]["edits"][i]["after"]+"\n"))
  for i in range(3):
   reject("changed_member_%d_name"%i,lambda v,i=i:v["changed"][i].__setitem__(1,v["changed"][i][1]+".wrong"))
  reject("member_population_missing",lambda v:v["all110"].pop())
  reject("member_population_extra",lambda v:v["all110"].append(copy.deepcopy(v["all110"][0])))
  reject("member_order",lambda v:v["all110"].reverse())
  reject("changed_population_missing",lambda v:v["changed"].pop())
  reject("changed_population_extra",lambda v:v["changed"].append(copy.deepcopy(v["changed"][0])))
  reject("changed_order",lambda v:v["changed"].reverse())
  reject("original_edit_missing",lambda v:v["whole_twelve_step_function_inverse"]["edits"].pop())
  reject("original_edit_order",lambda v:v["whole_twelve_step_function_inverse"]["edits"].reverse())
  reject("unchanged_106",lambda v:v.update(unchanged=106))
  reject("unchanged_float",lambda v:v.update(unchanged=107.0))
  reject("manifest_inverse_false",lambda v:v.update(whole_manifest_forward_inverse=False))
  reject("manifest_inverse_integer",lambda v:v.update(whole_manifest_forward_inverse=1))
  reject("unexpected_complete_field",lambda v:v.update(unexpected_field=True))
  reject("missing_complete_field",lambda v:v.pop("whole_manifest_forward_inverse"))
  need(len(negatives)==249,"all exact member, edit, order, shape and field controls")
  comparisons=put(out/"COMPLETE_PAGE_INVERSE_OBJECTS.json",dict(
   schema="r47.actual-source-v4.page-inverse-full-object-comparison.v1",
   helper=q["helper"],original_runner=q["original_runner"],candidate_runner=q["candidate_runner"],
   original_actual_complete_proof=q["full_source_inverse"],original_decoded_proof=pin(decoded),
   recomputed_complete_object=recomputed,saved_complete_object=saved,
   recomputed_every_type=all_types(recomputed),saved_every_type=all_types(saved),
   every_typed_difference=delta,all_fields_traversed=True,complete_canonical_json=pin(H.enc(recomputed)),
   original_python_equality=False,original_failure=rejected,
   complete_canonical_json_equality=True,negative_controls=negatives,
   original_verifier_function=dict(whole_utf8=old_function.decode(),**pin(old_function)),
   candidate_verifier_function=dict(whole_utf8=new_function.decode(),**pin(new_function)),
   helper_function=dict(whole_utf8=node_raw(hraw,next(n for n in ast.parse(hraw).body if isinstance(n,ast.FunctionDef)and n.name=="inverse_page_cursor")).decode()),
   whole_runner_one_edit_forward_reverse=True,
   original_all110=110,original_edits=12,original_changed=3,original_unchanged=107,
   no_HIA_parser_or_models_executed=True,full_SOURCE_admission=None))
  keys=sorted(OBSERVED)
  for path in keys:
   row=OBSERVED[path];read(row["row"]);need(OBSERVED[path]==row,"all complete inputs unchanged after controls")
  need(keys==sorted(OBSERVED),"final read adds no input")
  inventory=put(out/"COMPLETE_INPUT_READBACK.json",dict(schema="r47.actual-source-v4.page-inverse-complete-inputs.v1",entries=[OBSERVED[p]for p in keys],count=len(keys),all_final_bytes_and_entities_equal=True))
  report.update(status="PASS_ACTUAL_PAGE_INVERSE_TUPLE_JSON_REGRESSION_ONLY",
   complete_comparison=comparisons,complete_inputs=inventory,
   actual_original_failure_reproduced=rejected,only_typed_differences=delta,
   positive_complete_comparison=True,negative_controls=len(negatives),
   original110_members_read=110,original12_edits_recomputed=12,original3_changed=3,original107_unchanged=107,
   complete_original_helper_called=True,complete_canonical_json_equality=True,whole_runner_one_edit_forward_reverse=True,
   all_inputs_unchanged=True)
 except BaseException as e:report["error"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  report.update(elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  result=put(out/"REPORT.json",report);signal.alarm(0)
  print(json.dumps(dict(status=report["status"],report=result),sort_keys=True),flush=True)
 return 0 if report["status"]=="PASS_ACTUAL_PAGE_INVERSE_TUPLE_JSON_REGRESSION_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())

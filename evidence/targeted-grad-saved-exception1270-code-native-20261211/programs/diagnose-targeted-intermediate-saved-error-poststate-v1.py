#!/usr/bin/env python3
"""Read complete captured Owners; no entry, native, Torch, allocation or model rerun."""
import ast,copy,hashlib,importlib.util,json,lzma,re,stat,struct,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
D=B/"targeted-grad-intermediate-draft-v1"
M=D/"model-v1";S=D/"source-v2";O=D/"error-poststate-diagnosis-v1"
ENGINE=B/"continuation-inputs/model-rrelu-saved-order-entry-v4.py"
ENGINE_SHA="9d28371731ef4310ef5c43fe2e86d7da043abbc2ffa19e18555f37bb61a80894"
SOURCE="7de196e60408d26c27d38dc4effeb9d4f84872e7088c6189e564a0df170029d8"
WATCH={}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise AssertionError(m)
def read(p,pin=None):
 p=Path(p);a=p.lstat();b=p.read_bytes();z=p.lstat()
 key=lambda q:(q.st_dev,q.st_ino,q.st_mode,q.st_nlink,q.st_size,q.st_mtime_ns,q.st_ctime_ns)
 need(p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and key(a)==key(z)and len(b)==a.st_size,"stable complete "+str(p))
 need(pin is None or sha(b)==pin,"entire identity "+str(p))
 row=dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(a.st_mode));need(str(p)not in WATCH or WATCH[str(p)]==row,"input immutable")
 WATCH[str(p)]=row;return b
def save(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("x")as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"pure Python flags")
 O.mkdir(exist_ok=False)
 source=read(S/"aggregate.hepta",SOURCE)
 original=read(ENGINE,ENGINE_SHA);sp=importlib.util.spec_from_file_location("saved_poststate_exact_engine",ENGINE);engine=importlib.util.module_from_spec(sp);sys.modules[sp.name]=engine;exec(compile(original,str(ENGINE),"exec",dont_inherit=True,optimize=0),engine.__dict__)
 fn=next(x for x in ast.parse(original).body if isinstance(x,ast.FunctionDef)and x.name=="make_engine");new=copy.deepcopy(fn)
 need([a.arg for a in new.args.args]==["raw","before","request","O"],"whole original engine signature")
 new.args.args.append(ast.arg(arg="expected_functions"));sites=[n for n in ast.walk(new)if isinstance(n,ast.Compare)and ast.unparse(n)=="len(bodies) == 1177"]
 need(len(sites)==1,"one actual count site");sites[0].comparators[0]=ast.Name(id="expected_functions",ctx=ast.Load())
 inverse=copy.deepcopy(new);inverse.args.args.pop()
 sites=[n for n in ast.walk(inverse)if isinstance(n,ast.Compare)and ast.unparse(n)=="len(bodies) == expected_functions"];need(len(sites)==1,"one inverse count");sites[0].comparators[0]=ast.Constant(value=1177)
 need(ast.dump(inverse,include_attributes=False)==ast.dump(fn,include_attributes=False),"whole engine AST inverse")
 exec(compile(ast.fix_missing_locations(ast.Module(body=[new],type_ignores=[])),str(O/"derived-read-engine.py"),"exec"),engine.__dict__)
 (O/"derived-read-engine.py").write_text(ast.unparse(ast.fix_missing_locations(new))+"\n")
 model=json.loads(read(M/"report.json","ec4bc9a3b43d7e507d58d4ef2d5fdf22779c452b1b4a6ba7c6c2c8970d092620"))
 need(model["status"]=="COMPLETED_FULL_ORIGINAL_CENSUS_WITH_FAILURES"and len(model["cases"])==246 and len(model["failures"])==4,"actual complete250 failed model")
 terminal=json.loads(read(M/"authoritative-terminal.json","18e8754da9462776079ad27fdd3e97a9ee91fbde458eef6455b4fd0dda20f97b"))
 need(terminal["job_id"]=="1a2661da0ff-10ced-9de4"and terminal["state"]=="succeeded"and terminal["exit_code"]==0 and terminal["output_complete"]and terminal["output_durable"],"whole collector completed, not a model PASS")
 read(M/"authoritative-output.json","20f4f81a334a26dc445ac01bd22d9757b28b001d84eb8f2a8343b9165f581389")
 definitions={m[1].decode():m[0]for m in re.finditer(rb"^fn (\w+)\(.*?^end\n",source,re.M|re.S)};need(len(definitions)==1265,"entire candidate body census")
 names=["native_targeted_grad_command","native_targeted_grad_dispose","native_targeted_grad_check_node","native_targeted_grad_release_saved","native_targeted_grad_execute","native_targeted_grad_context_alloc","native_softmin_protocol_reply","entry","reply_error","state_header","partial_check_node","sd_previous_partial_check_node","history_original_partial_check_node","release_backward_saved","release_backward_saved_body","graph_saved_check","graph_saved_freed","so_slot_at","so_slot_lookup","object_address","dptr","getw","putw"]
 selected={}
 for name in names:
  if name not in definitions:continue
  p=O/"bodies"/(name+".hepta");p.parent.mkdir(exist_ok=True)
  with p.open("xb")as f:f.write(definitions[name])
  selected[name]=dict(path=str(p),bytes=len(definitions[name]),sha256=sha(definitions[name]))
 owners=read(B/"targeted-grad-subset-leaves-draft-v1/native-error-response-contract-v1/complete-original-owners.hepta","867a27b3a86634ea6a873909eb8bc16d5d8027c98c7cb9340376fba51312ec86")
 (O/"complete-original-owners.hepta").write_bytes(owners)
 rows=[]
 for fail in model["failures"]:
  i=fail["index"];case=M/("case-%04d"%i)
  failure=json.loads(read(case/"failure.json",fail["failure_sha256"]))
  reference=json.loads(read(case/"complete-original-reference.json"))
  need(reference["specification"]["graph"]=="ancestor-and-intermediate"and reference["specification"]["role"]=="mutate-saved-input","actual failure scope")
  need(failure["stage"].endswith("/targeted-round-4")and failure["exception"].endswith("actual 6 expected 10"),"actual first mismatch exact")
  frame_rows=[]
  for r in range(1,5):
   request_paths=list(case.glob("*-targeted-round-%d.request.bin"%r));need(len(request_paths)==1,"one captured exact frame")
   p=request_paths[0];stem=p.name[:-len(".request.bin")]
   request=read(p);response=read(case/(stem+".response.bin"))
   need(request[:8]==b"HTORCH03"and len(request)==96,"whole single record request")
   command=list(struct.unpack("<8Q",request[32:]));need(command[0]==142,"actual request")
   before_xz=read(case/(stem+".before-owner.bin.xz"));trial_xz=read(case/(stem+".trial-owner.bin.xz"))
   before=lzma.decompress(before_xz);trial=lzma.decompress(trial_xz)
   def decode(data,ids=None):
    e=engine.make_engine(source,data,request,O,1265)
    def call(name,*a):return e["run"](name,list(a),None)
    def word(at):return call("getw",1,at)
    if ids is None:ids=dict(output=call("public_node",1,command[1]),target0=call("public_node",1,command[3]),target1=call("public_node",1,command[4]))
    values={}
    for label,n in ids.items():
     p0=call("dptr",1,n);offset=call("object_address",1,p0);words=[word(p0+8*k)for k in range(84)]
     saved=[]
     slots=struct.unpack_from("<Q",data,139264+16)[0]
     for at in (280,288,296):
      token=words[at//8];kind=(token>>24)&255;slot=token&0xffffff
      row=None;physical=None
      if token and 1<=kind<=8 and 0<slot<=slots:
       physical=139264+128+((kind-1)*slots+slot-1)*64
       need(0<=physical<=len(data)-64,"actual typed row bounds")
       row=list(struct.unpack_from("<8Q",data,physical))
      saved.append(dict(descriptor_offset=at,token=token,kind=kind,slot=slot,physical_row=physical,row=row))
     values[label]=dict(node=n,physical=offset,whole84words=words,operation=words[5],parents=words[6:8],saved_released=words[41],saved=saved)
    need(bytes(e["buffers"][1])==data,"decoding is fully read only")
    return dict(ids=ids,errno=word(0),epoch=word(24),nodes=values)
   bef=decode(before);aft=decode(trial,bef["ids"])
   need(bef["nodes"]["output"]["operation"]==3 and bef["nodes"]["target1"]["operation"]==3,"actual two mul graph")
   need(bef["nodes"]["output"]["parents"]==[bef["ids"]["target1"]]*2 and bef["nodes"]["target1"]["parents"]==[bef["ids"]["target0"]]*2,"actual y=a*a a=x*x identity")
   need(len(response)==64 and struct.unpack_from("<Q",response,24)[0]==6,"actual unchanged direct-entry Version error")
   observation=dict(round=r,retain_graph=reference["rounds"][r-1]["retain_graph"],reference_status=reference["rounds"][r-1]["status"],reference_exception=reference["rounds"][r-1].get("exception"),request_words=command,response_hex=response.hex(),before_owner_sha256=sha(before),trial_owner_sha256=sha(trial),before=bef,trial=aft)
   frame_rows.append(observation)
  need(len({z["before_owner_sha256"]for z in frame_rows})==1,"all original modeled rollback states byte-identical")
  need(all(z["before"]["nodes"]["output"]["saved_released"]==0 for z in frame_rows),"output Saved always restored before next request")
  need(frame_rows[2]["trial"]["nodes"]["output"]["saved_released"]==1,"third actual trial already consumed output Saved before later Version failure")
  need(frame_rows[2]["trial"]["nodes"]["target1"]["saved_released"]==0,"failed intermediate Saved was not itself consumed")
  need("modified by an inplace operation"in frame_rows[2]["reference_exception"]and "already been freed"in frame_rows[3]["reference_exception"],"complete immutable Torch exception transition")
  row=dict(index=i,geometry=reference["specification"]["geometry"],frames=frame_rows,failure_sha256=fail["failure_sha256"],all_four_original_before_owners_equal=True,third_trial_output_saved_consumed=True,third_trial_intermediate_saved_unconsumed=True,original_reference_fourth_saved_freed=True)
  save(O/("case-%04d.json"%i),row);rows.append(dict(index=i,geometry=row["geometry"],report_sha256=sha((O/("case-%04d.json"%i)).read_bytes())))
 for p,v in list(WATCH.items()):read(p,v["sha256"])
 report=dict(status="PASS_READ_ONLY_CAUSAL_DIAGNOSIS_OF_FOUR_ACTUAL_SEMANTIC_FAILURES",candidate_sha256=SOURCE,functions=1265,model_job_id=terminal["job_id"],actual_model_status=model["status"],failed_cases=rows,failed_frames=4,original_total_cases=250,original_total_rounds=1000,model_completed_comparisons=model["round_classification"],complete_source_bodies=selected,original_owners_sha256=sha(owners),engine_source_sha256=ENGINE_SHA,read_only_engine_whole_AST_inverse=True,entry_not_executed=True,native_not_executed=True,Torch_not_executed=True,reference_unchanged=True,source_unchanged=True,all_original_Owner_captures_unchanged=True,conclusion="Original command-wide rollback restores the output Saved consumed during the third retain_graph=False trial before its later intermediate Version failure. Torch retains that executed-prefix consumption, so the fourth call fails SavedFreed rather than repeating SavedVersion.",inputs=WATCH)
 save(O/"report.json",report)
 print(json.dumps(dict(status=report["status"],failed_indexes=[x["index"]for x in rows],report_sha256=sha((O/"report.json").read_bytes())),sort_keys=True),flush=True)
if __name__=="__main__":main()

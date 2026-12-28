"""Bounded real-source high-rank cast model; exact original120 cases.
No compiler, native, Torch or actual Owner execution. Finite conversion and
resource cutpoints are inherited explicitly from the published HIGH196 model.
"""
import hashlib,json,re,types,itertools
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def functions(b):
 return{m[1].decode():m[0].decode()for m in re.finditer(rb"^fn (\w+)\([^\n]*\) -> [^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n",b,re.M)}
def verify(parent41fa_raw,base22c_raw,spec_raw,inner_spec_raw,outer_spec_raw,inner_model_raw,outer_model_raw,read_vm_raw,population_raw,reference_raw,client_spec_raw):
 S=json.loads(spec_raw);base=functions(base22c_raw);new=dict(base);need(len(base)==4456,"full22c function count")
 for n,r in S["functions"].items():
  need(base[n]==r["before"]["text"]and pin(base[n].encode())=={k:r["before"][k]for k in("bytes","sha256")},"whole22c body "+n);x=base[n]
  for e in r["exact_edits"]:need(x.count(e["before"])==1,"unique high120 edit");x=x.replace(e["before"],e["after"],1)
  need(x==r["after"]["text"],"exact new body");new[n]=x
  for e in reversed(r["exact_edits"]):need(x.count(e["after"])==1,"unique inverse");x=x.replace(e["after"],e["before"],1)
  need(x==base[n],"full body inverse")
 I=json.loads(inner_spec_raw);O0=json.loads(outer_spec_raw);original_parent=functions(parent41fa_raw);model_view=base22c_raw.decode();view_rows=[]
 for donor in(I,O0):
  for name,row in donor["functions"].items():
   a=row["before"]["text"];b=row["after"]["text"]
   need(original_parent[name]==a and base[name]==b,"complete original41fa and final22c high196 model endpoints "+name)
   need(model_view.count(b)==1,"exact model-only inverse body")
   model_view=model_view.replace(b,a,1);view_rows.append(dict(name=name,before=pin(a.encode()),after=pin(b.encode())))
 for name,row in I["new_functions"].items():
  b=row["body"];need(base[name]==b and model_view.count(b)==1 and name not in original_parent,"exact added high196 model-only helper inverse")
  model_view=model_view.replace(b,"",1)
 need(len(view_rows)==35 and len(I["new_functions"])==1,"complete35+1 model projection")
 original=outer_model_raw.decode();marker=" rows=[];case_rows=[]\n";need(original.count(marker)==1,"exact model factory boundary")
 projection=original.split(marker)[0]+' return dict(VM=VM,Raw=Raw,F=F,resource_contracts=resource_contracts)\n'
 anchor=' Base=context["VM"];Raw=context["base_module"].VM\n';need(projection.count(anchor)==1,"exact final-body factory injection")
 projection=projection.replace(anchor,' old=dict(BASE_FUNCTIONS);new=dict(FINAL_FUNCTIONS)\n'+anchor,1)
 O=types.ModuleType("_high120_pinned_outer_factory");O.BASE_FUNCTIONS=base;O.FINAL_FUNCTIONS=new;globals()["FACTORY_MODULE"]=O
 exec(compile(projection,"HIGH120_OUTER_FACTORY.py","exec"),O.__dict__)
 context=O.verify(model_view.encode(),inner_spec_raw,outer_spec_raw,inner_model_raw,read_vm_raw,population_raw,reference_raw,client_spec_raw)
 VM=context["VM"];Raw=context["Raw"];F=context["F"];DT=O.DT;WIDTH=O.WIDTH;FLOATS=O.FLOATS;scalar=O.scalar
 rows=[];case_rows=[]
 def check(group,label,actual,expected,detail=None):
  row=dict(group=group,label=label,actual=actual,expected=expected,detail=detail);rows.append(row);globals()["PROGRESS"]=dict(controls=len(rows),last=row)
  need(actual==expected,"high120 "+group+"/"+label+": "+repr(actual)+" != "+repr(expected))
 # Complete header bodies; strict low domain and invalid dtypes preserved.
 for source,target,rank in itertools.product((0,4,5,6,1,2,7,8,13,14,17),range(20),(4,5,6,64,65)):
  shape=[1]*(rank-2)+[2,3]
  if source not in WIDTH or target not in WIDTH:continue
  a=VM(base);b=VM(new)
  for v in(a,b):v.make(1,source,shape,req=1);v.make(2,target,shape,parent=1,req=1,kind=43)
  left=bytes(a.memory);right=bytes(b.memory)
  old=a.call("rankn_cast_ad_header_r46_v1",[0,2]);now=b.call("rankn_cast_ad_header_r46_v1",[0,2])
  extra=5<=rank<=64 and source in(0,4)and target in FLOATS
  check("header_domain","%s/%s/%s"%(source,target,rank),now,int(bool(old)or extra))
  check("header_readonly","%s/%s/%s"%(source,target,rank),bytes(a.memory)==left and bytes(b.memory)==right,True)
 for source,target in itertools.product((0,4),(5,6,7,8,13,14,15,16,17)):
  for off,value in((48,2),(304,0),(240,0),(32,0),(72,0),(64,1),(320,0),(184,1),(664,1),(96,0),(112,0),(120,1),(128,0),(136,6),(144,1),(152,1),(216,0),(224,0),(192,0)):
   v=VM(new);v.make(1,source,[1,1,1,2,3],req=1);v.make(2,target,[1,1,1,2,3],parent=1,req=1,kind=43);v.setfield(2,off,value)
   before=bytes(v.memory);r=v.call("rankn_cast_ad_header_r46_v1",[0,2])
   check("header_negative","%s/%s/%s"%(source,target,off),r,0);check("header_negative_readonly","%s/%s/%s"%(source,target,off),bytes(v.memory)==before,True)
 population=json.loads(population_raw);reference=json.loads(reference_raw)
 need(len(population["cases"])==len(reference["rows"])==120,"exact original120")
 refs={r["case"]["id"]:r for r in reference["rows"]};need(set(refs)==set(population["original_case_ids"]),"exact120 IDs")
 original_expected_errors=0;actual_errors=0;backward_total=0
 for case in population["cases"]:
  cid=case["id"];r=refs[cid];need(r["case"]==case,"whole original case");e=r["expected"];v=VM();source=DT[case["source"]];target=DT[case["target"]]
  root=v.make(1,source,case["base_shape"]);v.load_raw(root,bytes.fromhex(case["raw_hex"]))
  check("constructor_requires",str(cid),v.call("leaf_requires_grad",[0,40001,int(case["requires_grad"])]),40001)
  inp=root;permutation=case["permutation"]
  if permutation!=list(range(len(permutation))):
   z=v.nodes[root];inp=v.make(2,source,[z["shape"][i]for i in permutation],[z["strides"][i]for i in permutation],data=z["data"],parent=root,req=int(case["requires_grad"]),kind=44)
   for off,value in{72:1,160:v.fld(root,320),176:113,184:77,216:v.fld(root,216),224:v.fld(root,224),408:1,600:0,640:root,648:v.fld(root,320),656:0,664:1}.items():v.setfield(inp,off,value)
   v.setfield(root,600,1);hp=950000;hs=970000;v.holds[77]=(hp,128,hs)
   for off,value in{0:3544424464039105608,8:1,16:len(permutation),24:v.node_pointer(inp),32:v.fld(inp,320),40:113,48:len(permutation),56:0}.items():v.word(hp+off,value)
   v.memory[hp+64:hp+128]=bytes(permutation)+bytes(64-len(permutation))
  need(v.nodes[inp]["shape"]==case["shape"],"case shape/permutation")
  check("input_metadata",str(cid),v.metadata(inp),e["before"]["input"]["value"])
  v.word(4080,int(case["no_grad"]))
  if not case["copy"]and source==target:out=inp
  else:
   mode={"preserve_format":0,"contiguous_format":1,"channels_last_3d":3}[case["memory_format"]]
   out=v.call("rankn_to_copy_tensor",[0,inp,inp,mode,target])
  need(out!=0,"forward allocation case"+str(cid)+" error="+str(v.error))
  check("forward_metadata",str(cid),v.metadata(out),e["forward"]["state"]["output"]["value"])
  v.word(4080,0);mutation=case["mutation"]
  if mutation:
   n=inp if mutation["where"]=="input"else out;dt=v.nodes[n]["dtype"];word=scalar(mutation["value"],5 if dt==13 else dt)
   check("mutation",str(cid),v.call("f32_grad_fill_previous_tensor_v1",[0,n,word,1]),1)
   check("mutation_metadata",str(cid),v.metadata(n),e["backward"][0]["before"][mutation["where"]]["value"])
   check("mutation_graph",str(cid),v.call("normalization_cast_graph_r46_v1",[0,out]),2)
  observations=[]
  for j,seed in enumerate(case["backward"]):
   expected=e["backward"][j];v.steps=0;v.error=0;v.word(0,0);v.memory[v.report:v.report+32]=bytes(32)
   g=v.fresh(DT[seed["seed_dtype"]],seed["seed_shape"]);v.load_raw(g,bytes.fromhex(seed["seed_raw_hex"]));seed_before=v.metadata(g)
   check("seed_before",str(cid)+"/"+str(j),seed_before,expected["seed"]["value"])
   if v.fld(out,32):
    check("backward_selected",str(cid)+"/"+str(j),v.call("normalization_cast_selected_r46_v1",[0,out]),1)
    result=v.call("normalization_cast_backward_r46_v1",[0,out,g,int(seed["retain_graph"]),v.report])
   else:result=v.call("backward_command",[0,40000+out,40000+g,int(seed["retain_graph"])])
   want=int(expected["result"]["kind"]=="value");original_expected_errors+=not want;actual_errors+=not bool(result);backward_total+=1
   check("backward_result",str(cid)+"/"+str(j),result,want,dict(error=v.error,report=[v.get(v.report+i*8)for i in range(3)],last_returns=v.semantic_returns[-40:]))
   if not want:check("backward_error",str(cid)+"/"+str(j),v.error,2 if seed["seed_kind"]!="normal"else 12)
   check("seed_unchanged",str(cid)+"/"+str(j),v.metadata(g),expected["seed_after"]["value"])
   grad=v.fld(root,384);metadata=v.metadata(grad)
   check("gradient",str(cid)+"/"+str(j),metadata,expected["after"]["root_grad"]["value"])
   observations.append(dict(index=j,result=result,error=v.error,root_grad=metadata,seed_before=seed_before,seed_after=v.metadata(g)))
  case_rows.append(dict(id=cid,whole_case=case,reference_identity=pin(enc(e)),forward=v.metadata(out),backward=observations,executed_functions=sorted(set(v.executed))))
 check("population","all360",backward_total,360)
 check("population","expected4errors",original_expected_errors,4);check("population","actual4errors",actual_errors,4)
 return dict(schema="r47.real-high120.bounded-source-model.v1",status="PASS_BOUNDED_REAL_HIGH120_SOURCE_MODEL",controls=len(rows),results=rows,original120=case_rows,case_count=120,backward_count=360,resource_contracts=context["resource_contracts"],
  whole_source_bindings={n:dict(before=pin(base[n].encode()),after=pin(new[n].encode()))for n in sorted(new)},
  model_factory=dict(original=pin(outer_model_raw),projection=pin(projection.encode()),whole_utf8=projection),
  model_view=dict(identity=pin(model_view.encode()),exact35_function_inverses=view_rows,removed_helper=sorted(I["new_functions"]),actual_product_modified=False),
  inputs={k:pin(v)for k,v in dict(parent41fa=parent41fa_raw,base22c=base22c_raw,spec=spec_raw,inner_spec=inner_spec_raw,outer_spec=outer_spec_raw,inner_model=inner_model_raw,outer_model=outer_model_raw,read_vm=read_vm_raw,population=population_raw,reference=reference_raw,clients=client_spec_raw).items()},
  actual_Owner=False,source_gate=False,compiler_executed=False,native_executed=False,Torch_executed=False,native_qualification=None,
  scope="Original120 finite forward values/layouts and360 backward outcomes/gradient metadata under explicit synthetic resource/finite conversion cutpoints; no actual Owner/native qualification.")

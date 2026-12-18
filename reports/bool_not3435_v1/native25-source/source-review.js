function reviewBool3435Application(subject, identity) {
 const checks=[],check=(v,label,detail=null)=>{checks.push({label,pass:!!v,detail});if(!v)throw Error("Bool3435 source review: "+label);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pretty=x=>JSON.stringify(x,null,2)+"\n";
 const f=subject.application_files,p=JSON.parse(f["source-provenance.json"]),c=JSON.parse(f["contract.json"]),w=JSON.parse(subject.workflow.content),oldW=JSON.parse(subject.complete_parent_workflow);
 const build=new Function("return ("+subject.complete_application_builder+")")(),wb=new Function("return ("+subject.complete_workflow_builder+")")(),built=build(subject.complete_builder_input,identity,wb);
 for(const [name,raw]of Object.entries(f))check(built.application_files[name]===raw,"complete independently reconstructed application "+name,identity(raw));
 check(built.workflow.content===subject.workflow.content,"complete workflow generation",identity(subject.workflow.content));
 check(same(built.derivation_stages,subject.expected_derivation_stages),"all source derivation stages and two inverses");
 for(const row of built.derivation_stages)check(row.whole_forward&&row.whole_global_inverse&&row.whole_coordinate_inverse,"whole stage "+row.label,row);
 check(Object.keys(f).length===22&&Object.keys(c.local_inputs).length===21,"exact source population");
 for(const [n,pin]of Object.entries(c.local_inputs))check(same(identity(f[n]),pin),"current complete local pin "+n);
 check(same(c.source_provenance,identity(f["source-provenance.json"])),"complete provenance pin");
 const whole=(raw,name,kind="def")=>{
  const lines=raw.split(/(?<=\n)/),hits=[];let at=0;
  for(let i=0;i<lines.length;i++){if(lines[i].startsWith(kind+" "+name+(kind==="def"?"(":":"))){let j=i+1;while(j<lines.length&&!(lines[j].trim()&&!/^[ \t]/.test(lines[j])&&!/^\s*$/.test(lines[j])))j++;let text=lines.slice(i,j).join("");while(text.endsWith("\n\n"))text=text.slice(0,-1);hits.push({text,offset:at});}at+=lines[i].length;}
  check(hits.length===1,"unique complete Python "+kind+" "+name);return hits[0].text;
 };
 const preserved=[["observer.py","Memory","class"],["native.py","Native","class"],["native.py","tracked_runner_type","def"],["native.py","process_snapshot","def"],["native.py","failure_capture","def"],["replay.py","Replay","class"],["reference.py","tensor","def"],["qualify.py","private_environment","def"],["run.py","environment_inventory","def"],["run.py","preparation","def"]];
 const fullPreserved=[];
 for(const [file,name,kind]of preserved){const a=whole(p.complete_original_files[file],name,kind),b=whole(f[file],name,kind);check(a===b,"entire retained original "+file+"::"+name,identity(b));fullPreserved.push({file,name,identity:identity(b),complete_source:b});}
 check(f["failure.py"]===p.complete_original_files["failure.py"],"whole original failure capture unchanged");
 check(identity(f["archive.py"]).sha256==="392f63e3a6d421192f808b1c386bea5dafedf86b31c8015775cf931549cf7939","whole original ordinary archive unchanged");
 const tensorFields=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset_elements","version","requires_grad","is_leaf","is_view","logical_bytes","logical_bytes_hex","storage_bytes_hex"];
 const fm=f["qualify.py"].match(/TENSOR_FIELDS = \(([\s\S]*?)\)\n/);check(!!fm,"complete original field declaration");check(same([...fm[1].matchAll(/"([^"]+)"/g)].map(x=>x[1]),tensorFields),"all original14 fields ordered and unchanged");
 check(f["qualify.py"].includes('all(actual[key] == reference[key] for key in TENSOR_FIELDS)')&&f["qualify.py"].includes('reference["device"] == "cpu"')&&f["qualify.py"].includes('(actual["grad_fn"] is not None) == (reference["grad_fn"] is not None)'),"entire comparison fields and graph presence and CPU");
 const od=p.complete_observer_capture_derivation;check(p.complete_original_files["observer.py"].includes(od.complete_original_capture),"complete original capture present in unchanged Memory");
 let cap=od.complete_original_capture.split("\n").map(line=>line.startsWith("    ")?line.slice(4):line).join("\n").replace("def capture(self, token):","def capture_bool_not(memory, token):").replaceAll("self.","memory.");
 for(const [before,after]of od.literal_edits){check(cap.split(before).length===2,"one complete observer literal");cap=cap.replace(before,after);}
 check(cap===od.complete_derived_capture&&f["observer.py"].includes(cap),"full finite Bool capture exact original derivation",identity(cap));
 const fixture=JSON.parse(f["fixtures.json"]),events=JSON.parse(f["source-public-events.json"]);check(fixture.cases.length===1,"one complete normal fixture");
 const {recipe,plan}=fixture.cases[0],buf=h=>Uint8Array.from(h.match(/../g)??[],x=>parseInt(x,16)),hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
 function words(a){const b=new Uint8Array(a.length*8),v=new DataView(b.buffer);a.forEach((x,i)=>v.setBigUint64(i*8,BigInt.asUintN(64,BigInt(x)),true));return b;}
 function join(...arrays){const b=new Uint8Array(arrays.reduce((a,x)=>a+x.length,0));let at=0;for(const a of arrays){b.set(a,at);at+=a.length;}return b;}
 function gather(row,width){const b=buf(row.physical_hex),n=row.shape.reduce((a,x)=>a*x,1),out=new Uint8Array(n*width);for(let i=0;i<n;i++){let left=i,at=row.offset*width;for(let j=row.shape.length-1;j>=0;j--){at+=left%row.shape[j]*row.strides[j]*width;left=Math.floor(left/row.shape[j]);}check(left===0&&at+width<=b.length,"finite gather "+width+"/"+i);out.set(b.slice(at,at+width),i*width);}return out;}
 const bool=gather(recipe.bool_input,1),bo=gather(recipe.bool_output,1);
 check(hex(bool)===recipe.bool_input_logical_hex,"all original noncanonical Bool input bytes");
 check(hex(Uint8Array.from(bool,x=>x===0?1:0))===recipe.bool_output.logical_hex&&hex(bo)===recipe.bool_output.logical_hex,"exact mathematical logical NOT and transposed output bytes");
 const integer=gather(recipe.i64_input,8),io=new Uint8Array(integer.length),iv=new DataView(integer.buffer),ov=new DataView(io.buffer);for(let i=0;i<integer.length;i+=8)ov.setBigUint64(i,iv.getBigUint64(i,true)^((1n<<64n)-1n),true);
 check(hex(io)===recipe.i64_output.physical_hex&&hex(gather(recipe.i64_output,8))===recipe.i64_output.logical_hex,"exact BigInt original I64 bitwise complement");
 const encodings=[];
 for(const ev of plan.complete_noninitial_event_templates){
  let command,tail=new Uint8Array(0);
  if(ev.kind==="create"){const row=recipe[ev.role],g=words([row.dtype,row.shape.length,row.offset,row.storage_elements,...row.shape,...row.strides]),raw=buf(row.physical_hex);const pad=(8-((96+g.length)%8))%8;command=[147,1,1,96,g.length,96+g.length+pad,raw.length,0];tail=join(g,new Uint8Array(pad),raw);}
  else command=ev.words.map(v=>typeof v==="string"?BigInt(events.actual_created_handles[v]):v);
  while(command.length<8)command.push(0);
  const raw=join(buf("48544f5243483033"),words([1,96+tail.length,0]),words(command),tail),actual=events.complete25_events[ev.ordinal];
  check(raw.length<=1048576&&hex(raw)===actual.request_hex&&ev.label===actual.label&&ev.expected_status===actual.expected_status,"entire independent original8-word wire event "+ev.ordinal);
  encodings.push({ordinal:ev.ordinal,label:ev.label,identity:identity(raw),expected_status:ev.expected_status});
 }
 check(encodings.length===25&&plan.public_frames===26&&plan.owner_observations===32&&plan.refusals===3&&plan.tensors===5&&plan.release_references===5,"actual process plan25 plus original initializer32 Owner reads");
 check(plan.complete_noninitial_event_templates.filter(x=>x.release).every(x=>same(x.words.slice(0,3),[147,1,5])),"five original action5 releases");
 check(f["cases.py"].includes('before == current and replies == []')&&f["cases.py"].includes('current["bytes"] == before')&&f["cases.py"].includes('before == after')&&f["cases.py"].includes('survivor == output'),"whole native refusal and readonly and lifetime comparisons");
 const torch=f["torch_case.py"];for(const token of ["torch.frombuffer(buffer, dtype=dtype)","backing.as_strided(row[\"shape\"], row[\"strides\"], row[\"offset\"])","value = view.detach()","complete_backing=b, complete_intermediate_view=v, complete_leaf=actual",'actual["version"] == 0','actual["is_leaf"] is True and actual["is_view"] is False','actual["storage_bytes_hex"] == row["physical_hex"]','torch.bitwise_not(tensors["bool_input"])','torch.bitwise_not(tensors["i64_input"])','torch.bitwise_not(tensors["f32_input"])','except RuntimeError as error:','actual_all_tensors_before=complete_before, actual_all_tensors_after=complete_after'])check(torch.includes(token),"full actual Torch source interface "+token);
 check(!torch.includes(".clone(")&&!torch.includes("_unsafe_set")&&!torch.includes("set_version"),"no physical Bool normalization or unsafe Version assignment");
 check(torch.indexOf("constructors.append(")<torch.indexOf('need(actual["storage_bytes_hex"]')&&torch.indexOf("observations.append(")<torch.indexOf('need(actual["shape"]')&&torch.includes("global CURRENT_PUBLICATION_LIFECYCLE"),"complete actual three-stage construction and offending observation retained before any assertion");
 check(f["reference.py"].includes('getattr(adapter, "CURRENT_PUBLICATION_LIFECYCLE", None)')&&f["reference.py"].includes('G.dump(output / "report.json", result)'),"entire partial actual Torch evidence preserved in failure report");
 for(const token of ['== "AVX2"','== "2.15.0+cpu"','"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"','len(provenance["checks"]) == 11','helper.begin(G.ROOT, output, Path(__file__), False)','helper.finish_reference(state)'])check(f["reference.py"].includes(token),"fixed actual Torch custody "+token);
 check(c.reference.immutable_installed_members===12567&&c.reference.original_predicates===11&&c.reference.whole_wheel_bytes===209530490,"complete exact original reference wheel population");
 check(same(c.supervision_seconds,{private_venv:120,each_original_installation_or_materialization:900,cold_binding:900,actual_reference:300,actual_native:1800,pure_replay:900,qualification:900}),"every original application process budget");
 const pp=c.planned_population;check(pp.recipes===1&&pp.native_processes===2&&pp.public_frames===52&&pp.whole_owner_reads===64&&pp.actual_refusals_if_all_cases_pass===6&&pp.complete_tensor_comparisons===10,"two independent native processes bounded qualification population");
 for(const [n,required]of Object.entries({"native.py":['len(result["cases"]) == 2','original_finish_EOF_for_all_2=True','public_frames=52, complete_owner_observations=64, original_protocol_refusals=6'],"replay.py":['public_frames=52, complete_owner_observations=64, original_refusals=6','observed == G.parse(actual_raw)','replay.finish()'],"qualify.py":['len(states) == 32','tensors == 10 and frames == 52 and refusals == 6','left == right','raw_a == raw_b','before == after','12567'],"cold_binding.py":['contract["functions"] == 3435','source_only_reader=True','rebuilt == original','same exact3435','registry["complete_workflow"]'] })){
  for(const token of required)check(f[n].includes(token),"exact complete application interface "+n+" "+token);
 }
 const steps=w.jobs.native.steps;check(steps.length===21&&w.jobs.native["timeout-minutes"]===360&&same(w.permissions,oldW.permissions),"original full workflow process budget and permissions");
 for(let i=1;i<=3;i++)check(same(steps[i],oldW.jobs.native.steps[i]),"entire immutable checkout "+i);
 check(w.concurrency["cancel-in-progress"]===false&&!steps.some(x=>x["continue-on-error"]),"no automatic cancellation or masked failure");
 const sparse=steps[0].with["sparse-checkout"].split("\n");for(const name of Object.keys(c.producer_inputs))check(sparse.some(s=>name===s||name.startsWith(s+"/")),"all immutable producer sources checked out "+name);
 check(sparse.includes(c.dedicated_namespace)&&sparse.includes(c.application_workflow_path),"entire new app and actual workflow checkout");
 const mapping=run=>JSON.parse(run.match(/^expected = (.*)$/m)[1]);
 check(same(mapping(steps[4].run),c.producer_inputs),"complete gate and historical dependency pins");
 for(const [n,raw]of Object.entries(f))check(same(mapping(steps[5].run)[c.dedicated_namespace+"/"+n],identity(raw)),"full workflow receiving pin "+n);
 check(steps[7].run.includes('str(here / "check.py"),\n        "--output", str(root / "source-admission")]')&&!steps[7].run.includes('"--baseline"')&&!steps[7].run.includes('"--producer-root"'),"exact source checker CLI");
 check(steps[7].run.includes('source-admission/source-admission.json')&&steps[7].run.includes(c.source_check_status)&&f["check.py"].includes('source=contract["source"]')&&f["check.py"].includes("HIA_executed=False, compiler_executed=False"),"actual source-only report schema and path match");
 check(steps[7].run.includes('"source-admission", argv, 900)'),"original900-second source supervision");
 for(const [i,phase]of [[8,"source"],[9,"toolchain"],[10,"linker32"],[11,"linker16"],[12,"cold"],[14,"custody"]])check(steps[i].run.includes("tools/current_runtime/bool_not_affinity_native3435_v1/run.py --phase "+phase),"same new Bool gate original phase "+phase);
 check(steps[13].if==="always() && steps.affinity_cold.outcome == 'success' && steps.bool_not25_source.outcome == 'success'","new application executes only after exact new source and dual cold");
 check(steps[13].run.includes('tests/bool_not25_native3435_v1/run.py')&&steps[13].run.includes('--source "$BOOL3435_ROOT/admission" --cold "$BOOL3435_ROOT/cold"'),"actual application reuses only two current same-run images");
 for(let i=14;i<=20;i++)check(steps[i].if==="always()","complete failure custody always "+i);
 check(steps[18].run.includes('source-admission/source-admission.json')&&steps[18].run.includes('success_inferred=False')&&steps[18].run.includes('--private-root "$BOOL3435_NOT25_PRIVATE"'),"full source failure and private inputs archive");
 for(const i of[16,19])check(steps[i].uses===oldW.jobs.native.steps[i].uses&&steps[i].with["if-no-files-found"]==="error"&&steps[i].with["include-hidden-files"]===true,"original complete upload behavior "+i);
 check(c.qualification==="HOLD"&&c.runtime_qualified===false&&c.candidate_native===null&&c.actual_native_run===null&&c.actual_reference_run===null,"all future actual qualification remains unset");
 return {schema:"heptatorch.bool3435.native25.complete-source-review.v1",status:"PASS_SOURCE_ONLY_COMPLETE_APPLICATION_AND_WORKFLOW",checks,check_count:checks.length,complete_derivation_stages:built.derivation_stages,complete_preserved_definitions:fullPreserved,complete_encoded_public_events:encodings,complete_current_file_identities:Object.fromEntries(Object.entries(f).map(([n,x])=>[n,identity(x)])),workflow:identity(subject.workflow.content),original_Memory_Native_Replay_unchanged:true,actual_native_processes:null,actual_Torch_processes:null,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}

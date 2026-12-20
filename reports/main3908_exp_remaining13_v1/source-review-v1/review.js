function reviewRemaining13Source(input,read,U,G) {
 "use strict";
 const checks=[],reads=[],byPath=new Map();
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function need(ok,label,facts){if(!ok)throw Object.assign(new Error(label),{complete_checks:checks,facts});checks.push({label,status:"PASS_SOURCE",...(facts===undefined?{}:{facts})});}
 function identity(raw,pin,label){const p={blob_sha:G(raw,U),...U.identity(raw)};need(p.blob_sha===pin.blob_sha&&p.bytes===pin.bytes&&p.sha256===pin.sha256,label,p);return p;}
 function get(pin,label){const raw=read(pin);need(typeof raw==="string","complete original text "+label);identity(raw,pin,"whole Git/SHA identity "+label);reads.push({role:label,...pin});return raw;}
 function value(pin,label){return JSON.parse(get(pin,label));}
 function edit(before,edits,after,label){
  let raw=before;
  for(let i=0;i<edits.length;i++){const e=edits[i],at=e.character_offset;need(Number.isSafeInteger(at)&&at>=0&&raw.slice(at,at+e.before.length)===e.before,label+" exact before "+i);raw=raw.slice(0,at)+e.after+raw.slice(at+e.before.length);}
  need(raw===after,label+" entire forward equality");
  for(let i=edits.length-1;i>=0;i--){const e=edits[i],at=e.character_offset;need(raw.slice(at,at+e.after.length)===e.after,label+" exact reverse "+i);raw=raw.slice(0,at)+e.before+raw.slice(at+e.after.length);}
  need(raw===before,label+" entire inverse equality");
 }
 function includes(raw,parts,label){for(const s of parts)need(raw.includes(s),label+" "+s);}
 function reconstruct(pin,label){
  const doc=value(pin,label+" storage index"),parts=doc.parts;let raw="",offset=0,char=0;
  need(Array.isArray(parts)&&parts.length>0,label+" complete part roster");
  for(let i=0;i<parts.length;i++){const p=parts[i],piece=get(p,label+" part "+i);
   need(p.index===i&&p.bytes<=900000&&(p.start===offset||p.byte_offset===offset),label+" part offset and bound "+i);
   if(p.end!==undefined)need(p.end===offset+p.bytes,label+" part end "+i);
   if(p.character_offset!==undefined)need(p.character_offset===char&&p.characters===piece.length,label+" exact character span "+i);
   raw+=piece;offset+=p.bytes;char+=piece.length;
  }
  identity(raw,doc.whole||doc.logical_identity,label+" complete reconstruction");
  need(doc.logical_aggregate_created===false,label+" no logical aggregate GET");
  return {raw,value:JSON.parse(raw),index:doc};
 }
 need(input.schema==="heptatorch.remaining13.complete-SOURCE-input.v1"&&input.native_executed===false&&input.refs_written===false,"fixed SOURCE-only entry");
 need(input.parent_commit==="09fef41f2da628d7d6a2d535e4590da08b7638a3","exact Root four-pin fix parent");
 const NS="tests/main3908_exp_callers13_v1",WF=".github/workflows/hia-main3908-exp-native.yml";
 need(input.namespace===NS&&input.production.length===61,"exact new60 namespace plus existing workflow");
 for(const p of input.production){need(!byPath.has(p.path),"unique production path "+p.path);byPath.set(p.path,{pin:p,raw:get(p,"production "+p.path)});}
 const src=name=>byPath.get(NS+"/"+name).raw,pin=name=>byPath.get(NS+"/"+name).pin,obj=name=>JSON.parse(src(name));
 need([...byPath.keys()].every(p=>p===WF||p.startsWith(NS+"/")),"no other production path altered");
 const c=obj("contract.json");
 need(c.execution_enabled===false&&c.source_preflight_actual_receipt===null&&c.native_image===null,"new contract disabled pending real preflight and image");
 for(const k of ["native_stack_qualified","native_ELF_qualified","numeric_qualified","all17site_qualification","complete_PyTorch_rewrite","actual_branch_instrumentation"])need(c[k]===false,"unclaimed qualification "+k);
 need(c.lowrank_cases===108&&c.rankn_cases===16&&c.rankn_sigmoid_cases===8&&c.remaining_direct_caller_sites===13&&c.expected_new_native_sessions_per_image===124&&c.expected_new_native_sessions_both_images===248,"exact bounded population, not all old obligations");
 need(Object.keys(c.local_inputs).length===59&&input.originals.length===24,"complete local and original source populations");
 const local=[...byPath.keys()].filter(p=>p.startsWith(NS+"/")&&p!==NS+"/contract.json").map(p=>p.slice(NS.length+1)).sort();
 need(equal(local,Object.keys(c.local_inputs).sort()),"entire namespace source census");
 for(const name of local)need(equal(c.local_inputs[name],U.identity(src(name))),"contract whole local source "+name);
 const originals=new Map();
 for(const p of input.originals){need(!originals.has(p.path),"unique original input "+p.path);const raw=get(p,"original "+p.path);originals.set(p.path,{pin:p,raw});need(equal(c.original_inputs[p.path],U.identity(raw)),"complete original contract pin "+p.path);}
 need(equal(Object.keys(c.original_inputs).sort(),input.originals.map(p=>p.path).sort())&&equal(c.original_inputs,c.fixed_original_reference_inputs),"exact24 original inputs and private-reference population");
 const appRaw=get(input.auxiliary.application_contract,"original application contract"),app=JSON.parse(appRaw);
 const nativeRaw=get(input.auxiliary.native_contract,"original native contract"),native=JSON.parse(nativeRaw);
 need(equal(c.application_contract,U.identity(appRaw))&&equal(c.native_contract,U.identity(nativeRaw))&&equal(c.source,app.source)&&equal(c.source,native.candidate),"unchanged current source native/application join");
 need(app.execution_enabled===false&&native.native_execution_enabled===false,"both original producer activation gates remain disabled");
 need(equal(c.original_native_limits,native.limits)&&equal(c.original_source_packing_limits,native.source_packing_limits)&&equal(c.original_owner_source,native.Owner_source),"all native object/image/stack/source/Owner bounds unchanged");
 need(c.original_input_frame_limit===1048576&&c.original_complete_Owner_replay_expansion_limit===67108864&&c.original_reference_timeout_seconds===300&&c.original_reference_clean_import_timeout_seconds===60,"original wire Owner and reference limits");
 need(c.original_runtime_build_children===130&&c.original_separate_linker_build_children===8&&c.new_regression_children_not_in_original_build_population===true,"new sessions separate from build process counts");
 const plan=reconstruct(input.auxiliary.plan_storage,"current complete64 plan").value;
 need(equal(plan.source,c.source)&&plan.units_planned===64&&plan.predicted_external_call_sites===32729&&plan.total_call_sites===43561&&plan.total_native_defined_functions===3936,"complete current plan and strict current arithmetic prediction");
 const route=obj("source-routes.json"),old=value(input.auxiliary.caller_map,"complete old17 caller mapping");
 const names=old.complete_callers.filter(r=>!["scalar","sigmoidf","native_softmin_protocol_nograd_softmax"].includes(r.name)).map(r=>r.name);
 need(names.length===13&&equal(names,route.direct_caller_names)&&route.direct_site_count===13,"exact17 minus three scalar sites and one private-unreachable site");
 need(route.actual_branch_instrumentation===false&&route.native_executed===false&&route.all_old_exhaustive_suites_qualified===false,"source-route association not runtime hit qualification");
 const oldMap=new Map(old.complete_callers.map(r=>[r.name,r])),seen=[];
 need(route.complete_bodies.length===23,"complete13 caller and10 route helper bodies");
 for(const body of route.complete_bodies){
  const unitName=body.unit.path.slice("units/".length),unit=src("source-units/"+unitName),unitRow=plan.unit_roster.find(x=>x.path===body.unit.path),receipt=plan.unit_storage_receipts[body.unit.ordinal];
  need(unitRow&&receipt&&receipt.path===body.unit.path&&receipt.blob_sha===body.unit.blob_sha&&equal(unitRow.source,U.identity(unit)),"current whole unit and plan identity "+body.name);
  need(U.utf8(unit).length===unit.length&&unit.slice(body.byte_offset,body.byte_offset+body.complete_body.length)===body.complete_body,"exact complete ASCII unit body offset "+body.name);
  need(equal(U.identity(body.complete_body),body.body_identity)&&body.complete_body.startsWith("fn "+body.name+"(")&&body.complete_body.endsWith("end\n"),"complete header ABI/body/terminator "+body.name);
  const calls=[...body.complete_body.matchAll(/call\(([^)]*)\) \{"function":"([^"]+)"\}/g)].map(m=>({character_offset:m.index,arguments:m[1],function:m[2],raw:m[0]}));
  need(equal(calls,body.complete_calls),"every complete call and SSA argument "+body.name);
  if(body.remaining13_direct_caller){
   need(calls.filter(x=>x.function==="expf").length===1&&oldMap.get(body.name)?.complete_body===body.complete_body&&body.same_complete_body_as_oldmap===true,"unaltered whole direct caller and one expf site "+body.name);seen.push(body.name);
  }
 }
 need(equal(seen,names),"all13 current caller order");
 const unitRoster=value(input.auxiliary.unit_roster,"whole current unit copy roster");
 need(unitRoster.files.length===11,"exact11 whole current unit copies");
 for(const p of unitRoster.files)need(byPath.get(p.path)?.pin.blob_sha===p.blob_sha&&equal(U.identity(byPath.get(p.path).raw),{bytes:p.bytes,sha256:p.sha256}),"unchanged complete current HIA unit "+p.path);
 const vendor=value(input.auxiliary.rankn_roster,"unchanged rank-N package roster"),ranknMap=value(input.auxiliary.rankn_map,"original whole rank-N source map");
 need(vendor.files.length===33&&equal(vendor.original_source_map,{blob_sha:input.auxiliary.rankn_map.blob_sha,bytes:input.auxiliary.rankn_map.bytes,sha256:input.auxiliary.rankn_map.sha256}),"complete33 relocated original rank-N dependencies");
 for(const p of vendor.files)need(byPath.get(p.path)?.pin.blob_sha===p.blob_sha&&equal(U.identity(byPath.get(p.path).raw),{bytes:p.bytes,sha256:p.sha256}),"entire unchanged relocated rank-N source "+p.path);
 const fixture=obj("cases.json"),rankn=obj("rankn-native/cases.json");
 const generate=new Function(get(input.auxiliary.fixture_generator,"complete literal fixture generator")+";return makeRemaining13Fixture;")();
 need(JSON.stringify(generate(c.source,fixture.rankn_original16),null,2)+"\n"===src("cases.json"),"whole108 fixture exactly regenerated from literal-only generator");
 need(fixture.native_expected_values_in_source===false&&fixture.independent_Torch_reference_required===true&&fixture.private_op21_excluded===true&&fixture.Scalar97_excluded===true&&fixture.actual_branch_instrumentation===false,"no expected outputs or false branch coverage in fixture");
 need(rankn.cases.length===16&&pin("rankn-native/cases.json").blob_sha===fixture.rankn_original16.blob_sha&&equal(U.identity(src("rankn-native/cases.json")),{bytes:fixture.rankn_original16.bytes,sha256:fixture.rankn_original16.sha256}),"all original16 complete fixture bytes");
 const rankKeys=rankn.cases.map(r=>[r.rank,r.unary_operation,r.order,r.backward_opcode].join("/")).sort(),expectedKeys=[];
 for(const r of [5,64])for(const u of [14,15])for(const d of ["prefix","suffix"])for(const b of [57,58])expectedKeys.push([r,u,d,b].join("/"));
 need(equal(rankKeys,expectedKeys.sort()),"all16 rank direction AD opcode combinations retained");
 const counts={},layouts={},seeds=new Set(),words=new Set();
 for(const row of fixture.lowrank_cases){
  const s=row.source,n=s.shape.reduce((a,b)=>a*b,1),width=s.dtype===0?4:2;
  need(row.index===fixture.lowrank_cases.indexOf(row)&&s.storage_hex.length===s.storage_count*width*2&&/^[0-9a-f]*$/.test(s.storage_hex),"complete canonical literal bytes "+row.index);
  need(s.dtype===0||!s.requires_grad,"Half original no-AD domain "+row.index);
  need(s.requires_grad?typeof row.seed_hex==="string"&&row.seed_hex.length===n*8:row.seed_hex===null,"complete explicit nonuniform seed population "+row.index);
  if(s.requires_grad)for(let i=0;i<row.seed_hex.length;i+=8)seeds.add(row.seed_hex.slice(i,i+8));
  for(let i=0;i<s.storage_hex.length;i+=width*2)words.add(s.storage_hex.slice(i,i+width*2));
  const family=row.family.split("/")[0];counts[family]=(counts[family]||0)+1;layouts[row.family]=(layouts[row.family]||0)+1;
  if(s.strides){const last=s.offset+s.shape.reduce((v,d,k)=>v+(Math.max(d,1)-1)*s.strides[k],0);need(!n||last<s.storage_count,"complete literal view bounds "+row.index);}
  else need(s.offset===0&&n===s.storage_count,"complete dense literal shape "+row.index);
  if(row.operation==="log_softmax"){const axis=row.axis<0?row.axis+s.shape.length:row.axis;need(!([3,4].includes(s.shape.length)&&axis===1),"nonspatial log-softmax direct-site association "+row.index);}
 }
 need(equal(counts,{half:24,F32:24,softplus:48,log_softmax:12}),"entire108 family census");
 need(seeds.size===7&&seeds.has("00000000")&&seeds.has("00000080")&&seeds.has("0000803f")&&seeds.has("000080bf"),"positive/negative/zero-sign upstream seeds");
 need(words.has("00000000")&&words.has("00000080")&&words.has("01000000")&&words.has("0000807f")&&words.has("000080ff")&&words.has("3412c07f"),"literal F32 signed zeros subnormal infinity and NaN words");
 const caseRoutes=obj("case-routes.json");
 need(equal(caseRoutes.rows.map(r=>r.name),names)&&caseRoutes.runtime_branch_hits_measured===0&&caseRoutes.production_execution_performed===false&&caseRoutes.old_complete_suites_qualified===false,"all13 explicit static route scopes");
 for(const row of caseRoutes.rows)need(row.runtime_branch_hit_observed===false&&row.mapping_kind==="SOURCE_ROUTE_AND_LITERAL_INPUT_ASSOCIATION_ONLY"&&row.lowrank.every(i=>Number.isInteger(i)&&i>=0&&i<108)&&row.rankn.every(i=>rankn.cases[i]?.unary_operation===14),"valid bounded source case association "+row.name);
 const commonD=value(input.auxiliary.common_derivation,"whole common derivation"),scalar=get(input.auxiliary.scalar_common,"original scalar common");
 need(commonD.before===scalar&&commonD.after===src("common.py")&&commonD.edits.length===5,"exact whole common derivative");
 edit(scalar,commonD.edits,src("common.py"),"common five-edit");
 const installD=value(input.auxiliary.install_derivation,"whole installer derivation"),installOld=get(input.auxiliary.original_installer,"original complete installer");
 need(installD.before===installOld&&installD.after===src("reference_install.py")&&installD.edits.length===3,"exact whole original private installer derivative");
 edit(installOld,installD.edits,src("reference_install.py"),"installer three-label-edit");
 const rankD=value(input.auxiliary.rankn_derivation,"whole rank-N comparison extraction"),compareOld=get(input.auxiliary.original_rankn_compare,"original complete rank-N comparator");
 need(rankD.complete_original===compareOld&&rankD.complete_current===src("rankn_compare.py"),"complete original and derived rank-N comparator");
 const field=rankD.whole_fields_and_require_function,block=rankD.whole_numerical_AD_lifecycle_block;
 need(compareOld.slice(field.character_start,field.character_end)===field.raw&&src("rankn_compare.py").includes(field.raw),"entire unchanged14-field set and original require");
 need(compareOld.slice(block.character_start,block.character_end)===block.original&&src("rankn_compare.py").includes(block.current)&&block.edits.length===1,"complete original numeric AD lifecycle block");
 edit(block.original,block.edits,block.current,"rank-N only evidence path");
 need(rankD.numeric_predicates_removed===0&&rankD.tolerances_added===0&&rankD.old3348_input_source_unchanged===true,"no historical predicates or tolerances changed");
 const workflow=get(input.auxiliary.workflow_before,"Root corrected original workflow"),afterWF=byPath.get(WF).raw,wD=value(input.auxiliary.workflow_derivation,"whole workflow derivation");
 need(wD.before===workflow&&wD.after===afterWF&&wD.edits.length===6,"complete Root workflow and explicit six changes");
 edit(workflow,wD.edits,afterWF,"workflow exact");
 function steps(raw,name){const begin=raw.indexOf("  "+name+":\n"),end=raw.indexOf("\n  native:\n",begin+1);return raw.slice(begin,end<0?raw.length:end).split("\n").filter(l=>/^      -(?:$| name:)/.test(l)).length;}
 need(steps(workflow,"source_controls")===4&&steps(workflow,"native")===18&&steps(afterWF,"source_controls")===5&&steps(afterWF,"native")===20,"actual YAML step counts4+18 to5+20");
 need(afterWF.includes('    if: "false"\n')&&afterWF.includes("timeout-minutes: 360")&&afterWF.includes("timeout-minutes: 60"),"original disabled native and original job deadlines");
 need(afterWF.split(pin("contract.json").sha256).length-1===2,"both new commands bind exact new contract");
 need(afterWF.indexOf('id: "remaining13"')>afterWF.indexOf('id: "application"')&&afterWF.indexOf('id: "remaining13"')<afterWF.indexOf('id: "custody"'),"new bounded native attempt preserves old48 then custody order");
 includes(afterWF,["hia-main3908-exp-source-controls/remaining13","actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02","include-hidden-files: true",'if: "always() && steps.remaining13.outcome != \'skipped\'"'],"whole new failure evidence upload");
 const before=reconstruct(input.auxiliary.beforeimages_storage,"complete exact parent tree evidence").value;
 need(before.parent_commit===input.parent_commit&&before.root_tree==="eaf7398e5733db963a383acd59970d531d4f16cb"&&before.new_namespace_absent_from_complete_tests_tree===true,"actual current parent and absent namespace");
 need(before.complete_namespace404.status==="fulfilled"&&before.complete_namespace404.value.response.isError===true&&before.complete_namespace404.value.response.structuredContent.error_code==="NOT_FOUND","complete explicit new-namespace404 preserved");
 const trees=new Map([["",JSON.parse(before.complete_root_response.structuredContent.content)]]);
 for(const q of before.complete_subtree_responses){const doc=JSON.parse(q.response.structuredContent.content);need(!q.response.isError&&doc.sha===q.sha&&doc.truncated===false,"complete nonrecursive source tree "+q.path);trees.set(q.path,doc);}
 need(!trees.get("tests").tree.some(r=>r.path==="main3908_exp_callers13_v1"),"all60 new production paths absent under exact parent tree");
 const expectedOriginals=[...input.originals,input.auxiliary.application_contract,input.auxiliary.native_contract,input.auxiliary.workflow_before];
 for(const p of expectedOriginals){const seg=p.path.split("/"),leaf=seg.pop(),node=trees.get(seg.join("/")),row=node?.tree.find(r=>r.path===leaf);need(row?.type==="blob"&&row.sha===p.blob_sha&&row.size===p.bytes,"actual current tree complete before pin "+p.path);}
 const common=src("common.py"),reference=src("reference.py"),observer=src("native.py"),runner=src("run.py"),reader=src("read.py"),checker=src("check_source.py");
 includes(common,["active=False,reference=False","and config[\"native_image\"] is None","A.admit(env[\"producer\"],gate,base,upstream,context,env[\"app_config\"])","actual_ELF_relocation_rows_bound_per_cold\"]==32729","strict_global_relocation_limit\"]==32768","app_config[\"execution_enabled\"] is True and native[\"native_execution_enabled\"] is True"],"actual current admission interface");
 includes(reference,["custody.begin(ROOT,out,__file__,False)","len(provenance[\"checks\"])==11","original[\"ROWS\"]==[]","custody.capture(ROOT,out,__file__,torch,provenance,False,context)","torch.backends.cpu.get_cpu_capability()==\"AVX2\"","row=rankn.execute(torch,spec)","value.backward(seed)","custody.finish_reference(context)"],"actual private reference interface");
 includes(observer,["activation.compare(actual,expected,label,self.activation_numerical)","forward.Observer.values(self,label,actual,expected,","self.check(label+\" all original Half word bytes\",actual,expected)","n.one(29,result,seed)","n.one(11,root)","n.one(41,result)","n.end(generator,rng)","live_counts(),baseline)"],"unchanged numerical and Owner predicates consumed");
 includes(reader,["custody.read(env[\"producer\"],directory,execution,report,inputs.bind,","actual==fact","loaded[\"base\"].Replay(image,loaded[\"wire\"],path,inputs.bind)","loaded[\"native\"].execute_case(observer,row,env[\"M\"],loaded[\"base\"].Memory)","finish=session.finish()","rankn_owner_assertions_reexecuted_by_reader=False"],"complete actual reference and saved native readback");
 includes(runner,["P.execute(argv,process_dir,timeout,cwd=cwd)","custody.supervise(P,argv,execution,300,producer,inputs.bind)","for side in (\"a\",\"b\"):","session.finish()","row[\"finish_error\"]=error_record(error)","reader.canonical(again)==reader.canonical","set(report[\"sides\"])=={\"a\",\"b\"}","out/\"evidence-inventory.json\""],"original process/full-error/paired-image completion");
 includes(checker,["sys.addaudithook(audit)","current==set(config[\"local_inputs\"])|{\"contract.json\"}","compile(data,str(HERE/name),\"exec\",dont_inherit=True,optimize=0)","env[\"M\"].command(case,token)","packet==wanted","synthetic activation changed zero sign","synthetic activation NaN class","synthetic activation infinity sign","synthetic activation finite bound","SOURCE-only explicit refusal: "],"future genuine CPython source controls");
 need(!/subprocess|Popen|ctypes|runpy/.test(src("model.py"))&&!src("model.py").includes("math.exp"),"literal model has no native or surrogate numerical implementation");
 return {schema:"heptatorch.remaining13.complete-SOURCE-review.v1",status:"PASS_COMPLETE_SOURCE_ONLY_PENDING_CPYTHON_AND_NATIVE",checks:checks.length,complete_checks:checks,complete_source_reads:reads,production_files:61,new_namespace_files:60,unchanged_rankn_files:33,unchanged_current_HIA_units:11,complete_callers:13,complete_current_bodies:23,literal_lowrank_cases:108,original_rankn_cases:16,new_sessions_per_image:124,new_sessions_both_images:248,fixture_family_population:counts,full_original_suites_preserved_as_obligations:c.old_complete_regressions_not_replaced,source_only:true,JS_SOURCE_reviewer_executed:true,CPython_executed:false,native_executed:false,Torch_executed:false,actual_branch_hits_measured:0,original_logs_read:false,actual_payload_read:false,refs_written:false,all17site_qualification:false,whole_PyTorch_rewrite_complete:false};
}

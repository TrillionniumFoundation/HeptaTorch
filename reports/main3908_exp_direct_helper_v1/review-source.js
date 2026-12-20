async function reviewExpSameImageHelperSource(inputRaw, readRaw, U, gitBlobSha) {
"use strict";
const input=JSON.parse(inputRaw),checks=[],reads=[],S={};
const yes=(v,label)=>{if(!v)throw new Error(label);checks.push(label);};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const has=(raw,list,label)=>{for(const text of list)yes(raw.includes(text),label+": "+text);};
yes(input.schema==="heptatorch.exp.unchanged-image-helper-source-input.v1"&&input.inputs.length===38,"fixed38 whole sources");
yes(input.scope.source_only&&!input.scope.native_executed&&!input.scope.image_bytes_read&&!input.scope.original_joblogs_read&&!input.scope.actual_start,"SOURCE only");
yes(new Set(input.inputs.map(r=>r.role)).size===38,"unique input roles");
for(let at=0;at<38;at+=4){
 const pins=input.inputs.slice(at,at+4),settled=await Promise.allSettled(pins.map(p=>readRaw(p)));
 for(let j=0;j<pins.length;j++){
  const p=pins[j],r=settled[j];yes(r.status==="fulfilled","whole callback "+p.role);
  yes(typeof r.value==="string"&&eq(U.identity(r.value),{bytes:p.bytes,sha256:p.sha256}),"whole byte/SHA "+p.role);
  yes(gitBlobSha(r.value,U)===p.blob_sha,"whole Git "+p.role);
  S[p.role]=r.value;reads.push({...p,entire_body:true});
 }
}
const get=role=>{yes(typeof S[role]==="string","source role "+role);return S[role];};
const C=JSON.parse(get("contract.json")),P=JSON.parse(get("plan")),F=JSON.parse(get("facts"));
const D=get("direct_image.py"),O=get("private_owner.py"),R=get("observe.py"),CP=get("check_source.py");
yes(eq(C.source,P.source)&&eq(P.source,F.source),"one current source identity");
yes(C.execution_enabled===false&&C.actual_image_identity===null&&C.actual_direct_helper_result===null&&C.overall==="HOLD","disabled actual/native");
yes(C.all17site_qualification===false&&C.direct_helper_counts_as_production_entry===false&&C.production_exp_site_reachable===false,"scope remains separate");
for(const [name,pin] of Object.entries(C.local_inputs))yes(eq(U.identity(get(name)),pin),"local pin "+name);
yes(eq(C.source_plan,U.identity(get("plan"))),"complete plan binding");
for(const [key,role] of [["application_contract","application_contract.json"],["application_admission","application_build_admission.py"],["application_common","application_common.py"],["public_wire","application_original16/public_wire.py"],["native_contract","native_contract"]])
 yes(eq(C[key],U.identity(get(role))),"dependency pin "+key);
const all=F.core.concat(...F.support.map(s=>s.definitions));
yes(F.core.length===3908&&all.length===3936&&all.reduce((n,r)=>n+r.call_sites,0)===43561,"entire function and call census");
const incoming=[],sites=[];
for(const r of all)for(const [n,count] of r.calls){
 if(n===C.helper)incoming.push({caller:r.name,multiplicity:count});
 if(n==="expf")sites.push({caller:r.name,sites:count});
}
yes(eq(incoming,[{caller:"native_softmin_protocol_mode",multiplicity:1}]),"only one complete production incoming edge");
yes(sites.length===16&&sites.reduce((n,r)=>n+r.sites,0)===17,"complete16caller17site census");
yes(P.global_exports===3919&&P.total_native_defined_functions===3936&&P.complete_function_count===3908&&P.complete_import_declarations_checked===6085&&P.unit_roster.length===64&&P.total_call_sites===43561&&P.predicted_external_call_sites===32729,"complete plan populations");
const providers={};
for(const u of P.unit_roster)for(const n of u.exports){yes(!Object.hasOwn(providers,n),"unique global "+n);providers[n]=u.name;}
yes(Object.keys(providers).length===3919&&providers[C.helper]==="main_callforward_3908_v1_32","actual declared object export");
const facts=Object.fromEntries(F.core.map(r=>[r.name,r])),bodies={},bindings=[],unitNames=[];
function parseUnit(raw){
 const first=/^hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z_][A-Za-z_0-9]*\nexports\(([^\n]*)\)\n/.exec(raw);
 yes(!!first,"scoped whole unit envelope");let at=first[0].length;
 const defs={},imports={},sigs={},exports=first[1].split(",");
 while(at<raw.length){
  const m=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\([A-Za-z_][A-Za-z_0-9]*\))\n/.exec(raw.slice(at));
  yes(!!m,"scoped header at "+at);const n=m[1],abi=[m[2]?m[2].split(",").map(x=>x.split(":")[1]):[],m[3]?m[3].split(","):[],m[4]?m[4].split(",").sort():[]];
  yes(!Object.hasOwn(sigs,n),"one typed declaration "+n);sigs[n]=abi;
  if(m[5]==="external()"){imports[n]=abi;at+=m[0].length;continue;}
  const end=raw.indexOf("\nend\n",at+m[0].length);yes(end>=0,"definition EOF "+n);defs[n]=raw.slice(at,end+5);at=end+5;
 }
 yes(at===raw.length&&exports.every(n=>Object.hasOwn(defs,n)),"unit full EOF and exports");return{defs,imports,sigs,exports};
}
const prefix="tools/current_runtime/main3908_exp_source_v1/units/";
for(const pin of input.inputs.filter(r=>r.path.startsWith(prefix))){
 const name=pin.path.slice(prefix.length,-6),raw=get(pin.role),u=P.unit_roster.find(r=>r.name===name),p=parseUnit(raw);
 yes(!!u&&eq(u.source,U.identity(raw)),"whole selected unit "+name);unitNames.push(name);
 yes(eq(p.exports,u.exports)&&Object.keys(p.defs).length===u.functions&&Object.keys(p.sigs).length===u.signatures,"full selected interface "+name);
 const f=name==="owners"?Object.fromEntries(F.support.find(s=>s.name===name).definitions.map(r=>[r.name,r])):facts;
 for(const [n,body] of Object.entries(p.defs)){
  const r=f[n];yes(!!r&&eq(U.identity(body),r.body)&&eq(p.sigs[n],r.ABI),"whole definition/ABI "+n);
  const calls={};for(const m of body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g))calls[m[1]]=(calls[m[1]]??0)+1;
  const rows=Object.entries(calls).sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0);
  yes(eq(rows,r.calls)&&rows.reduce((n,r)=>n+r[1],0)===(body.match(/ = call\(/g)||[]).length,"all direct call occurrences "+n);
  bodies[n]=body;bindings.push({unit:name,name:n,body:r.body,ABI:r.ABI,calls:r.calls});
 }
}
yes(unitNames.length===8,"eight whole selected unit images");

const helper=bodies[C.helper],mode=bodies.native_softmin_protocol_mode;
has(helper,['v18:u64 = const() {"value":21}',"branch v93 b11(v80,v81,v82,v86,v89) exact_scalar_log(v80,v81,v82,v86,v89)",
 'exact_ldiff:u64 = call(exact_lword,exact_lword) {"function":"subf"}',
 'exact_lexp:u64 = call(exact_ldiff) {"function":"expf"}','v116:u64 = call(v112) {"function":"logf"}',
 'v117:u64 = call(v115,v116) {"function":"subf"}'],"exact scalar helper source");
has(mode,['softmax_operation:u64 = const() {"value":20}',
 'result:u64 = call(ss,softmax_operation,negative_s,dimension_s) {"function":"native_softmin_protocol_nograd_softmax"}'],"sole production constant20");
yes((helper.match(/"function":"expf"/g)||[]).length===1,"exactly one helper expf occurrence");
const required=["step","close","public_node","getw","publish_tensor","finish_command","state_header",C.helper];
for(const n of required)yes(!!bodies[n]&&providers[n]!==undefined,"whole direct-call source "+n);
has(bodies.step,['branch empty0 empty_owner','"function":"tensor_step"'],"actual original Owner dispatch");
has(bodies.step_impl,['slots5:u64 = const() {"value":64}','pool5:u64 = const() {"value":131072}',
 '"function":"make_trial"','_ = owner.drop(original9)'],"actual original allocation/ownership");
has(bodies.close,["_ = owner.drop(state)","ret()"],"actual original close");
has(bodies.finish_command,['"function":"graph_collect_since"','{"value":200}','{"value":2}'],"original lifetime completion");
has(O,['class Session(wire.Session)','self.owner = (0,0)','self.owner=None  # transferred exactly once','self.mapped.call("step"',
 'self.borrowed("public_node",[token])','self.borrowed("getw",[8])','self.borrowed(direct.HELPER,[operation,internal,dimension])',
 'self.borrowed("publish_tensor",[output])','self.borrowed("finish_command",[before])','self.mapped.call("close",[owner])==()',
 'self.mapped.owners-=1','self.dead=True'],"private direct Owner path");
yes(!O.includes("def create(")&&!O.includes("def tensor(")&&!O.includes("subprocess."),"whole original wire-body methods inherited");
has(O,["0x00000000,0x80000000,0x00000001,0x80000001,0x00800000,0x80800000",
 "0x3f000000,0xbf000000,0x3f800000,0xbf800000,0x40800000,0xc0800000","0x7f7fffff,0xff7fffff",
 "for w in words for d in (0,(1<<64)-1) for op in (21,20)","expected=0 if operation==21 else 0x3f800000",
 "before==after","direct_word==expected",'"all_17_sites_qualified":False','"overall_qualification":"HOLD"'],"bounded scalar unit tests");
yes(C.case_count===56&&C.op21_expected_exp_callsite_cases===28&&C.op20_controls===28,"fixed56 population");
function pyFunction(raw,name){
 const re=new RegExp("^def "+name+"\\([^\\n]*\\)[^\\n]*:\\n","m"),m=re.exec(raw);yes(!!m,"whole named source function "+name);
 const tail=raw.slice(m.index),next=tail.slice(m[0].length).search(/^def /m);return next<0?tail:tail.slice(0,m[0].length+next);
}
const linker=get("tools/current_runtime/entropy_linker/source/linker-authoring.txt"),headers=pyFunction(linker,"headers");
const writes=[],template=new Uint8Array(4096);
for(const m of headers.matchAll(/^\s+write\(o,(\d+),(\d+),(\d+)\)$/gm)){
 const at=Number(m[1]),width=Number(m[3]);let v=BigInt(m[2]);
 yes(at+width<=4096&&width>=1&&width<=8,"exact original prefix write "+at);
 for(let i=0;i<width;i++){template[at+i]=Number(v&255n);v>>=8n;}writes.push([at,m[2],width]);
}
yes(writes.length===186,"all186 original constant writes");
const holes=[[96,8],[104,8],[875,4],[1357,4],[372,8]];
for(const [at,n] of holes)template.fill(0,at,at+n);
has(headers,["put(o,96,get(w,64))","put(o,104,get(w,64))","write(o,875,get(w,88)-879,4)","write(o,1357,get(w,96)-1361,4)","put(o,372,get(w,104)+4096)"],"all original dynamic prefix holes");
const hex=Array.from(template,v=>v.toString(16).padStart(2,"0")).join("")+"\n";
yes(hex===get("startup-prefix.hex")&&eq(U.identity(template),C.startup_prefix_template),"entire original4096 prefix and all unsafe integer constants");
const gen=get("tools/generate_hia_selfhost.py"),multi=get("tools/hia_selfhost_multi_results.py");
const start=pyFunction(gen,"function_start"),copyArg=pyFunction(gen,"copy_argument"),ret=pyFunction(multi,"return_results");
has(start,["mem(o, w, 137, 6, 5, 18446744073709551608)","mem(o, w, 139, 0, 7, i * 16)","mem(o, w, 139, 0, 7, i * 16 + 8)"],"original private RDI args/RSI result pointer/16B descriptors");
has(ret,["mem(o, w, 139, 2, 5, 18446744073709551608)","mem(o, w, 137, 0, 2, count * 16)","mem(o, w, 137, 0, 2, count * 16 + 8)","emit(o, w, 201)","emit(o, w, 195)"],"original multi-result slots and balanced return");
const additions=get("tools/owned_modules/module_compiler_additions.txt"),originalInterface=pyFunction(additions,"module_interface");
has(originalInterface,["while i < 16:","while i < 3:","emit8(o, w, get(w, fb + 176))","emit8(o, w, get(w, fb + 32))"],"complete original interface layout");
has(get("tools/stack_budget/adapt.py"),["ordinary_codegen_and_all_owner_checks_unchanged","module_interface(o, w, fb, 1, i)","while i < 7:"],"original ABI3 stack metadata change");

has(D,["signature_text(parsed[\"signatures\"][name])",'signature_text(parsed["signatures"][exported_name])',"signature_text(sig)",
 'machine["records"][want[24]]','list(values) == want','record["imported"] is bool(imported)',
 "S.inspect(source, raw)","E.audit_object(raw, parsed, expected)","E.readback(directory, contract, plan",
 'image[start:start+len(code)] == code',"relocations == 32729 < 32768","image[:PAGE] == prefix",
 "same opened admitted image","2|0x100000","pointer != BASE","no alternate mapping",
 "self._anonymous(STACK+2*PAGE,0)","self.libc.mprotect(self.stack+PAGE,STACK,1|2)",
 "self.libc.mprotect(self.bridge,PAGE,1|4)",'"native_executed_here":False','"overall_qualification":"HOLD"'],
 "complete immutable source/object/image/ABI gate");
has(D,["NOT_ENTERED_START_JOURNAL_FAILED","UNKNOWN_NATIVE_CALL_OUTCOME",'record.update(status="RETURNED"',
 'record["journal_error"]',"self.blocked = True","self.owners==0","Secondary mapping cleanup failure"],"truthful failures/no retry");
has(R,['config["execution_enabled"] is True and args.execute_unchanged_image_private_helper',
 "out.mkdir(parents=True,exist_ok=False)",'save_new(out/"attempt-start.json",report)',
 'A.admit(producer,paths["gate_root"]',"mapped=direct.MappedImage","owner.finite_cases(Session,direct,mapped",
 '"overall_qualification":"HOLD"','save_new(out/"complete-attempt.json",report)',
 "resource.setrlimit(resource.RLIMIT_CPU,(120,120))"],"separate disabled actual entry");
yes(R.indexOf('save_new(out/"attempt-start.json",report)')<R.indexOf("mapped=direct.MappedImage"),"durable attempt START before mapping");
yes(D.indexOf("self.save_call(record)")<D.indexOf("self.invoke(self.image"),"durable per-call START before invocation");
has(CP,["original parser returns bytes","direct.typed_interfaces(raw,one,detail,machine)","for index in range(40):",
 "start-failure","invoke-failure","return-failure","MappedImage.__new__","target.invoke=invoke",'"native_or_HIA_executed":False'],
 "future real CPython bytes-boundary and clearly NON_NATIVE fake controls");
const expectedBridge=[
 ["push rbp","55"],["push rbx","53"],["push r12","4154"],["push r13","4155"],["push r14","4156"],["push r15","4157"],
 ["mov r11,rsp","4989e3"],["mov rax,rdi","4889f8"],["mov rdi,rsi","4889f7"],["mov rsi,rdx","4889d6"],
 ["mov rsp,rcx","4889cc"],["push r11","4153"],["sub rsp,8","4883ec08"],["cld","fc"],["call rax","ffd0"],
 ["cld","fc"],["add rsp,8","4883c408"],["mov rsp,[rsp]","488b2424"],["pop r15","415f"],["pop r14","415e"],
 ["pop r13","415d"],["pop r12","415c"],["pop rbx","5b"],["pop rbp","5d"],["ret","c3"]];
const bridge=Array.from(D.slice(D.indexOf("BRIDGE = ("),D.indexOf("BRIDGE_BYTES = ")).matchAll(/\("([^"]+)","([0-9a-f]+)"\)/g),m=>[m[1],m[2]]);
yes(eq(bridge,expectedBridge),"complete bridge25 instruction/opcode table");
const bridgeModels=[];
for(const seed of [0n,0xfedcba9876543210n]){
 const names=["rbp","rbx","r12","r13","r14","r15"],r={rsp:0x7fffffffe008n,rdi:0x401000n,rsi:0x700000n,rdx:0x710000n,rcx:0x900000n};
 names.forEach((name,i)=>r[name]=BigInt.asUintN(64,seed+BigInt(i+1)*0x1111111111111111n));
 const original={...r},mem=new Map(),events=[];let df=true;
 for(const [ins] of bridge){
  const [op,text]=ins.split(" "),a=(text||"").split(",");
  if(op==="push"){r.rsp-=8n;mem.set(r.rsp,r[a[0]]);}
  else if(op==="pop"){r[a[0]]=mem.get(r.rsp);r.rsp+=8n;}
  else if(op==="mov")r[a[0]]=a[1]==="[rsp]"?mem.get(r.rsp):r[a[1]];
  else if(op==="sub")r.rsp-=BigInt(a[1]);
  else if(op==="add")r.rsp+=BigInt(a[1]);
  else if(op==="cld")df=false;
  else if(op==="call"){
   yes(r.rax===original.rdi&&r.rdi===original.rsi&&r.rsi===original.rdx,"NON_NATIVE symbolic private ABI arguments/results");
   yes(r.rsp%16n===0n&&!df,"NON_NATIVE aligned private call and clear direction flag");
   events.push({entry:r.rax.toString(),args:r.rdi.toString(),results:r.rsi.toString(),rsp:r.rsp.toString()});
   for(const n of ["rax","rcx","rdx","rdi","rsi","r8","r9","r10","r11",...names])r[n]=0xdeadbeefn;
   df=true;
  }else if(op==="ret")yes(r.rsp===original.rsp&&names.every(n=>r[n]===original[n])&&!df,"NON_NATIVE all six callee-saved registers and old RSP restored");
  else throw new Error("unsupported bridge model instruction");
 }
 const strings=x=>Object.fromEntries(Object.entries(x).map(([k,v])=>[k,v.toString()]));
 bridgeModels.push({seed:seed.toString(),complete_before:strings(original),complete_after:strings(r),events,native_executed:false});
}
const old=get("frozen_before_direct_image.py"),oldContract=JSON.parse(get("frozen_before_contract.json"));
yes(old.includes('args, results, effects = parsed["signatures"][name]')&&D.includes('args, results, effects = signature_text(parsed["signatures"][name])'),"frozen bytes/string SOURCE mistake retained");
yes(oldContract.local_inputs["direct_image.py"].bytes===22115&&C.local_inputs["direct_image.py"].bytes===23244,"frozen original and corrected body pins");
const selected={};for(const n of required.concat(["native_softmin_protocol_mode","make_trial","step_impl","tensor_step"]))selected[n]=bodies[n];
return {
 schema:"heptatorch.exp.unchanged-image-helper-source-review.v1",status:"PASS_BOUNDED_SOURCE_AND_NON_NATIVE_SYMBOLIC_ABI_ONLY",
 checks:checks.length,complete_checks:checks,complete_read_roster:reads,complete_selected_unit_body_bindings:bindings,
 complete_direct_source_bodies:selected,complete17_source_callsite_census:sites,
 production_reachability:{helper:C.helper,complete_incoming:incoming,production_operation:20,exp_branch_operation:21,
  production_exp_site_reachable:false,direct_helper_is_separate:true},
 complete_original_prefix_derivation:{headers,constant_writes:writes,holes,template_identity:U.identity(template)},
 complete_original_ABI_sources:{function_start:start,copy_argument:copyArg,return_results:ret,module_interface:originalInterface},
 complete_bridge_instruction_table:bridge,complete_non_native_bridge_models:bridgeModels,current_contract:C,
 current_candidates:input.inputs.filter(r=>r.path.startsWith("tools/current_runtime/main3908_exp_direct_helper_v1/")),
 history:{frozen_before_direct:input.inputs.find(r=>r.role==="frozen_before_direct_image.py"),frozen_before_contract:input.inputs.find(r=>r.role==="frozen_before_contract.json"),
  runtime_replacement:input.runtime_replacement,unexecuted_draft_interface_mismatch_retained:true},
 qualifications:{CPython_source_controls_executed:false,real_ELF_read:false,image_read:false,image_mapped:false,
  native_or_HIA_executed:false,Torch_executed:false,production_entry_coverage:false,private_helper56_actual:false,all17site_actual:false,overall:"HOLD"},
 remaining:["actual CPython source controls","published exact actual Exp SOURCE qualification","fresh current two-image ELF/stack admission",
 "separate explicit direct-helper authorization and actual56","other production caller regressions; direct helper is not a production entry hit"]
};
}

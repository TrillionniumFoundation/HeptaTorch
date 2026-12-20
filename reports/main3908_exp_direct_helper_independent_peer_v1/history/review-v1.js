async function reviewExpDirectHelperIndependentPeer(inputRaw, readRaw, U, gitBlobSha) {
"use strict";
const I=JSON.parse(inputRaw),checks=[],reads=[],S=new Map(),scope={SOURCE_only:true,CPython_executed:false,native_executed:false,image_read:false,image_mapped:false,original_log_read:false,archive_decoded:false,actual_START_created:false,refs_written:false};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function yes(v,label){if(!v)throw Error(label);checks.push(label);}
function checkPin(raw,p){yes(typeof raw==="string","whole text "+p.blob_sha);yes(eq(U.identity(raw),{bytes:p.bytes,sha256:p.sha256}),"complete byte/SHA "+p.blob_sha);yes(gitBlobSha(raw)===p.blob_sha,"complete Git "+p.blob_sha);}
yes(I.schema==="heptatorch.exp.direct-helper.independent-peer-input.v1","fixed independent input schema");
yes(eq(I.scope,scope),"SOURCE-only permitted scope");
const declarations=I.source_pins.concat(I.publication_pins,[I.author_ready,I.author_roster,I.author_source_input,I.ledger,I.author_expected,I.author_replay]);
const allowed=new Map();
for(const p of declarations){const k=(p.repository||I.repository)+":"+p.blob_sha;if(allowed.has(k)){const q=allowed.get(k);yes(p.bytes===q.bytes&&p.sha256===q.sha256,"all repeated whole pins agree "+p.blob_sha);}else allowed.set(k,p);}
for(const [key,p] of allowed){const raw=await readRaw(p);checkPin(raw,p);S.set(key,raw);reads.push({repository:p.repository||I.repository,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256,entire_body:true});}
const raw=p=>S.get((p.repository||I.repository)+":"+p.blob_sha),roles=Object.fromEntries(I.source_pins.map(p=>[p.role,raw(p)]));
const D=roles["direct_image.py"],O=roles["private_owner.py"],R=roles["observe.py"],CP=roles["check_source.py"],
 C=JSON.parse(roles["contract.json"]),N=JSON.parse(roles.native_contract),A=JSON.parse(roles["application_contract.json"]),
 P=JSON.parse(roles.plan),F=JSON.parse(roles.facts),ready=JSON.parse(raw(I.author_ready)),roster=JSON.parse(raw(I.author_roster)),
 ledger=JSON.parse(raw(I.ledger)),author=JSON.parse(raw(I.author_expected)),replay=JSON.parse(raw(I.author_replay));
yes(eq(JSON.parse(raw(I.author_source_input)).inputs,I.source_pins),"complete author fixed38 roster exact");
yes(I.source_pins.length===38&&roster.files.length===21&&eq(roster.files,I.publication_pins),"entire final publication roster");
yes(eq(author.complete_read_roster,I.source_pins.map(p=>({...p,entire_body:true}))),"author result whole38 source joins");
yes(author.checks===8350&&author.status==="PASS_BOUNDED_SOURCE_AND_NON_NATIVE_SYMBOLIC_ABI_ONLY","author actual SOURCE result");
yes(replay.entire_result_bytes_equal===true&&eq(replay.complete_source_result,author)&&replay.source_reads===38,"actual fresh complete author result");
yes(JSON.stringify(replay.complete_source_result,null,2)+"\n"===raw(I.author_expected),"author complete858271 inner text");
yes(replay.native_executed===false&&replay.CPython_executed===false&&replay.actual_image_read===false&&replay.actual_log_read===false&&replay.execution_started===false,"author replay zero actual");
const ns="tools/current_runtime/main3908_exp_direct_helper_v1/";
yes(ready.current_production.length===7&&ready.current_production.every(p=>p.path.startsWith(ns)),"all seven new files stay in separate namespace");
yes(!roster.files.some(p=>p.path.startsWith(N.namespace+"/")||p.path.startsWith(A.namespace+"/")),"no overwrite of original native/application paths");
yes(Object.keys(N.local_inputs).length+1===20&&Object.keys(A.local_inputs).length+1===56,"original native20 and application56 pin populations");
yes(N.native_execution_enabled===false&&A.execution_enabled===false&&C.execution_enabled===false,"all three original/current execution gates disabled");
yes(C.actual_image_identity===null&&C.actual_direct_helper_result===null&&C.overall==="HOLD","no invented image or native result");
yes(C.production_exp_site_reachable===false&&C.direct_helper_counts_as_production_entry===false&&C.all17site_qualification===false,"private-helper-only contract");
yes(eq(C.source,N.candidate)&&eq(C.source,A.source)&&eq(C.source,P.source)&&eq(C.source,F.source),"one exact new Exp source across full contracts");
for(const [name,pin] of Object.entries(C.local_inputs))yes(eq(U.identity(roles[name]),pin),"each complete local SOURCE pin "+name);
for(const [field,role] of [["native_contract","native_contract"],["application_contract","application_contract.json"],["application_admission","application_build_admission.py"],["application_common","application_common.py"],["public_wire","application_original16/public_wire.py"],["source_plan","plan"]])yes(eq(C[field],U.identity(roles[role])),"whole external consumer pin "+field);
for(const [k,n] of Object.entries({image_bytes:16777216,objects:64,object_bytes:1048576,stack_bytes:8388608,stack_reserve_bytes:4096,stack_path_bytes:8384512}))yes(C.limits[k]===N.limits[k]&&C.limits[k]===n,"exact retained original native resource "+k);
yes(C.limits.request_bytes===1048576&&C.limits.response_bytes===1048576,"original body extent limits");
yes(ready.parent_sources.source_publication==="6305ec7f34cf8b64033b88d962d6fc36bd79fa2d"&&ready.parent_sources.native_windows_publication==="7189d27c6e615f9ea413a00eb4ab52eae4976956","actual immutable SOURCE parents, not numeric admission");
function contains(body,tokens,label){for(const t of tokens)yes(body.includes(t),label+" :: "+t);}
function before(body,a,b,label){const i=body.indexOf(a),j=body.indexOf(b);yes(i>=0&&j>i,label);}
function py(raw,name,indent=""){const escaped=indent.replace(/ /g," ");const re=new RegExp("^"+escaped+"def "+name+"\\([^\\n]*\\)[^\\n]*:\\n","m"),m=re.exec(raw);yes(!!m,"whole Python definition "+name);
 const tail=raw.slice(m.index+m[0].length),next=tail.search(new RegExp("^(?:"+escaped+"def |"+escaped+"class |"+(indent?"[^ \\n#]":"if __name__")+")","m"));
 return raw.slice(m.index,next<0?raw.length:m.index+m[0].length+next);}
const evidence={};
const admit=py(D,"admit"),mapping=py(D,"__init__","    "),call=py(D,"call","    "),close=py(D,"close","    "),typed=py(D,"typed_interfaces"),signature=py(D,"signature_text");
Object.assign(evidence,{complete_admission:admit,complete_mapping:mapping,complete_call:call,complete_close:close,complete_typed_interfaces:typed,complete_signature_normalization:signature});
contains(signature,["type(signature) is tuple and len(signature) == 3","type(group) is tuple","type(item) is bytes",'item.decode("ascii", "strict")'],"original parser bytes ABI explicitly converted");
contains(roles["tools/current_runtime/main3908_exp_source_v1/build_portable.py"],['return (tuple(p.split(b":")[1] for p in parameters), results, tuple(sorted(effects)))','imports[name] = signatures[name]'],"real parser tuple-of-bytes boundary");
contains(typed,['sections[7][4:6]','struct.unpack_from("<8Q", raw, at)','int.from_bytes(b"HIAOBJ01","little"),3,n,len(parsed["signatures"])','size == 64 + n * 256','struct.unpack_from("<32Q", raw, at + 64 + i * 256)','symbol = i + 2','names[str(symbol)]','sum(EFFECTS[v] for v in effects)','want[21+j] = TYPES[results[j]]','want[24] = order.index(name)','list(values) == want','record["name"] == name','record["symbol"] == symbol','record["imported"] is bool(imported)'],"all ABI words and real stack row");
contains(roles.native_relocations,['complete_sections=[list(row) for row in sections]','complete_symbol_names={str(key):value for key,value in names.items()}','rows.append([ordinal, at, offset, symbol, kind, addend, target])','summary == expected','return summary'],"real ELF reader JSON representation and summary API");
contains(roles["tools/stack_budget/inspect_stack.py"],["'imported':bool(imported)","'records':records","'calls_from_source':sorted(called)","frame==declared_frame==(slots+2)*16+576","assert len(results)==len(edges),'source call graph cycle'"],"real stack inspector data-only rows and full DAG");
contains(admit,['set(modules) == set(MODULES)','C.read(Path(module.__file__))[0]','binding["current_numeric_qualification"] is False','binding["fresh_linker_children"] == 8','binding["runtime_compiler_linker_children"] == 130','binding["units_per_cold"] == 64','len(binding["complete_compared_files"]) == 132','plan["total_call_sites"] == 43561','plan["predicted_external_call_sites"] == 32729','E.readback(directory, contract, plan, build, expected_audit)','B.parse_source(source, unit=True)','E.audit_object(raw, parsed, expected)','S.inspect(source, raw)','detail == old["complete_ELF_relocations"]','machine == old["complete_original_machine_frame_inspection"]','exports[target]["ABI"] == abi','image[start:start+len(code)] == code','relocations == 32729 < 32768','image[:PAGE] == prefix','C.read(image_path) == (image,image_fact)','C.read(directory/"relocation-audit.json") == (audit_raw,audit_fact)'],"entire exact unchanged source/object/image admission");
contains(admit,['image[cursor:start] == b"\\0"*(start-cursor)','align(cursor,PAGE) == len(image)','image[cursor:] == b"\\0"*(len(image)-cursor)','kind == 4 and addend == -4','-(1<<31) <= displacement < (1<<31)','path["maximum_path_bytes"] <= STACK-RESERVE','path["required_stack_bytes"] == path["maximum_path_bytes"]+RESERVE <= STACK'],'full placements/relocations/EOF/original stack');
const appAdmit=roles["application_build_admission.py"];
contains(appAdmit,['registry["failed_phases"]==[]','len(R.NORMAL)==7','old.check_receipt(row["process_receipt"],root/"processes"/phase)','E.readback(output,c,plan,builds[side],cold["complete_actual_ELF_and_stack_audits"][side])','images["a"]["identity"]==images["b"]["identity"]','len(compared)==132','sum(len(r["processes"]) for r in builds.values())==130','complete_build_reports=builds','complete_actual_ELF_and_stack_audits=audits','current_numeric_qualification=False'],"actual upstream binding API and all original phases");
contains(mapping,['authorization == {"execute_unchanged_image_private_helper":True}','sys.platform == "linux"','platform.machine() == "x86_64"','os.sysconf("SC_PAGE_SIZE") == PAGE','os.O_RDONLY|os.O_NOFOLLOW','pointer = self.libc.mmap(BASE,len(raw),1|4,2|0x100000,descriptor,0)','pointer not in (None,ctypes.c_void_p(-1).value)','if pointer != BASE:','self.libc.munmap(pointer,len(raw))','no alternate mapping','self.stack = self._anonymous(STACK+2*PAGE,0)','self.libc.mprotect(self.stack+PAGE,STACK,1|2)','self.bridge = self._anonymous(PAGE,1|2)','self.libc.mprotect(self.bridge,PAGE,1|4)','self.initialization_failure','self._release_mappings()','cleanup_failure','error.add_note('],'mapping conflict refuses and distinct guarded bridge');
yes((mapping.match(/self\.libc\.mmap\(/g)||[]).length===1,"only one fixed-image mmap no MAP_FIXED fallback");
contains(call,['not self.closed and not self.busy and not self.blocked and name in REQUIRED_ABI','words = (ctypes.c_uint64*(16*2))()','words[2*i],words[2*i+1] = value','words[2*i] = value','output = (ctypes.c_uint64*8)()','int(output[2*i]),int(output[2*i+1])','int(output[2*i])','self.calls.append(record)','NOT_ENTERED_START_JOURNAL_FAILED','UNKNOWN_NATIVE_CALL_OUTCOME','record.update(status="RETURNED",result_words=[int(x) for x in output])','self.blocked = True','record["journal_error"]','finally:\n            self.busy = False'],'call slots/complete results/failure states');
before(call,"self.calls.append(record)","self.save_call(record)","complete local START before journal");
before(call,"self.save_call(record)","self.busy = True","per-call durable START before entry");
before(call,"self.busy = True","self.invoke(","nonreentrancy active during single native call");
before(call,'record.update(status="RETURNED"','# A post-return journal failure',"known return before final persistence failure");
yes((call.match(/self\.invoke\(/g)||[]).length===1&&!call.includes("while "),"one actual invoke site with no retry loop");
contains(close,["not self.closed and not self.busy and not self.blocked and self.owners==0","self.verify_image()","self._release_mappings()","self.closed=True"],"all owners closed before unmap");
const ownerFns=["__init__","issue","borrowed","helper","finish"].map(n=>[n,py(O,n,"        ")]);
evidence.complete_Owner_methods=Object.fromEntries(ownerFns);
contains(O,['class Session(wire.Session)','self.owner = (0,0)','self.mapped.owners += 1','self.owner=None  # transferred exactly once','self.mapped.call("step"','self.owner=returned','self.dead=True','self.owner==original','self.mapped.call("close",[owner])==()','self.mapped.owners-=1'],'original Owner initialization, borrow, transfer and close');
yes(!/^        def (create|tensor|run|one)\(/m.test(O),"original factories/metadata bodies inherited no Python numeric implementation");
const helper=Object.fromEntries(ownerFns).helper;
const order=['self.borrowed("state_header",[])','self.borrowed("public_node",[token])','self.borrowed("getw",[8])','self.borrowed(direct.HELPER,[operation,internal,dimension])','self.borrowed("publish_tensor",[output])','self.borrowed("finish_command",[before])'];
for(let i=1;i<order.length;i++)before(helper,order[i-1],order[i],"exact native lifetime call order "+i);
const wire=roles["application_original16/public_wire.py"];
contains(wire,["class Session:","def create(self,description,requires=None):","row=self.issue(body,[97])[0]","def tensor(self,token):","(13,token),(96,token,0),(94,token)","self.one((98,token,0,count))","self.identities[token]==identity","math.isfinite"],"full original constructor and public metadata checks");
contains(O,["session.create(","before=session.tensor(handle)","result=session.helper(handle,operation,dimension)","actual=session.tensor(result)","after=session.tensor(handle)","before==after","actual[\"shape\"]==[]","actual[\"numel\"]==1","actual[\"dtype\"]==0","actual[\"element_size\"]==4",'actual["requires_grad"] is False','direct_word==expected',"terminal=session.finish()"],"bounded scalar input/output/lifetime checks");
const wordsBlock=O.slice(O.indexOf("    words=("),O.indexOf("    rows=[]",O.indexOf("    words=(")));
const words=Array.from(wordsBlock.matchAll(/0x([0-9a-f]{8})/g),m=>parseInt(m[1],16));
yes(words.length===14&&new Set(words).size===14&&words.every(x=>((x>>>23)&255)<255),"14 explicit finite binary32 words");
yes(words.includes(0)&&words.includes(0x80000000)&&words.includes(0x7f7fffff)&&words.includes(0xff7fffff),"both zeros and signed finite maxima");
yes(C.case_count===14*2*2&&C.op21_expected_exp_callsite_cases===28&&C.op20_controls===28,"56 private cases separate from production application56");
contains(R,['config["execution_enabled"] is True and args.execute_unchanged_image_private_helper','app_config["execution_enabled"] is True','A.admit(producer,paths["gate_root"]','direct.admit(binding,args.side,native_contract,plan','mapped=direct.MappedImage','Session=owner.session_class(wire,direct)','owner.finite_cases(Session,direct,mapped','mapped.close()','complete_native_call_records','complete_traceback=traceback.format_exc()','save_new(out/"complete-attempt.json",report)'],'future caller entire gate/failure chain');
const gateOrder=['config["execution_enabled"] is True','save_new(out/"attempt-start.json",report)','A.admit(','direct.admit(','mapped=direct.MappedImage','owner.finite_cases(','mapped.close()','status="PASS_UNCHANGED_IMAGE_PRIVATE_HELPER56_ONLY"'];
for(let i=1;i<gateOrder.length;i++)before(R,gateOrder[i-1],gateOrder[i],"future execution gate order "+i);
contains(R,['resource.setrlimit(resource.RLIMIT_CORE,(0,0))','resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20))','resource.setrlimit(resource.RLIMIT_CPU,(120,120))','resource.setrlimit(resource.RLIMIT_STACK,(8<<20,8<<20))'],'unchanged bounded helper-process resource scope');
contains(CP,['config["direct_helper_counts_as_production_entry"] is False','type(item) is bytes','direct.typed_interfaces(raw,one,detail,machine)','for index in range(40):','target=direct.MappedImage.__new__','target.save_call=save;target.invoke=invoke','"start-failure"','"invoke-failure"','"return-failure"','native_or_HIA_executed":False'],'future real-Python source controls explicit no native');
let current=ledger.complete_before;
yes(current===roles["frozen_before_direct_image.py"]&&ledger.complete_after===D,"whole frozen direct before/after retained");
const editChecks=[];
for(const e of ledger.edits){yes(eq(U.identity(current),e.before_identity),"whole edit before "+e.label);yes(current.indexOf(e.before)===e.at&&current.lastIndexOf(e.before)===e.at,"single exact edit coordinates "+e.label);current=current.slice(0,e.at)+e.after+current.slice(e.at+e.before.length);yes(eq(U.identity(current),e.after_identity),"whole edit after "+e.label);editChecks.push({label:e.label,at:e.at,before_identity:e.before_identity,after_identity:e.after_identity});}
yes(current===D&&ledger.edits.length===7,"seven exact direct edits");
let inverse=current,global=current;for(const e of [...ledger.edits].reverse()){yes(inverse.slice(e.at,e.at+e.after.length)===e.after,"coordinate inverse "+e.label);inverse=inverse.slice(0,e.at)+e.before+inverse.slice(e.at+e.after.length);yes(global.indexOf(e.after)>=0&&global.indexOf(e.after)===global.lastIndexOf(e.after),"global inverse unique "+e.label);global=global.replace(e.after,e.before);}
yes(inverse===global&&inverse===ledger.complete_before,"both entire inverses reproduce original");
yes(ledger.contract_complete_before===roles["frozen_before_contract.json"]&&ledger.contract_complete_after===roles["contract.json"],"whole contract pair bound");
yes(ledger.runtime_replacement.outcome==="UNKNOWN"&&ledger.runtime_replacement.unknown_operation_retried===false&&ledger.runtime_replacement.unfrozen_initial_draft_and_10_edit_array_recovery===false,"lost author history not fabricated");
const allFacts=F.core.concat(...F.support.map(x=>x.definitions)),incoming=[],expSites=[];
for(const f of allFacts)for(const [callee,count] of f.calls){if(callee===C.helper)incoming.push({caller:f.name,count});if(callee==="expf")expSites.push({caller:f.name,count});}
yes(eq(incoming,[{caller:"native_softmin_protocol_mode",count:1}]),"full facts sole production incoming edge");
yes(expSites.length===16&&expSites.reduce((n,x)=>n+x.count,0)===17,"full17-site census separate from helper");
const definitions={};
for(const p of I.source_pins.filter(p=>p.path.includes("/units/"))){const body=raw(p);let count=0;
 for(const m of body.matchAll(/^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n[\s\S]*?^end\n/gm)){definitions[m[1]]=m[0];count++;}
 yes(count>0,"whole fixed unit definition scan "+p.path);
}
const H=definitions[C.helper],mode=definitions.native_softmin_protocol_mode;
contains(mode,['softmax_operation:u64 = const() {"value":20}','call(ss,softmax_operation,negative_s,dimension_s) {"function":"native_softmin_protocol_nograd_softmax"}'],"production only operation20");
contains(H,['v18:u64 = const() {"value":21}','branch v93 b11(v80,v81,v82,v86,v89) exact_scalar_log','call(exact_lword,exact_lword) {"function":"subf"}','call(exact_ldiff) {"function":"expf"}','call(v112) {"function":"logf"}'],'private scalar21 precise expf zero-argument path');
for(const n of ["step","tensor_step","step_impl","make_trial","close","state_header","public_node","publish_tensor","finish_command","getw"])yes(typeof definitions[n]==="string"&&definitions[n]===author.complete_direct_source_bodies[n],"complete real HIA method independent extraction "+n);
contains(definitions.step,['branch empty0 empty_owner','{"function":"tensor_step"}'],'real original step dispatcher');
contains(definitions.make_trial,['buffer.try_new(amount)','{"function":"init_state"}'],'actual Owner initialization not Python state');
contains(definitions.close,['_ = owner.drop(state)','ret()'],'actual original owning close');
const requiredABI={step:[["readbuf","mutbuf","buffer","readbuf"],["buffer","u32"],["alloc","read","trap","write"]],close:[["buffer"],[],["alloc","trap"]],public_node:[["mutbuf","u64"],["u64"],["read","trap","write"]],getw:[["mutbuf","u64"],["u64"],["read","trap","write"]],publish_tensor:[["mutbuf","u64"],["u64"],["read","trap","write"]],finish_command:[["mutbuf","u64"],["u64"],["read","trap","write"]],state_header:[["mutbuf"],["u64"],["read","trap","write"]],native_softmin_protocol_nograd_softmax:[["mutbuf","u64","u64","u64"],["u64"],["read","trap","write"]]};
for(const [n,want] of Object.entries(requiredABI)){const m=/^fn \w+\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\)/.exec(definitions[n]);const got=[m[1]?m[1].split(",").map(x=>x.split(":")[1]):[],m[2]?m[2].split(","):[],m[3]?m[3].split(",").sort():[]];yes(eq(got,want),"complete original direct-call ABI "+n);}
const abi=author.complete_original_ABI_sources;
for(const [role,name,key] of [["tools/generate_hia_selfhost.py","function_start","function_start"],["tools/generate_hia_selfhost.py","copy_argument","copy_argument"],["tools/hia_selfhost_multi_results.py","return_results","return_results"],["tools/owned_modules/module_compiler_additions.txt","module_interface","module_interface"]])yes(py(roles[role],name)===abi[key],"whole original compiler ABI source "+name);
contains(abi.function_start,["mem(o, w, 137, 6, 5, 18446744073709551608)","mem(o, w, 139, 0, 7, i * 16)","mem(o, w, 139, 0, 7, i * 16 + 8)"],"compiler RSI output pointer RDI16-byte input slots");
contains(abi.return_results,["mem(o, w, 139, 2, 5, 18446744073709551608)","mem(o, w, 137, 0, 2, count * 16)","mem(o, w, 137, 0, 2, count * 16 + 8)","emit(o, w, 201)","emit(o, w, 195)"],"compiler complete descriptor return slots and balanced frame");
const bridgeRows=Array.from(D.slice(D.indexOf("BRIDGE = ("),D.indexOf("BRIDGE_BYTES = ")).matchAll(/\("([^"]+)","([0-9a-f]+)"\)/g),m=>[m[1],m[2]]);
const exactOpcodes=["55","53","4154","4155","4156","4157","4989e3","4889f8","4889f7","4889d6","4889cc","4153","4883ec08","fc","ffd0","fc","4883c408","488b2424","415f","415e","415d","415c","5b","5d","c3"];
yes(eq(bridgeRows.map(r=>r[1]),exactOpcodes),"independent entire bridge opcode grammar");
const decodeHex=h=>{if(!/^(?:[0-9a-f]{2})*$/.test(h))throw Error("invalid hex");return Array.from(h.matchAll(/../g),m=>parseInt(m[0],16));};
const bytecode=decodeHex(bridgeRows.map(r=>r[1]).join(""));
const instructionSet=new Map([["55",["push","rbp"]],["53",["push","rbx"]],["4154",["push","r12"]],["4155",["push","r13"]],["4156",["push","r14"]],["4157",["push","r15"]],["4989e3",["mov","r11","rsp"]],["4889f8",["mov","rax","rdi"]],["4889f7",["mov","rdi","rsi"]],["4889d6",["mov","rsi","rdx"]],["4889cc",["mov","rsp","rcx"]],["4153",["push","r11"]],["4883ec08",["sub","rsp",8n]],["fc",["cld"]],["ffd0",["call","rax"]],["4883c408",["add","rsp",8n]],["488b2424",["load","rsp","rsp"]],["415f",["pop","r15"]],["415e",["pop","r14"]],["415d",["pop","r13"]],["415c",["pop","r12"]],["5b",["pop","rbx"]],["5d",["pop","rbp"]],["c3",["ret"]]]);
function model(bytes){let at=0,decoded=[];while(at<bytes.length){let hit=null;for(const [hex,ins] of instructionSet){const b=decodeHex(hex);if(b.every((x,i)=>bytes[at+i]===x)){if(hit)throw Error("ambiguous instruction");hit={ins,n:b.length};}}if(!hit)throw Error("unknown instruction byte");decoded.push(hit.ins);at+=hit.n;}
 const regs={rsp:0x7fffffffe008n,rdi:0x401000n,rsi:0x700000n,rdx:0x710000n,rcx:0x900000n,rbp:1n,rbx:2n,r12:3n,r13:4n,r14:5n,r15:6n},initial={...regs},mem=new Map(),events=[];let df=true;
 for(const [op,a,b] of decoded){if(op==="push"){regs.rsp-=8n;mem.set(regs.rsp,regs[a]);}else if(op==="pop"){if(!mem.has(regs.rsp))throw Error("bad pop");regs[a]=mem.get(regs.rsp);regs.rsp+=8n;}else if(op==="mov")regs[a]=regs[b];else if(op==="load"){if(!mem.has(regs[b]))throw Error("bad load");regs[a]=mem.get(regs[b]);}else if(op==="sub")regs[a]-=b;else if(op==="add")regs[a]+=b;else if(op==="cld")df=false;
 else if(op==="call"){if(regs[a]!==initial.rdi||regs.rdi!==initial.rsi||regs.rsi!==initial.rdx||regs.rsp%16n!==0n||df)throw Error("private ABI or alignment failure");events.push({target:regs[a].toString(),argument_slots:regs.rdi.toString(),result_slots:regs.rsi.toString(),call_rsp:regs.rsp.toString()});for(const k of Object.keys(regs))if(k!=="rsp")regs[k]=0xbadbadbadn;df=true;}
 else if(op==="ret"){if(regs.rsp!==initial.rsp||["rbp","rbx","r12","r13","r14","r15"].some(k=>regs[k]!==initial[k])||df)throw Error("restore failure");}}
 if(events.length!==1)throw Error("not exactly one private call");
 return {SOURCE_symbolic_only:true,native_executed:false,decoded_instruction_count:decoded.length,events,final_old_rsp:regs.rsp.toString(),six_callee_saved_restored:true};
}
const bridgeModel=model(bytecode);yes(bridgeModel.decoded_instruction_count===25,"byte-decoded symbolic bridge no execution");
const controls=[];
function refuses(action,label){let failed=false,error=null;try{action();}catch(e){failed=true;error=String(e.message);}yes(failed,"NON_NATIVE rejection "+label);controls.push({label,kind:"SOURCE_DATA_OR_SYMBOLIC_ONLY",rejected:true,error});}
for(let i=0,at=0;i<exactOpcodes.length;i++){const b=[...bytecode];b[at]^=255;refuses(()=>model(b),"unrecognized bridge byte at instruction "+i);at+=exactOpcodes[i].length/2;}
for(const state of [
 {pointer:null,expected:4194304,reason:"failed mmap"},
 {pointer:-1,expected:4194304,reason:"MAP_FAILED"},
 {pointer:8388608,expected:4194304,reason:"wrong address"},
])refuses(()=>{if(state.pointer===null||state.pointer===-1||state.pointer!==state.expected)throw Error(state.reason);},"explicit SOURCE predicate "+state.reason);
yes(ledger.CPython_executed===false&&ledger.native_executed===false,"history does not transfer runtime qualification");
return {schema:"heptatorch.exp.direct-helper.independent-peer-result.v1",status:"PASS_INDEPENDENT_SOURCE_ONLY_NO_CONFIRMED_BLOCKER",
 check_count:checks.length,complete_checks:checks,complete_read_roster:reads,
 candidate_ready:I.author_ready,candidate_roster:I.author_roster,
 complete_seven_edit_reconstruction:editChecks,complete_before_and_after_bound:true,both_whole_inverses_equal:true,
 complete_native20_contract:U.identity(roles.native_contract),complete_application56_contract:U.identity(roles["application_contract.json"]),
 exact_private_ABIs:requiredABI,complete_function_evidence:evidence,
 original_public_wire_source:U.identity(wire),case_words:words,
 production_reachability:{sole_incoming:incoming,production_operation:20,private_branch_operation:21,private_test_does_not_cover_production_entry:true,scalar_expf_argument_from_x_minus_x_only:true},
 all_source_exp_callers:expSites,complete_symbolic_bridge:bridgeModel,complete_non_native_controls:controls,
 author_replay:{checks:8350,expected:I.author_expected,actual_full_replay:I.author_replay,entire_inner_result_bytes_equal:true},
 limitations:["No CPython execution; future written Python controls were source-reviewed only.","No real ELF/image mapping or native calls; MAP_FIXED_NOREPLACE remains a runtime gate.","Only 28 private op21 scalar cases plus28 op20 controls are planned; scalar expf argument is zero.","The full original native20/application56 contracts are unchanged; their live reports must still pass.","Per-call journal and original outer supervisor are required for hardware termination; this source review cannot guarantee durable I/O success."],
 scope,production_entry_coverage:false,private_helper56_actual:false,all17site_qualification:false,overall:"HOLD"};
}
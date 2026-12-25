
function parseCompleteHIA(raw,unit=false,limits=true) {
 const need=(x,m)=>{if(!x)throw Error(m);},NAME="[A-Za-z_][A-Za-z_0-9]*";
 need(typeof raw==="string","complete HIA text");
 const first=/^hia-asm.v1 hepta.hia.program.v8 [A-Za-z_][A-Za-z_0-9]*\n/.exec(raw);need(first,"source header");
 let cursor=first[0].length,exports=[];
 if(raw.startsWith("exports(",cursor)){const end=raw.indexOf(")\n",cursor);need(end>=0,"exports end");exports=raw.slice(cursor+8,end).split(",");need(new Set(exports).size===exports.length&&exports.every(x=>new RegExp("^"+NAME+"$").test(x)),"exports");cursor=end+2;}
 need(Boolean(exports.length)===unit,"exports domain");
 const definitions={},imports={},signatures={},calls={},callSites={},order=[],offsets={};
 const HEADER=new RegExp("fn ("+NAME+")\\(([^\\n]*)\\) -> \\(([^\\n]*)\\) effects\\(([^\\n]*)\\) (external\\(\\)|entry\\("+NAME+"\\))\\n","y");
 while(cursor<raw.length){HEADER.lastIndex=cursor;const m=HEADER.exec(raw);need(m,"top-level at "+cursor);
 const name=m[1];need(!Object.hasOwn(signatures,name),"duplicate "+name);
 const params=m[2]?m[2].split(","):[],results=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(","):[];
 need(params.every(x=>new RegExp("^"+NAME+":"+NAME+"$").test(x)),"params");need(params.length<=16&&results.length<=3&&new Set(effects).size===effects.length,"signature limits");
 signatures[name]=[params.map(x=>x.split(":")[1]),results,effects.slice().sort()];
 if(m[5]==="external()"){imports[name]=signatures[name];cursor=HEADER.lastIndex;continue;}
 const end=raw.indexOf("\nend\n",HEADER.lastIndex);need(end>=0,"function end "+name);
 const body=raw.slice(cursor,end+5),blocks=[...body.matchAll(/^block [A-Za-z_][A-Za-z_0-9]*\(([^\n]*)\)$/gm)];
 need(blocks.length>0&&blocks.length<=256,"block count "+name);need(blocks.every(x=>!x[1]||x[1].split(",").length<=16),"block parameters");
 const sites=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(x=>x[1]);
 need(sites.length===body.split(" = call(").length-1,"call grammar "+name);
 definitions[name]=body;offsets[name]=cursor;calls[name]=Array.from(new Set(sites));callSites[name]=sites;order.push(name);cursor=end+5;
 }
 need(order.length>0,"empty definitions");need(exports.every(n=>Object.hasOwn(definitions,n)),"export not defined");
 need(unit||Object.keys(imports).length===0,"aggregate import");
 const stats={functions:order.length,signatures:Object.keys(signatures).length,imports:Object.keys(imports).length,blocks:(raw.match(/^block /gm)||[]).length,instructions:raw.split(" = ").length-1,source_bytes:raw.length};
 if(unit&&limits)need(stats.source_bytes<=1048576&&stats.signatures<=256&&stats.blocks<=2560&&stats.instructions<=8192,"unit cap");
 if(unit)for(const name of order)need(calls[name].every(t=>Object.hasOwn(signatures,t)),"undeclared call "+name);
 return {header:first[0],exports,definitions,imports,signatures,calls,callSites,order,offsets,stats};
}
async function runMainF32RecoveryReview(IO,H) {
 const INPUT={"path":"continuation/main_f32_actual_source_recovery_v1/input.json","blob_sha":"dc8dcb143068c3688eade7037568f35dedf69310","bytes":78035,"sha256":"c724f503218b7e90a1ee672c79f4269dd16fa3b51a70efd1f9d63182d7c576c2"}, PROGRAM={"path":"continuation/main_f32_actual_source_recovery_v1/recover_source.py","blob_sha":"9586e813dbbbb8dab01b81f3dc2d668d5bc58ad5","bytes":20724,"sha256":"a7be091ea7151b5ea99ebecacb4b7ee47bab22aa481862747885a2075a3e4eef"};
 const checks=[],reads=new Map();
 const require=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);};
 const id3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const eq=(a,b)=>{if(a===b)return true;if(typeof a!==typeof b||a===null||b===null)return false;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>eq(x,b[i]));if(typeof a==="object"){const ka=Object.keys(a).sort(),kb=Object.keys(b).sort();return eq(ka,kb)&&ka.every(k=>eq(a[k],b[k]));}return false;};
 function exactJSON(raw) {
   let out="",i=0,unsafe=0;
   while(i<raw.length){if(raw[i]==='"'){let j=i+1;for(;j<raw.length;j++){if(raw[j]==="\\"){j++;continue;}if(raw[j]==='"'){j++;break;}}out+=raw.slice(i,j);i=j;continue;}
     if(raw[i]==="-"||raw[i]>="0"&&raw[i]<="9"){const m=/^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/.exec(raw.slice(i));if(!m)throw Error("JSON number");const t=m[0];if(!/[.eE]/.test(t)&&!Number.isSafeInteger(Number(t))){out+=JSON.stringify({exact_integer_lexeme:t});unsafe++;}else out+=t;i+=t.length;continue;}out+=raw[i++];}
   return {value:JSON.parse(out),unsafe_integer_lexemes:unsafe};
 }
 async function read(pin){const raw=await IO.read(pin);require(eq(H.identity(raw),id3(pin)),"whole3ID:"+pin.path);reads.set(pin.path+"\0"+pin.blob_sha,pin);return raw;}
 const inputRaw=await read(INPUT),I=JSON.parse(inputRaw),programRaw=await read(PROGRAM);
 require(eq(I.program,PROGRAM),"fixed executing reader");
 require(I.schema==="heptatorch.main-f32-actual-source-recovery.input.v1","input schema");
 require(I.counts.logical_files===96&&I.counts.logical_bytes===31675941&&I.counts.physical_parts===149&&I.counts.part_uses===157,"all exact recovery populations");
 require(programRaw.includes("B.check_sources(manifest, source_root, read_source)")&&programRaw.includes("exec(compile(builder_raw, str(builder_path), \"exec\"), B.__dict__)"),"actual original whole builder invoked");
 require(programRaw.includes("sys.version_info[:2] == (3, 12)")&&programRaw.includes("sys.flags.isolated == 1 and sys.flags.no_site == 1")&&programRaw.includes("sys.dont_write_bytecode"),"real isolated no-site Python guard remains");
 require(programRaw.includes('raw == encode(value) and same(decode(raw), value)'),"full independent report recomputation and byte equality");
 const history={},unsafe={};
 for(const role of Object.keys(I.history).sort()){const raw=await read(I.history[role]),parsed=exactJSON(raw);history[role]=parsed.value;unsafe[role]=parsed.unsafe_integer_lexemes;}
 const M=history.export_manifest,S=history.source_report,R=history.final_readback,X=history.source_index,C=history.capture;
 require(M.status==="PASS_COMPLETE_IMMUTABLE_SOURCE_DOMAINS"&&S.status==="PASS_ORIGINAL_SOURCE_RECOVERY_AND_NINE_INVERSES"&&R.status==="PASS_COMPLETE_STOPPED_SOURCE_AND_IMMUTABLE_READBACK","complete original SOURCE and stopped report statuses");
 require(M.selection==="parent"&&S.selection==="parent"&&eq(Object.keys(M.domains).sort(),["client14","parent82"]),"separate exact source domains");
 require(M.fixed_main_commit===I.origin.fixed_main_commit&&M.fixed_main_tree===I.origin.fixed_main_tree,"real fixed main source");
 require(M.context.GITHUB_RUN_ID===I.origin.run&&M.context.GITHUB_RUN_ATTEMPT===I.origin.attempt&&M.context.GITHUB_SHA===I.origin.checkout_head&&M.context.GITHUB_JOB===I.origin.job_name,"historical job context retained separately");
 require(String(C.run)===I.origin.run&&String(C.job)===I.origin.job&&C.head===I.origin.checkout_head&&C.original_run_conclusion==="success"&&C.original_job_conclusion==="success"&&C.log_GET_count===1,"one previously closed successful capture");
 for(const doc of [M,S,R])require(doc.native_executed===false&&doc.Torch_executed===false&&doc.numerical_qualification===false,"historical source only");
 require(M.cold_build_executed===false&&S.cold_build_executed===false&&M.refs_written===false&&R.refs_written===false,"no build/ref qualification");
 require(eq(M.original_source_report,R.source_report),"original source report exact physical binding");
 require(eq(M.source_index,I.original_source_index),"original source index exact pin");
 require(eq(id3(R.manifest),id3(I.history.export_manifest))&&eq(id3(R.source_report),id3(I.history.source_report)),"readback exact complete original identities");
 const proof=S.complete_original.proof.value;
 require(proof.status==="PASS_COMPLETE_SOURCE_INVERSE_AND_ORDERED_WHOLE_EFFECT_PROOF"&&proof.whole_parent82_inverse_exact===true&&proof.all14clients_unchanged===true&&proof.all14limits_and_module_dependencies_preserved===true&&proof.all4374_old_ABIs_and_owners_preserved===true,"historical complete strict inverse guards retained");
 require(proof.functions===4374&&proof.units===64&&proof.external_calls===24053&&proof.behavior_qualified===false&&proof.native_Torch_compiler_linker_executed===false,"historical proof finite scope");
 const partPins=Object.values(I.parts).sort((a,b)=>a.path.localeCompare(b.path)),parts=new Map();
 for(let i=0;i<partPins.length;i+=8){const ps=partPins.slice(i,i+8),results=await Promise.allSettled(ps.map(p=>IO.read(p)));for(let j=0;j<ps.length;j++){if(results[j].status!=="fulfilled")throw results[j].reason;const p=ps[j],raw=results[j].value;require(eq(H.identity(raw),id3(p)),"whole physical part:"+p.path);reads.set(p.path+"\0"+p.blob_sha,p);parts.set(p.blob_sha,raw);}}
 const joined={parent82:{},client14:{}},logical=[],used=new Set();let total=0,partUses=0;
 for(const domain of ["parent82","client14"]){const index=domain==="parent82"?X.parent82:X.parent14,names=Object.keys(index).sort();require(names.length===I.counts[domain]&&eq(names,Object.keys(M.domains[domain]).sort())&&eq(names,Object.keys(S.domains[domain]).sort())&&eq(names,Object.keys(I.logical[domain]).sort()),"exact complete "+domain+" roster");
 for(const name of names){const row=M.domains[domain][name],original=row.original;require(eq(original,S.domains[domain][name]),"lossless complete physical history:"+domain+"/"+name);require(eq(id3(original),I.logical[domain][name])&&eq({bytes:original.bytes,sha256:original.sha256},index[name]),"whole source index identity:"+domain+"/"+name);
 require(original.path.endsWith((domain==="parent82"?"/candidate/bitmap-cfg/inverse82/":"/candidate/bitmap-cfg/client14/")+name),"unmixed physical domain:"+domain+"/"+name);
 let offset=0,chunks=[];for(const part of row.parts){require(part.offset===offset&&part.bytes>0&&part.bytes<=M.part_bytes,"exact ordered part interval");require(eq(id3(part),id3(I.parts[part.blob_sha])),"full part pin");const raw=parts.get(part.blob_sha);require(typeof raw==="string","whole physical part available");chunks.push(raw);offset+=part.bytes;partUses++;used.add(part.blob_sha);}
 const raw=chunks.join(""),identity=H.identity(raw);require(offset===original.bytes&&eq(identity,id3(original)),"whole logical three identities:"+domain+"/"+name);joined[domain][name]=raw;logical.push({domain,path:name,identity,part_count:row.parts.length});total+=identity.bytes;}}
 require(used.size===149&&parts.size===149&&total===31675941&&logical.length===96&&partUses===157,"whole rejoined population");
 const manifest=JSON.parse(joined.parent82["tools/current_runtime/source/manifest.json"]),A=parseCompleteHIA(joined.parent82["tools/current_runtime/source/runtime.hepta"]),ownership={},providers={},units=[],dependencies={};
 require(manifest.schema==="heptatorch.complete-runtime-source.v1"&&manifest.runtime.sha256===I.logical.parent82["tools/current_runtime/source/runtime.hepta"].sha256,"original complete manifest binding");
 for(const k of ["functions","blocks","instructions"])require(A.stats[k]===manifest.runtime[k]&&A.stats[k]===I.counts[k],"original runtime count:"+k);
 require(manifest.units.length===64&&manifest.units[0].name==="rng03"&&manifest.units.at(-1).name==="owners","original 64-unit order/cap");
 for(const entry of manifest.units){const path="tools/current_runtime/source/"+entry.path,raw=joined.parent82[path],identity=H.identity(raw),u=parseCompleteHIA(raw,true);require(identity.sha256===entry.sha256&&eq(identity,I.logical.parent82[path]),"complete module binding:"+entry.name);
 if(!["rng03","owners"].includes(entry.name)){require(eq([...u.exports].sort(),u.order.slice().sort()),"all local core functions exported:"+entry.name);for(const name of u.order){require(!Object.hasOwn(ownership,name)&&A.definitions[name]===u.definitions[name],"complete runtime/unit definition:"+name);ownership[name]=entry.name;}}
 for(const name of u.exports){require(!providers[name],"unique exported function:"+name);providers[name]={unit:entry.name,signature:u.signatures[name]};}
 units.push({name:entry.name,path,identity,stats:u.stats,imports:Object.keys(u.imports),definitions:u.order,exports:u.exports,signatures:u.signatures,calls:Object.values(u.callSites).flat().length,external_calls:Object.values(u.callSites).flat().filter(n=>Object.hasOwn(u.imports,n)).length});}
 require(Object.keys(ownership).length===4374&&eq(Object.keys(ownership).sort(),A.order.slice().sort()),"complete module coverage of all4374");
 for(const u of units){const ds=new Set();for(const name of u.imports){const provider=providers[name];require(provider&&provider.unit!==u.name&&eq(provider.signature,u.signatures[name]),"whole declared ABI/effect:"+u.name+":"+name);ds.add(provider.unit);}dependencies[u.name]=[...ds].sort();}
 const done=new Set(),layers=[];while(done.size<units.length){const ready=units.filter(u=>!done.has(u.name)&&dependencies[u.name].every(n=>done.has(n))).map(u=>u.name);require(ready.length>0,"complete module DAG");layers.push(ready);for(const name of ready)done.add(name);}
 require(units.reduce((n,u)=>n+u.external_calls,0)===24053,"all physical SOURCE external calls");
 const builder=joined.parent82["tools/current_runtime/build.py"];
 require(builder.includes('def check_sources(manifest, source_root, bind):')&&builder.includes('require(ready, "cyclic module imports")')&&builder.includes('require(core.keys() == runtime["definitions"].keys()'),"all original complete builder guards retained");
 const unit18=I.logical.parent82["tools/current_runtime/source/units/scan3920v1_18.hepta"],unit28=I.logical.parent82["tools/current_runtime/source/units/scan3920v1_28.hepta"];
 require(unit18.bytes===586992&&unit18.sha256==="2cec38bbe6004fcbec6906607233c1836eb5e61910ef90bec0126b94a715da98"&&unit28.bytes===500435&&unit28.sha256==="7f5fc60725b46b89fc08d3878f3118fab927b730e795c7a6b78e2f37c69be689","both requested whole units recovered");
 const whole=[...reads.values()].sort((a,b)=>a.path.localeCompare(b.path)||a.blob_sha.localeCompare(b.blob_sha));
 return {
 schema:"heptatorch.main-f32-actual-source-recovery.complete-hosted-review.v1",
 status:"PASS_COMPLETE_IMMUTABLE_SOURCE_RECOVERY_REVIEW",
 input:INPUT,program:PROGRAM,check_count:checks.length,
 whole_read_count:whole.length,whole_read_bytes:whole.reduce((n,p)=>n+p.bytes,0),whole_reads:whole,
 physical_parts:149,part_uses:157,logical_files:96,logical_bytes:31675941,
 logical_identities:logical,original_builder:I.logical.parent82["tools/current_runtime/build.py"],
 complete_original_builder_unchanged:true,original_14_limits:I.limits,original_manifest:I.logical.parent82["tools/current_runtime/source/manifest.json"],
 runtime_counts:{functions:4374,blocks:44666,instructions:208074,units:64,external_calls:24053},
 units:units.map(({signatures,...u})=>u),complete_ownership:ownership,dependencies,topological_layers:layers,
 required_units:{unit18,unit28},original_context: M.context,origin:I.origin,
 raw_history_pins:I.history,unsafe_integer_lexemes_preserved_in_exact_raw:unsafe,
 actual_historical_SOURCE_success:true,historical_nine_inverse_controls_are_fixed_evidence:true,
 new_recovery_CPython_executed:false,actual_HIA_compilation:false,actual_native:false,actual_Torch:false,
 numerical_qualification:false,qualification_transferred:false,refs_written:false,
 validation_scope:"Whole 149 physical parts, all96 complete logical files, exact historical evidence, original complete builder source and hosted structural mirror. New Python run/read entry is statically reviewed, not executed. No old log or artifact request."
 };
}

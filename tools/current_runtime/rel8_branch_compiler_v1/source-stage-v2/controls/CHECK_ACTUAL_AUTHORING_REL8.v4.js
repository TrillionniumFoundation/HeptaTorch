function createRel8SourceChecker() {
"use strict";
const MASK=(1n<<64n)-1n,BASE=1515024,TABLE=1515040,COUNT_MAX=16896;
function need(x,m){if(!x)throw Error(m);}
function blocks(source){
 const ms=[...source.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)],out={};
 for(let i=0;i<ms.length;i++){need(!(ms[i][1]in out),"duplicate function");out[ms[i][1]]=source.slice(ms[i].index,i+1<ms.length?ms[i+1].index:source.length);}
 return out;
}
const PREC={or:1,and:2,"==":3,"!=":3,"<":3,">":3,"<=":3,">=":3,"|":4,"^":5,"&":6,"<<":7,">>":7,"+":8,"-":8,"*":9};
function expression(s){
 const re=/\s*(\d+|[A-Za-z_][A-Za-z_0-9]*|==|!=|<=|>=|<<|>>|[()+,*\-&|^<>])/gy,t=[];let at=0,m;
 while(at<s.length){re.lastIndex=at;m=re.exec(s);need(m&&m.index===at,"unsupported expression "+s.slice(at));t.push(m[1]);at=re.lastIndex;}
 let i=0;
 function atom(){const z=t[i++];need(z!==undefined,"missing expression");if(/^\d+$/.test(z))return["int",z];if(z==="("){const r=parse(1);need(t[i++]===")","paren");return r;}need(/^[A-Za-z_][A-Za-z_0-9]*$/.test(z),"atom "+z);if(t[i]==="("){i++;const a=[];if(t[i]!==")"){while(true){a.push(parse(1));if(t[i]!==",")break;i++;}}need(t[i++]===")","call paren");return["call",z,a];}return["var",z];}
 function parse(p){let a=atom();while(PREC[t[i]]>=p){const op=t[i++],b=parse(PREC[op]+1);a=["bin",op,a,b];}return a;}
 const x=parse(1);need(i===t.length,"expression EOF "+s);return x;
}
function parseFunction(source){
 const lines=source.trimEnd().split("\n"),h=/^def ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\) -> u64:$/.exec(lines[0]);need(h,"function grammar");
 const args=h[2]?h[2].split(",").map(x=>{const m=/^\s*([A-Za-z_][A-Za-z_0-9]*): (u64|readbuf|mutbuf)\s*$/.exec(x);need(m,"parameter grammar");return m[1];}):[];
 let i=1;
 function block(indent){const out=[];while(i<lines.length){if(!lines[i].trim()){i++;continue;}const sp=lines[i].match(/^ */)[0].length;if(sp<indent)break;need(sp===indent,"block indentation");const s=lines[i].slice(indent);
 if(s.startsWith("elif ")||s==="else:")break;
 if(s.startsWith("if ")){need(s.endsWith(":"),"if colon");const arms=[];i++;arms.push([expression(s.slice(3,-1)),block(indent+4)]);let tail=[];while(i<lines.length&&lines[i].startsWith(" ".repeat(indent))){const x=lines[i].slice(indent);if(x.startsWith("elif ")&&x.endsWith(":")){i++;arms.push([expression(x.slice(5,-1)),block(indent+4)]);}else if(x==="else:"){i++;tail=block(indent+4);break;}else break;}out.push(["if",arms,tail]);}
 else if(s.startsWith("while ")){need(s.endsWith(":"),"while colon");i++;out.push(["while",expression(s.slice(6,-1)),block(indent+4)]);}
 else if(s.startsWith("return ")){i++;out.push(["ret",expression(s.slice(7))]);}
 else{const a=/^([A-Za-z_][A-Za-z_0-9]*) = (.+)$/.exec(s);i++;out.push(a?["set",a[1],expression(a[2])]:["expr",expression(s)]);}
 }return out;}
 const body=block(4);need(i===lines.length,"function statement EOF");return{name:h[1],args,body};
}
function machine(source){
 const fm=blocks(source),names=["rel8_block_jump","rel8_false_edge_begin","rel8_false_edge_patch","rel8_prefix_before","rel8_layout","rel8_write","put","get","state_get32","state_put32","fail","emit","emit4","emit8","emit_bytes","write4","relocation","fix_all","module_relocations"],defs={};
 for(const n of names){need(fm[n],"missing complete source body "+n);defs[n]=parseFunction(fm[n]);}
 const calls={},steps={n:0},access={reads:0,writes:0};function tick(){need(++steps.n<=5000000,"finite source interpreter bound");}
 const truth=x=>typeof x==="boolean"?x:x!==0n;
 function numeric(x){need(typeof x==="bigint","integer operand");return x;}
 function index(a,x){need(a instanceof Uint8Array&&typeof x==="bigint"&&x>=0n&&x<BigInt(a.length),"original buffer bound");return Number(x);}
 function call(n,a){
  tick();calls[n]=(calls[n]||0)+1;
  if(n==="byte"){access.reads++;return BigInt(a[0][index(a[0],a[1])]);}
  if(n==="store"){access.writes++;a[0][index(a[0],a[1])]=Number(numeric(a[2])&255n);return 0n;}
  if(n==="length"){need(a.length===1&&a[0]instanceof Uint8Array,"length");return BigInt(a[0].length);}
  const f=defs[n];need(f&&a.length===f.args.length,"complete source call "+n);const env={};f.args.forEach((x,i)=>env[x]=a[i]);
  const r=execute(f.body,env);need(r&&r.returned,"explicit function return "+n);return r.value;
 }
 function value(t,e){tick();if(t[0]==="int")return BigInt(t[1]);if(t[0]==="var"){need(Object.hasOwn(e,t[1]),"unbound scalar "+t[1]);return e[t[1]];}if(t[0]==="call")return call(t[1],t[2].map(x=>value(x,e)));need(t[0]==="bin","expression node");const op=t[1],a=value(t[2],e);if(op==="and")return truth(a)&&truth(value(t[3],e));if(op==="or")return truth(a)||truth(value(t[3],e));const b=value(t[3],e);numeric(a);numeric(b);switch(op){case"+":return(a+b)&MASK;case"-":return(a-b)&MASK;case"*":return(a*b)&MASK;case"&":return a&b;case"|":return a|b;case"^":return a^b;case">>":need(b<64n,"defined shift");return a>>b;case"<<":need(b<64n,"defined shift");return(a<<b)&MASK;case"==":return a===b;case"!=":return a!==b;case"<":return a<b;case">":return a>b;case"<=":return a<=b;case">=":return a>=b;default:throw Error("operator");}}
 function execute(body,e){for(const s of body){tick();if(s[0]==="set")e[s[1]]=value(s[2],e);else if(s[0]==="expr")value(s[1],e);else if(s[0]==="ret")return{returned:true,value:value(s[1],e)};else if(s[0]==="if"){let used=false;for(const [p,b]of s[1])if(truth(value(p,e))){used=true;const r=execute(b,e);if(r)return r;break;}if(!used){const r=execute(s[2],e);if(r)return r;}}else if(s[0]==="while"){while(truth(value(s[1],e))){const r=execute(s[2],e);if(r)return r;}}else throw Error("statement");}return null;}
 return{call,reset(){steps.n=0;},stats(){return{expression_statement_steps:steps.n,calls:{...calls},buffer_accesses:{...access}};},source_bodies:Object.fromEntries(names.map(n=>[n,fm[n]])),parsed:defs};
}
const size=b=>b.kind==="jmp"?5:6;
function validate(c){need(Number.isInteger(c.extent)&&c.extent>0&&c.extent<=1048576,"bounded object");let end=0;for(const b of c.branches){need((b.kind==="jmp"||b.kind==="je")&&Number.isInteger(b.site)&&Number.isInteger(b.target)&&b.site>=end&&b.site+size(b)<c.extent&&b.target>=0&&b.target<c.extent,"exact source layout");end=b.site+size(b);for(const x of c.branches)need(!(b.target>x.site&&b.target<x.site+size(x)),"target cannot enter instruction interior");}}
function map(c,selected,x){let n=x;for(let i=0;i<c.branches.length;i++)if(selected[i]&&c.branches[i].site<x)n-=size(c.branches[i])-2;return n;}
function allValid(c,selected){return c.branches.every((b,i)=>!selected[i]||(-128<=map(c,selected,b.target)-map(c,selected,b.site)-2&&map(c,selected,b.target)-map(c,selected,b.site)-2<=127));}
function exhaustive(c){let best=-1,plans=[];for(let mask=0;mask<(1<<c.branches.length);mask++){const p=c.branches.map((_,i)=>Boolean(mask&(1<<i)));if(!allValid(c,p))continue;const saved=p.reduce((s,v,i)=>s+(v?size(c.branches[i])-2:0),0);if(saved>best){best=saved;plans=[p];}else if(saved===best)plans.push(p);}need(best>=0,"long layout always valid");return{maximum_saving:best,plans};}
function put64(a,n,x){new DataView(a.buffer,a.byteOffset,a.byteLength).setBigUint64(n,BigInt(x)&MASK,true);}
function get64(a,n){return new DataView(a.buffer,a.byteOffset,a.byteLength).getBigUint64(n,true);}
function put32(a,n,x){new DataView(a.buffer,a.byteOffset,a.byteLength).setUint32(n,Number(x),true);}
function get32(a,n){return new DataView(a.buffer,a.byteOffset,a.byteLength).getUint32(n,true);}
function runCase(vm,c){
 validate(c);vm.reset();const w=new Uint8Array(2097152),o=new Uint8Array(c.extent+8192);o.fill(0x90);w.fill(0x5a,1496592,1502736);w.fill(0xa7,1502736,1515024);w[48]=1;
 const ids=c.branches.map((_,i)=>i),indices=[];
 for(let i=0;i<c.branches.length;i++){const b=c.branches[i];put32(w,56,64+b.site);put64(w,86016+i*320,64+b.target);let r;if(b.kind==="jmp"){vm.call("rel8_block_jump",[o,w,BigInt(ids[i])]);r=BigInt(i);}else r=vm.call("rel8_false_edge_begin",[o,w]);indices.push(Number(r));need(get32(w,56)===64+b.site+size(b),"unchanged long sizing bytes");}
 for(let i=0;i<c.branches.length;i++)if(c.branches[i].kind==="je"){put32(w,56,64+c.branches[i].target);vm.call("rel8_false_edge_patch",[o,w,BigInt(indices[i])]);}
 put32(w,56,64+c.extent);vm.call("rel8_layout",[w]);need(get32(w,40)===0,"candidate layout internal rejection");
 const selected=c.branches.map((b,i)=>{const flag=Number(get64(w,TABLE+i*32+16));need(flag===size(b)-2||flag===size(b)+6,"exact candidate decision tag");return flag>=8;});
 need(allValid(c,selected),"every selected displacement fits");const best=exhaustive(c),saved=selected.reduce((s,v,i)=>s+(v?size(c.branches[i])-2:0),0);need(saved===best.maximum_saving,"globally smallest valid fixed-population layout");
 if(c.expected_short)need(JSON.stringify(selected)===JSON.stringify(c.expected_short),"fixed signed boundary layout");
 for(let i=1496592;i<1502736;i++)need(w[i]===0x5a,"original complete block-name workspace is preserved");
 for(let i=1502736;i<1515024;i++)need(w[i]===0xa7,"all256 complete original export records preserved after layout");
 const mapped=c.branches.map(b=>({site:64+map(c,selected,b.site),target:64+map(c,selected,b.target)})),events=c.branches.map((b,i)=>({kind:"branch",index:i,site:b.site}));
 for(const [i,a]of(c.calls||[]).entries())events.push({kind:"call",index:i,site:a.site});
 events.sort((a,b)=>a.site-b.site);put64(w,BASE,0);put32(w,224,0);w[48]=2;
 for(let i=0;i<c.branches.length;i++)put64(w,86016+i*320,mapped[i].target);
 const calls=[];for(const e of events){
  const start=64+map(c,selected,e.site);put32(w,56,start);
  if(e.kind==="branch"){const b=c.branches[e.index];if(b.kind==="jmp")vm.call("rel8_block_jump",[o,w,BigInt(e.index)]);else vm.call("rel8_false_edge_begin",[o,w]);need(get32(w,56)===start+(selected[e.index]?2:size(b)),"actual emitter width equals converged width");}
  else{const a=c.calls[e.index],id=32+e.index;put64(w,4096+id*320+288,7+e.index);if(a.kind==="local")put64(w,4096+id*320,64+map(c,selected,a.target));vm.call("emit",[o,w,232n]);vm.call("relocation",[o,w,a.kind==="local"?1n:3n,BigInt(id)]);need(get32(w,56)===start+5,"call bytes remain rel32");calls.push({...a,start,id});}
 }
 for(let i=0;i<c.branches.length;i++)if(c.branches[i].kind==="je"){put32(w,56,mapped[i].target);vm.call("rel8_false_edge_patch",[o,w,BigInt(i)]);}
 put32(w,56,64+map(c,selected,c.extent));vm.call("fix_all",[o,w]);need(get32(w,40)===0,"all final exact 1/4-byte patches");
 const result=[];for(let i=0;i<c.branches.length;i++){const b=c.branches[i],p=mapped[i].site,n=selected[i]?2:size(b),code=o.slice(p,p+n);need(b.kind==="jmp"?code[0]===(selected[i]?0xeb:0xe9):selected[i]?code[0]===0x74:code[0]===0x0f&&code[1]===0x84,"same exact branch condition");const d=selected[i]?new DataView(code.buffer).getInt8(1):new DataView(code.buffer).getInt32(n-4,true);need(p+n+d===mapped[i].target,"whole final displacement target identity");result.push({kind:b.kind,old_site:b.site,old_target:b.target,new_site:p-64,new_target:mapped[i].target-64,short:selected[i],bytes:[...code],signed_displacement:d});}
 const relocation_rows=[];for(const a of calls){need(o[a.start]===0xe8,"same E8 call");const v=new DataView(o.buffer).getInt32(a.start+1,true);if(a.kind==="local")need(a.start+5+v===64+map(c,selected,a.target),"same mapped complete direct-call target");else need(v===0,"unchanged unresolved import operand");relocation_rows.push({kind:a.kind,operand:a.start+1-64,target:a.target===undefined?null:map(c,selected,a.target),symbol:a.symbol||null});}
 const reloc_start=(get32(w,56)+7)&~7;put32(w,56,reloc_start);vm.call("module_relocations",[o,w]);const external=calls.filter(a=>a.kind==="external");need(get32(w,56)===reloc_start+24*external.length,"whole actual ELF relocation population");external.forEach((a,i)=>{need(get64(o,reloc_start+i*24)===BigInt(a.start+1-64)&&get64(o,reloc_start+i*24+8)===(BigInt(7+a.id-32)<<32n|4n),"complete external relocation position/type/symbol");need(get64(o,reloc_start+i*24+16)===MASK-3n,"original -4 addend");});
 need(Number(get64(w,BASE))===c.branches.length&&Number(get64(w,BASE+8))===c.branches.length,"exact phase1/phase2 stable branch identity");
 for(let i=1502736;i<1515024;i++)need(w[i]===0xa7,"all256 complete original export records preserved after emit/fix/relocation");
 return{name:c.name,complete_original256_export_records_unchanged:true,branch_count:c.branches.length,selected,bytes_saved:saved,old_extent:c.extent,new_extent:map(c,selected,c.extent),all_valid_plans_exhausted:1<<c.branches.length,exhaustive_minimum_saved:best.maximum_saving,branches:result,calls:relocation_rows,stats:vm.stats()};
}
function generatedCases(){
 let seed=0x47ab319d;const next=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed;},out=[];
 for(let k=0;k<96;k++){let site=0;const bs=[];for(let i=0;i<1+k%7;i++){site+=next()%130;const kind=next()&1?"jmp":"je";bs.push({site,target:0,kind});site+=kind==="jmp"?5:6;}const extent=site+1;const targets=[0,extent-1,...bs.map(b=>b.site),...bs.map(b=>b.site+size(b))].filter(t=>!bs.some(b=>t>b.site&&t<b.site+size(b)));for(const b of bs)b.target=targets[next()%targets.length];out.push({name:"fixed-lcg-"+k,extent,branches:bs});}out.push({name:"mixed-prefix-snapshot-guard",extent:201,branches:[{site:0,target:200,kind:"jmp"},{site:131,target:5,kind:"jmp"}],expected_short:[false,true]});return out;
}
function replaceOne(s,a,b){need(s.split(a).length===2,"unique real mutant");return s.replace(a,b);}
function run(authoring,fixtures,mutants=true){
 need(fixtures.cases.length===27,"frozen named cases");const source=blocks(authoring);need(Object.keys(source).length===134,"full candidate function population");
 const vm=machine(authoring),cases=[...fixtures.cases,...generatedCases()],proof=cases.map(c=>runCase(vm,c));let mutant_rows=[];
 if(mutants){
 const defs=[
 ["wrong next-IP backward"," - before) - 2\n"," - before) - 5\n"],
 ["exclusive minus128","if delta > 127 and delta < 18446744073709551488:\n                    put","if delta > 127 and delta <= 18446744073709551488:\n                    put"],
 ["inclusive plus128","if delta > 127 and delta < 18446744073709551488:\n                    put","if delta > 128 and delta < 18446744073709551488:\n                    put"],
 ["target-prefix includes target site","if get(w, 1515040 + middle * 32) < target:","if get(w, 1515040 + middle * 32) <= target:"],
 ["missing second expansion round","                    changed = 1\n","                    changed = 0\n"],
 ["mutated within-round prefix snapshot","            before = get(w, record + 24)\n","            if get(w, record + 16) >= 8:\n                before = before + get(w, record + 16) - 8\n"],
 ["wrong JE condition","    if short == 1:\n        emit(o, w, 116)\n","    if short == 1:\n        emit(o, w, 117)\n"],
 ["short relocation emits four bytes","    if kind == 7:\n        emit(o, w, 0)\n","    if kind == 7:\n        emit4(o, w, 0)\n"],
 ["wrong direct-call displacement","                write4(o, at, pos - at - 4)\n","                write4(o, at, pos - at - 5)\n"]
 ];
 for(const [name,a,b]of defs){const changed=replaceOne(authoring,a,b),m=machine(changed);let witness=null;for(const c of cases){try{runCase(m,c);}catch(e){witness={case:c.name,error:String(e.message)};break;}}need(witness,"live mutant must be rejected "+name);mutant_rows.push({name,before:a,after:b,witness});}
 const mut=authoring.replaceAll("1515040","1496592");const m=machine(mut);let witness=null;for(const c of cases){try{runCase(m,c);}catch(e){witness={case:c.name,error:String(e.message)};break;}}need(witness,"workspace mutant");mutant_rows.push({name:"overlap original block-name workspace",literal_before:"1515040",literal_after:"1496592",witness});
 const prior=authoring.replaceAll("1515024","1507328").replaceAll("1515032","1507336").replaceAll("1515040","1507360"),pm=machine(prior);let prior_witness=null;for(const c of cases){try{runCase(pm,c);}catch(e){prior_witness={case:c.name,error:String(e.message)};break;}}need(prior_witness,"actual v1 complete exports overlap must reject");mutant_rows.push({name:"actual v1 overlaps complete256 exports",whole_old_source_restored:true,witness:prior_witness});
 }
 const bounds={old_exports_start:1502736,old_export_count:256,old_export_record_bytes:48,old_exports_end:1502736+256*48,new_count:BASE,new_saved_count:BASE+8,new_table_start:TABLE,new_records:COUNT_MAX,new_record_bytes:32,new_table_end:TABLE+COUNT_MAX*32,workspace_bytes:2097152};
 need(bounds.old_exports_end===BASE&&TABLE===BASE+16&&bounds.new_table_end<=bounds.workspace_bytes,"complete scratch interval separation");
 return{schema:"heptatorch.rel8.complete-authoring-finite-layout-proof.v2",workspace_bounds:bounds,status:"PASS_FIXED_BOUNDARIES_EXHAUSTIVE_LAYOUTS_ACTUAL_SOURCE_EMITTER_AND_RELOCATION",complete_candidate_functions:134,complete_interpreted_functions:Object.keys(vm.parsed),fixtures:proof,fixture_count:proof.length,mutants:mutant_rows,source_bodies:vm.source_bodies,interpreter_semantics:"Strict parsed original Python-like authoring subset; all u64 arithmetic wraps, all buffer operations check bounds. HIA lowering and native execution are not claimed.",native_executed:false,HIA_lowering_executed:false,hard_resource_qualification:false};
}
return{run,machine,runCase,generatedCases,blocks,parseFunction};
}

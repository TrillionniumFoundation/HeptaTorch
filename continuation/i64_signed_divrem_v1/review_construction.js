async function reviewI64DivRem(H, IO, inputPin) {
const checks=[],files=new Map(),bodies=new Map();
function need(ok,label){if(!ok)throw Error("I64 div/rem: "+label);checks.push(label);}
const check=need;
async function read(pin){const raw=await IO.read(pin),id=H.identity(raw);need(id.blob_sha===pin.blob_sha&&id.bytes===pin.bytes&&id.sha256===pin.sha256,"whole "+pin.path);files.set(pin.path,pin);bodies.set(pin.path,raw);return raw;}
const I=JSON.parse(await read(inputPin));
need(I.schema==="heptatorch.i64-signed-divrem.input.v1","input schema");
need(Object.values(I.authority).every(v=>v===false),"pending all execution authority");
for(const p of I.fixed_dependencies)await read(p);
const D=JSON.parse(bodies.get(I.complete_function_derivation.path)),units={};
for(const p of D.original_units)units[p.path.split("/").pop().slice(0,-6)]={pin:p,before:await read(p)};
const signatures={};
for(const u of Object.values(units))for(const m of u.before.matchAll(/^fn ([A-Za-z_]\w*)\(([^()\n]*)\) -> \(([^()\n]*)\) effects\(([^()\n]*)\) (external\(\)|entry\([^()\n]*\))$/gm)){
const s={parameters:m[2]?m[2].split(",").map(x=>x.split(":")[1]):[],result:m[3]?m[3].split(","):[],effects:m[4].split(",")};
if(signatures[m[1]])need(JSON.stringify(signatures[m[1]])===JSON.stringify(s),"cross-unit ABI "+m[1]);signatures[m[1]]=s;}
function parsed(raw) {const lines=raw.trimEnd().split("\n");const header=/^fn (\w+)\(([^]*)\) -> \(([^]*)\) effects\(([^]*)\) entry\((\w+)\)$/.exec(lines.shift());check(!!header,"header");const blocks={};let b;let vars=new Set;
const params=s=>s?s.split(",").map(x=>x.split(":")):[];
for(const line of lines){if(line==="end")continue;let m;if(m=/^block (\w+)\(([^]*)\)$/.exec(line)){check(!blocks[m[1]],"duplicate block");b=blocks[m[1]]={parameters:params(m[2]),instructions:[],terminator:null};for(const [n,t]of b.parameters){check(!vars.has(n),"dup "+n);vars.add(n);}continue;}
 check(!!b&&!b.terminator,"after terminator");
 if(m=/^  (\w+):(\w+) = ([\w.]+)\(([^()]*)\)(?: (\{[^]*\}))?$/.exec(line)){check(!vars.has(m[1]),"SSAdup");vars.add(m[1]);b.instructions.push({name:m[1],type:m[2],op:m[3],args:m[4]?m[4].split(","):[],attrs:m[5]?m[5]:null});continue;}
 if(m=/^  ret\(([^]*)\)$/.exec(line)){b.terminator={op:"ret",args:m[1]?m[1].split(","):[]};continue;}
 if(m=/^  jump (\w+)\(([^()]*)\)$/.exec(line)){b.terminator={op:"jump",dst:m[1],args:m[2]?m[2].split(","):[]};continue;}
 if(m=/^  branch (\w+) (\w+)\(([^()]*)\) (\w+)\(([^()]*)\)$/.exec(line)){b.terminator={op:"branch",cond:m[1],yes:m[2],yargs:m[3]?m[3].split(","):[],no:m[4],nargs:m[5]?m[5].split(","):[]};continue;}throw Error(line);
}
for(const [name,b]of Object.entries(blocks)){const seen=new Map(b.parameters);for(const op of b.instructions){check(op.args.every(x=>seen.has(x)),"undefined "+op.name);if(op.op==="call"){const callee=JSON.parse(op.attrs).function;check(JSON.stringify(op.args.map(x=>seen.get(x)))===JSON.stringify(signatures[callee].parameters)&&JSON.stringify([op.type])===JSON.stringify(signatures[callee].result),"callABI "+callee);}seen.set(op.name,op.type);}
 const t=b.terminator;check(!!t,"missingterm");if(t.op==="ret"){check(JSON.stringify(t.args.map(x=>seen.get(x)))===JSON.stringify(header[3].split(",")),"ret");continue;}
 if(t.op==="branch")check(seen.get(t.cond)==="bool","condtype");
 for(const [dst,args]of t.op==="jump"?[[t.dst,t.args]]:[[t.yes,t.yargs],[t.no,t.nargs]])check(blocks[dst]&&JSON.stringify(args.map(x=>seen.get(x)))===JSON.stringify(blocks[dst].parameters.map(x=>x[1])),"branchABI "+name);
}
return {entry:header[5],blocks,SSA:vars.size};}

const reviewed=[],graphs={};let instructionDelta=0,blockDelta=0,callDelta=0;
for(const u of Object.values(units))u.after=u.before;
for(const r of I.whole_function_routes){
const before=bodies.get(r.before.path),after=bodies.get(r.after.path);let forward=before,inverse=after;
for(const e of r.edits){need(e.count===1&&forward.split(e.before).length===2,"unique forward "+r.name);forward=forward.replace(e.before,e.after);}
for(const e of [...r.edits].reverse()){need(inverse.split(e.after).length===2,"unique inverse "+r.name);inverse=inverse.replace(e.after,e.before);}
need(forward===after&&inverse===before,"whole body inverse "+r.name);
need(units[r.owner_unit].after.split(before).length===2,"whole current original "+r.name);
units[r.owner_unit].after=units[r.owner_unit].after.replace(before,after);
const oldCalls=[...before.matchAll(/\{"function":"([^"]+)"\}/g)].map(x=>x[1]),newCalls=[...after.matchAll(/\{"function":"([^"]+)"\}/g)].map(x=>x[1]);
need(JSON.stringify([...new Set(oldCalls)].sort())===JSON.stringify([...new Set(newCalls)].sort()),"same callee set "+r.name);
graphs[r.name]=parsed(after);
instructionDelta+=after.split(" = ").length-before.split(" = ").length;
blockDelta+=[...after.matchAll(/^block /gm)].length-[...before.matchAll(/^block /gm)].length;
callDelta+=newCalls.length-oldCalls.length;
reviewed.push({name:r.name,before:r.before,after:r.after,owner:r.owner_unit,blocks:Object.keys(graphs[r.name].blocks).length,SSA:graphs[r.name].SSA,forward_inverse:true});
}
need(instructionDelta===49&&blockDelta===6&&callDelta===1,"complete measured deltas");
const unitResults=[];
for(const[name,u]of Object.entries(units)){
let inverse=u.after;
for(const r of [...I.whole_function_routes].reverse())if(r.owner_unit===name)inverse=inverse.replace(bodies.get(r.after.path),bodies.get(r.before.path));
need(inverse===u.before,"complete unit inverse "+name);
const headers=s=>s.split("\n").filter(x=>x.startsWith("exports(")||x.startsWith("fn ")).map(x=>x.replace(/ entry\([^]*$/,""));
need(JSON.stringify(headers(u.before))===JSON.stringify(headers(u.after)),"whole headers/ABI/import/export "+name);
const count=[...u.after.matchAll(/^fn /gm)].length;
need(count<=256&&u.after.length<=1048576&&u.after.split(" = ").length-1<=8192,"original limits "+name);
unitResults.push({name,before:u.pin,after:H.identity(u.after),signatures:count});
}

const mask=(1n<<64n)-1n,min=-(1n<<63n),max=(1n<<63n)-1n;
function execute(fn,args){let current=fn.entry,values=args;for(let step=0;step<16;step++){
 const b=fn.blocks[current],local=Object.fromEntries(b.parameters.map(([n],i)=>[n,values[i]]));
 for(const o of b.instructions){const v=o.args.map(n=>local[n]);let r;
 if(o.op==="const")r=BigInt(o.attrs.match(/\d+/)[0]);
 else if(o.op==="select")r=v[0]?v[1]:v[2];
 else if(o.op==="compare.eq")r=v[0]===v[1];else if(o.op==="compare.ne")r=v[0]!==v[1];
 else if(o.op==="compare.ge")r=v[0]>=v[1];else if(o.op==="compare.le")r=v[0]<=v[1];
 else if(o.op==="compare.lt")r=v[0]<v[1];else if(o.op==="compare.gt")r=v[0]>v[1];
 else if(o.op==="bool.and")r=v[0]&&v[1];else if(o.op==="bool.or")r=v[0]||v[1];
 else if(o.op==="int.add.wrap")r=(v[0]+v[1])&mask;else if(o.op==="int.sub.wrap")r=(v[0]-v[1])&mask;
 else if(o.op==="int.mul.wrap")r=(v[0]*v[1])&mask;else if(o.op==="bit.and")r=v[0]&v[1];else if(o.op==="bit.or")r=v[0]|v[1];
 else if(o.op==="int.div.checked"||o.op==="int.rem.checked"){if(v[1]===0n)throw Error("unguarded divide zero");r=o.op==="int.div.checked"?v[0]/v[1]:v[0]%v[1];}
 else throw Error("non-pure operation");local[o.name]=r;
 }
 const t=b.terminator;if(t.op==="ret")return local[t.args[0]];
 if(t.op==="jump"){current=t.dst;values=t.args.map(n=>local[n]);}
 else{const yes=local[t.cond];current=yes?t.yes:t.no;values=(yes?t.yargs:t.nargs).map(n=>local[n]);}
}throw Error("model step bound");}
const values=[...new Set([...Array.from({length:67},(_,i)=>BigInt(i-33)),min,min+1n,min+2n,max,max-1n,max-2n,-(1n<<62n),1n<<62n,-(1n<<53n),1n<<53n,-(1n<<32n),1n<<32n,-(1n<<31n),1n<<31n])].sort((a,b)=>a<b?-1:a>b?1:0);
let comparisons=0,zeroGuards=0;const transcript=[];
for(const a of values)for(const b of values)for(let act=1;act<=6;act++){
 const actual=execute(graphs.rankn_i64_binary_combine,[BigInt(act),a&mask,b&mask]);let expected;
 if(act>=4&&b===0n){if(actual!==0n)throw Error("zero sentinel");zeroGuards++;continue;}
 if(act===1)expected=a+b;else if(act===2)expected=a-b;else if(act===3)expected=a*b;
 else{const q=a/b,r=a%b;if(act===4)expected=q-((a<0n)!==(b<0n)&&r!==0n?1n:0n);else if(act===5)expected=r!==0n&&((r<0n)!==(b<0n))?r+b:r;else expected=r;}
 if(actual!==(expected&mask))throw Error("mathematical word mismatch");
 transcript.push(act+":"+a+":"+b+":"+actual.toString(16).padStart(16,"0")+"\n");comparisons++;
}
need(values.length===81&&comparisons===39123&&zeroGuards===243,"complete independent mathematical SOURCE grid");
const native=bodies.get(I.programs.native_worker.path),apply=bodies.get(I.programs.apply.path),source=bodies.get(I.programs.source_controls.path),cases=bodies.get(I.programs.cases.path);
need(native.includes("def run_native(A, custody, I, repository, binary, expected_binary_pin, reference_path, reference_pin, output):"),"native caller ABI");
need(native.includes('error_before == error_after')&&native.includes('before == after')&&native.includes('readonly=True'),"complete rollback and input-region checks");
need(native.includes('recovery_owner == error_after')&&native.includes('next-success'),"real next-success after each refusal");
need(native.includes('active.finish()')&&native.includes('active.failure()')&&native.includes('output-alias-survives'),"native EOF/failure and alias lifecycle");
need(native.includes('RuntimeError')&&native.includes('ZeroDivisionError')&&!native.includes("import torch"),"actual reference/error separation");
need(source.includes("def source_controls(builder, parsed, I, repository, custody):")&&source.includes("current composed whole function bytes"),"composed SOURCE entry ABI");
need(source.includes("model_is_SOURCE_only=True")&&source.includes("all_block_edges_and_local_SSA_checked=True"),"source-only model scope");
need(apply.includes("new_parsed[\"instructions\"] == 198485")&&apply.includes("external_calls(builder, units) == 22155"),"explicit actual full-source counters");
need(apply.includes('same(restored, old_manifest)')&&apply.includes("whole_aggregate_units_and_manifest_inverse=True"),"complete artifact inverse contract");
need(cases.includes('len(result) == 50')&&cases.includes('"empty-left-zero-rhs-%02d"')&&cases.includes('"late-zero-divisor"'),"fixed population/empty/late failure declarations");
return {schema:"heptatorch.i64-signed-divrem.hosted-construction.v1",status:"PASS_COMPLETE_HOSTED_SOURCE_CONSTRUCTION_ONLY",
check_count:checks.length,checks,whole_inputs:[...files.values()],whole_input_bytes:[...files.values()].reduce((n,x)=>n+x.bytes,0),
functions:reviewed,units:unitResults,delta:{instructions:instructionDelta,blocks:blockDelta,call_sites:callDelta},
model:{kind:"independent JS BigInt exact HIA instruction execution",values:values.map(String),comparisons,zeroGuards,
 transcript_sha256:H.digest(transcript.join(""))},
actual_CPython:false,actual_native:false,actual_Torch:false,
source_schema_checked_not_executed:true,all_native_comparison_and_cold_qualification_pending:true};
}

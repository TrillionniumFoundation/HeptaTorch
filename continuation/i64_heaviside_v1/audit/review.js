const FIXED_REVIEW = {"input":{"path":"continuation/i64_heaviside_v1/input.json","blob_sha":"8bfcce4cca59c1ae95512bf42359c8e69ffa1700","bytes":34258,"sha256":"d6c0b5b91961b7bcb0ed382f83f579b00d233428d11f8f98bc09cf62f5d0798b"},"units":[{"path":"continuation/retained_r46_hardsigmoid_source_v1/hosted-xz-readback-v1/source70/tools/current_runtime/source/units/scan3920v1_08.hepta","blob_sha":"e0b54e638d647500455f04f625e00f5dbe56209a","bytes":462672,"sha256":"d8845e56814f823fef30edef9a48e9f8f56389f7de1558b3de9abf1f598a9a35"},{"path":"continuation/retained_r46_hardsigmoid_source_v1/hosted-xz-readback-v1/source70/tools/current_runtime/source/units/scan3920v1_13.hepta","blob_sha":"cbf1fd0e5936655d91ca4fe45eb7679f7752d12d","bytes":285942,"sha256":"dc6bf244f395329e907a5aa8d39844d49ad55d0cbd8bdbae37fc81c8468b0197"},{"path":"continuation/retained_r46_hardsigmoid_source_v1/hosted-xz-readback-v1/source70/tools/current_runtime/source/units/scan3920v1_22.hepta","blob_sha":"cc58a3278fce23dcea3d8d4696ce055ae71e0bb9","bytes":261169,"sha256":"3dffb04ee24864208c36269087855dad9e801320af0317fd75a7ae519c34ae16"}],"program_derivation":{"path":"continuation/i64_heaviside_v1/complete-program-derivation.json","blob_sha":"0673188c555b46f045c8343d4a617ad0222403b3","bytes":7659,"sha256":"4290e63d4f89ad842b84124595ef9fb5065cdb017757f0c79aa89eff42e5ecc3"}};

function check(ok,message){if(!ok)throw Error(message);}
const WORD_MASK=(1n<<64n)-1n;
const WORD_SIGN=1n<<63n;
function word(n){return BigInt(n)&WORD_MASK;}
function signed(n){n=word(n);return n>=WORD_SIGN?n-(1n<<64n):n;}
function list(s){return s?s.split(","):[];}
function parseHia(raw){
 const lines=raw.split("\n");check(lines.pop()==="","final newline");
 const h=/^fn ([A-Za-z_]\w*)\(([^()]*)\) -> \(([^()]*)\) effects\(([^()]*)\) entry\((\w+)\)$/.exec(lines.shift());
 check(h&&lines.pop()==="end","complete function");
 const params=s=>list(s).map(x=>{const m=/^(\w+):(u64|bool|readbuf|mutbuf)$/.exec(x);check(m,"typed param");return {name:m[1],type:m[2]};});
 const blocks={},order=[],defined=new Set();let current;
 for(const line of lines){
  let m=/^block (\w+)\(([^()]*)\)$/.exec(line);
  if(m){check(!blocks[m[1]],"unique block");const ps=params(m[2]);check(ps.length<=16,"block param bound");
   for(const p of ps){check(!defined.has(p.name),"SSA unique param");defined.add(p.name);}
   current=blocks[m[1]]={parameters:ps,instructions:[],terminal:null};order.push(m[1]);continue;}
  check(current&&!current.terminal,"only before terminal");
  m=/^  (\w+):(u64|bool) = ([a-z.]+)\(([^()]*)\)(?: (\{.*\}))?$/.exec(line);
  if(m){check(!defined.has(m[1]),"SSA unique result");defined.add(m[1]);
   let attrs={};
   if(m[5]){const n=/^\{"value":([0-9]+)\}$/.exec(m[5]);attrs=n?{value:BigInt(n[1])}:JSON.parse(m[5]);}
   current.instructions.push({name:m[1],type:m[2],op:m[3],args:list(m[4]),attrs});continue;}
  check(/^  (branch |jump |ret\()/.test(line),"complete terminal");current.terminal=line.trim();
 }
 check(blocks[h[5]]&&JSON.stringify(params(h[2]))===JSON.stringify(blocks[h[5]].parameters),"exact entry");
 const edges={};
 for(const [name,b]of Object.entries(blocks)){
  check(b.terminal,"terminal required");
  const local=new Map(b.parameters.map(x=>[x.name,x.type]));
  for(const i of b.instructions){check(i.args.every(a=>local.has(a)),"block local SSA");const ts=i.args.map(a=>local.get(a));
   if(i.op==="const")check(i.type==="u64"&&i.args.length===0&&typeof i.attrs.value==="bigint"&&i.attrs.value>=0n&&i.attrs.value<=WORD_MASK,"const type");
   else if(i.op.startsWith("compare."))check(i.type==="bool"&&ts.length===2&&ts[0]===ts[1],"compare type");
   else if(i.op==="select")check(ts.length===3&&ts[0]==="bool"&&ts[1]===ts[2]&&ts[1]===i.type,"select type");
   else if(i.op.startsWith("bool."))check(i.type==="bool"&&ts.length===2&&ts.every(t=>t==="bool"),"bool type");
   else if(i.op!=="call")check(i.type==="u64"&&ts.length===2&&ts.every(t=>t==="u64"),"integer type");
   local.set(i.name,i.type);
  }
  const target=s=>{const m=/^(\w+)\(([^()]*)\)$/.exec(s);check(m&&blocks[m[1]],"target exists");const args=list(m[2]);check(args.length===blocks[m[1]].parameters.length&&args.every((a,i)=>local.get(a)===blocks[m[1]].parameters[i].type),"branch ABI");return m[1];};
  if(b.terminal.startsWith("ret(")){const m=/^ret\(([^()]*)\)$/.exec(b.terminal);check(m&&JSON.stringify(list(m[1]).map(a=>local.get(a)))===JSON.stringify(list(h[3])),"return ABI");edges[name]=[];}
  else if(b.terminal.startsWith("jump "))edges[name]=[target(b.terminal.slice(5))];
  else{const m=/^branch (\w+) (\w+\([^()]*\)) (\w+\([^()]*\))$/.exec(b.terminal);check(m&&local.get(m[1])==="bool","branch condition");edges[name]=[target(m[2]),target(m[3])];}
 }
 const reached=new Set(),pending=[h[5]];while(pending.length){const n=pending.pop();if(!reached.has(n)){reached.add(n);pending.push(...edges[n]);}}
 check(reached.size===order.length,"all blocks reachable");
 return {name:h[1],entry:h[5],parameters:params(h[2]),blocks,order,SSA:defined.size,edges};
}
function executeHia(p,arguments_,call=null,limit=256){
 let label=p.entry,args=arguments_,steps=0;
 for(;;){
  const b=p.blocks[label];check(args.length===b.parameters.length,"execute arity");
  const local=new Map(b.parameters.map((q,i)=>[q.name,args[i]]));
  for(const i of b.instructions){check(++steps<=limit,"instruction limit");const v=i.args.map(a=>local.get(a));let out;
   switch(i.op){
    case"const":out=i.attrs.value;break;
    case"compare.eq":out=v[0]===v[1];break;
    case"compare.ne":out=v[0]!==v[1];break;
    case"compare.lt":out=v[0]<v[1];break;
    case"compare.le":out=v[0]<=v[1];break;
    case"compare.gt":out=v[0]>v[1];break;
    case"compare.ge":out=v[0]>=v[1];break;
    case"select":check(typeof v[0]==="boolean","select value");out=v[0]?v[1]:v[2];break;
    case"bool.and":out=v[0]&&v[1];break;
    case"bool.or":out=v[0]||v[1];break;
    case"bit.and":out=v[0]&v[1];break;
    case"bit.or":out=v[0]|v[1];break;
    case"bit.xor":out=v[0]^v[1];break;
    case"int.add.wrap":out=word(v[0]+v[1]);break;
    case"int.sub.wrap":out=word(v[0]-v[1]);break;
    case"int.mul.wrap":out=word(v[0]*v[1]);break;
    case"int.div.checked":check(v[1]!==0n,"no unguarded div0");out=v[0]/v[1];break;
    case"int.rem.checked":check(v[1]!==0n,"no unguarded rem0");out=v[0]%v[1];break;
    case"call":check(call,"explicit call callback");out=call(i.attrs.function,v);break;
    default:throw Error("unsupported op "+i.op);
   }
   check(i.type==="bool"?typeof out==="boolean":typeof out==="bigint"&&out>=0n&&out<=WORD_MASK,"typed result "+i.name);
   local.set(i.name,out);
  }
  const t=b.terminal;if(t.startsWith("ret(")){return {value:local.get(t.slice(4,-1)),steps};}
  let target=t.slice(5);
  if(t.startsWith("branch ")){const m=/^branch (\w+) (\w+\([^()]*\)) (\w+\([^()]*\))$/.exec(t);target=local.get(m[1])?m[2]:m[3];}
  const m=/^(\w+)\(([^()]*)\)$/.exec(target);label=m[1];args=list(m[2]).map(a=>local.get(a));check(++steps<=limit,"transition limit");
 }
}
function independent(action,left,right){
 if(action===7)return word(left===0n?right:left>0n?1n:0n);
 if(action===1)return word(left+right);if(action===2)return word(left-right);if(action===3)return word(left*right);
 if(right===0n)return 0n;
 const q=left/right,r=left%right;
 if(action===4)return word(q-((r!==0n&&(left<0n)!==(right<0n))?1n:0n));
 if(action===5)return word(r!==0n&&(r<0n)!==(right<0n)?r+right:r);
 if(action===6)return word(r);throw Error("action");
}
function hex(n){return word(n).toString(16).padStart(16,"0");}

function commandObservation(program,version,action,reserves=[0n,0n,0n],handles=[11n,22n]){
 const record=new Map([[8n,version],[16n,action],[24n,handles[0]],[32n,handles[1]],[40n,reserves[0]],[48n,reserves[1]],[56n,reserves[2]]]);
 const observed=[];let error=0;
 const same=(a,b)=>a.length===b.length&&a.every((x,i)=>x===b[i]);
 const callback=(name,values)=>{
  observed.push([name,values.map(x=>typeof x==="bigint"?hex(x):x)]);
  if(name==="getr"){check(values[0]==="request"&&record.has(values[1]),"command fields");return record.get(values[1]);}
  if(name==="r43_local_getw_scan3920v1_13"){check(same(values,["owner",8n]),"command count");return 99n;}
  if(name==="rankn_lookup"){check(values[0]==="owner","lookup owner");const r=new Map([[11n,101n],[22n,202n],[0n,0n]]);check(r.has(values[1]),"fixed handles");return r.get(values[1]);}
  if(name==="rankn_i64_default_tensor"){check(same(values,["owner",101n,202n,action]),"tensor args");return 303n;}
  if(name==="rankn_created_result"){check(same(values,["owner",303n,99n]),"created args");return 404n;}
  if(name==="rankn_i64_default_emit_response"){check(same(values.slice(0,3),["owner","output",128n])&&(same(values.slice(3),[404n,0n])||same(values.slice(3),[0n,0n])),"emit args");return 512n;}
  if(name==="terror"){check(same(values,["owner",7n]),"format error");error=7;return 0n;}
  throw Error("unexpected command call "+name);
 };
 const run=executeHia(program,["request","output","owner",0n,128n,0n],callback);
 return {result:Number(run.value),error,calls:observed,steps:run.steps};
}
function fillObservation(pure,fill,action,left,right){
 check(left.length===right.length&&left.length<=2,"bounded fill");
 const count=BigInt(left.length),pointers=new Map([[11n,1000n],[22n,2000n],[33n,3000n]]);
 const fixed=new Map([[1000n,1n],[2000n,1n],[3000n,1n],[3008n,count],[1016n,10000n],[2016n,20000n]]);
 const calls=[],combines=[],stores=[];let status=0;
 const same=(a,b)=>a.length===b.length&&a.every((x,i)=>x===b[i]);
 const cb=(name,args)=>{
  calls.push({function:name,arguments:args.map(x=>typeof x==="bigint"?hex(x):x)});
  if(name==="rankn_i64_binary_available"){check(args[0]==="owner"&&[11n,22n].includes(args[1]),"availability");return count>0n?count:1n;}
  if(name==="dptr"){check(args[0]==="owner"&&pointers.has(args[1]),"descriptor");return pointers.get(args[1]);}
  if(name==="r43_local_getw_scan3920v1_08"){
   check(args[0]==="owner","whole word");const at=args[1];if(fixed.has(at))return fixed.get(at);
   for(const [base,vs]of [[10000n,left],[20000n,right]])if(base<=at&&at<base+8n*BigInt(vs.length)&&(at-base)%8n===0n)return word(vs[Number((at-base)/8n)]);
   throw Error("unexpected address "+at);
  }
  if(name==="rankn_shape_base"){check(args[0]==="owner"&&pointers.has(args[1]),"shape");return pointers.get(args[1])+100n;}
  if(name==="rankn_stride_base"){check(args[0]==="owner"&&[11n,22n].includes(args[1]),"stride");return pointers.get(args[1])+200n;}
  if(name==="rankn_checked_broadcast_offset"){
   check(same(args.slice(0,4),["owner",1n,3100n,1n])&&(same(args.slice(4,6),[1100n,1200n])||same(args.slice(4,6),[2100n,2200n]))&&args[6]>=0n&&args[6]<count&&args[7]===(count>0n?count:1n),"offset ABI");return args[6]+1n;
  }
  if(name==="rankn_i64_binary_combine"){check(args[0]===BigInt(action),"action preserved");const value=executeHia(pure,args).value;combines.push({action,left_word_hex:hex(args[1]),right_word_hex:hex(args[2]),result_word_hex:hex(value)});return value;}
  if(name==="rankn_i64_default_store"){check(same(args.slice(0,2),["owner",33n])&&args[2]===BigInt(stores.length),"store ABI");stores.push({index:Number(args[2]),word_hex:hex(args[3])});return 1n;}
  if(name==="terror"){check(same(args,["owner",7n]),"original zero status");status=7;return 0n;}
  throw Error("unrecognized fill call "+name);
 };
 const run=executeHia(fill,["owner",11n,22n,33n,BigInt(action)],cb);
 return {result:Number(run.value),error:status,complete_calls:calls,complete_combines:combines,complete_stores:stores,steps:run.steps};
}
function observationsWithoutSteps(row){const copy={...row};delete copy.steps;return copy;}

function runHiaReview(H,bodies,I){
 const old=parseHia(bodies[I.incremental_routes[0].before.path]);
 const next=parseHia(bodies[I.incremental_routes[0].after.path]);
 const fill=parseHia(bodies[I.whole_function_routes[1].after.path]);
 const oldCommand=parseHia(bodies[I.incremental_routes[1].before.path]);
 const newCommand=parseHia(bodies[I.incremental_routes[1].after.path]);
 const MIN=-(1n<<63n),MAX=(1n<<63n)-1n;
 const valuesSet=new Set();for(let n=-33n;n<=33n;n++)valuesSet.add(n);
 for(const v of [MIN,MIN+1n,MIN+2n,MAX,MAX-1n,MAX-2n,-(1n<<62n),1n<<62n,-(1n<<53n),1n<<53n,-(1n<<32n),1n<<32n,-(1n<<31n),1n<<31n])valuesSet.add(v);
 const values=[...valuesSet].sort((a,b)=>a<b?-1:a>b?1:0);check(values.length===81,"all81 values");
 const identical=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 let oldCount=0,zeroCount=0,newCount=0,maxPure=0,trace="";
 for(const left of values)for(const right of values)for(let action=1;action<=7;action++){
  const args=[BigInt(action),word(left),word(right)],actual=executeHia(next,args);
  check(actual.value===independent(action,left,right),"actual complete body against independent integer specification");
  maxPure=Math.max(maxPure,actual.steps);
  if(action<=6){check(executeHia(old,args).value===actual.value,"unchanged complete ancestor output");if(action>=4&&right===0n)zeroCount++;else oldCount++;}else newCount++;
  trace+=action+":"+hex(left)+":"+hex(right)+":"+hex(actual.value)+"\n";
 }
 check(oldCount===39123&&zeroCount===243&&newCount===6561,"exact scalar populations");
 const commands=[],missing=[],fills=[];let oldCommands=0,oldFills=0,maxCommand=0,maxFill=0;
 for(const version of [0n,1n,2n,WORD_MASK])for(const action of [0n,1n,2n,3n,4n,5n,6n,7n,8n,9n,WORD_SIGN,WORD_MASK])for(const reserves of [[0n,0n,0n],[1n,0n,0n],[0n,1n,0n],[0n,0n,1n]]){
  const prior=commandObservation(oldCommand,version,action,reserves),actual=commandObservation(newCommand,version,action,reserves);
  const expected=version===1n&&action>=1n&&action<=7n&&reserves.every(x=>x===0n);
  check(actual.calls.some(r=>r[0]==="rankn_i64_default_tensor")===expected&&actual.error===(expected?0:7),"exact command admission");
  if(action!==7n||version!==1n){check(identical(prior,actual),"entire prior command trace");oldCommands++;}
  else if(expected)check(prior.error===7&&!prior.calls.some(r=>r[0]==="rankn_lookup"),"old7 refused before lookup");
  maxCommand=Math.max(maxCommand,prior.steps,actual.steps);
  commands.push({version_word_hex:hex(version),action_word_hex:hex(action),reserved:reserves.map(Number),expected_admission:expected,original_observation:prior,final_observation:actual});
 }
 for(let action=1;action<=7;action++)for(const handles of [[0n,22n],[11n,0n]]){
  const actual=commandObservation(newCommand,1n,BigInt(action),undefined,handles);
  check(!actual.calls.some(r=>r[0]==="rankn_i64_default_tensor"),"missing handle refuses");
  if(action<=6)check(identical(actual,commandObservation(oldCommand,1n,BigInt(action),undefined,handles)),"inherited handle refusal");
  missing.push({action,handles:handles.map(Number),observation:actual});
 }
 for(const left of [-1n,0n,1n])for(const right of [0n,-7n,MIN,MAX])for(let action=1;action<=7;action++){
  const actual=fillObservation(next,fill,action,[left],[right]),reject=action>=4&&action<=6&&right===0n;
  check(actual.result===(reject?0:1)&&actual.error===(reject?7:0),"fill actual branch");
  if(reject)check(!actual.complete_stores.length&&!actual.complete_combines.length,"zero before combine/store");
  else check(identical(actual.complete_stores,[{index:0,word_hex:hex(independent(action,left,right))}]),"complete raw store");
  if(action<=6){check(identical(actual,fillObservation(old,fill,action,[left],[right])),"original fill trace");oldFills++;}
  maxFill=Math.max(maxFill,actual.steps);fills.push({action,left_decimal:String(left),right_decimal:String(right),complete_observation:actual});
 }
 for(const action of [4,5,6]){
  const actual=fillObservation(next,fill,action,[-7n,MIN],[3n,0n]);
  check(identical(actual,fillObservation(old,fill,action,[-7n,MIN],[3n,0n]))&&actual.error===7&&actual.complete_stores.length===1,"unchanged latezero prefix");oldFills++;
  maxFill=Math.max(maxFill,actual.steps);fills.push({action,kind:"late-zero",complete_observation:actual});
 }
 for(let action=1;action<=7;action++){
  const actual=fillObservation(next,fill,action,[],[]);
  check(actual.result===1&&actual.error===0&&!actual.complete_stores.length&&!actual.complete_combines.length,"empty never computes");
  if(action<=6){check(identical(actual,fillObservation(old,fill,action,[],[])),"unchanged empty");oldFills++;}
  maxFill=Math.max(maxFill,actual.steps);fills.push({action,kind:"empty",complete_observation:actual});
 }
 check(commands.length===192&&oldCommands===188&&missing.length===14&&fills.length===94&&oldFills===81,"all command/fill populations");
 const mutationSpecs=[
  ["new-action-dispatch",'heaviside_action:u64 = const() {"value":7}','heaviside_action:u64 = const() {"value":4}',7,0n,MIN],
  ["zero-branch","input_zero:bool = compare.eq(hs_left,hs_zero)","input_zero:bool = compare.ne(hs_left,hs_zero)",7,0n,MIN],
  ["signed-order","input_nonnegative:bool = compare.lt(hs_left,hs_sign)","input_nonnegative:bool = compare.ge(hs_left,hs_sign)",7,-1n,0n],
  ["positive-boundary",'hs_sign:u64 = const() {"value":9223372036854775808}','hs_sign:u64 = const() {"value":9223372036854775807}',7,MAX,0n],
  ["zero-keeps-values","select(input_zero,hs_right,indicator)","select(input_zero,hs_zero,indicator)",7,0n,MIN],
  ["indicator-word","select(input_nonnegative,hs_one,hs_zero)","select(input_nonnegative,hs_zero,hs_one)",7,1n,MIN],
  ["original-floor-adjustment","int.sub.wrap(trunc_quotient,floor_adjustment)","int.add.wrap(trunc_quotient,floor_adjustment)",4,-7n,3n],
  ["original-remainder-sign","select(adjust_floor,shifted_remainder,trunc_remainder)","select(adjust_floor,trunc_remainder,trunc_remainder)",5,-7n,3n],
  ["original-fmod-sign","select(left_negative,negative_remainder,remainder_magnitude)","select(left_negative,remainder_magnitude,remainder_magnitude)",6,-7n,3n]
 ];
 const currentRaw=bodies[I.incremental_routes[0].after.path],commandRaw=bodies[I.incremental_routes[1].after.path],fillRaw=bodies[I.whole_function_routes[1].after.path],mutants=[];
 for(const [name,before,after,action,left,right]of mutationSpecs){
  check(currentRaw.split(before).length===2,"one mutation site");const mutant=parseHia(currentRaw.replace(before,after)),args=[BigInt(action),word(left),word(right)];
  const expected=executeHia(next,args).value,actual=executeHia(mutant,args).value;check(expected!==actual,"mutant detected");
  mutants.push({name,action,left_word_hex:hex(left),right_word_hex:hex(right),correct_word_hex:hex(expected),mutant_word_hex:hex(actual)});
 }
 const fillNeedle='fmod_action:u64 = const() {"value":6}';check(fillRaw.split(fillNeedle).length===2,"one division upper bound");
 const mutatedFill=parseHia(fillRaw.replace(fillNeedle,'fmod_action:u64 = const() {"value":7}'));
 const wrongZero=fillObservation(next,mutatedFill,7,[0n],[0n]);check(wrongZero.error===7&&!wrongZero.complete_stores.length,"mutated fill wrongly refuses action7");
 mutants.push({name:"new-action-must-not-enter-divrem-zero-guard",observation:wrongZero});
 const cmdNeedle='ac_seven:u64 = const() {"value":7}';check(commandRaw.split(cmdNeedle).length===2,"one command upper bound");
 for(const [value,action,error]of [[6,7,7],[8,8,0]]){
  const p=parseHia(commandRaw.replace(cmdNeedle,'ac_seven:u64 = const() {"value":'+value+'}')),actual=commandObservation(p,1n,BigInt(action));
  check(actual.error===error,"command boundary mutant");mutants.push({name:"action-ceiling-"+value,observation:actual});
 }
 check(mutants.length===12,"all12 mutants");
 return {authority:{actual_CPython:false,actual_HIA:false,actual_Torch:false,actual_Owner:false},parsed_functions:[old,next,fill,newCommand].map(p=>({name:p.name,blocks:p.order.length,SSA_names:p.SSA,instructions:Object.values(p.blocks).reduce((n,b)=>n+b.instructions.length,0)})),operand_values_decimal:values.map(String),original_nonzero_comparisons:oldCount,original_zero_guards:zeroCount,new_heaviside_comparisons:newCount,complete_transcript_identity:H.identity(trace),complete_command_observations:commands,unchanged_original_command_trace_pairs:oldCommands,complete_missing_handle_observations:missing,complete_fill_observations:fills,unchanged_original_fill_trace_pairs:oldFills,complete_mutations:mutants,maximum_instruction_steps:{pure:maxPure,command:maxCommand,fill:maxFill},original_command_fill_bound:256};
}

async function review(IO,H){
 const readPins=new Map(),bodies={},checks=[];
 function need(value,message){check(value,message);checks.push({name:message,pass:true});}
 function same(a,b){if(typeof a!==typeof b||a===null||b===null)return a===b;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>same(x,b[i]));if(typeof a==="object")return Object.keys(a).length===Object.keys(b).length&&Object.keys(a).every(k=>Object.hasOwn(b,k)&&same(a[k],b[k]));return a===b;}
 async function read(pin){const raw=await IO.read(pin);const id=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>id[k]===pin[k]),"whole:"+pin.path);if(readPins.has(pin.path))need(same(readPins.get(pin.path),pin),"one pin:"+pin.path);readPins.set(pin.path,pin);bodies[pin.path]=raw;return raw;}
 const I=JSON.parse(await read(FIXED_REVIEW.input));
 for(const pin of I.fixed_dependencies)await read(pin);
 for(const pin of FIXED_REVIEW.units)await read(pin);
 need(I.schema==="heptatorch.i64-heaviside.input.v1","source input schema");
 const D=JSON.parse(bodies[I.heaviside_fixed.original_input.path]);
 need(same(I.original_contract,D.original_contract)&&same(I.original_source_proof,D.original_source_proof)&&same(I.original_counts,D.original_counts),"whole original4211 ancestry");
 need(same(I.fixed_dependencies.slice(0,D.fixed_dependencies.length),D.fixed_dependencies),"all22 ordered original dependencies retained");
 need(I.fixed_dependencies.length===31&&I.fixed_dependencies.filter(x=>x.path.endsWith(".py")).length===15,"exact31/15 closure");
 for(const p of Object.values(I.programs))need(readPins.has(p.path)&&same(readPins.get(p.path),p),"program registered:"+p.path);
 need(I.fixed_dependencies.every(p=>p.path!==FIXED_REVIEW.input.path),"acyclic input");
 need(same(I.native_support,D.native_support)&&same(I.unchanged_function_guards,D.unchanged_function_guards),"all original native helpers and nine guards unchanged");
 const F=JSON.parse(bodies[I.complete_function_derivation.path]),P=JSON.parse(bodies[FIXED_REVIEW.program_derivation.path]);
 need(same(F.complete_original_to_composed_routes,I.whole_function_routes)&&same(F.complete_divrem_to_heaviside_routes,I.incremental_routes),"whole relation tables exactly equal");
 function replaceOne(raw,before,after){need(typeof before==="string"&&before!==after&&raw.split(before).length===2,"exact complete literal");return raw.replace(before,after);}
 let forward=bodies[P.before.path],inverse=bodies[P.after.path];
 for(const e of P.edits){need(e.count===1,"typed apply group");forward=replaceOne(forward,e.before,e.after);}
 for(const e of [...P.edits].reverse())inverse=replaceOne(inverse,e.after,e.before);
 need(forward===bodies[P.after.path]&&inverse===bodies[P.before.path],"complete apply forward inverse");
 for(const r of I.whole_function_routes){
  let f=bodies[r.before.path],i=bodies[r.after.path];for(const e of r.edits)f=replaceOne(f,e.before,e.after);for(const e of [...r.edits].reverse())i=replaceOne(i,e.after,e.before);
  need(f===bodies[r.after.path]&&i===bodies[r.before.path],"complete original composed function:"+r.name);
 }
 for(const r of I.incremental_routes){let f=bodies[r.before.path],i=bodies[r.after.path];for(const e of r.edits)f=replaceOne(f,e.before,e.after);for(const e of [...r.edits].reverse())i=replaceOne(i,e.after,e.before);need(f===bodies[r.after.path]&&i===bodies[r.before.path],"complete divrem successor function:"+r.name);}
 need(same(I.whole_function_routes[1].after,D.whole_function_routes[1].after),"whole divrem fill unchanged");
 const unitReviews=[];
 function definitions(raw){const out={};for(const m of raw.matchAll(/^fn (\w+)\(/gm)){const end=raw.indexOf("\nend\n",m.index);need(end>m.index&&!Object.hasOwn(out,m[1]),"whole definition:"+m[1]);out[m[1]]=raw.slice(m.index,end+5);}return out;}
 function calls(raw){return [...new Set([...raw.matchAll(/"function":"([^"]+)"/g)].map(m=>m[1]))].sort();}
 for(const pin of FIXED_REVIEW.units.slice(0,2)){
  const owner=pin.path.split("/").pop().slice(0,-6),original=bodies[pin.path];let final=original;
  const rs=I.whole_function_routes.filter(r=>r.owner_unit===owner);for(const r of rs)final=replaceOne(final,bodies[r.before.path],bodies[r.after.path]);
  let rev=final;for(const r of [...rs].reverse())rev=replaceOne(rev,bodies[r.after.path],bodies[r.before.path]);
  need(rev===original,"whole original unit recovered:"+owner);
  const a=definitions(original),b=definitions(final);
  need(same(Object.keys(a),Object.keys(b)),"complete unit definition order:"+owner);
  for(const name of Object.keys(a)){need(same(calls(a[name]),calls(b[name])),"same complete callee set:"+name);if(!I.targets.includes(name))need(a[name]===b[name],"unchanged full function:"+name);}
  const record=F.complete_two_unit_reviews.find(r=>r.name===owner);
  need(same(H.identity(final),record.after_computed_identity),"computed final whole unit:"+owner);
  unitReviews.push({owner,whole_before:pin,whole_after_identity:H.identity(final),full_function_count:Object.keys(a).length,changed_names:rs.map(r=>r.name),whole_inverse_identity:H.identity(rev)});
 }
 const dispatch=bodies[FIXED_REVIEW.units[2].path],df=F.original_dispatch_function;
 need(dispatch.indexOf(df.body)===df.offset_bytes&&dispatch.split(df.body).length===2&&same(H.identity(df.body),df.identity),"complete150 dispatcher provenance");
 const upstream=F.source_semantics;need(bodies[upstream.source.path].slice(upstream.offset_bytes,upstream.offset_bytes+upstream.complete_kernel.length)===upstream.complete_kernel&&same(H.identity(upstream.complete_kernel),upstream.complete_kernel_identity),"complete fixed31a77 heaviside kernel");
 const source=bodies[I.programs.source_controls.path];
 need(source.includes(JSON.stringify(df.identity)),"actual SOURCE whole dispatcher guard");
 need(source.includes('original_controls = D.source_controls(builder, ancestor_parsed, old_I, repository, custody)')&&source.includes('scalar_controls(D, old_pure, current_pure, C)')&&source.includes('fill_controls(D, S, old_pure, current_pure, old_fill, C)'),"original complete controls and final controls invoked");
 const report=runHiaReview(H,bodies,I);
 return {schema:"heptatorch.i64-heaviside.hosted-complete-review.v1",status:"PASS_HOSTED_EXACT_SOURCE_AND_WORD_REVIEW_ONLY",qualification:{actual_CPython:false,actual_native_compilation:false,actual_HIA:false,actual_Torch:false,public_heaviside_API:false},input:FIXED_REVIEW.input,complete_reads:[...readPins.values()],whole_files:readPins.size,whole_bytes:[...readPins.values()].reduce((n,p)=>n+p.bytes,0),complete_assertions:checks,assertion_count:checks.length,complete_unit_reviews:unitReviews,full_program_derivation:P,complete_HIA_observations:report,actual_SOURCE_entry_required:true};
}

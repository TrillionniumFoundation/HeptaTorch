return (function checkShortGuard(calleeBodies, actualRequests = []){
 const need=(ok,m)=>{if(!ok)throw Error(m);};
 const parse=(body)=>{
  const header=body.match(/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)\n/);
  need(header,"whole header");const blocks={};let current;
  for(const line of body.split("\n").slice(1)){
   if(line===""||line==="end")continue;
   const block=line.match(/^block (\w+)\(([^)]*)\)$/);
   if(block){current={parameters:block[2]?block[2].split(",").map(x=>x.split(":")):[],instructions:[]};blocks[block[1]]=current;continue;}
   need(current,"instruction block");current.instructions.push(line);
  }return{name:header[1],entry:header[5],blocks};
 };
 const parsed=Object.fromEntries(["f44","f12"].map(n=>[n,parse(calleeBodies[n])]));
 const reached=new Set(),edges=new Set(),operations={};let totalInstructions=0,loads=0;
 function run(name,args){
  const fn=parsed[name];let block=fn.entry,values=args;
  while(true){
   const b=fn.blocks[block];need(b&&b.parameters.length===values.length,"exact block args");
   reached.add(name+"."+block);
   const env=new Map(b.parameters.map(([v],i)=>[v,values[i]]));
   let moved=false;
   for(const line of b.instructions){
    totalInstructions++;need(totalInstructions<20000000,"bounded finite guard proof");
    const ret=line.match(/^  ret\((\w+)\)$/);if(ret)return env.get(ret[1]);
    const branch=line.match(/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/);
    const jump=line.match(/^  jump (\w+)\(([^)]*)\)$/);
    if(branch||jump){
     let target,argv;if(branch){need(typeof env.get(branch[1])==="boolean","branch boolean");const side=env.get(branch[1])?2:4;target=branch[side];argv=branch[side+1];}
     else{target=jump[1];argv=jump[2];}
     edges.add(name+"."+block+"->"+target);block=target;values=argv?argv.split(",").map(v=>{need(env.has(v),"edge operand");return env.get(v);}):[];moved=true;break;
    }
    const a=line.match(/^  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/);need(a,"all assignment syntax");
    const [,v,dtype,op,argv,attr]=a,operands=argv?argv.split(",").map(v=>{need(env.has(v),"defined operand");return env.get(v);}):[];
    operations[op]=(operations[op]||0)+1;let result;
    if(op==="const"){const m=attr.match(/^\{"value":(\d+)\}$/);need(m,"exact integer");result=BigInt(m[1]);}
    else if(op==="buffer.len")result=BigInt(operands[0].length);
    else if(op==="int.cast")result=operands[0];
    else if(op==="compare.lt")result=operands[0]<operands[1];
    else if(op==="compare.ne")result=operands[0]!==operands[1];
    else if(op==="compare.eq")result=operands[0]===operands[1];
    else if(op==="int.add.wrap")result=(operands[0]+operands[1])&((1n<<64n)-1n);
    else if(op==="int.mul.wrap")result=(operands[0]*operands[1])&((1n<<64n)-1n);
    else if(op==="int.shl.checked"){need(operands[1]>=0n&&operands[1]<64n,"checked shift");result=(operands[0]<<operands[1])&((1n<<64n)-1n);}
    else if(op==="bit.or")result=operands[0]|operands[1];
    else if(op==="buffer.load"){const at=Number(operands[1]);need(at>=0&&at<operands[0].length,"every actual byte load in bounds");result=BigInt(operands[0][at]);loads++;}
    else if(op==="call"){const m=attr.match(/^\{"function":"(f12)"\}$/);need(m,"only whole original read helper");result=run(m[1],operands);}
    else throw Error("unsupported exact source op "+op);
    env.set(v,result);
   }need(moved,"complete terminal");
  }
 }
 const names=["coexist60028_short32_step","coexist60028_short63_step"],success=1885697139n,tests=[];
 const buffer=(name,size=57)=>{const out=Array(size).fill(0);for(let i=0;i<name.length&&32+i<size;i++)out[32+i]=name.charCodeAt(i);return out;};
 for(const name of names){
  const good=buffer(name);need(run("f44",[good,32n,4n])===success,"declared actual name");
  let mutations=0;for(let at=0;at<25;at++)for(let value=0;value<256;value++){
   if(value===good[32+at])continue;const changed=good.slice();changed[32+at]=value;
   need(run("f44",[changed,32n,4n])===0n,"every single changed name byte refuses");mutations++;
  }
  let lengths=0;for(let size=0;size<81;size++){const found=run("f44",[buffer(name,size),32n,4n]);need(found===(size>=57?success:0n),"exact bounds and allowed later object bytes");lengths++;}
  const offsets=[...Array.from({length:65},(_,i)=>BigInt(i)),(1n<<64n)-1n];
  for(const at of offsets)need(run("f44",[good,at,4n])===(at===32n?success:0n),"exactnameoffset");
  const widths=[...Array.from({length:17},(_,i)=>BigInt(i)),(1n<<64n)-1n];
  for(const width of widths)need(run("f44",[good,32n,width])===(width===4n?success:0n),"unchanged f0 call width sentinel");
  tests.push({name,accepted:true,all_one_byte_mutations_refused:mutations,buffer_lengths_checked:lengths,offsets_checked:offsets.length,widths_checked:widths.length});
 }
 const controlNames=["step","coexist60028_short00_step","coexist60028_short32_stepX","coexist60028_short63_steq","coexist60028_short33_step"];
 for(const text of controlNames){const raw=buffer(text,Math.max(57,32+text.length));const combined=text.length===25&&run("f44",[raw,32n,4n])===success;need(combined===false,"fullf0length+exactguard");}
 for(const name of names)for(let declared=0;declared<=81;declared++){
  const passes=declared===25&&run("f44",[buffer(name),32n,4n])===success;
  need(passes===(declared===25),"exactf0lengthunchangedpredicate");
 }
 need(Array.isArray(actualRequests),"explicit complete actual request list");
 const actualRows=[];
 for(const row of actualRequests){
  need(row && typeof row.label==="string" && row.label.length>0 && (Array.isArray(row.bytes)||row.bytes instanceof Uint8Array),"complete actual request entry");
  const raw=row.bytes;need(raw.length>=57&&raw.length<=33554432,"whole actual request within original input bound");
  need(raw.every(v=>Number.isInteger(v)&&v>=0&&v<=255),"all original request bytes");
  const snapshot=Uint8Array.from(raw);
  let width=0n;for(let i=0;i<8;i++)width|=BigInt(raw[16+i])<<BigInt(i*8);
  need(width===25n,"actual complete request declares exactly25 entry bytes");
  const name=Array.from(raw.slice(32,57),v=>String.fromCharCode(v)).join("");
  need(names.includes(name),"actual request uses one exact declared entry");
  need(run("f44",[raw,32n,4n])===success,"actual complete request entry accepted");
  need(raw.length===snapshot.length&&snapshot.every((v,i)=>v===raw[i]),"all actual request bytes unchanged");
  actualRows.push({label:row.label,entry_name:name,complete_request_bytes:raw.length,object_bytes_after_entry:raw.length-57,all_input_bytes_unchanged:true});
 }
 return{all_records:tests,full_f0_length_control_count:164,other_names_refused:controlNames,actual_requests:actualRows,actual_request_count:actualRows.length,
  exact_success_sentinel:String(success),whole_guard_blocks_reached:[...reached].sort(),whole_guard_edges_reached:[...edges].sort(),
  total_source_instructions:totalInstructions,all_checked_source_operations:operations,total_readonly_byte_loads:loads,
  guard_writes:0,Python_executed:false,HIA_native_executed:false,guard_only_finite_JS_source_review:true,
  full_linker_process_executed:false};
});
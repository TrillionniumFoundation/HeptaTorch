function checkExternalOwner(input,hash){
 const need=(v,m)=>{if(!v)throw Error(m)},pin=s=>hash(s),R=JSON.parse(input.relation),before=R.before.whole_utf8,after=R.after.whole_utf8,getter=input.getter;
 need(pin(input.relation).git_blob_sha==="63e774885ce03b351dd33099f98cfd5dcc7d05eb","whole original relation");
 need(pin(getter).git_blob_sha==="f82267f549e8a6375806f8cda38bda1acc536227","whole fixed original getter");
 const simple=p=>({bytes:p.bytes,sha256:p.sha256}),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 need(eq(simple(pin(before)),{bytes:R.before.bytes,sha256:R.before.sha256})&&eq(simple(pin(after)),{bytes:R.after.bytes,sha256:R.after.sha256}),"whole source endpoints");
 let derived=before;const steps=[];
 for(const step of R.steps){
  need(eq(simple(pin(derived)),step.before)&&derived.slice(step.offset,step.offset+step.before_utf8.length)===step.before_utf8,"whole forward step");
  derived=derived.slice(0,step.offset)+step.after_utf8+derived.slice(step.offset+step.before_utf8.length);
  need(eq(simple(pin(derived)),step.after),"whole forward output");steps.push(step);
 }
 need(derived===after&&steps.length===4,"all four complete forward steps");
 for(const step of [...steps].reverse()){need(derived.slice(step.offset,step.offset+step.after_utf8.length)===step.after_utf8,"whole inverse extent");derived=derived.slice(0,step.offset)+step.before_utf8+derived.slice(step.offset+step.after_utf8.length);}
 need(derived===before,"whole inverse");
 const split=s=>{let ms=[...s.matchAll(/^block ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\)\n/gm)];return Object.fromEntries(ms.map((m,i)=>[m[1],s.slice(m.index,i+1<ms.length?ms[i+1].index:s.length)]))};
 const a=split(after),b=split(before);need(eq(Object.keys(a),Object.keys(b))&&Object.keys(a).filter(n=>a[n]!==b[n]).join(",")==="life_owner_scan","entire identical block graph outside scan");
 need(before.split("\n")[0]===after.split("\n")[0],"complete public ABI and entry");
 const oldUsage={};for(const n of ["life_owner_scan_x49","life_owner_scan_x52"]){let refs=[...before.matchAll(new RegExp("\\b"+n+"\\b","g"))];need(refs.length===2&&!new RegExp("\\b"+n+"\\b").test(after),"whole-function old word only definition and equality");oldUsage[n]=refs.map(m=>m.index);}
 function declarations(s){
  const seen=new Map(),rows=[];for(const l of s.split("\n")){
   let part;if(l.startsWith("block ")){let m=/^block \w+\(([^)]*)\)$/.exec(l);need(m,"whole block");part=m[1];}else if(l.startsWith("  ")&&l.includes(" = ")){part=l.split(" = ")[0].trim();if(part==="_")continue;if(part.startsWith("(")){need(part.endsWith(")"),"tuple declaration");part=part.slice(1,-1);}}else continue;
   for(const t of part?part.split(","):[]){let m=/^(\w+):(\w+)$/.exec(t.trim());need(m,"typed declaration");if(m[1]==="_")continue;need(!seen.has(m[1]),"full-function unique SSA declaration "+m[1]);seen.set(m[1],m[2]);rows.push({name:m[1],type:m[2]});}
  }return rows;
 }
 const oldDecl=declarations(before),newDecl=declarations(after);
 const MASK=(1n<<64n)-1n;
 const typeWidth=t=>({u8:8,u64:64,usize:64})[t];
 const scalar=(t,n)=>({type:t,constant:BigInt(n)});
 const bitValue=(t,n)=>({type:t,bits:Array.from({length:typeWidth(t)},(_,i)=>((BigInt(n)>>BigInt(i))&1n)?true:[])});
 const bits=v=>v.bits||bitValue(v.type,v.constant).bits;
 const or=(x,y)=>x===true||y===true?true:[...new Map([...x,...y].map(v=>[JSON.stringify(v),v])).values()].sort((p,q)=>JSON.stringify(p).localeCompare(JSON.stringify(q)));
 function evalStraight(lines,initial){
  const regs=new Map(Object.entries(initial)),events=[],shifts=[];let read=0,result=null;
  for(const line of lines){
   if(!line.trim()||line.startsWith("fn ")||line.startsWith("block ")||line==="end")continue;
   if(line.startsWith("  ret(")){const m=/^  ret\((\w+)\)$/.exec(line);need(m,"one full getter return");result=regs.get(m[1]);continue;}
   const m=/^  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);need(m,"complete typed straight instruction "+line);
   const [,name,type,op,args,metadata]=m,aa=args?args.split(",").map(n=>{need(regs.has(n),"defined local operand "+n);return regs.get(n)}):[],meta=metadata?JSON.parse(metadata):{};
   need(!regs.has(name),"single local definition "+name);let v;
   if(op==="const"){need(Object.keys(meta).join()==="value"&&Number.isInteger(meta.value)&&BigInt(meta.value)>=0n&&BigInt(meta.value)<(1n<<BigInt(typeWidth(type))),"typed constant");v=scalar(type,meta.value);}
   else if(op==="call"){need(type==="u64"&&meta.function==="object_address"&&Object.keys(meta).length===1&&aa[0].type==="mutbuf"&&aa[1].logical==="L","exact same address callee/arguments");events.push({event:"call",callee:"object_address",state:"S",logical:"L"});v={type,address:0n};}
   else if(op==="int.add.wrap"){need(aa.length===2&&aa[0].type===type&&aa[1].type===type&&aa[1].constant!==undefined,"well-typed constant advance");v=aa[0].address!==undefined?{type,address:(aa[0].address+aa[1].constant)&MASK}:scalar(type,(aa[0].constant+aa[1].constant)&MASK);}
   else if(op==="int.cast"){
    need(aa.length===1&&eq(meta,{mode:"wrap"}),"exact wrapping cast");const x=aa[0];need(typeWidth(type)!==undefined&&typeWidth(x.type)!==undefined,"integer cast types");
    if(x.address!==undefined){need(type==="usize"&&x.type==="u64","exact x86_64 address cast");v={type,address:x.address};}
    else if(x.constant!==undefined)v=scalar(type,x.constant&((1n<<BigInt(typeWidth(type)))-1n));
    else {need(type==="u64"&&x.type==="u8","original byte zero extension");v={type,bits:[...x.bits,...Array(56).fill(null).map(()=>[])]};}
   }else if(op==="buffer.load"){need(type==="u8"&&aa[0].type==="mutbuf"&&aa[1].type==="usize"&&aa[1].address!==undefined,"typed single byte read");events.push({event:"load",offset:aa[1].address.toString()});v={type,bits:Array.from({length:8},(_,i)=>[[read,i,0]])};read++;}
   else if(op==="bit.or"||op==="bit.xor"){
    need(aa.length===2&&aa.every(x=>x.type===type),"same-width bitwise operands");const [x,y]=aa.map(bits);need(x.length===typeWidth(type)&&y.length===x.length,"complete bit width");
    if(op==="bit.or")v={type,bits:x.map((p,i)=>or(p,y[i]))};
    else v={type,bits:x.map((p,i)=>{need(y[i]===true||y[i].length===0,"constant XOR right operand");if(y[i]!==true)return p;need(Array.isArray(p)&&p.length===1,"one original data bit before XOR");return [[p[0][0],p[0][1],p[0][2]^1]];})};
   }else if(op==="int.shl.checked"){
    need(type==="u64"&&aa.length===2&&aa[0].type==="u64"&&aa[1].type==="u64"&&aa[1].constant!==undefined,"typed checked shift");let shift=Number(aa[1].constant),x=bits(aa[0]);need(shift>=0&&shift<64,"valid checked shift count");need(x.slice(64-shift).every(v=>Array.isArray(v)&&v.length===0),"no shifted-out nonzero bit for every byte value");shifts.push(shift);v={type,bits:[...Array(shift).fill(null).map(()=>[]),...x].slice(0,64)};
   }else throw Error("unexpected symbolic operation "+op);
   regs.set(name,v);
  }return {regs,events,shifts,reads:read,result};
 }
 function constraints(v,target){
  let out=new Map(),bb=bits(v);need(bb.length===typeWidth(v.type),"full result width");
  for(let i=0;i<bb.length;i++){const want=Number((BigInt(target)>>BigInt(i))&1n),x=bb[i];if(x===true){need(want===1,"constant target consistency");continue;}if(!x.length){need(want===0,"zero target consistency");continue;}need(!want||x.length===1,"OR target one must have singleton bit");for(const [byte,bit,neg]of x){const key=byte*8+bit,value=want^neg;need(!out.has(key)||out.get(key)===value,"consistent bit assignment");out.set(key,value);}}
  return [...out].sort((x,y)=>x[0]-y[0]);
 }
 const old=evalStraight(getter.trimEnd().split("\n"),{v0:{type:"mutbuf",buffer:"S"},v1:{type:"u64",logical:"L"}});
 need(old.reads===8&&old.result.type==="u64"&&eq(old.shifts,[0,8,16,24,32,40,48,56]),"complete old eight-byte assembly");
 const pairs=[];
 for(const [label,target,arg,word,cmp,constname] of [["external_active",1,"life_owner_scan_x48","life_owner_scan_x49","life_owner_scan_x54","life_owner_scan_x53"],["external_kind",63325,"life_owner_scan_x51","life_owner_scan_x52","life_owner_scan_x56","life_owner_scan_x55"]]){
  const lines=a.life_owner_scan.split("\n").filter(l=>l.startsWith("  "+label+"_"));
  const fresh=evalStraight(lines,{life_owner_scan_l_s:{type:"mutbuf",buffer:"S"},[arg]:{type:"u64",logical:"L"}});
  const c0=constraints(old.result,target),c1=constraints(fresh.regs.get(label+"_fold7"),0);
  need(c0.length===64&&eq(c0,c1),"complete64bit equality condition");
  need(fresh.reads===8&&eq(old.events,fresh.events),"same ordered opaque-address call and all eight byte reads");
  need(b.life_owner_scan.includes("  "+constname+':u64 = const() {"value":'+target+"}\n")&&b.life_owner_scan.includes("  "+cmp+":bool = compare.eq("+word+","+constname+")\n"),"actual old typed equality");
  need(a.life_owner_scan.includes("  "+cmp+":bool = compare.eq("+label+"_fold7,"+label+"_zero)\n")&&fresh.regs.get(label+"_zero").constant===0n,"actual new typed zero equality");
  pairs.push({label,target,original_checked_shifts:old.shifts,all_checked_shifts_nontrapping:true,ordered_events:fresh.events,complete_constraints:c0,first_trap_event_prefixes:Array.from({length:10},(_,i)=>fresh.events.slice(0,i))});
 }
 const block=a.life_owner_scan,position0=block.indexOf("external_active_physical:"),position1=block.indexOf("external_kind_physical:"),end0=block.indexOf("external_active_byte7:"),end1=block.indexOf("external_kind_byte7:"),branch=block.indexOf("  branch ");
 need(position0<end0&&end0<position1&&position1<end1&&end1<branch,"all active reads before all kind reads before branch, no short circuit");
 return {schema:"heptatorch.external-owner.precision-independent-typed-bit-review.v1",status:"PASS_LOCAL_TYPED_SOURCE_RELATIONS_ONLY",whole_relation:pin(input.relation),getter:pin(getter),before:pin(before),after:pin(after),whole_inverse:true,original_ABI_equal:true,only_changed_block:"life_owner_scan",old_word_uses:oldUsage,old_declarations:oldDecl,new_declarations:newDecl,groups:pairs,all128data_bits:true,all16ordered_reads:true,usize_bits_assumption:64,native_executed:false,whole395_model_rerun:false,full_native_callframe_or_stack_equivalence:false,qualification_inherited:false};
}
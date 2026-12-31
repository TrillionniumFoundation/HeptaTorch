function symbolicSoUget(source){
 const M=(1n<<64n)-1n,need=(x,m)=>{if(!x)throw Error(m);},A=(a,c)=>({kind:'address',a:a&M,c:c&M}),W=b=>({kind:'word',bits:b}),env=new Map([['v0',{kind:'owner'}],['v1',A(1n,0n)]]),events=[],trace=[];
 const widths={u8:8,u64:64,usize:64};
 function word(v,width){if(v.kind==='word')return W(Array.from({length:width},(_,i)=>v.bits[i]||[]));need(v.kind==='address'&&v.a===0n,'constant bit vector');return W(Array.from({length:width},(_,i)=>(v.c>>BigInt(i))&1n?['1']:[]));}
 function value(n){need(env.has(n),'defined source register '+n);return env.get(n);}
 const lines=source.split('\n');need(lines[0]==='fn so_uget(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)'&&lines[1]==='block b0(v0:mutbuf,v1:u64)'&&lines.at(-2)==='end'&&lines.at(-1)==='','entire one-block source grammar');
 let returned=null,operations=0;
 for(const line of lines.slice(2,-2)){
  const ret=/^  ret\((\w+)\)$/.exec(line);if(ret){need(returned===null,'one complete return');returned=word(value(ret[1]),64);trace.push({return_register:ret[1]});continue;}
  need(returned===null,'no source instructions after return');
  const m=/^  (\w+):(u8|u64|usize) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);need(m,'complete supported source instruction '+line);const [,dest,type,op,args,metaRaw]=m,meta=metaRaw?JSON.parse(metaRaw):{},names=args?args.split(','):[],v=names.map(value);need(!env.has(dest),'SSA definition');let out;
  if(op==='const'){need(!v.length&&Object.keys(meta).length===1&&Number.isSafeInteger(meta.value)&&meta.value>=0,'exact source constant');out=A(0n,BigInt(meta.value));need(out.c<(1n<<BigInt(widths[type])),'typed constant range');}
  else if(op==='int.add.wrap'){need(v.length===2&&!Object.keys(meta).length&&(type==='u64'||type==='usize')&&v.every(x=>x.kind==='address'),'whole modular address addition');out=A(v[0].a+v[1].a,v[0].c+v[1].c);}
  else if(op==='int.cast'){need(v.length===1&&JSON.stringify(meta)==='{"mode":"wrap"}','exact wrapping cast');if(v[0].kind==='address'){need(widths[type]===64,'no dynamic address truncation');out=A(v[0].a,v[0].c);}else out=word(v[0],widths[type]);}
  else if(op==='buffer.load'){need(v.length===2&&type==='u8'&&!Object.keys(meta).length&&v[0].kind==='owner'&&v[1].kind==='address','exact ordered byte load');const address={coefficient:v[1].a.toString(),constant:v[1].c.toString(),modulus:'18446744073709551616'};events.push({operation:'buffer.load',owner:'v0',address});const key=address.coefficient+'*v1+'+address.constant;out=W(Array.from({length:8},(_,i)=>['byte('+key+').bit'+i]));}
  else if(op==='int.shl.checked'){need(v.length===2&&type==='u64'&&!Object.keys(meta).length&&v[1].kind==='address'&&v[1].a===0n&&v[1].c<64n,'checked source shift always in range');const n=Number(v[1].c),bits=word(v[0],64).bits;out=W(Array.from({length:64},(_,i)=>i<n?[]:bits[i-n]));}
  else if(op==='bit.or'){need(v.length===2&&type==='u64'&&!Object.keys(meta).length,'exact whole word OR');const a=word(v[0],64).bits,b=word(v[1],64).bits;out=W(a.map((q,i)=>q.includes('1')||b[i].includes('1')?['1']:[...new Set([...q,...b[i]])].sort()));}
  else throw Error('unsupported source opcode '+op);
  env.set(dest,out);operations++;trace.push({destination:dest,type,operation:op,args:names,result:out.kind==='address'?{kind:'affine_mod2_64',coefficient:out.a.toString(),constant:out.c.toString()}:{kind:'exact_unsigned_bits',bits:out.bits}});
 }
 need(returned!==null,'complete final source return');return {ordered_loads:events,return_bits:returned.bits,operations,full_instruction_trace:trace,pointer_bits:64,all_pure_checked_shifts_proved_in_range:true,stores:0,external_calls:0};
}

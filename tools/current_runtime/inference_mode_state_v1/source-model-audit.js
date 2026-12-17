"use strict";
// Static authoring check only. Real native execution is a separate required gate.
function audit(source) {
  const U = (1n << 64n) - 1n;
  const lines = source.split("\n");
  const functions = new Map(), coverage = new Map();
  let fn = null, block = null;
  const names = value => value.trim() === "" ? [] : value.split(",").map(x => x.trim());
  const params = value => names(value).map(x => {
    const m = /^([A-Za-z_][A-Za-z_0-9]*):(u64|bool)$/.exec(x);
    if (!m) throw Error("parameter: " + x);
    return {name:m[1],type:m[2]};
  });
  const exported = /^exports\(([^)]*)\)$/.exec(lines[1]);
  if (!exported) throw Error("whole export declaration");
  for (let i = 2; i < lines.length; i++) {
    const line = lines[i].trim();
    if (!line) continue;
    let m;
    if ((m = /^fn (\w+)\(([^)]*)\) -> \(u64\) effects\(trap\) entry\((\w+)\)$/.exec(line))) {
      if (fn || functions.has(m[1])) throw Error("unique complete function");
      fn = {name:m[1],params:params(m[2]),entry:m[3],blocks:new Map()};
      functions.set(fn.name,fn); block = null;
    } else if ((m = /^block (\w+)\(([^)]*)\)$/.exec(line))) {
      if (!fn || fn.blocks.has(m[1])) throw Error("unique function-local block");
      block = {name:m[1],params:params(m[2]),instructions:[]};
      fn.blocks.set(block.name,block);
    } else if (line === "end") {
      if (!fn || !block) throw Error("complete function end");
      fn = block = null;
    } else {
      if (!fn || !block) throw Error("instruction outside block");
      block.instructions.push({text:line,line:i+1});
    }
  }
  if (fn || functions.size !== 9 || names(exported[1]).join(",") !== [...functions.keys()].join(",")) throw Error("whole nine-export module");
  for (const f of functions.values()) {
    const defined = new Set();
    const add = name => {if (defined.has(name)) throw Error("function-global SSA definition uniqueness: "+f.name+"."+name);defined.add(name);};
    for (const p of f.params) add(p.name);
    const entry = f.blocks.get(f.entry);
    if (!entry || JSON.stringify(entry.params)!==JSON.stringify(f.params)) throw Error("exact function and entry signature");
    for (const b of f.blocks.values()) {
      if (b.name!==f.entry) for (const p of b.params) add(p.name);
      for (const ins of b.instructions) {
        const assignment=/^(\w+):(u64|bool) = /.exec(ins.text);
        if (assignment) add(assignment[1]);
      }
    }
  }
  const hit = name => coverage.set(name,(coverage.get(name)||0)+1);
  function execute(name,args,depth=0) {
    if (depth > 8) throw Error("unexpected recursive source");
    const f=functions.get(name);
    if (!f || f.params.length!==args.length || args.some(v=>typeof v!=="bigint"||v<0n||v>U)) throw Error("typed call");
    hit("function:"+name);
    let next=f.entry, values=args, steps=0;
    for (;;) {
      const b=f.blocks.get(next);
      if (!b || b.params.length!==values.length) throw Error("block arguments");
      hit("block:"+name+"."+next);
      const env=new Map(b.params.map((p,i)=>[p.name,values[i]]));
      const read = x => {if(!env.has(x))throw Error("undefined SSA "+x);return env.get(x);};
      let transferred=false;
      for (const ins of b.instructions) {
        if (++steps>512) throw Error("source step bound");
        hit("line:"+ins.line);
        let m;
        if ((m=/^ret\((\w+)\)$/.exec(ins.text))) return read(m[1]);
        if ((m=/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(ins.text))) {
          const condition=read(m[1]);if(typeof condition!=="boolean")throw Error("bool branch");
          next=condition?m[2]:m[4];values=names(condition?m[3]:m[5]).map(read);
          hit("edge:"+name+"."+b.name+"."+next);transferred=true;break;
        }
        m=/^(\w+):(u64|bool) = ([a-z.]+)\(([^)]*)\)(.*)$/.exec(ins.text);
        if(!m||env.has(m[1]))throw Error("unique SSA operation: "+ins.text);
        const a=names(m[4]).map(read),op=m[3];let v;
        if(op==="const"){const c=/^ \{"value":([0-9]+)\}$/.exec(m[5]);if(!c||a.length)throw Error("exact integer constant");v=BigInt(c[1]);}
        else if(op==="call"){const c=/^ \{"function":"(\w+)"\}$/.exec(m[5]);if(!c)throw Error("whole call target");v=execute(c[1],a,depth+1);}
        else {
          if(m[5]||a.length!==2)throw Error("binary operation");
          const [x,y]=a;
          if(op==="compare.lt")v=x<y;
          else if(op==="compare.eq")v=x===y;
          else if(op==="compare.ge")v=x>=y;
          else if(op==="compare.ne")v=x!==y;
          else if(op==="bool.and")v=x&&y;
          else if(op==="bit.and")v=x&y;
          else if(op==="bit.or")v=x|y;
          else if(op==="int.sub.wrap")v=(x-y)&U;
          else if(op==="int.shl.checked"){if(y>=64n)throw Error("invalid shift");v=(x<<y)&U;}
          else if(op==="int.shr.checked"){if(y>=64n)throw Error("invalid shift");v=x>>y;}
          else throw Error("unsupported instruction "+op);
        }
        if(m[2]==="u64"?(typeof v!=="bigint"||v<0n||v>U):typeof v!=="boolean")throw Error("typed SSA result");
        env.set(m[1],v);
      }
      if(!transferred)throw Error("unterminated source block");
    }
  }
  const F=["default","get","set","open","close"].map(x=>x==="open"||x==="close"?"heptatorch_autograd_guard_"+x:"heptatorch_autograd_state_"+x);
  let checks=0;const groups={};
  function equal(group,index,args,want){const got=execute(F[index],args);if(got!==want)throw Error(group+": "+args+" got "+got+" expected "+want);checks++;groups[group]=(groups[group]||0)+1;return got;}
  const put=(s,f,v)=>{const bits=Array.from({length:6},(_,k)=>(s>>BigInt(k))&1n);bits[Number(f)]=v;return bits.reduce((z,b,k)=>z+b*(2n**BigInt(k)),0n);};
  equal("default",0,[],45n);
  const tokens=new Set();
  for(let s=0n;s<64n;s++)for(let f=0n;f<6n;f++){
    const old=(s/(2n**f))%2n;
    equal("all_getters",1,[s,f],old);
    for(let v=0n;v<2n;v++){
      const entered=put(s,f,v);
      equal("all_setters",2,[s,f,v],entered);
      const record=1024n+128n*f+64n*old+entered;tokens.add(record.toString());
      equal("all_guard_opens",3,[s,f,v],record);
      for(let current=0n;current<64n;current++)equal("all_guard_restores",4,[current,record],put(current,f,old));
    }
  }
  if(tokens.size!==768)throw Error("all well-formed records exactly reachable");
  for(let s=0n;s<66n;s++)for(let record=0n;record<2050n;record++){
    const field=(record/128n)%8n,old=(record/64n)%2n;
    equal("complete_small_record_domain",4,[s,record],s<64n&&record>=1024n&&record<2048n&&field<6n?put(s,field,old):U);
  }
  const boundaries=[0n,1n,2n,5n,6n,7n,63n,64n,65n,127n,128n,255n,256n,1023n,1024n,1791n,1792n,2047n,2048n,2049n,65535n,65536n,2n**31n-1n,2n**31n,2n**32n-1n,2n**32n,2n**53n-1n,2n**53n,2n**63n-1n,2n**63n,U-1n,U];
  for(const s of boundaries)for(const f of boundaries){
    equal("u64_getter_edges",1,[s,f],s<64n&&f<6n?(s/(2n**f))%2n:U);
    equal("u64_record_edges",4,[s,f],s<64n&&f>=1024n&&f<2048n&&(f/128n)%8n<6n?put(s,(f/128n)%8n,(f/64n)%2n):U);
    for(const v of boundaries){
      const valid=s<64n&&f<6n&&v<2n,changed=valid?put(s,f,v):U;
      equal("u64_setter_edges",2,[s,f,v],changed);
      equal("u64_open_edges",3,[s,f,v],valid?1024n+128n*f+64n*((s/(2n**f))%2n)+changed:U);
    }
  }
  // Independent bit-list model, never a runtime C10 oracle.
  const I=["validate","word","restore","constant"].map(x=>"heptatorch_inference_mode_"+x);
  const bitword = bits => bits.reduce((value,bit,index)=>value+(bit?2n**BigInt(index):0n),0n);
  const bits = value => Array.from({length:64},(_,bit)=>(value/(2n**BigInt(bit)))%2n===1n);
  const constants=[bitword(Array.from({length:64},(_,bit)=>bit===34)),
                   bitword(Array.from({length:64},(_,bit)=>bit>=35&&bit<=37)),
                   bitword([false,true,false,false,false,true]),
                   bitword([true,false,true,true,false,true])];
  const inferenceWord=(value,mode,selector)=>{
    if(mode>=2n||selector>=3n||(selector===0n&&value>=64n))return U;
    if(selector===0n)return constants[mode===1n?2:3];
    const result=bits(value);
    if(selector===1n)result[34]=mode===0n;
    else for(let k=35;k<=37;k++)result[k]=mode===1n;
    return bitword(result);
  };
  const status=(flags,mode,selector)=>flags<64n&&mode<2n&&selector<3n?0n:U;
  let inferenceChecks=0;
  function iequal(group,index,args,want){
    const got=execute(I[index],args);if(got!==want)throw Error(group+": "+args+" got "+got+" expected "+want);
    checks++;inferenceChecks++;groups[group]=(groups[group]||0)+1;return got;
  }
  const edge=[...boundaries,3n,4n],basis=[0n,U,0x5555555555555555n,0xaaaaaaaaaaaaaaaan,
    ...Array.from({length:64},(_,k)=>1n<<BigInt(k)),
    ...Array.from({length:64},(_,k)=>U^(1n<<BigInt(k)))];
  for(const selector of edge)iequal("inference_constant_edges",3,[selector],selector<4n?constants[Number(selector)]:U);
  for(const value of edge)for(const mode of edge)for(const selector of edge){
    iequal("inference_validate_edges",0,[value,mode,selector],status(value,mode,selector));
    iequal("inference_word_edges",1,[value,mode,selector],inferenceWord(value,mode,selector));
  }
  for(const value of [...edge,...basis])for(const selector of edge)
    iequal("inference_restore_edges",2,[value,selector],
      selector<3n&&(selector!==0n||value<64n)?value:U);
  for(let flags=0n;flags<64n;flags++)for(let mode=0n;mode<2n;mode++)for(let selector=0n;selector<3n;selector++)
    iequal("inference_validate_all_flags",0,[flags,mode,selector],0n);
  let seed=0x1020304050607080n;
  for(let k=0;k<4096;k++){seed=(seed*6364136223846793005n+1442695040888963407n)&U;
    for(let mode=0n;mode<2n;mode++)for(let selector=1n;selector<3n;selector++)
      iequal("inference_full_u64_generated",1,[seed,mode,selector],inferenceWord(seed,mode,selector));
  }
  for(const value of basis)for(let mode=0n;mode<2n;mode++)for(let selector=1n;selector<3n;selector++)
    iequal("inference_all_single_bit_and_complement_keysets",1,[value,mode,selector],inferenceWord(value,mode,selector));
  let completeTriples=0;
  for(let flags=0n;flags<64n;flags++)for(let k=0;k<basis.length;k++)for(let outer=0n;outer<2n;outer++)for(let inner=0n;inner<2n;inner++){
    const start=[flags,basis[k],basis[(k*17+11)%basis.length]],saved=start.slice();
    let state=start.slice();
    const enter=mode=>{iequal("inference_nested_validate",0,[state[0],mode,0n],0n);
      state=state.map((value,selector)=>iequal("inference_nested_enter",1,[value,mode,BigInt(selector)],inferenceWord(value,mode,BigInt(selector))));};
    enter(outer);const mid=state.slice();enter(inner);
    state=[(flags*7n+BigInt(k)+3n*outer+5n*inner)%64n,~start[1]&U,~start[2]&U];
    state=mid.map((value,selector)=>iequal("inference_nested_restore_inner",2,[value,BigInt(selector)],value));
    if(state.some((v,i)=>v!==mid[i]))throw Error("complete inner restore");
    state=saved.map((value,selector)=>iequal("inference_nested_restore_outer",2,[value,BigInt(selector)],value));
    if(state.some((v,i)=>v!==saved[i]))throw Error("complete outer restore");
    completeTriples++;
  }
  for(const f of functions.values())for(const b of f.blocks.values())for(const ins of b.instructions)if(!coverage.has("line:"+ins.line))throw Error("unreached instruction "+ins.line);
  return {schema:"heptatorch.inference-mode-state.source-model.v1",status:"PASS_STATIC_SOURCE_MODEL_ONLY",native_execution:false,global_ssa_definition_uniqueness:true,functions:functions.size,blocks:[...functions.values()].reduce((n,f)=>n+f.blocks.size,0),reachable_guard_records:tokens.size,original_checks:checks-inferenceChecks,inference_checks:inferenceChecks,complete_nested_triples:completeTriples,checked_constants:constants.map(String),checks,groups,coverage:Object.fromEntries(coverage)};
}
if(typeof module!=="undefined") module.exports={audit};

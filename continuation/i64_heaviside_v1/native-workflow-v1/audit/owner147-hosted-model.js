function reviewOwner147Model(raw, plan, selectedCases) {
  const fail = message => { throw new Error(message); };
  const need = (condition, message) => { if (!condition) fail(message); };
  const start = raw.indexOf("fn step_impl("), end = raw.indexOf("\nend\n", start);
  need(start >= 0 && end > start, "complete step_impl");
  const body = raw.slice(start,end+5), heads=[...body.matchAll(/^block ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\)$/gm)], blocks={};
  for(let i=0;i<heads.length;i++){
    const m=heads[i];if(!(m[1].startsWith("readonly_query_")||m[1]==="commit"))continue;
    blocks[m[1]]={params:m[2]?m[2].split(",").map(p=>p.split(":")[0]):[],lines:body.slice(m.index+m[0].length+1,i+1<heads.length?heads[i+1].index:body.lastIndexOf("\nend\n")).split("\n").map(x=>x.trim()).filter(Boolean)};
  }
  need(Object.keys(blocks).length===14,"complete14 classifier blocks");
  const mask=(1n<<64n)-1n;
  const read64=(bytes,at)=>{let out=0n;const n=Number(at);need(n>=0&&n+8<=bytes.length,"bounded request word");for(let i=0;i<8;i++)out|=BigInt(bytes[n+i])<<BigInt(8*i);return out;};
  const write64=(bytes,at,value)=>{let v=BigInt(value)&mask;for(let i=0;i<8;i++)bytes[at+i]=Number(v>>BigInt(8*i)&255n);};
  const results=[];
  for(const c of selectedCases){
    const commands=[];for(let k=0;k<(c.repeat||1);k++)commands.push(...c.commands.map(x=>x.slice()));
    const tail=c.append_hex||"",unpad=32+64*commands.length+tail.length/2,length=Math.max(unpad,c.pad_to||0);
    let packet=new Uint8Array(length);const magic=c.magic||"HTORCH03";need(magic.length===8,"eight magic bytes");
    for(let i=0;i<8;i++)packet[i]=magic.charCodeAt(i);
    write64(packet,8,c.count_override===undefined?commands.length:c.count_override);write64(packet,16,c.declared_override===undefined?length:c.declared_override);write64(packet,24,c.header_reserved||0);
    commands.forEach((words,n)=>{for(let j=0;j<8;j++)write64(packet,32+64*n+8*j,words[j]===undefined?0:words[j]);});
    for(let k=0;k<tail.length;k+=2)packet[32+64*commands.length+k/2]=parseInt(tail.slice(k,k+2),16);
    if(c.truncate_to!==undefined)packet=packet.slice(0,c.truncate_to);
    const oldLength=c.original_length===undefined?plan.default_original_length:c.original_length,trialLength=c.trial_length===undefined?oldLength:c.trial_length;
    const old={role:"original",raw:Uint8Array.from({length:oldLength},(_,i)=>(i*17+3)&255),dropped:false};
    const trial={role:"trial",raw:Uint8Array.from({length:trialLength},(_,i)=>(i*17+3)&255),dropped:false};
    for(const n of c.trial_flips||[]){need(n>=0&&n<trialLength,"fixture flip bounded");trial.raw[n]^=1;}
    const oldCopy=Array.from(old.raw),trialCopy=Array.from(trial.raw),work={role:"work",raw:new Uint8Array(),dropped:false};
    const handles=JSON.parse(JSON.stringify(plan.default_handles));for(const [h,v]of Object.entries(c.handle_overrides||{})){need(handles[h],"existing handle fixture");Object.assign(handles[h],v);}
    const values=new Map([["8",BigInt(plan.node_limit)]]),slots=new Map(),descriptors=new Map();
    for(const row of Object.values(handles)){slots.set(String(BigInt(row.slot)+48n),BigInt(row.node));descriptors.set(String(row.node),BigInt(row.descriptor));for(const [offset,key]of[[576,"dtype"],[32,"requires_grad"],[40,"history"]])values.set(String(BigInt(row.descriptor)+BigInt(offset)),BigInt(row[key]));}
    const calls={},visits={},dropped=[];
    const bytes=x=>x instanceof Uint8Array?x:x.raw;
    function invoke(name,a){
      calls[name]=(calls[name]||0)+1;
      if(name==="getr")return read64(bytes(a[0]),a[1]);
      if(name==="so_slot_lookup"){need(a[0]===trial&&a[1]===1n,"trial lookup");return BigInt(handles[String(a[2])]?.slot||0);}
      if(name==="so_uget"){need(a[0]===trial&&slots.has(String(a[1])),"fixture slot");return slots.get(String(a[1]));}
      if(name==="getw"){need(a[0]===trial&&values.has(String(a[1])),"fixture word");return values.get(String(a[1]));}
      if(name==="dptr"){need(a[0]===trial&&descriptors.has(String(a[1])),"fixture descriptor");return descriptors.get(String(a[1]));}
      fail("unexpected callee "+name);
    }
    let label="readonly_query_header",passed=[packet,old,trial,BigInt(plan.returned_output_bytes),work],result=null,steps=0;
    while(result===null){
      need(blocks[label],"known classifier block");const b=blocks[label];need(b.params.length===passed.length,"block arity");
      const env=Object.fromEntries(b.params.map((p,i)=>[p,passed[i]]));visits[label]=(visits[label]||0)+1;let transferred=false;
      const argsOf=s=>s?s.split(",").map(n=>{need(Object.prototype.hasOwnProperty.call(env,n),"defined source operand "+n);return env[n];}):[];
      for(const line of b.lines){
        need(++steps<=20000000,"original source step budget");
        let m=line.match(/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/);
        if(m){need(typeof env[m[1]]==="boolean","Boolean branch");const k=env[m[1]]?2:4;label=m[k];passed=argsOf(m[k+1]);transferred=true;break;}
        m=line.match(/^jump (\w+)\(([^)]*)\)$/);if(m){label=m[1];passed=argsOf(m[2]);transferred=true;break;}
        m=line.match(/^ret\(([^)]*)\)$/);if(m){result=argsOf(m[1]);transferred=true;break;}
        m=line.match(/^(.*?) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (.*))?$/);need(m,"instruction grammar");
        const [,lhs,op,names,attrs]=m,a=argsOf(names);let out;
        if(op==="const"){const n=attrs.match(/"value":(-?\d+)/);need(n,"exact integer constant");out=BigInt(n[1]);}
        else if(op==="call"){const n=attrs.match(/"function":"([^"]+)"/);need(n,"call attribute");out=invoke(n[1],a);}
        else if(op==="buffer.len")out=BigInt(bytes(a[0]).length);
        else if(op==="borrow.mut"||op==="borrow.read"){need(!a[0].dropped,"live loan");out=a[0];}
        else if(op==="loan.end"){need(a.length===1,"one loan");}
        else if(op==="owner.drop"){need(!a[0].dropped&&(a[0]===old||a[0]===trial),"one Owner drop");a[0].dropped=true;dropped.push(a[0].role);}
        else if(op==="buffer.load"){const p=Number(a[1]);need(p>=0&&p<bytes(a[0]).length,"bounded Owner byte");out=BigInt(bytes(a[0])[p]);}
        else if(op.startsWith("compare.")){const name=op.slice(8);out={eq:()=>a[0]===a[1],ne:()=>a[0]!==a[1],lt:()=>a[0]<a[1],le:()=>a[0]<=a[1],gt:()=>a[0]>a[1],ge:()=>a[0]>=a[1]}[name]();}
        else if(op==="select"){need(a.length===3&&typeof a[0]==="boolean","exact typed HIA select condition");out=a[0]?a[1]:a[2];}
        else if(op==="bool.and")out=a[0]&&a[1];
        else if(op==="bool.or")out=a[0]||a[1];
        else if(op==="bit.and")out=a[0]&a[1];
        else if(op==="bit.or")out=a[0]|a[1];
        else if(op==="int.cast")out=a[0];
        else if(op==="int.add.wrap")out=a[0]+a[1];
        else if(op==="int.sub.wrap")out=a[0]-a[1];
        else if(op==="int.mul.wrap")out=a[0]*a[1];
        else if(op==="int.div.checked"){need(a[1]!==0n,"checked divide");out=a[0]/a[1];}
        else if(op==="int.shr.checked"){need(a[1]>=0n&&a[1]<64n,"checked shift");out=a[0]>>a[1];}
        else fail("unsupported "+op);
        if(lhs!=="_"){const[n,kind]=lhs.split(":");if(["u64","u32","u8","usize"].includes(kind))out=BigInt(out)&((1n<<BigInt({u64:64,u32:32,u8:8,usize:64}[kind]))-1n);env[n]=out;}
      }
      need(transferred,"terminator");
    }
    const expected=c.expected==="preserve"?old:trial;
    need(result[0]===expected&&result[1]===BigInt(plan.returned_output_bytes),"actual source classifier selects the expected original return path and output byte count");
    need(JSON.stringify(dropped)===JSON.stringify(expected===old?["trial"]:["original"])&&!expected.dropped,"exact source-model ownership result");
    need(JSON.stringify(Array.from(old.raw))===JSON.stringify(oldCopy)&&JSON.stringify(Array.from(trial.raw))===JSON.stringify(trialCopy),"no Owner byte mutation");
    results.push({name:c.name,selected:c.expected,steps,visited:visits,calls});
  }
  return results;
}

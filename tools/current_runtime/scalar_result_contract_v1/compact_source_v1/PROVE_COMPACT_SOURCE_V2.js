function hashesASCII(s) {
  if ([...s].some(c => c.charCodeAt(0) > 127)) throw new Error("ASCII identity input required");
  const b = Array.from(s,c=>c.charCodeAt(0));
  function words(a) {
    const n=a.length, out=a.slice(); out.push(128);
    while(out.length%64!==56) out.push(0);
    const bits=BigInt(n)*8n;
    for(let i=7;i>=0;i--) out.push(Number((bits>>BigInt(i*8))&255n));
    const w=[]; for(let i=0;i<out.length;i+=4) w.push(((out[i]<<24)|(out[i+1]<<16)|(out[i+2]<<8)|out[i+3])>>>0);
    return w;
  }
  const hex=a=>a.map(x=>(x>>>0).toString(16).padStart(8,"0")).join("");
  const rol=(x,n)=>(x<<n)|(x>>>(32-n)), ror=(x,n)=>(x>>>n)|(x<<(32-n));
  function sha1(a) {
    const data=words(a),h=[0x67452301,0xefcdab89,0x98badcfe,0x10325476,0xc3d2e1f0];
    for(let p=0;p<data.length;p+=16){
      const w=data.slice(p,p+16); for(let i=16;i<80;i++)w[i]=rol(w[i-3]^w[i-8]^w[i-14]^w[i-16],1);
      let [a,b,c,d,e]=h;
      for(let i=0;i<80;i++){let f,k;if(i<20){f=(b&c)|(~b&d);k=0x5a827999;}else if(i<40){f=b^c^d;k=0x6ed9eba1;}else if(i<60){f=(b&c)|(b&d)|(c&d);k=0x8f1bbcdc;}else{f=b^c^d;k=0xca62c1d6;}
        const t=(rol(a,5)+f+e+k+w[i])>>>0;e=d;d=c;c=rol(b,30);b=a;a=t;
      }
      [a,b,c,d,e].forEach((v,i)=>h[i]=(h[i]+v)>>>0);
    } return hex(h);
  }
  function sha256(a) {
    const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
    const data=words(a),h=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19];
    for(let p=0;p<data.length;p+=16){
      const w=data.slice(p,p+16);
      for(let i=16;i<64;i++){const x=w[i-15],y=w[i-2];w[i]=(w[i-16]+(ror(x,7)^ror(x,18)^(x>>>3))+w[i-7]+(ror(y,17)^ror(y,19)^(y>>>10)))>>>0;}
      let [a,b,c,d,e,f,g,z]=h;
      for(let i=0;i<64;i++){const t1=(z+(ror(e,6)^ror(e,11)^ror(e,25))+((e&f)^(~e&g))+K[i]+w[i])>>>0,t2=((ror(a,2)^ror(a,13)^ror(a,22))+((a&b)^(a&c)^(b&c)))>>>0;z=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}
      [a,b,c,d,e,f,g,z].forEach((v,i)=>h[i]=(h[i]+v)>>>0);
    }return hex(h);
  }
  const header=Array.from("blob "+b.length+"\0",c=>c.charCodeAt(0));
  return {bytes:b.length,sha256:sha256(b),sha1:sha1(b),git_blob_sha:sha1(header.concat(b))};
}
function proveCompactSources(originalSource, candidateSource, inverseText) {
  "use strict";
  const MASK=(1n<<64n)-1n, W=1n<<64n;
  const assert=(v,m)=>{if(!v)throw new Error(m);};
  const stable=v=>JSON.stringify(v,(_,x)=>typeof x==="bigint"?x.toString():x);
  function named(raw){if(!raw)return [];return raw.split(",").map(x=>{const m=/^([A-Za-z_][A-Za-z0-9_]*):(u64|bool|readbuf|mutbuf)$/.exec(x);assert(m,"typed parameter");return {name:m[1],type:m[2]};});}
  function args(raw){return raw===""?[]:raw.split(",").map(x=>{assert(/^[A-Za-z_][A-Za-z0-9_]*$/.test(x),"argument token");return x;});}
  function parse(source){
    assert(source.endsWith("\n"),"whole source trailing LF");
    const lines=source.slice(0,-1).split("\n");
    assert(lines.shift()==="hia-asm.v1 hepta.hia.program.v8 purescalar_result_contract_v1","exact program header");
    const functions={}, order=[]; let cursor=0;
    while(cursor<lines.length){
      const first=cursor, header=lines[cursor++];
      const m=/^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\) -> \((u64)\) effects\(read,write,trap\) entry\(([A-Za-z_][A-Za-z0-9_]*)\)$/.exec(header);
      assert(m,"full function header: "+header);assert(!functions[m[1]],"unique function");
      const f={name:m[1],params:named(m[2]),result:m[3],entry:m[4],blocks:{},order:[]};let b=null;
      while(cursor<lines.length && lines[cursor]!=="end"){
        const line=lines[cursor++], bm=/^block ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)$/.exec(line);
        if(bm){assert(!f.blocks[bm[1]],"unique block");b={name:bm[1],params:named(bm[2]),code:[]};f.blocks[b.name]=b;f.order.push(b.name);continue;}
        assert(b && /^  \S/.test(line),"no skipped source line");
        let x=/^  ([A-Za-z_][A-Za-z0-9_]*):(u64|bool) = ([a-z][a-z0-9_.]*)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);
        if(x){
          const ins={kind:"assign",dest:x[1],type:x[2],op:x[3],args:args(x[4]),line};
          if(x[3]==="const"){
            const cm=/^\{"value":([0-9]+)\}$/.exec(x[5]||"");assert(cm,"exact integer constant");
            ins.value=BigInt(cm[1]);assert(ins.value<=MASK && !ins.args.length && ins.type==="u64","u64 exact constant");
          }else if(x[3]==="call"){
            const cm=/^\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}$/.exec(x[5]||"");assert(cm,"exact call metadata");ins.callee=cm[1];
          }else assert(x[5]===undefined,"unexpected instruction metadata");
          b.code.push(ins);continue;
        }
        x=/^  branch ([A-Za-z_][A-Za-z0-9_]*) ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\) ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)$/.exec(line);
        if(x){b.code.push({kind:"branch",condition:x[1],yes:x[2],yesargs:args(x[3]),no:x[4],noargs:args(x[5]),line});continue;}
        x=/^  jump ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)$/.exec(line);
        if(x){b.code.push({kind:"jump",target:x[1],args:args(x[2]),line});continue;}
        x=/^  ret\(([A-Za-z_][A-Za-z0-9_]*)\)$/.exec(line);
        assert(x,"unsupported whole instruction: "+line);b.code.push({kind:"ret",args:[x[1]],line});
      }
      assert(lines[cursor++]==="end","complete function end");
      assert(f.blocks[f.entry],"declared entry exists");
      assert(stable(f.params)===stable(f.blocks[f.entry].params),"entry parameter identity");
      f.text=lines.slice(first,cursor).join("\n")+"\n";functions[f.name]=f;order.push(f.name);
    }
    assert(order.length===12,"complete twelve functions");
    const ops=new Set(["const","call","compare.eq","compare.ne","compare.lt","compare.ge","compare.gt","compare.le","bool.and","bool.or","bool.not","select","bit.or","bit.and","int.add.wrap","int.sub.wrap","int.mul.wrap","int.shr.checked"]);
    const externals={runtime_default_scalar_dtype_valid:[["u64"],"u64"],runtime_default_scalar_dtype_get:[["mutbuf"],"u64"],putw:[["mutbuf","u64","u64"],"u64"],getr:[["readbuf","u64"],"u64"],scalartype3294_promote_types:[["u64","u64"],"u64"],terror:[["mutbuf","u64"],"u64"],scalartype3294_emit:[["mutbuf","u64","u64","u64","u64"],"u64"]};
    for(const f of Object.values(functions))for(const b of Object.values(f.blocks)){
      const env=new Map();for(const p of b.params){assert(!env.has(p.name),"unique block parameter");env.set(p.name,p.type);}
      const read=n=>{assert(env.has(n),"block-local definition: "+n);return env.get(n);};
      function target(name,values){const t=f.blocks[name];assert(t && values.length===t.params.length,"jump arity");values.forEach((v,i)=>assert(read(v)===t.params[i].type,"parallel block argument type"));}
      b.code.forEach((i,k)=>{
        assert(k===b.code.length-1 || i.kind==="assign","terminator is last");
        if(i.kind==="assign"){
          assert(ops.has(i.op),"supported instruction set");assert(!env.has(i.dest),"SSA result unique in block");
          const ts=i.args.map(read);
          if(i.op==="const")assert(ts.length===0,"constant arity");
          else if(i.op==="call"){
            const c=functions[i.callee],sig=c?[c.params.map(p=>p.type),c.result]:externals[i.callee];
            assert(sig && stable(sig[0])===stable(ts) && sig[1]===i.type,"complete call signature");
          }else if(i.op.startsWith("compare."))assert(stable(ts)==='["u64","u64"]'&&i.type==="bool","comparison types");
          else if(i.op.startsWith("bool."))assert(ts.length===(i.op==="bool.not"?1:2)&&ts.every(t=>t==="bool")&&i.type==="bool","boolean types");
          else if(i.op==="select")assert(ts.length===3&&ts[0]==="bool"&&ts[1]===ts[2]&&ts[1]===i.type,"select types");
          else assert(stable(ts)==='["u64","u64"]'&&i.type==="u64","word operation types");
          env.set(i.dest,i.type);
        }else if(i.kind==="branch"){assert(read(i.condition)==="bool","branch bool");target(i.yes,i.yesargs);target(i.no,i.noargs);}
        else if(i.kind==="jump")target(i.target,i.args);
        else assert(read(i.args[0])===f.result,"result type");
      });
      assert(b.code.length && b.code[b.code.length-1].kind!=="assign","complete block terminator");
    }
    return {functions,order,source};
  }
  function value(lo,hi,expr,type="u64",terms=null){
    assert(lo>=0n && hi>=lo && hi<=(type==="bool"?1n:MASK),"valid abstract bounds");
    return {lo,hi,expr:lo===hi?String(lo):expr,type,terms:lo===hi?null:terms};
  }
  const constant=n=>value(n,n,String(n));
  const bool=n=>value(n?1n:0n,n?1n:0n,n?"1":"0","bool");
  const dump=v=>v.type==="readbuf"?{type:v.type,expr:v.expr}:{type:v.type,lo:String(v.lo),hi:String(v.hi),expr:v.expr};
  const exact=v=>{assert(v.lo===v.hi,"abstract split required: "+v.expr);return v.lo;};
  function compare(op,a,b){
    if(op==="ne")return bool(exact(compare("eq",a,b))===0n);
    if(op==="ge")return bool(exact(compare("lt",a,b))===0n);
    if(op==="gt")return compare("lt",b,a);
    if(op==="le")return bool(exact(compare("lt",b,a))===0n);
    if(op==="eq"){
      if(a.expr===b.expr)return bool(true);
      if(a.hi<b.lo||b.hi<a.lo)return bool(false);
      if(a.lo===a.hi&&b.lo===b.hi)return bool(a.lo===b.lo);
    }else if(op==="lt"){
      if(a.hi<b.lo)return bool(true);
      if(a.lo>=b.hi)return bool(false);
    }else throw new Error("comparison opcode");
    throw new Error("abstract split required for "+op+" "+stable([dump(a),dump(b)]));
  }
  function operation(op,a){
    if(op.startsWith("compare."))return compare(op.slice(8),a[0],a[1]);
    if(op==="bool.not")return bool(exact(a[0])===0n);
    if(op==="bool.and")return bool(exact(a[0])===1n&&exact(a[1])===1n);
    if(op==="bool.or")return bool(exact(a[0])===1n||exact(a[1])===1n);
    if(op==="select")return exact(a[0])===1n?a[1]:a[2];
    if(op==="bit.or"){
      if(a[0].lo===0n&&a[0].hi===0n)return a[1];
      if(a[1].lo===0n&&a[1].hi===0n)return a[0];
      if(a.every(v=>v.lo===v.hi))return constant(a[0].lo|a[1].lo);
      const terms=Array.from(new Set(a.flatMap(v=>v.terms||[v.expr]))).sort();
      return value(a[0].lo>a[1].lo?a[0].lo:a[1].lo,MASK,stable(["or",...terms]),"u64",terms);
    }
    if(op==="int.add.wrap")return constant((exact(a[0])+exact(a[1]))&MASK);
    throw new Error("no abstract implementation for "+op);
  }
  function run(P,name,input,words={}){
    const context={steps:0,blocks:[],calls:[],reads:[]};
    function execute(n,values){
      const f=P.functions[n];assert(f && values.length===f.params.length,"run signature");
      values.forEach((v,i)=>assert(v.type===f.params[i].type,"run argument type"));
      if(n==="purescalar_argument_v1"){
        const index=exact(values[2]);assert(index>=2n&&index<=7n,"fixed read index");
        const key=String(index);assert(words[key],"complete opaque read value");
        context.reads.push({function:n,arguments:values.map(dump),read_word:key});
        return words[key];
      }
      assert(["purescalar_type_v1","purescalar_complex_default_v1","purescalar_default_command_value_v1"].includes(n),"closed evaluated callee");
      let block=f.entry, incoming=values;
      for(;;){
        assert(++context.steps<=2000,"finite exact control-flow limit");
        const b=f.blocks[block];context.blocks.push(n+"::"+block);
        const env=new Map();b.params.forEach((p,i)=>env.set(p.name,incoming[i]));
        const get=k=>{assert(env.has(k),"executed register");return env.get(k);};
        let transferred=false;
        for(const i of b.code){
          assert(++context.steps<=2000,"finite instruction limit");
          if(i.kind==="assign"){
            const args=i.args.map(get);let out;
            if(i.op==="const")out=constant(i.value);
            else if(i.op==="call"){
              context.calls.push({caller:n,callee:i.callee,arguments:args.map(dump)});
              out=execute(i.callee,args);
            }else out=operation(i.op,args);
            assert(out.type===i.type,"actual abstract result type");env.set(i.dest,out);
          }else if(i.kind==="ret")return get(i.args[0]);
          else{
            if(i.kind==="branch"){
              const yes=exact(get(i.condition))===1n;block=yes?i.yes:i.no;
              incoming=(yes?i.yesargs:i.noargs).map(get);
            }else {block=i.target;incoming=i.args.map(get);}
            transferred=true;break;
          }
        }
        assert(transferred,"every path terminates or transfers");
      }
    }
    const result=execute(name,input);
    return {result:dump(result),read_trace:context.reads,executed_blocks:context.blocks,calls:context.calls,abstract_steps:context.steps};
  }
  function partition(name,ranges){
    let next=0n,volume=0n;
    for(const [lo,hi] of ranges){assert(lo===next && hi>=lo && hi<=MASK,"disjoint gap-free partition "+name);next=hi+1n;volume+=hi-lo+1n;}
    assert(next===W && volume===W,"whole u64 partition "+name);
    return {name,ranges:ranges.map(([lo,hi])=>({lo:String(lo),hi:String(hi)})),volume:String(volume)};
  }
  const partitions={
    kind:partition("kind",[[0n,0n],[1n,1n],[2n,2n],[3n,3n],[4n,4n],[5n,5n],[6n,6n],[7n,7n],[8n,MASK]]),
    lo:partition("lo",[[0n,0n],[1n,1n],[2n,(1n<<63n)-1n],[1n<<63n,1n<<63n],[(1n<<63n)+1n,MASK]]),
    hi:partition("hi",[[0n,0n],[1n,MASK]]),
    dtype:partition("dtype",[[0n,4n],[5n,5n],[6n,6n],[7n,7n],[8n,MASK]]),
    padding:partition("padding word",[[0n,0n],[1n,MASK]]),
    arg2:partition("argument word",[[0n,0n],[1n,47n],[48n,MASK]]),
    opcode:partition("opcode",[[0n,61102n],[61103n,61103n],[61104n,MASK]]),
    any:partition("arbitrary current dtype",[[0n,MASK]])
  };
  const from=(name,r)=>value(BigInt(r.lo),BigInt(r.hi),name);
  const equivalent=(a,b)=>stable(a.result)===stable(b.result)&&stable(a.read_trace)===stable(b.read_trace);
  function compareCase(A,B,name,input,words,description){
    const before=run(A,name,input,words),after=run(B,name,input,words);
    const row={...description,function:name,arguments:input.map(dump),opaque_words:Object.fromEntries(Object.entries(words).map(([k,v])=>[k,dump(v)])),before,after,equivalent:equivalent(before,after)};
    if(!row.equivalent){const error=new Error("whole-source relational counterexample");error.counterexample=row;throw error;}
    return row;
  }
  const originalIdentity=hashesASCII(originalSource),candidateIdentity=hashesASCII(candidateSource),inverseIdentity=hashesASCII(inverseText);
  assert(originalIdentity.git_blob_sha==="001f9314a15d54a3fddac7329a6a252fb889ac20"&&originalIdentity.bytes===11906,"fixed original twelve-function identity");
  assert(candidateIdentity.git_blob_sha==="a9b953b75a8d3017885fda5a1be70640013f9169"&&candidateIdentity.bytes===11476,"fixed candidate twelve-function identity");
  assert(inverseIdentity.git_blob_sha==="798cc17668c45477887740f6d3eae05dab0dff2f","fixed complete inverse identity");
  const A=parse(originalSource),B=parse(candidateSource),I=JSON.parse(inverseText);
  assert(stable(A.order)===stable(B.order),"all twelve original function positions");
  assert(I.before_whole_utf8===originalSource&&I.after_whole_utf8===candidateSource&&I.edits.length===2,"full inverse originals");
  let forward=originalSource,reverse=candidateSource;
  const changed=new Set(I.edits.map(x=>x.function));
  assert(changed.size===2&&changed.has("purescalar_type_v1")&&changed.has("purescalar_default_command_value_v1"),"only selected two functions");
  for(const e of I.edits){
    assert(A.functions[e.function].text===e.before&&B.functions[e.function].text===e.after,"each complete function inverse");
    assert(forward.split(e.before).length===2,"single whole-body match");forward=forward.replace(e.before,e.after);
  }
  for(const e of I.edits.slice().reverse()){assert(reverse.split(e.after).length===2,"single reverse body");reverse=reverse.replace(e.after,e.before);}
  assert(forward===candidateSource&&reverse===originalSource,"complete source forward/reverse equality");
  const unchanged=A.order.filter(n=>!changed.has(n));
  assert(unchanged.length===10&&unchanged.every(n=>A.functions[n].text===B.functions[n].text),"all ten untouched whole bodies");
  const pure=A.functions.purescalar_complex_default_v1;
  assert(pure.order.length===1&&pure.blocks.start.code.every(i=>i.kind==="ret"||(i.kind==="assign"&&["const","compare.eq","select"].includes(i.op))),"eager complex helper has no read/write/trap/call");
  const argument=A.functions.purescalar_argument_v1;
  assert(argument.order.length===1&&argument.text===B.functions[argument.name].text,"opaque read adapter exact whole identity");
  assert(argument.blocks.start.code.map(x=>x.kind==="assign"?x.op:x.kind).join(",")==="const,int.mul.wrap,int.add.wrap,call,ret","same wrap/address/getr adapter");
  assert(argument.blocks.start.code[3].callee==="getr","opaque adapter sole effect is original getr");
  const oldDefault=A.functions.purescalar_default_command_value_v1.text,newDefault=B.functions.purescalar_default_command_value_v1.text;
  assert(oldDefault.slice(oldDefault.indexOf("block argument("))===newDefault.slice(newDefault.indexOf("block argument(")),"whole argument/error/default suffix unchanged");
  function typeRows(P,Q,stopAfterFailure=false){
    const rows=[];let volume=0n;
    for(const k of partitions.kind.ranges)for(const l of partitions.lo.ranges)for(const h of partitions.hi.ranges)for(const d of partitions.dtype.ranges){
      const input=[from("kind",k),from("lo",l),from("hi",h),from("dtype",d)];
      const size=input.reduce((v,x)=>v*(x.hi-x.lo+1n),1n);volume+=size;
      rows.push(compareCase(P,Q,"purescalar_type_v1",input,{}, {family:"type",ordinal:rows.length,box_volume:String(size)}));
    }
    assert(rows.length===450&&volume===(1n<<256n),"complete type 256-bit Cartesian domain");
    return {rows,volume:String(volume)};
  }
  function defaultRows(P,Q){
    const rows=[];let volume=0n;
    for(let bits=0;bits<32;bits++)for(const a of partitions.arg2.ranges)for(const o of partitions.opcode.ranges){
      const words={"2":from("word2",a)};
      for(let j=0;j<5;j++)words[String(j+3)]=from("word"+(j+3),partitions.padding.ranges[(bits>>j)&1]);
      const dtype=from("dtype",partitions.any.ranges[0]),opcode=from("opcode",o);
      const input=[{type:"readbuf",expr:"shared immutable readbuf"},value(0n,MASK,"rec"),opcode,dtype];
      const dimensions=[...Object.values(words),opcode,dtype];
      const size=dimensions.reduce((v,x)=>v*(x.hi-x.lo+1n),1n);volume+=size;
      rows.push(compareCase(P,Q,"purescalar_default_command_value_v1",input,words,{family:"default",ordinal:rows.length,padding_mask:bits,box_volume:String(size)}));
    }
    assert(rows.length===288&&volume===(1n<<512n),"complete default 512-bit Cartesian domain");
    return {rows,volume:String(volume)};
  }
  const type=typeRows(A,B),defaults=defaultRows(A,B);
  function replaceOnce(raw,before,after){assert(raw.split(before).length===2,"whole-source mutant exact match");return raw.replace(before,after);}
  const specifications=[
    {name:"unsigned_boundary_strict_gt",family:"type",edits:[["large:bool = compare.ge(lo,boundary)","large:bool = compare.gt(lo,boundary)"]],dimension:"u64 boundary classification"},
    {name:"complex_high_word_rejected",family:"type",edits:[["high_valid:bool = bool.or(complex,high_zero)","high_valid:bool = bool.or(high_zero,high_zero)"]],dimension:"complex payload high word"},
    {name:"padding_word7_ignored",family:"default",edits:[["bad:u64 = bit.or(bad3456,v7)","bad:u64 = bit.or(bad3456,v6)"]],dimension:"last complete padding word"},
    {name:"padding_read4_read5_swapped",family:"default",edits:[['v4:u64 = call(r,rec,four) {"function":"purescalar_argument_v1"}','v4:u64 = call(r,rec,five) {"function":"purescalar_argument_v1"}'],['v5:u64 = call(r,rec,five) {"function":"purescalar_argument_v1"}','v5:u64 = call(r,rec,four) {"function":"purescalar_argument_v1"}']],dimension:"observable read/trap prefix order"}
  ];
  const mutants=[];
  for(const spec of specifications){
    let source=candidateSource;for(const [oldText,newText]of spec.edits)source=replaceOnce(source,oldText,newText);
    const mutant=parse(source);let rejected=null;
    try{if(spec.family==="type")typeRows(A,mutant);else defaultRows(A,mutant);}catch(e){if(!e.counterexample)throw e;rejected=e.counterexample;}
    assert(rejected,"every changed full-source candidate refused by same relation entry");
    mutants.push({...spec,whole_source:source,identity:hashesASCII(source),refused:true,first_counterexample:rejected});
  }
  const stats=P=>({functions:P.order.length,blocks:Object.values(P.functions).reduce((n,f)=>n+f.order.length,0),instructions:Object.values(P.functions).reduce((n,f)=>n+Object.values(f.blocks).reduce((a,b)=>a+b.code.length,0),0),selected:Object.fromEntries(Array.from(changed,n=>[n,{blocks:P.functions[n].order.length,instructions:Object.values(P.functions[n].blocks).reduce((n,b)=>n+b.code.length,0)}]))});
  return {
    schema:"heptatorch.scalar-result.compact-source-relational-proof.v1",
    status:"PASS",execution_engine:"JavaScript BigInt direct complete-source abstract interpreter",
    original:originalIdentity,candidate:candidateIdentity,inverse:inverseIdentity,
    unchanged_whole_functions:unchanged,forward_and_reverse_complete:true,
    source_stats:{original:stats(A),candidate:stats(B)},partitions,
    type_domain:{bits:256,boxes:type.rows.length,volume:type.volume,all_four_u64_arguments:true},
    default_domain:{bits:512,boxes:defaults.rows.length,volume:defaults.volume,all_eight_u64_words:true,readbuf_and_rec:"arbitrary shared immutable readbuf and arbitrary equal u64 record position",opaque_read_contract:"same unchanged complete address adapter and getr; equal ordered call operands imply equal success or fault prefixes"},
    eager_callee_total_effect_free:{function:pure.name,complete_body: pure.text,allowed_operations:["const","compare.eq","select","ret"]},
    opaque_address_adapter:{function:argument.name,complete_body:argument.text,body_unchanged:true},
    result_relation:"identical canonical symbolic expression and inclusive bounds; identical ordered read arguments; interval overlap alone never admits equality",
    proof_rows:[...type.rows,...defaults.rows],mutants,
    compiled_machine_size_observed:false,native_executed:false,Torch_executed:false,
    aggregate_resource_admission:false,qualification_changed:false
  };
}

if(typeof module!=="undefined") module.exports={hashesASCII,proveCompactSources};

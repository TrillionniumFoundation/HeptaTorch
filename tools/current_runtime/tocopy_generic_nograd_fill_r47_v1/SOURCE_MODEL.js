function makeExactIntegerInterpreter(bodies, primitives={}) {
  const parsed = new Map(), max = (1n<<64n)-1n;
  function parse(name) {
    if(parsed.has(name)) return parsed.get(name);
    const text=bodies[name]; if(typeof text!=="string") throw Error("missing complete body "+name);
    const h=/^fn [^\n]* entry\((\w+)\)/.exec(text); if(!h) throw Error("body entry "+name);
    const blocks=new Map();
    for(const m of text.matchAll(/^block (\w+)\(([^)]*)\)\n([\s\S]*?)(?=^block |^end\n)/gm)){
      if(blocks.has(m[1]))throw Error("duplicate block");
      const params=m[2]?m[2].split(",").map(x=>x.trim().split(":")[0]):[];
      blocks.set(m[1],{params,lines:m[3].trim().split("\n").map(x=>x.trim()).filter(Boolean)});
    }
    const p={entry:h[1],blocks}; parsed.set(name,p);return p;
  }
  function run(name,args,options={}) {
    if(Object.hasOwn(primitives,name)) return primitives[name](...args);
    const p=parse(name); let label=options.entry||p.entry, vals=args, budget=200000;
    for(;;){
      if(options.stop&&Object.hasOwn(options.stop,label))return options.stop[label](...vals);
      const block=p.blocks.get(label);if(!block||block.params.length!==vals.length)throw Error("block arity "+name+"/"+label);
      const e=new Map(block.params.map((n,i)=>[n,vals[i]]));
      const get=n=>{if(!e.has(n))throw Error("undefined "+name+"/"+label+"/"+n);return e.get(n);};
      let transferred=false;
      for(const line of block.lines){
        if(--budget<0)throw Error("instruction budget");
        let m;
        if((m=/^ret\(([^)]*)\)$/.exec(line)))return get(m[1]);
        if((m=/^jump (\w+)\(([^)]*)\)$/.exec(line))){
          label=m[1];vals=m[2]?m[2].split(",").map(get):[];transferred=true;break;
        }
        if((m=/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line))){
          const yes=get(m[1]);if(typeof yes!=="boolean")throw Error("nonboolean branch");
          label=yes?m[2]:m[4];const a=yes?m[3]:m[5];vals=a?a.split(",").map(get):[];transferred=true;break;
        }
        m=/^(?:(\w+):(\w+)|(_)) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);
        if(!m)throw Error("instruction "+line);
        const n=m[1]||m[3],type=m[2],op=m[4],a=m[5]?m[5].split(",").map(get):[],meta=m[6]||"";let v;
        if(op==="const"){const vmatch=/"value":([0-9]+)/.exec(meta);if(!vmatch)throw Error("const value");v=BigInt(vmatch[1]);}
        else if(op==="call"){const fn=JSON.parse(meta).function;v=run(fn,a);}
        else if(op==="select")v=a[0]?a[1]:a[2];
        else if(op.startsWith("compare.")){const o=op.slice(8);v=({eq:()=>a[0]===a[1],ne:()=>a[0]!==a[1],lt:()=>a[0]<a[1],le:()=>a[0]<=a[1],gt:()=>a[0]>a[1],ge:()=>a[0]>=a[1]})[o]();}
        else if(op==="bool.and")v=a[0]&&a[1];
        else if(op==="bool.or")v=a[0]||a[1];
        else if(op==="bool.not")v=!a[0];
        else if(op==="bit.and")v=a[0]&a[1];
        else if(op==="bit.or")v=a[0]|a[1];
        else if(op==="bit.xor")v=a[0]^a[1];
        else if(op==="int.cast"){v=BigInt.asUintN(type==="u8"?8:64,a[0]);}
        else if(op==="buffer.store"){const i=Number(a[1]);if(!Number.isSafeInteger(i)||i<0||i>=a[0].length)throw Error("store bounds");a[0][i]=Number(a[2]);v=undefined;}
        else if(op.startsWith("int.")){
          const [,which,mode]=op.split(".");
          if(which==="add")v=a[0]+a[1];
          else if(which==="sub")v=a[0]-a[1];
          else if(which==="mul")v=a[0]*a[1];
          else if(which==="div"){if(a[1]===0n)throw Error("divide zero");v=a[0]/a[1];}
          else if(which==="rem"){if(a[1]===0n)throw Error("remainder zero");v=a[0]%a[1];}
          else if(which==="shr"||which==="shl"){if(a[1]<0n||a[1]>=64n)throw Error("shift bounds");v=which==="shr"?a[0]>>a[1]:a[0]<<a[1];}
          else throw Error("unsupported integer "+op);
          if(mode==="checked"&&(v<0n||v>max))throw Error("checked range "+op);
          if(mode==="wrap")v=BigInt.asUintN(64,v);
        } else throw Error("unsupported op "+op);
        if(n!=="_"){if(e.has(n))throw Error("duplicate definition "+n);e.set(n,v);}
      }
      if(!transferred)throw Error("missing terminator");
    }
  }
  return run;
}

function runGenericFillSourceModel(spec, contracts, interpreterSource) {
  const make = eval("("+interpreterSource+")");
  const originals=Object.fromEntries(Object.entries(contracts.functions).map(([n,row])=>[n,row.whole_body_utf8]));
  function assert(x,m){if(!x)throw Error(m);}
  const reduced={states:0,admitted:0,fallback:0,graph_rejected:0};
  for(const role of ["Half18","CDE"]){
    let graph=0n;const run=make({...originals,native_f32_nograd_fill_admit_v1:spec.admit[role].after},{normalization_cast_graph_r46_v1:()=>graph});
    for(const rank of [0n,1n,4n,5n,64n,65n])for(let dtype=0n;dtype<=19n;dtype++)
    for(const req of [0n,1n,2n])for(const kind of [0n,17n,43n,64162n])for(const flag of [0n,1n,9n,273n])
    for(graph of [0n,1n,2n,3n,18446744073709551615n]){
      const selected=(dtype===5n||dtype>=14n&&dtype<=17n)&&rank<=4n&&req===1n&&kind===64162n&&flag===0n;
      const want=selected?(graph===2n?"admitted":"graph_rejected"):"fallback";
      const got=run("native_f32_nograd_fill_admit_v1",[{},17n,rank,dtype,req,kind,flag],{entry:"reduced_fill_select",stop:{r41_audit:()=>"admitted",previous:()=>"graph_rejected",r41_select:()=>"fallback"}});
      assert(got===want,"selector "+role);reduced.states++;reduced[got]++;
    }
  }
  const conversion=[];
  for(const dtype of [5n,6n,13n,14n,15n,16n,17n]){
    let status=0n;const run=make(originals,{terror:(_s,c)=>{if(!status)status=c;return 0n;}});
    const word=run("scalar_float_fill_convert",[{},4n,4611686018427387904n,dtype,6n]);
    const expected={5:16384n,6:16384n,13:16384n,14:64n,15:72n,16:64n,17:68n}[dtype.toString()];
    assert(status===0n&&word===expected,"2.0 conversion "+dtype);
    conversion.push({dtype:dtype.toString(),word:word.toString(),width:run("dtype_width",[dtype]).toString()});
  }
  function execute(cfg, before=false) {
    const tag=1n<<63n,ptr=4096n,shapeAt=6000n,stridesAt=6100n,storageRow=8192n,versionRow=9000n,base=8n,node=17n;
    const shape=cfg.shape||[2n,3n],strides=cfg.strides||[3n,1n],dtype=cfg.dtype,req=cfg.req??1n,kind=cfg.kind??64162n,flags=cfg.flags??0n;
    const width={0:4n,1:1n,2:8n,4:8n,5:2n,6:2n,7:8n,8:16n,9:1n,13:4n,14:1n,15:1n,16:1n,17:1n}[dtype.toString()]||0n;
    const count=shape.reduce((a,b)=>a*b,1n),span=count===0n?0n:1n+shape.reduce((a,n,i)=>a+(n-1n)*strides[i],0n);
    const storageLength=cfg.shortStorage?((span*width)-1n):span*width;
    const mem=new Uint8Array(1024).fill(165),map=new Map(),events=[];
    const set=(a,v)=>map.set(a.toString(),v),get=(_s,a)=>map.get(a.toString())??0n;
    set(0n,0n);set(8n,100n);set(4080n,cfg.mode??1n);
    for(const [off,val] of [[0n,BigInt(shape.length)],[8n,count],[16n,tag+base],[32n,req],[40n,kind],[216n,11n],[224n,12n],[232n,0n],[304n,1n],[576n,dtype],[664n,flags]])set(ptr+off,val);
    shape.forEach((v,i)=>set(shapeAt+8n*BigInt(i),v));strides.forEach((v,i)=>set(stridesAt+8n*BigInt(i),v));
    set(storageRow+16n,base);set(storageRow+24n,storageLength);set(versionRow+16n,cfg.versionOverflow?((1n<<64n)-1n):0n);
    const bodies={...originals,complex_fill_v1:before?spec.complex.before:spec.complex.after,
      native_f32_nograd_fill_admit_v1:spec.admit.CDE.after,
      f32_grad_fill_previous_tensor_v1:spec.word.after};
    const primitives={
      dptr:()=>ptr,getw:get,r43_local_getw_resize_inplace_storage_v1:get,r43_local_getw_silu_inplace_f32_forward_v1:get,r43_local_getw_scan3920v1_02:get,
      so_uget:get,so_uput:(_s,a,v)=>{events.push({event:"version_write",value:v.toString()});set(a,v);return v;},
      so_storage_live:()=>cfg.deadStorage?0n:storageRow,so_version_live:()=>versionRow,
      rankn_shape_base:()=>shapeAt,rankn_stride_base:()=>stridesAt,
      terror:(_s,c)=>{if(get(mem,0n)===0n)set(0n,c);events.push({event:"error",status:c.toString()});return 0n;},
      complex_same_dtype_view_state_v1:()=>cfg.old?1n:0n,
      valid:()=>1n,normalization_cast_graph_r46_v1:()=>cfg.graph??2n,
      so_audit:()=>cfg.ownerError?9n:0n,
      u1524_rankn_fill_admit:()=>{if(get(mem,0n)===0n)set(0n,7n);return 0n;},
      object_address:(_s,a)=>{assert(a>=tag&&a-tag<BigInt(mem.length),"encoded object address");events.push({event:"store",address:(a-tag).toString()});return a-tag;}
    };
    const run=make(bodies,primitives);
    const result=cfg.complex?run("complex_fill_v1",[mem,node,cfg.real??1073741824n,cfg.imag??3221225472n]):
      run("f32_grad_fill_previous_tensor_v1",[mem,node,cfg.word??64n,cfg.option??1n]);
    if(result===1n&&get(mem,0n)===0n){
      const expected=new Uint8Array(mem.length).fill(165),lane=cfg.complex?width/2n:width;
      for(let i=0n;i<count;i++){
        let ix=i,offset=0n;for(let ax=shape.length-1;ax>=0;ax--){offset+=(ix%shape[ax])*strides[ax];ix/=shape[ax];}
        const words=cfg.complex?[cfg.real??1073741824n,cfg.imag??3221225472n]:[cfg.word??64n];
        for(let part=0;part<words.length;part++)for(let k=0n;k<lane;k++)expected[Number(base+offset*width+BigInt(part)*lane+k)]=Number((words[part]>>(k*8n))&255n);
      }
      assert(mem.every((v,i)=>v===expected[i]),"complete numerical bytes and untouched extent");
    }
    return{result:result.toString(),status:get(mem,0n).toString(),version:get(mem,versionRow+16n).toString(),mem:Array.from(mem),events,span:Number(span*width),count:Number(count)};
  }
  const rows=[];
  for(const dtype of [7n,8n]){
    for(const geometry of [{shape:[],strides:[]},{shape:[0n],strides:[1n]},{shape:[2n,3n],strides:[3n,1n]},{shape:[2n,3n,2n,2n],strides:[12n,1n,6n,3n]}]){
      const cfg={complex:true,dtype,...geometry,real:dtype===7n?1073741824n:4611686018427387904n,imag:dtype===7n?3221225472n:13835058055282163712n};
      const v=execute(cfg);assert(v.result==="1"&&v.status==="0"&&v.version==="1","complex success");
      assert(v.events.filter(e=>e.event==="store").length===2*v.count,"dual lane count");
      assert(v.mem.slice(0,8).concat(v.mem.slice(8+v.span)).every(x=>x===165),"complex canary");
      rows.push({kind:"complex_success",dtype:dtype.toString(),shape:geometry.shape.map(String),count:v.count,stores:2*v.count});
      for(const bad of [{mode:0n},{graph:0n},{graph:1n},{ownerError:true},{versionOverflow:true},{req:0n},{kind:43n},{flags:1n},...(v.count?[{shortStorage:true},{deadStorage:true}]:[])]){
        const f=execute({...cfg,...bad});assert(f.result==="0"&&f.mem.every(x=>x===165)&&f.events.every(e=>e.event!=="version_write"),"complex fail atomic");
        rows.push({kind:"complex_rejection",dtype:dtype.toString(),bad:Object.keys(bad)[0],status:f.status});
      }
      const legacy={...cfg,old:true,req:0n,kind:0n,mode:0n};const a=execute(legacy,true),b=execute(legacy,false);
      assert(JSON.stringify(a)===JSON.stringify(b),"old complex path whole observable equivalence");
    }
  }
  for(const dtype of [5n,14n,15n,16n,17n]){
    for(const geometry of [{shape:[],strides:[]},{shape:[0n],strides:[1n]},{shape:[2n,3n],strides:[3n,1n]},{shape:[2n,3n,2n,2n],strides:[12n,1n,6n,3n]}]){
      const cfg={complex:false,dtype,...geometry,word:dtype===5n?16384n:64n};
      const v=execute(cfg);assert(v.result==="1"&&v.status==="0"&&v.version==="1","reduced success");
      assert(v.events.filter(e=>e.event==="store").length===v.count,"single word count");
      assert(v.mem.slice(0,8).concat(v.mem.slice(8+v.span)).every(x=>x===165),"word canary");
      rows.push({kind:"word_success",dtype:dtype.toString(),shape:geometry.shape.map(String),count:v.count});
      for(const bad of [{option:0n},{graph:0n},{graph:1n},{ownerError:true},{versionOverflow:true},...(v.count?[{shortStorage:true},{deadStorage:true}]:[])]){
        const f=execute({...cfg,...bad});assert(f.result==="0"&&f.mem.every(x=>x===165)&&f.events.every(e=>e.event!=="version_write"),"word fail atomic");
        rows.push({kind:"word_rejection",dtype:dtype.toString(),bad:Object.keys(bad)[0],status:f.status});
      }
      if(dtype>=14n)for(const word of [256n,65535n,4294967295n,4294967296n,18446744073709551615n]){
        const f=execute({...cfg,word});assert(f.status==="7"&&f.mem.every(x=>x===165)&&f.events.every(e=>e.event!=="version_write"),"FP8 raw word bound");
        rows.push({kind:"fp8_raw_rejection",dtype:dtype.toString(),word:word.toString()});
      }
    }
  }
  let fp8RawCodes=0;
  for(const dtype of [14n,15n,16n,17n])for(let word=0n;word<256n;word++){
    const v=execute({complex:false,dtype,word});assert(v.result==="1"&&v.status==="0"&&v.version==="1","complete FP8 raw byte domain");fp8RawCodes++;
  }
  for(const real of [4294967296n,18446744073709551615n]){
    const f=execute({complex:true,dtype:7n,real});assert(f.status==="7"&&f.mem.every(x=>x===165)&&f.events.every(e=>e.event!=="version_write"),"C64 high lane");
    const g=execute({complex:true,dtype:8n,real,imag:real});assert(g.result==="1"&&g.status==="0"&&g.version==="1","C128 full lanes");
  }
  return {schema:"r47.generic-cast-nograd-fill.source-model.v1",selector:reduced,conversion,writer_cases:rows.length,rows,
    legacy_complex_complete_observable_comparisons:8,wide_lane_controls:4,fp8_raw_byte_controls:fp8RawCodes,complete_numerical_bytes_and_canaries_checked:true,
    executed_complete_bodies:["scalar_float_fill_convert","scalar_float_fill_narrow","round_f16","wrapped_f64_to_f32","half_narrow_bf16","dtype_width","complex_fill_v1","complex_element_address_v1","f32_grad_fill_previous_tensor_v1","native_f32_nograd_fill_admit_v1","rankn_previous_valid","u1524_rankn_fill_address","rankn_checked_linear_offset","version_can_bump","bump_version","typed_store"],
    boundary_assumptions:["Graph result and Owner audit are explicit boundary inputs, not an implementation of the full graph or Owner validator.",
      "Public dispatch and command rollback are not executed.","Checked storage/shape pointers and object-address encoding are modeled.","Original HIA integer bodies supply conversion, full-element bounds, per-lane stores, version preflight and version commit.",
      "This JavaScript source interpretation is not a HIA parser, compiler or native/PyTorch qualification."],
    actual_HIA_parser:null,actual_cold:null,actual_native:null};
}

function runFrozenGenericFillModel(patch, contracts) {
 const f=patch.functions;
 const spec={admit:Object.fromEntries(Object.entries(f.native_f32_nograd_fill_admit_v1.variants).map(([k,v])=>[k,{after:v.whole_after_utf8}])),
 word:{after:f.f32_grad_fill_previous_tensor_v1.whole_after_utf8},
 complex:{before:f.complex_fill_v1.whole_before_utf8,after:f.complex_fill_v1.whole_after_utf8}};
 return runGenericFillSourceModel(spec,contracts,makeExactIntegerInterpreter.toString());
}
if(typeof module!=="undefined")module.exports={runFrozenGenericFillModel};

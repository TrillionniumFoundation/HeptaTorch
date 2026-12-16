function independentLayoutReview(artifacts, sha256) {
  "use strict";
  const MASK=(1n<<64n)-1n;
  const need=(x,m)=>{if(!x)throw Error("independent layout peer: "+m);};
  const expectedRows=[
    [
      ["Strided","strided","Strided",0],
      ["Sparse","sparse_coo","Sparse",1],
      ["SparseCsr","sparse_csr","SparseCsr",2],
      ["Mkldnn","_mkldnn","Mkldnn",6],
      ["SparseCsc","sparse_csc","SparseCsc",3],
      ["SparseBsr","sparse_bsr","SparseBsr",4],
      ["SparseBsc","sparse_bsc","SparseBsc",5],
      ["Jagged","jagged","Jagged",7]
    ],
    [
      ["Contiguous","contiguous_format","Contiguous",1],
      ["Preserve","preserve_format","Preserve",0],
      ["ChannelsLast","channels_last","ChannelsLast",2],
      ["ChannelsLast3d","channels_last_3d","ChannelsLast3d",3]
    ]
  ].map((group,family)=>group.map(([enumerator,primary,enum_name,registration_position],id)=>({
    id,enumerator,primary,alias:family===1&&id===0?"legacy_contiguous_format":"",
    enum_name,repr:"torch."+primary,registration_position,reducer_kind:family
  })));
  const upstream=artifacts.upstream;
  function enumNames(path,tag){
    const pattern=new RegExp("enum class "+tag+" : int8_t \\{([^}]+)\\};");
    const m=pattern.exec(upstream[path]);need(m,"whole enum "+path);
    const names=m[1].split(",").map(s=>s.trim()).filter(Boolean);
    need(names.pop()==="NumOptions","enum sentinel "+path);
    return names;
  }
  need(JSON.stringify(enumNames("torch/headeronly/core/Layout.h","Layout"))===
       JSON.stringify(expectedRows[0].map(x=>x.enumerator)),"all original layout enum IDs");
  need(JSON.stringify(enumNames("torch/headeronly/core/MemoryFormat.h","MemoryFormat"))===
       JSON.stringify(expectedRows[1].map(x=>x.enumerator)),"all original memory-format enum IDs");
  const lr=upstream["torch/csrc/utils/tensor_layouts.cpp"].match(/registerLayout\(\s*torch_module,[\s\S]*?\);/g)||[];
  need(lr.length===8,"all complete layout registrations");
  for(const row of expectedRows[0]){
    const call=lr[row.registration_position].replace(/\s+/g," ");
    need(call.includes("at::Layout::"+row.enumerator+",")&&call.includes('"'+row.primary+'",')&&
         call.includes('"'+row.repr+'"'),"actual layout registration "+row.enumerator);
    need(upstream["c10/core/Layout.h"].includes('case at::k'+row.enumerator+':\n      return stream << "'+row.enum_name+'";'),"layout C++ stream "+row.enumerator);
  }
  const mr=upstream["torch/csrc/utils/tensor_memoryformats.cpp"].match(/add_memory_format\(at::MemoryFormat::[^;]+;/g)||[];
  need(mr.length===4,"all complete memory registrations");
  for(const row of expectedRows[1]){
    need(mr[row.registration_position]==='add_memory_format(at::MemoryFormat::'+row.enumerator+', "'+row.primary+'");',"memory registration "+row.enumerator);
    need(upstream["c10/core/MemoryFormat.h"].includes('case MemoryFormat::'+row.enumerator+':\n      return stream << "'+row.enum_name+'";'),"memory C++ stream "+row.enumerator);
  }
  need(upstream["torch/__init__.py"].includes("legacy_contiguous_format = contiguous_format  # defined by _C._initExtension()"),"literal actual legacy alias");
  const layoutReduction='copyreg.pickle(torch.layout, lambda obj: (_get_layout, (str(obj),)))';
  need(upstream["torch/serialization.py"].split(layoutReduction).length===2,"one actual copyreg layout reducer");
  need(!upstream["torch/csrc/Layout.cpp"].includes("__reduce__"),"no native Layout reduce slot");
  need(upstream["torch/csrc/MemoryFormat.cpp"].includes(
    "static PyObject* THPMemoryFormat_reduce(PyObject* _self, PyObject* /*noargs*/) {\n"+
    "  auto* self = reinterpret_cast<THPMemoryFormat*>(_self);\n"+
    "  return THPUtils_packString(self->name);\n}\n"),"actual complete qualified MemoryFormat reducer");
  const params=s=>s?s.split(",").map(x=>{
    const m=/^(\w+):(u64|bool)$/.exec(x);need(m,"parameter "+x);return {name:m[1],type:m[2]};
  }):[];
  const args=s=>s?s.split(","):[];
  function parse(source){
    const matches=[...source.matchAll(/^fn (\w+)\(([^)]*)\) -> \(u64\) effects\(trap\) entry\((\w+)\)\n([\s\S]*?)^end\n/gm)];
    need(matches.map(x=>x[0]).join("")===source,"all complete new HIA bytes parsed");
    const functions=new Map();
    for(const m of matches){
      need(!functions.has(m[1]),"unique function");
      const f={name:m[1],params:params(m[2]),entry:m[3],body:m[0],blocks:new Map()};
      let block=null;
      for(const line of m[4].trimEnd().split("\n")){
        const b=/^block (\w+)\(([^)]*)\)$/.exec(line);
        if(b){need(!f.blocks.has(b[1]),"unique block");block={name:b[1],params:params(b[2]),ops:[],term:null};f.blocks.set(b[1],block);continue;}
        need(block&&!block.term,"instruction follows live block");
        let z=/^  (\w+):(u64|bool) = ([a-z.]+)\(([^)]*)\)(?: (.+))?$/.exec(line);
        if(z){
          const ins={name:z[1],type:z[2],op:z[3],args:args(z[4]),attr:z[5]||null};
          if(ins.op==="const"){const c=/^\{"value":([0-9]+)\}$/.exec(ins.attr||"");need(c,"lossless const");ins.literal=BigInt(c[1]);}
          else if(ins.op==="call"){const c=/^\{"function":"(\w+)"\}$/.exec(ins.attr||"");need(c,"exact call");ins.target=c[1];}
          else need(ins.attr===null,"no unparsed attributes");
          block.ops.push(ins);continue;
        }
        z=/^  ret\((\w+)\)$/.exec(line);
        if(z){block.term={op:"ret",value:z[1]};continue;}
        z=/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line);
        if(z){block.term={op:"branch",condition:z[1],arms:[{label:z[2],args:args(z[3])},{label:z[4],args:args(z[5])}]};continue;}
        throw Error("unsupported complete source line "+line);
      }
      need(f.blocks.has(f.entry),"actual entry block");functions.set(f.name,f);
    }
    const blockNames=new Set(),edgeNames=new Set(),callSites=new Set(),callGraph=new Map();
    let instructions=0,maxBlockParameters=0;
    for(const f of functions.values()){
      need(JSON.stringify(f.params)===JSON.stringify(f.blocks.get(f.entry).params),"entry parameters match");
      const allNames=new Set();callGraph.set(f.name,new Set());
      for(const b of f.blocks.values()){
        const env=new Map();
        for(const p of b.params){need(!allNames.has(p.name),"SSA parameter uniqueness");allNames.add(p.name);env.set(p.name,p.type);}
        maxBlockParameters=Math.max(maxBlockParameters,b.params.length);
        const type=name=>{need(env.has(name),"defined SSA use "+f.name+"/"+b.name+"/"+name);return env.get(name);};
        for(const [i,x] of b.ops.entries()){
          need(!allNames.has(x.name),"SSA uniqueness");allNames.add(x.name);
          const kinds=x.args.map(type);
          const eq=(expected,out)=>need(JSON.stringify(kinds)===JSON.stringify(expected)&&x.type===out,"typed opcode "+x.op);
          switch(x.op){
            case "const":eq([],"u64");need(x.literal>=0n&&x.literal<=MASK,"whole uint64 constant");break;
            case "compare.eq":case "compare.lt":case "compare.le":eq(["u64","u64"],"bool");break;
            case "bool.and":eq(["bool","bool"],"bool");break;
            case "select":need(kinds.length===3&&kinds[0]==="bool"&&kinds[1]===kinds[2]&&x.type===kinds[1],"typed select");break;
            case "int.shr.checked":case "bit.and":case "int.mul.wrap":eq(["u64","u64"],"u64");break;
            case "call":{
              const callee=functions.get(x.target);need(callee,"closed new call target");
              eq(callee.params.map(p=>p.type),"u64");callGraph.get(f.name).add(x.target);
              callSites.add(f.name+"/"+b.name+"/"+i+"->"+x.target);break;
            }
            default:throw Error("unsupported opcode "+x.op);
          }
          env.set(x.name,x.type);instructions++;
        }
        need(b.term,"complete block terminator");instructions++;blockNames.add(f.name+"/"+b.name);
        if(b.term.op==="ret")need(type(b.term.value)==="u64","actual u64 return");
        else{
          need(type(b.term.condition)==="bool","branch condition");
          for(const arm of b.term.arms){
            const target=f.blocks.get(arm.label);need(target,"complete branch target");
            need(JSON.stringify(arm.args.map(type))===JSON.stringify(target.params.map(p=>p.type)),"edge parameter types");
            edgeNames.add(f.name+"/"+b.name+"->"+arm.label);
          }
        }
      }
      const seen=new Set(),active=new Set();
      function visit(label){
        need(!active.has(label),"acyclic new CFG");
        if(seen.has(label))return;seen.add(label);active.add(label);
        const term=f.blocks.get(label).term;
        if(term.op==="branch")for(const arm of term.arms)visit(arm.label);
        active.delete(label);
      }
      visit(f.entry);need(seen.size===f.blocks.size,"all new blocks reachable");
    }
    const seen=new Set(),active=new Set();
    function visit(name){need(!active.has(name),"acyclic call graph");if(seen.has(name))return;seen.add(name);active.add(name);for(const target of callGraph.get(name))visit(target);active.delete(name);}
    visit("heptatorch_layout_value");visit("heptatorch_memory_format_value");
    need(seen.size===functions.size,"all seven functions reached from actual exports");
    return {functions,blockNames,edgeNames,callSites,instructions,maxBlockParameters};
  }
  function engine(parsed){
    const cache=new Map(),coverage={blocks:new Set(),edges:new Set(),calls:new Set(),shifts:new Set(),byteShifts:new Set()};
    function invoke(name,values,depth=0){
      need(depth<20,"bounded acyclic interpreter");
      const key=name+":"+values.join(","),memo=name==="htlmv_layout_word"||name==="htlmv_memory_format_word"||name==="htlmv_registration";
      if(memo&&cache.has(key))return cache.get(key);
      const f=parsed.functions.get(name);need(f&&f.params.length===values.length,"actual call arity");
      let label=f.entry,parameters=values;
      for(let step=0;step<50;step++){
        const b=f.blocks.get(label);coverage.blocks.add(name+"/"+label);
        need(b.params.length===parameters.length,"block actual arity");
        const env=new Map(b.params.map((p,i)=>[p.name,parameters[i]]));
        for(const [i,x]of b.ops.entries()){
          const v=x.args.map(k=>{need(env.has(k),"actual SSA use");return env.get(k);});
          let value;
          switch(x.op){
            case "const":value=x.literal;break;
            case "compare.eq":value=v[0]===v[1];break;
            case "compare.lt":value=v[0]<v[1];break;
            case "compare.le":value=v[0]<=v[1];break;
            case "bool.and":value=v[0]&&v[1];break;
            case "select":value=v[0]?v[1]:v[2];break;
            case "bit.and":value=v[0]&v[1];break;
            case "int.mul.wrap":value=(v[0]*v[1])&MASK;break;
            case "int.shr.checked":
              need(v[1]>=0n&&v[1]<64n,"actual checked shift bound");
              coverage.shifts.add(String(v[1]));if(x.name==="shifted")coverage.byteShifts.add(String(v[1]));
              value=v[0]>>v[1];break;
            case "call":coverage.calls.add(name+"/"+label+"/"+i+"->"+x.target);value=invoke(x.target,v,depth+1);break;
            default:throw Error("unknown actual op");
          }
          need(x.type==="bool"?typeof value==="boolean":typeof value==="bigint"&&value>=0n&&value<=MASK,"actual typed result");
          env.set(x.name,value);
        }
        if(b.term.op==="ret"){const result=env.get(b.term.value);if(memo)cache.set(key,result);return result;}
        const arm=b.term.arms[env.get(b.term.condition)?0:1];
        coverage.edges.add(name+"/"+label+"->"+arm.label);
        parameters=arm.args.map(x=>env.get(x));label=arm.label;
      }
      throw Error("new graph exceeds finite interpreter bound");
    }
    return {invoke,coverage};
  }
  const fields=["primary","alias","enum_name","repr"],names=["heptatorch_layout_value","heptatorch_memory_format_value"];
  function wanted(family,op,id,index){
    if(op>=11n)return 2n<<32n;
    const group=expectedRows[family];
    if(id>=BigInt(group.length))return 1n<<32n;
    const row=group[Number(id)];
    if(op<8n){
      const text=row[fields[Number(op/2n)]];
      if((op&1n)===0n)return index===0n?BigInt(text.length):3n<<32n;
      return index<BigInt(text.length)?BigInt(text.charCodeAt(Number(index))):3n<<32n;
    }
    if(index!==0n)return 3n<<32n;
    if(op===8n)return BigInt(family);
    if(op===9n)return BigInt(row.registration_position);
    return BigInt(group.length);
  }
  const parsed=parse(artifacts.metadata),model=engine(parsed),trace=[];
  let lengths=0,bytes=0,scalars=0,grid=0;
  function check(family,op,id,index,group){
    const a=model.invoke(names[family],[op,id,index]),b=wanted(family,op,id,index);
    need(a===b,"whole actual HIA leaf "+[family,op,id,index]+" got "+a+" expected "+b);
    if(a>>32n)need((a&0xffffffffn)===0n,"all error low words zero");
    if(group==="leaf")trace.push([family,String(op),String(id),String(index),String(a)]);
  }
  for(let family=0;family<2;family++)for(const row of expectedRows[family]){
    for(let field=0;field<4;field++){
      check(family,BigInt(field*2),BigInt(row.id),0n,"leaf");lengths++;
      for(let index=0;index<row[fields[field]].length;index++){check(family,BigInt(field*2+1),BigInt(row.id),BigInt(index),"leaf");bytes++;}
    }
    for(const op of [8n,9n,10n]){check(family,op,BigInt(row.id),0n,"leaf");scalars++;}
  }
  const union=a=>[...new Set(a.map(String))].map(BigInt);
  const ops=union([...Array(16).keys(),31,63,127,128,255,256,65535,0xffffffffn,0x100000000n,(1n<<63n)-1n,1n<<63n,MASK]);
  const ids=union([...Array(12).keys(),15,16,31,63,127,128,255,256,65535,0xffffffffn,0x100000000n,(1n<<63n)-1n,1n<<63n,MASK]);
  const indices=union([...Array(28).keys(),31,32,63,64,65,127,128,255,256,65535,0xffffffffn,0x100000000n,(1n<<63n)-1n,1n<<63n,MASK]);
  for(let family=0;family<2;family++)for(const op of ops)for(const id of ids)for(const index of indices){check(family,op,id,index,"grid");grid++;}
  const sameSet=(a,b)=>a.size===b.size&&[...a].every(v=>b.has(v));
  need(sameSet(parsed.blockNames,model.coverage.blocks),"all added blocks reached");
  need(sameSet(parsed.edgeNames,model.coverage.edges),"all added edges reached");
  need(sameSet(parsed.callSites,model.coverage.calls),"all added callsites reached");
  const mutations=[
    ["operation domain","htlmv_value",'operation_limit:u64 = const() {"value":11}','operation_limit:u64 = const() {"value":12}',[0,11,0,0]],
    ["layout enum domain","htlmv_value",'layout_count:u64 = const() {"value":8}','layout_count:u64 = const() {"value":9}',[0,0,8,0]],
    ["memory enum domain","htlmv_value",'memory_count:u64 = const() {"value":4}','memory_count:u64 = const() {"value":5}',[1,0,4,0]],
    ["operation error priority","htlmv_value",'operation_status:u64 = const() {"value":8589934592}','operation_status:u64 = const() {"value":4294967296}',[0,11,8,1]],
    ["scalar zero index","htlmv_value",'scalar_zero:u64 = const() {"value":0}','scalar_zero:u64 = const() {"value":1}',[1,8,0,0]],
    ["strict byte end","htlmv_value","compare.lt(byte_index_value,byte_length)","compare.le(byte_index_value,byte_length)",[1,3,0,24]],
    ["alias third word","htlmv_memory_format_word",'raw2_4:u64 = const() {"value":8386104319403253619}','raw2_4:u64 = const() {"value":8386104319403253620}',[1,3,0,16]],
    ["Mkldnn underscore","htlmv_layout_word",'raw0_3:u64 = const() {"value":31083625032936799}','raw0_3:u64 = const() {"value":31083625032936800}',[0,1,3,0]],
    ["Mkldnn registration","htlmv_registration",'position3:u64 = const() {"value":6}','position3:u64 = const() {"value":3}',[0,9,3,0]],
    ["full alias length","htlmv_memory_format_word",'raw3_4:u64 = const() {"value":24}','raw3_4:u64 = const() {"value":23}',[1,2,0,0]],
    ["distinct family","heptatorch_memory_format_value",'family:u64 = const() {"value":1}','family:u64 = const() {"value":0}',[1,8,0,0]],
    ["byte word selector","htlmv_value",'word_shift:u64 = const() {"value":3}','word_shift:u64 = const() {"value":4}',[1,3,0,16]],
    ["full shift boundary","htlmv_value",'offset_mask:u64 = const() {"value":7}','offset_mask:u64 = const() {"value":15}',[1,3,0,8]]
  ];
  const rejected=mutations.map(([label,name,before,after,witness])=>{
    const original=parsed.functions.get(name).body;need(original.split(before).length===2,"one mutation context");
    const changed=artifacts.metadata.replace(original,original.replace(before,after));
    const [family,o,v,i]=witness,expected=wanted(family,BigInt(o),BigInt(v),BigInt(i));
    let actual=null,exception=null;try{actual=engine(parse(changed)).invoke(names[family],[BigInt(o),BigInt(v),BigInt(i)]);}catch(e){exception=String(e.message);}
    need(exception!==null||actual!==expected,"negative source control rejected "+label);
    return {label,function:name,witness,expected:String(expected),actual:actual===null?null:String(actual),source_interpreter_exception:exception,changed_source_sha256:sha256(changed)};
  });
  return {
    independent_expected_rows:expectedRows,
    independent_new_functions:parsed.functions.size,
    independent_new_blocks:parsed.blockNames.size,
    independent_new_edges:parsed.edgeNames.size,
    independent_new_call_sites:parsed.callSites.size,
    independent_new_instructions_including_terminators:parsed.instructions,
    maximum_new_block_parameters:parsed.maxBlockParameters,
    all_new_typed_SSA_uses_edges_and_calls_checked:true,
    all_new_CFG_and_call_graphs_acyclic:true,
    all_new_blocks_edges_and_calls_reached:true,
    explicit_finite_semantic_requests:{lengths,bytes,scalars,total:lengths+bytes+scalars},
    independent_boundary_grid:{operations:ops.map(String),values:ids.map(String),indices:indices.map(String),requests:grid},
    complete_semantic_trace_sha256:sha256(JSON.stringify(trace)),
    checked_shift_values:[...model.coverage.shifts].map(Number).sort((a,b)=>a-b),
    checked_byte_decode_shifts:[...model.coverage.byteShifts].map(Number).sort((a,b)=>a-b),
    independent_source_mutations:rejected,
    full_unsigned_domain_argument:"The actual entry wrappers pass all three u64 arguments unchanged. Operation <11, enum <8/<4, scalar/length index==0 and byte index<length guards are checked on the full actual source. Every accepted semantic leaf is enumerated; rejected uint64 intervals are not enumerated exhaustively.",
    actual_native_or_Torch_or_Python_execution:false,
    original_parent_numerical_qualification_transferred:false
  };
}

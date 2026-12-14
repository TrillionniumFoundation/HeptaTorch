return function runGeometryEvidence(input,h){
 const need=(v,m)=>{if(!v)throw Error(m);},same=(a,b,m)=>need(JSON.stringify(a)===JSON.stringify(b),m);
 const build=new Function(input.interpreter_source)(),fixtures=new Function(input.fixture_source)()(),I=build(input.bodies),U=x=>BigInt.asUintN(64,BigInt(x));
 const normalize=(rank,dim)=>{const d=BigInt(dim),r=BigInt(rank),n=d<0n?d+r:d;return n<0n||n>=r?null:Number(n);};
 const swap=(a,d0,d1)=>{const b=a.slice();[b[d0],b[d1]]=[b[d1],b[d0]];return b;};
 const expectedOffsets=(g,d0,d1)=>{const target=swap(g.shape,d0,d1),out=[],coordinate=Array(g.rank).fill(0);function visit(axis){if(axis===g.rank){const src=swap(coordinate,d0,d1);out.push(src.reduce((n,c,i)=>n+c*g.strides[i],0));return;}for(let k=0;k<target[axis];k++){coordinate[axis]=k;visit(axis+1);}}visit(0);return out;};
 const patterns=[
 {dtype:0,width:4,words:["00000000","00000080","4523c17f","0000807f","0000803f","01000000"]},
 {dtype:1,width:1,words:["00","01","02","80","ff"]},
 {dtype:2,width:8,words:["0000000000000000","ffffffffffffffff","0000000000000080","ffffffffffffff7f","0100000000000000"]},
 {dtype:4,width:8,words:["0000000000000000","0000000000000080","010000000000f87f","000000000000f07f","000000000000f03f","0100000000000000"]},
 {dtype:5,width:2,words:["0000","0080","017e","007c","003c","0100"]},
 {dtype:6,width:2,words:["0000","0080","c17f","807f","803f","0100"]}
 ],hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join(""),unhex=s=>Uint8Array.from(s.match(/../g)||[],x=>parseInt(x,16));
 let normalized=0,offset_count=0,payload_bytes=0;const normalization=[],geometry=[],raw_copies=[],negative=[];
 for(const rank of[5,6,8,16,32,64])for(const dim of[0n,1n,BigInt(rank-1),-1n,-BigInt(rank),BigInt(rank),-BigInt(rank)-1n,-(1n<<63n),(1n<<63n)-1n]){
  const s=I.state(),actual=I.run("rankn_i64_dim_normalize",[s,BigInt(rank),U(dim)]),expected=normalize(rank,dim);need(actual===(expected===null?0n:BigInt(expected+1))&&s.error===(expected===null?2n:0n),"dimension normalization "+rank+"/"+dim);normalization.push({rank,dim:dim.toString(),encoded:actual.toString(),status:Number(s.error)});normalized++;
 }
 for(const g of fixtures){const s=I.state(),shapeAt=256n,strideAt=2048n,targetAt=4096n,d0=normalize(g.rank,g.dims[0]),d1=normalize(g.rank,g.dims[1]);need(d0!==null&&d1!==null,"fixture valid dims");
  for(let i=0;i<g.rank;i++){I.putw(s,shapeAt+8n*BigInt(i),BigInt(g.shape[i]));I.putw(s,strideAt+8n*BigInt(i),BigInt(g.strides[i]));}
  const original=hex(s.mem),beforeSource=hex(s.mem.slice(256,256+g.rank*8));
  const shapeRet=I.run("rankn_transpose_copy_shape",[s,shapeAt,targetAt,BigInt(d0),BigInt(d1),8n*BigInt(g.rank)]);need(shapeRet===1n&&s.error===0n,"shape helper");const target=Array.from({length:g.rank},(_,i)=>Number(I.getw(s,targetAt+8n*BigInt(i))));same(target,swap(g.shape,d0,d1),"actual shape swap "+g.name);need(hex(s.mem.slice(256,256+g.rank*8))===beforeSource,"original shape unmodified");const pre=unhex(original);for(let i=0;i<s.mem.length;i++)if(i<4096||i>=4096+g.rank*8)need(s.mem[i]===pre[i],"shape only exact new geometry span");
  const expected=expectedOffsets(g,d0,d1),actual=[],beforeOffset=hex(s.mem);need(expected.length===g.numel,"independent Cartesian count");
  for(let index=0;index<g.numel;index++){const encoded=I.run("rankn_transpose_copy_offset",[s,BigInt(g.rank),shapeAt,strideAt,BigInt(index),BigInt(g.storage_elements-g.base_offset),BigInt(d0),BigInt(d1)]);need(encoded===BigInt(expected[index])+1n,"actual address "+g.name+"/"+index);actual.push(Number(encoded-1n));offset_count++;}
  need(hex(s.mem)===beforeOffset&&s.error===0n,"address helper read-only");
  const past=I.run("rankn_transpose_copy_offset",[s,BigInt(g.rank),shapeAt,strideAt,BigInt(g.numel),BigInt(g.storage_elements-g.base_offset),BigInt(d0),BigInt(d1)]);need(past===0n,"past-end/empty index refuses");negative.push({fixture:g.name,kind:"first-past-end-or-empty",encoded:"0"});
  geometry.push({name:g.name,rank:g.rank,shape:g.shape,strides:g.strides,dims:g.dims,normalized:[d0,d1],base_offset:g.base_offset,output_shape:target,numel:g.numel,independent_offsets:expected,actual_offsets:actual});
  for(const t of patterns){const storage=new Uint8Array(g.storage_elements*t.width);for(let k=0;k<g.storage_elements;k++)storage.set(unhex(t.words[k%t.words.length]),k*t.width);
    const out=new Uint8Array(g.numel*t.width),want=new Uint8Array(g.numel*t.width);
    actual.forEach((a,i)=>out.set(storage.slice((g.base_offset+a)*t.width,(g.base_offset+a+1)*t.width),i*t.width));
    expected.forEach((a,i)=>want.set(storage.slice((g.base_offset+a)*t.width,(g.base_offset+a+1)*t.width),i*t.width));
    need(hex(out)===hex(want),"exact raw payload "+g.name+"/"+t.dtype);payload_bytes+=out.length;
    raw_copies.push({fixture:g.name,dtype:t.dtype,width:t.width,source_storage_hex:hex(storage),output_hex:hex(out),expected_hex:hex(want),compared_bytes:out.length});
  }
 }
 for(const x of[{name:"zero-available",rank:5,shape:[2,1,1,1,1],strides:[1,1,1,1,1],index:0,available:0},{name:"rank65",rank:65,shape:Array(65).fill(1),strides:Array(65).fill(1),index:0,available:1},{name:"stride-beyond-available",rank:5,shape:[2,1,1,1,1],strides:["18446744073709551615",1,1,1,1],index:1,available:2},{name:"second-axis-sum-overflow",rank:5,shape:[2,2,1,1,1],strides:["9223372036854775807","9223372036854775807",1,1,1],index:3,available:"18446744073709551614"}]){
  const s=I.state();for(let i=0;i<x.rank;i++){I.putw(s,256n+8n*BigInt(i),BigInt(x.shape[i]));I.putw(s,2048n+8n*BigInt(i),BigInt(x.strides[i]));}
  const r=I.run("rankn_transpose_copy_offset",[s,BigInt(x.rank),256n,2048n,BigInt(x.index),BigInt(x.available),0n,0n]);need(r===0n,"bounded offset refusal "+x.name);negative.push({fixture:x.name,kind:"invalid-bound",encoded:r.toString()});
 }
 return{schema:"heptatorch.transpose-copy168.source-geometry-model.v1",status:"PASS_BOUNDED_GEOMETRY_MODEL_ONLY",executed_functions:I.function_names,body_pins:Object.fromEntries(Object.entries(input.bodies).map(([n,v])=>[n,h.pin(v)])),normalization_checks:normalized,normalization,geometries:geometry,raw_dtype_copies:raw_copies,raw_copy_records:raw_copies.length,compared_raw_bytes:payload_bytes,exact_offset_comparisons:offset_count,boundary_refusals:negative,source_memory_exactly_preserved:true,source_scope:I.scope,original_HIA_owner_primitives_executed:false,actual_SOURCE:null,actual_compiler:null,actual_native:null,actual_Oracle:null};
};
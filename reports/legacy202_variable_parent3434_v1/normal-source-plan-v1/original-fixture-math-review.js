function reviewOriginalCatStackFixtures(files,identity){
"use strict";
const need=(x,m)=>{if(!x)throw Error("original fixture: "+m);},hx=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join(""),unhex=s=>Uint8Array.from(s.trim().match(/../g)||[],x=>parseInt(x,16)),gcd=(a,b)=>{a=a<0n?-a:a;while(b){const r=a%b;a=b;b=r;}return a;},q=(n,d=1n)=>{const g=gcd(n,d);return{n:n/g,d:d/g};},add=(a,b)=>q(a.n*b.d+b.n*a.d,a.d*b.d),qs=a=>a.d===1n?String(a.n):a.n+"/"+a.d;
function f32(v){const sign=(v>>>31)?-1n:1n,e=(v>>>23)&255,m=v&0x7fffff;need(e!==255,"finite fixed input");if(!e&&!m)return q(0n);const n=BigInt(e?m+0x800000:m)*sign,k=(e?e-127-23:-149);return k>=0?q(n<<BigInt(k)):q(n,1n<<BigInt(-k));}
function pack(values){const b=new Uint8Array(values.length*4),v=new DataView(b.buffer);for(let i=0;i<values.length;i++){const a=values[i];v.setFloat32(4*i,Number(a.n)/Number(a.d),true);need(qs(f32(v.getUint32(4*i,true)))===qs(a),"exact selected original binary32 result");}return b;}
const specs=[
 {name:"cat-256-repeated-inputs",input_file:{bytes:6881,sha256:"cf7a24578a496477c5a31fd8b63f6040612bc2854a633f5f671a9752b71797d3"},output_file:{bytes:393,sha256:"e07840b5ae02f6e7f15037dfceea76356551112cd89b6d19c8b1c81a7ca9a85d"}},
 {name:"stack-scalars-axis-0",input_file:{bytes:1201,sha256:"140d8f274cf116f5e9fe94e4c5d22faa9ff772699965f78db790ad6a436760b0"},output_file:{bytes:617,sha256:"0b2a92c8c6f1dde59bd9b12ddcd7f1612cf6a352ecd3df15c596f9d1260946b8"}}
],reports=[];
for(const spec of specs){
 const inp=files[spec.name].input_hex,exp=files[spec.name].output_hex;need(JSON.stringify(identity(inp))===JSON.stringify(spec.input_file)&&JSON.stringify(identity(exp))===JSON.stringify(spec.output_file),"complete fixed file pair "+spec.name);
 const raw=unhex(inp),expected=unhex(exp),dv=new DataView(raw.buffer),u=p=>Number(dv.getBigUint64(p,true)),commands=Array.from({length:u(8)},(_,i)=>Array.from({length:8},(_,j)=>u(32+64*i+8*j)));
 need(String.fromCharCode(...raw.slice(0,8))==="HTORCH01"&&u(16)===raw.length&&u(24)===0,"original complete envelope");
 const tensors={},gradients={},records=[],joins=[];let next=1;
 for(let at=0;at<commands.length;at++){
  const c=commands[at],op=c[0];let value,payload=new Uint8Array();
  if(op===1){
   const shape=c.slice(3,3+c[1]),count=shape.reduce((n,d)=>n*d,1),offset=c[7];need(offset>=32+64*commands.length&&offset+4*count<=raw.length,"literal full factory data");
   const values=Array.from({length:count},(_,i)=>f32(dv.getUint32(offset+4*i,true)));value=next++;tensors[value]={shape,values,requires:c[2],parents:null};
  }else if(op===34||op===35){
   need(c[1]===0,"selected axis0 original fixtures");const offset=c[2],count=u(offset),parents=Array.from({length:count},(_,i)=>u(offset+8+8*i));need(count>0&&parents.every(p=>tensors[p]),"all original ordinary list inputs exist");
   const first=tensors[parents[0]],values=parents.flatMap(p=>tensors[p].values),shape=op===34?[values.length]:[parents.length,...first.shape];value=next++;
   tensors[value]={shape,values,requires:parents.some(p=>tensors[p].requires)?1:0,parents};
   joins.push({op,legacy_result:value,parents,occurrences:Object.fromEntries([...new Set(parents)].map(p=>[p,parents.filter(n=>n===p).length])),shape,values:values.map(qs)});
  }else if(op===29){
   const y=tensors[c[1]],seed=tensors[c[2]];need(y&&seed&&JSON.stringify(y.shape)===JSON.stringify(seed.shape),"old explicit seed full shape");
   let cursor=0;for(const p of y.parents){const x=tensors[p],part=seed.values.slice(cursor,cursor+x.values.length);cursor+=part.length;
    if(x.requires){const prior=gradients[p]||x.values.map(()=>q(0n));gradients[p]=prior.map((v,i)=>add(v,part[i]));}
   }need(cursor===seed.values.length,"each occurrence consumes its full cotangent");value=1;
  }else if(op===10||op===11){
   const t=tensors[c[1]];need(!!t,"old observed input exists");const values=op===10?t.values:gradients[c[1]];need(!!values,"old gradient computed in reference");value=values.length;payload=pack(values);
  }else throw Error("unplanned original opcode "+op);
  records.push({opcode:op,status:0,value,payload});
 }
 const extent=32+records.reduce((n,r)=>n+32+r.payload.length,0),actual=new Uint8Array(extent),a=new DataView(actual.buffer);actual.set(Array.from("HTORSP01",x=>x.charCodeAt(0)));a.setBigUint64(8,1n,true);a.setBigUint64(16,BigInt(records.length),true);let off=32;
 for(const r of records){[r.opcode,r.status,r.value,r.payload.length].forEach((v,i)=>a.setBigUint64(off+8*i,BigInt(v),true));off+=32;actual.set(r.payload,off);off+=r.payload.length;}
 need(hx(actual)===hx(expected),"entire original response reproduced by exact linear math "+spec.name);
 reports.push({name:spec.name,input_file:identity(inp),output_file:identity(exp),request:identity(raw),expected_response:identity(expected),independent_math_response:identity(actual),commands:commands.map(c=>c.map(String)),joins,leaf_gradients:Object.fromEntries(Object.entries(gradients).map(([k,v])=>[k,{exact_values:v.map(qs),logical_hex:hx(pack(v))}])),complete_expected_response_equal:true,original_fixture_modified:false});
}
return{schema:"heptatorch.legacy202-variable-parent3434.existing-fixture-math-review.v1",status:"PASS_FIXED_LEGAL_FIXTURE_MATH_ONLY",reports,original_packets:2,complete_original_commands:reports.reduce((n,r)=>n+r.commands.length,0),scope:{fixed_reference_commit:"137438748dd3aef7f19f4b908606554e713de928",HIA_VM_executed:false,native_executed:false,Torch_executed:false,Owner_bytes_read_or_created:false,actual3434_qualification_transferred:false}};
}
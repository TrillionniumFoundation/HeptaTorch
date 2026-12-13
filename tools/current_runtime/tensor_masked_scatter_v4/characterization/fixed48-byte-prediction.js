function(spec,variant) {
 const need=(x,m)=>{if(!x)throw new Error(m)}, maxI64=9223372036854775807n, widths={0:4,1:1,2:8,4:8,5:2,6:2};
 need(variant==="inactive-v1"||variant==="revision-v2","prediction variant");
 const values={};
 for(const name of ["self","mask","source"]) {
  const b=spec.bindings[name],base=spec[name];
  need(base&&b,"input spec");
  if(b.kind==="same") {need(values[b.of],"same binding order");values[name]=values[b.of];continue;}
  const prior=b.kind==="detached"?values[b.of]:null;
  need(b.kind==="new"||b.kind==="detached","binding kind");if(b.kind==="detached")need(prior,"detached binding order");
  const shape=base.shape.slice(),strides=base.strides.slice(),dtype=prior?prior.dtype:base.dtype,width=widths[dtype];
  need(width&&shape.length===strides.length&&shape.length<=64,"rank/dtype");
  need(shape.every(n=>Number.isSafeInteger(n)&&n>=0&&n<=262144)&&strides.every(n=>Number.isSafeInteger(n)&&n>=0),"geometry integers");
  const t={dtype,width,shape,strides,offset:base.offset,physical_hex:prior?prior.physical_hex:base.physical_hex,storage:prior?prior.storage:name,version:prior?prior.version:name,tensor:name};
  if(!prior&&spec.construction[name]==="expand")t.strides=shape.map(n=>n===1?1:0);
  need(Number.isSafeInteger(t.offset)&&t.offset>=0&&t.physical_hex.length%2===0,"physical input");
  values[name]=t;
 }
 const {self,mask,source}=values;
 const numel=s=>s.some(x=>x===0)?0n:s.reduce((a,x)=>a*BigInt(x),1n);
 const coordinates=(shape,index)=>{const c=new Array(shape.length);for(let i=shape.length-1;i>=0;i--){const d=BigInt(shape[i]);need(d>0n,"nonempty coordinate");c[i]=Number(index%d);index/=d;}need(index===0n,"linear index");return c;};
 const wordAt=(t,coords)=>{need(coords.length===t.shape.length,"coordinate rank");let at=BigInt(t.offset);for(let i=0;i<coords.length;i++){need(coords[i]>=0&&coords[i]<t.shape[i],"coordinate bounds");at+=BigInt(coords[i])*BigInt(t.strides[i]);}const byte=Number(at)*t.width;need(Number.isSafeInteger(byte)&&byte>=0&&(byte+t.width)*2<=t.physical_hex.length,"physical capacity");return t.physical_hex.slice(byte*2,(byte+t.width)*2);};
 const broadcastWord=(t,coords)=>wordAt(t,t.shape.map((n,i)=>n===1?0:coords[coords.length-t.shape.length+i]));
 const failure=(reason,more={})=>({index:spec.index,label:spec.label,status:"rejected",hia_status:2,reason,...more});
 if(self.dtype!==source.dtype||mask.dtype!==1)return failure("dtype-domain");
 const rank=Math.max(self.shape.length,mask.shape.length),shape=[];
 for(let axis=0;axis<rank;axis++){const a=self.shape[axis-(rank-self.shape.length)]??1,b=mask.shape[axis-(rank-mask.shape.length)]??1;if(a!==b&&a!==1&&b!==1)return failure("broadcast-incompatible");shape.push(a===1?b:a);}
 const total=numel(shape);
 if(total>16777216n)return failure("output-numel-cap");
 const strides=new Array(rank);let step=1n;
 for(let axis=rank-1;axis>=0;axis--){strides[axis]=step.toString();if(axis>0){const factor=BigInt(Math.max(shape[axis],1));if(step>maxI64/factor)return failure("canonical-stride-overflow",{shape});step*=factor;}}
 let selected=0n;
 const maskWords=[];
 for(let i=0n;i<total;i++){const c=coordinates(shape,i),w=broadcastWord(mask,c),on=BigInt("0x"+w)!==0n;maskWords.push(on);if(on)selected++;}
 if(selected>numel(source.shape))return failure("source-short",{shape,selected:Number(selected),source_numel:Number(numel(source.shape))});
 let consumed=0n,logical="";
 for(let i=0n;i<total;i++){
  let word;
  if(maskWords[Number(i)]){word=wordAt(source,coordinates(source.shape,consumed++));if(self.dtype===1)word=BigInt("0x"+word)===0n?"00":"01";}
  else {word=broadcastWord(self,coordinates(shape,i));if(variant==="revision-v2"&&self.dtype===1)word=BigInt("0x"+word)===0n?"00":"01";}
  need(word.length===self.width*2,"output raw word width");logical+=word;
 }
 need(consumed===selected,"complete exact source consumption");
 return {index:spec.index,label:spec.label,status:"ok",shape,strides:strides.map(x=>Number(x)),numel:Number(total),selected:Number(selected),source_numel:Number(numel(source.shape)),physical_hex:logical,logical_hex:logical,storage_bytes:Number(total)*self.width,storage_offset:0,dtype:self.dtype,element_width:self.width,initial_version:variant==="inactive-v1"?1:0,requires_grad:false,is_leaf:true,grad_fn:null,is_view:false,base_is_none:true,storage_fresh_from_all_inputs:true,version_fresh_from_all_inputs:true};
}
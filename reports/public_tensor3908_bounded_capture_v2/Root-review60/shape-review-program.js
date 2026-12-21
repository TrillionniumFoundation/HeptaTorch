async function rootV2ShapeReview(raw,pin,U,T,Git,J,C){
 const checks=[],need=(x,s)=>{if(!x)throw Error(s);checks.push(s);};
 const B=new Function(raw+";return createTensor188BoundedCaptureV2;")()(U,T,Git,J,C);
 B.rememberVerified(raw,pin,{complete_remote_readback_verified:true,source:"Root verified immutable SOURCE"});
 function bits(x){const a=new Uint8Array(8);new DataView(a.buffer).setFloat64(0,x,false);return Array.from(a,v=>v.toString(16).padStart(2,"0")).join("");}
 const root=Object.create(null),shared={numbers:[-0,0,1.25,Number.MIN_VALUE,9007199254740994,Infinity,-Infinity,NaN],big:1n<<80n,explicit_undefined:undefined};
 const array=[10,20];Object.defineProperty(array,"0",{enumerable:false,writable:false});Object.defineProperty(shared,"hidden",{value:"preserved",enumerable:false,writable:false,configurable:false});
 root.a=shared;root.b=shared;root.self=root;root.array=array;root.bytes=new Uint8Array([0,127,128,255]);root.same_bytes=root.bytes;root.source=raw;root.utf16="x".repeat(65535)+"\ud83d\ude80"+"\ud800"+"tail";
 root.error=new TypeError("SOURCE memory shape");Object.defineProperty(root.error,"detail",{value:root,enumerable:false,writable:false});root.error.cause=shared;
 const one=B.capture(root,"Root v2 SOURCE shape"),a=await B.restore(one,p=>B.localRead(p)),v=a.value;
 need(Object.getPrototypeOf(v)===null,"null prototype");need(v.self===v&&v.a===v.b,"cycles and shared object identity");
 need(v.array[0]===10&&v.array[1]===20&&v.array.length===2&&!Object.getOwnPropertyDescriptor(v.array,"0").enumerable&&!Object.getOwnPropertyDescriptor(v.array,"0").writable,"dense array nonenumerable nonwritable element");
 need(v.bytes===v.same_bytes&&Array.from(v.bytes).join(",")==="0,127,128,255","shared complete bytes");
 need(v.source===raw,"whole verified SOURCE projection");need(v.utf16===root.utf16,"whole UTF16 and split surrogate boundary");
 need(v.a.big===(1n<<80n)&&Object.hasOwn(v.a,"explicit_undefined")&&v.a.explicit_undefined===undefined,"bigint and explicit undefined");
 need(v.a.numbers.length===shared.numbers.length&&v.a.numbers.every((x,i)=>bits(x)===bits(shared.numbers[i])),"all original binary64 words");
 need(Object.getOwnPropertyNames(v.a).join("|")===Object.getOwnPropertyNames(shared).join("|"),"complete own field order");
 const d=Object.getOwnPropertyDescriptor(v.a,"hidden");need(d.value==="preserved"&&!d.enumerable&&!d.writable&&!d.configurable,"hidden data descriptor");
 need(v.error instanceof TypeError&&v.error.message===root.error.message&&v.error.detail===v&&v.error.cause===v.a,"Error subtype and original graph references");
 need(a.complete_Error_metadata.length===1&&a.complete_Error_metadata[0].original_intrinsic_accessor_descriptor_retained,"complete original Error metadata");
 const two=B.capture({prior_root:one.raw,root},"Root v2 nested SOURCE shape"),b=await B.restore(two,p=>B.localRead(p));
 need(b.value.prior_root===one.raw&&b.value.root.self===b.value.root,"nested capture root and cycles");
 const objects=B.closure(two).map(x=>x.pin);need(objects.every(x=>x.bytes<=675000),"unchanged675k physical object bound");
 need(one.complete_original_typed_capture===null&&two.complete_original_typed_capture===null&&b.old_complete_capture_identity===null,"no invented old aggregate identity");
 return{schema:"heptatorch.Root.v2-shape-review58.v1",status:"PASS_SOURCE_ONLY_MEMORY_ROUNDTRIP",core:pin,checks:checks.length,complete_checks:checks,first_root:one.pin,nested_root:two.pin,complete_objects:objects,original_remote_payload_reads:0,actual_ref_writes:0,native_executed:false};
}
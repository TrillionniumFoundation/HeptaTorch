"use strict";
// Result-free full input census. No valid C10 or HIA result is generated here.
function auditRequests(sha256) {
 const U=(1n<<64n)-1n;
 const B=[0n,1n,2n,5n,6n,7n,63n,64n,65n,127n,128n,255n,256n,1023n,1024n,1791n,1792n,2047n,2048n,2049n,65535n,65536n,(1n<<31n)-1n,1n<<31n,(1n<<32n)-1n,1n<<32n,(1n<<53n)-1n,1n<<53n,(1n<<63n)-1n,1n<<63n,U-1n,U];
 const E=[...B,3n,4n].sort((a,b)=>a<b?-1:a>b?1:0);
 const K=[0n,U,0x5555555555555555n,0xaaaaaaaaaaaaaaaan,...Array.from({length:64},(_,i)=>1n<<BigInt(i)),...Array.from({length:64},(_,i)=>U^(1n<<BigInt(i)))];
 function* old() {
  yield ["default",[0n,0n,0n,0n]];
  for(let a=0n;a<64n;a++)for(let b=0n;b<6n;b++){
   yield ["all_getters",[1n,a,b,0n]];
   for(let c=0n;c<2n;c++){yield ["all_setters",[2n,a,b,c]];yield ["all_guard_opens",[3n,a,b,c]];}
  }
  for(let b=1024n;b<1792n;b++)for(let a=0n;a<64n;a++)yield ["all_guard_restores",[4n,a,b,0n]];
  for(let a=0n;a<66n;a++)for(let b=0n;b<2050n;b++)yield ["complete_small_record_domain",[4n,a,b,0n]];
  for(const a of B)for(const b of B){
   yield ["u64_getter_edges",[1n,a,b,0n]];yield ["u64_record_edges",[4n,a,b,0n]];
   for(const c of B){yield ["u64_setter_edges",[2n,a,b,c]];yield ["u64_open_edges",[3n,a,b,c]];}
  }
  for(const [op,name]of [[5n,"nested_normal"],[6n,"nested_exception"]])
   for(let a=0n;a<64n;a++)for(let b=0n;b<6n;b++)for(let inside=0n;inside<6n;inside++)
    for(let outer=0n;outer<2n;outer++)for(let inner=0n;inner<2n;inner++)yield [name,[op,a,b,4n*inside+2n*inner+outer]];
 }
 function* extra(){
  for(const a of E)yield ["inference_constants",[7n,a,0n,0n,0n,0n,0n,0n]];
  for(const a of E)for(const b of E)for(const c of E)yield ["word_u64_edges",[8n,a,b,c,0n,0n,0n,0n]];
  for(let a=0n;a<64n;a++)for(let b=0n;b<2n;b++)yield ["word_all_flags",[8n,a,b,0n,0n,0n,0n,0n]];
  for(const a of K)for(let b=0n;b<2n;b++)for(const c of [1n,2n])yield ["word_all_key_bits",[8n,a,b,c,0n,0n,0n,0n]];
  for(const a of E)for(const b of E)yield ["restore_u64_edges",[9n,a,b,0n,0n,0n,0n,0n]];
  for(let a=0n;a<64n;a++)yield ["restore_all_flags",[9n,a,0n,0n,0n,0n,0n,0n]];
  for(const a of K)for(const b of [1n,2n])yield ["restore_all_key_bits",[9n,a,b,0n,0n,0n,0n,0n]];
  for(const a of E)for(const b of E)for(const c of E)yield ["validate_u64_edges",[10n,a,b,c,0n,0n,0n,0n]];
  for(let a=0n;a<64n;a++)for(let b=0n;b<2n;b++)for(let c=0n;c<3n;c++)yield ["validate_all_flags",[10n,a,b,c,0n,0n,0n,0n]];
  for(let i=0;i<E.length;i++)for(const d of E)for(const e of E)yield ["atomic_u64_edges",[11n,E[i],K[(i*7+3)%K.length],K[(i*11+5)%K.length],d,e,0n,0n]];
  for(let a=0n;a<64n;a++)for(let i=0;i<K.length;i++)for(let d=0n;d<2n;d++)yield ["atomic_all_flags_keysets",[11n,a,K[i],K[(i*17+11)%K.length],d,BigInt(i%3),0n,0n]];
  for(const [op,name]of [[12n,"inference_nested_normal"],[13n,"inference_nested_exception"]])
   for(let a=0n;a<64n;a++)for(let i=0;i<K.length;i++)for(let d=0n;d<2n;d++)for(let e=0n;e<2n;e++)
    yield [name,[op,a,K[i],K[(i*17+11)%K.length],d,e,(a*7n+BigInt(i)+3n*d+5n*e)%64n,K[(i*23+Number(a))%K.length]]];
 }
 function valid(r){
  const [op,a,b,c,d,e]=r;
  if(op===0n)return true;
  if(op===1n)return a<64n&&b<6n;
  if(op===2n||op===3n)return a<64n&&b<6n&&c<2n;
  if(op===4n)return a<64n&&b>=1024n&&b<2048n&&(b/128n)%8n<6n;
  if(op===5n||op===6n)return a<64n&&b<6n&&c<24n;
  if(op===7n)return a<4n;
  if(op===8n)return b<2n&&c<3n&&(c!==0n||a<64n);
  if(op===9n)return b<3n&&(b!==0n||a<64n);
  if(op===10n)return a<64n&&b<2n&&c<3n;
  if(op===11n)return a<64n&&d<2n&&e<3n;
  return a<64n&&d<2n&&e<2n&&r[6]<64n;
 }
 const raw=new Uint8Array(477339*64),oldraw=new Uint8Array(272389*32),view=new DataView(raw.buffer),oldview=new DataView(oldraw.buffer);
 const groups={},operations=Array(14).fill(0),actual=Array(14).fill(0),refusals=Array(14).fill(0),wrapper=Array(14).fill(0);
 const counters={inference_field_getters:0,inference_field_setters:0,InferenceMode_scopes:0,inference_keyset_reads:0,inference_keyset_forces:0,inference_inner_exception_unwinds:0,inference_outer_exception_unwinds:0};
 let requests=0,words=0,calls=0;
 function row(name,r,isOld){
  const op=Number(r[0]),admitted=valid(r);groups[name]=(groups[name]||0)+1;operations[op]++;
  const extent=(op===5||op===6)?6:op===11?7:op>=12?18:1;
  const used=(op===5||op===6)?5:op===11?(admitted?7:1):op>=12?14:1;
  words+=extent;calls+=used;
  if(!admitted)refusals[op]++;else if(op===10)wrapper[op]++;else actual[op]++;
  for(let k=0;k<8;k++){const v=r[k]??0n;if(v<0n||v>U)throw Error("u64");view.setBigUint64(requests*64+k*8,v,true);if(isOld&&k<4)oldview.setBigUint64(requests*32+k*8,v,true);}
  requests++;
  if(!isOld&&admitted&&op!==10){
   let scopes=0,gets=0,sets=0,reads=0,forces=0;
   if(op===7){if(r[1]>=2n){scopes=1;gets=6;}}
   else if(op===8){scopes=1;gets=6;sets=6;reads=1;forces=1;}
   else if(op===9){scopes=1;gets=6;sets=12;reads=1;forces=2;}
   else if(op===11){scopes=1;gets=12;sets=6;reads=2;forces=1;}
   else {scopes=2;gets=36;sets=12;reads=6;forces=2;if(op===13){counters.inference_inner_exception_unwinds++;counters.inference_outer_exception_unwinds++;}}
   counters.InferenceMode_scopes+=scopes;counters.inference_field_getters+=gets;counters.inference_field_setters+=sets;counters.inference_keyset_reads+=reads;counters.inference_keyset_forces+=forces;
  }
 }
 for(const[name,r]of old())row(name,r,true);
 if(requests!==272389||words!==364549||calls!==346117)throw Error("whole old counts");
 for(const[name,r]of extra())row(name,r,false);
 const original={bytes:oldraw.length,sha256:sha256(oldraw)};
 if(original.sha256!=="84d7a60ccd06ce54bda6dd6864a6346eea95075b67ee665a80ac2c691181acfa")throw Error("full original input SHA");
 if(requests!==477339||words!==2055627||calls!==1531359)throw Error("whole new counts");
 return {schema:"heptatorch.inference-mode-state.result-free-JS-census.v1",requests,response_words:words,native_export_calls:calls,groups,operations,actual_C10_requests_by_operation:actual,raw_wrapper_refusals_by_operation:refusals,wrapper_only_successful_validations_by_operation:wrapper,actual_C10_requests:actual.reduce((a,b)=>a+b),raw_wrapper_refusals:refusals.reduce((a,b)=>a+b),wrapper_only_successful_validations:wrapper.reduce((a,b)=>a+b),direct_inference_reference_helper_and_scope_counters:counters,request_identity:{bytes:raw.length,sha256:sha256(raw)},complete_original_boolean_input:original,original_prefix_whole_byte_inverse:true,expected_outputs_generated:false,Python_C10_HIA_executed:false};
}
if(typeof module!=="undefined")module.exports={auditRequests};

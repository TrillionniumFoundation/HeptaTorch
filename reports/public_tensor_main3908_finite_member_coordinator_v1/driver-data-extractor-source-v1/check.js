function checkTensor188DriverDataExtractor(sources){
"use strict";
const U=new Function(sources.identity)(),UTF8=new Function(sources.utf8+";return createStrictUtf8();")(),Git=new Function(sources.git_identity+";return createReceiptGitBlobIdentity;")()(UTF8),J=new Function(sources.lossless_json)(),C=new Function(sources.capture_codec+";return createDptrMetadataCaptureCodec;")()(U,J),Capture=new Function(sources.Root_capture+";return createFixed1071RootErrorAwareCapture;")(),Factory=new Function(sources.extractor+";return createTensor188DriverDataExtractor;")();
const checks=[],captures=[],need=(v,m)=>{checks.push({condition:m,pass:!!v});if(!v)throw Error("NON_NATIVE data extraction: "+m);};let interfaceCalls=0;
const api={call(){interfaceCalls++;throw Error("must not invoke retained API");}};
function snapshot(value){
 const phase={schema:"NON_NATIVE_PHASE_LOCAL",complete_primary_throw:{present:true,value},events:[{complete_original_throw:value}],complete_portable_snapshot:{NON_NATIVE:true},complete_capture_raw:"NON_NATIVE complete saved phase text",capture_instance:api};
 return{complete_driver_local:{complete_phase_A_local:phase,complete_phase_B_local:null,complete_failed_member_capture:{A:phase,B:null,evidence:{complete_original_events:[],complete_capture:{raw:"NON_NATIVE evidence",capture_instance:api}}}},complete_boundary_local:{complete_tool_events:[{return_present:true,complete_original_return:value}],complete_state_events:[{return_present:true,complete_original_return:value}],complete_state_values:[value],complete_latest_state_values:[{key:"NON_NATIVE",value}],complete_operation_locals:[{complete_member_local_capture:phase}],complete_capture_attempts:[{portable:{NON_NATIVE:true},raw:null,instance:api}]},retained_original_member:api,complete_IO:{complete_IO:[],unknown_creates:[]}};
}
const primary=value=>({return_present:false,throw_present:true,complete_original_return:undefined,complete_original_throw:value});
for(const [label,value]of [["undefined",undefined],["null",null],["false",false],["zero",0],["negative-zero",-0],["string","NON_NATIVE original"]]){
 const x=Factory({U,UTF8,Git,C,Capture}),s=snapshot(value),p=primary(value),out=x.extract(p,s);
 need(out.complete_original_primary===p&&Object.is(out.complete_original_primary.complete_original_throw,value),"exact primary presence/value "+label);
 need(Object.is(out.complete_data_snapshot.complete_boundary_local.complete_state_values[0],value),"unfiltered state value "+label);
 const rendered=x.render(p,s);need(rendered.complete_capture_raw.length>0,"complete typed result "+label);captures.push({case:label,...rendered});
}
const error=new TypeError("NON_NATIVE original TypeError");Object.defineProperty(error,"detail",{value:{NON_NATIVE:true},enumerable:false});error.cause=new Error("NON_NATIVE original cause");
const x=Factory({U,UTF8,Git,C,Capture}),s=snapshot(error),p=primary(error),out=x.extract(p,s);
need(out.complete_data_snapshot.complete_boundary_local.complete_tool_events[0].complete_original_return===error&&out.complete_data_snapshot.complete_boundary_local.complete_state_values[0]===error,"exact shared SDK/state Error retained");
need(out.complete_data_snapshot.complete_driver_local.complete_phase_A_local.complete_primary_throw.value===error&&Object.getOwnPropertyDescriptor(error,"detail").enumerable===false,"phase original Error and non-enumerable data retained");
need(!Object.hasOwn(out.complete_data_snapshot,"retained_original_member")&&!Object.hasOwn(out.complete_data_snapshot.complete_driver_local.complete_phase_A_local,"capture_instance")&&!Object.hasOwn(out.complete_data_snapshot.complete_boundary_local.complete_capture_attempts[0],"instance"),"only declared callable slots omitted");
need(out.omitted_callable_interfaces.length===6&&interfaceCalls===0,"all known interfaces listed and none invoked");
captures.push({case:"real-Error",...x.render(p,s)});
let getters=0;const custom=new Error("NON_NATIVE custom");Object.defineProperty(custom,"stack",{get(){getters++;return"must not read";},configurable:true});
const cx=Factory({U,UTF8,Git,C,Capture}),cs=snapshot(custom),cp=primary(custom);cx.extract(cp,cs);let refused=false;try{cx.render(cp,cs);}catch{refused=true;}
need(refused&&getters===0&&cx.getLastExtraction().complete_original_primary===cp&&cx.getLastExtraction().complete_data_packet.complete_original_primary.complete_original_throw===custom,"custom SDK stack rejected by typed capture without getter; full originals retained");
const tx=Factory({U,UTF8,Git,C,Capture}),ts=snapshot(1),tp=primary(undefined);Object.defineProperty(ts.complete_driver_local,"owned_accessor",{get(){getters++;return 3;},enumerable:true});refused=false;try{tx.extract(tp,ts);}catch{refused=true;}
need(refused&&getters===0&&tx.getLastExtraction().complete_original_primary===tp&&tx.getLastExtraction().complete_original_snapshot===ts,"owned-record accessor refused before read; primary and raw snapshot retained");
const toolFunction=function NON_NATIVE_tool_return(){return 1;},fx=Factory({U,UTF8,Git,C,Capture}),fs=snapshot(toolFunction),fp=primary(toolFunction),fd=fx.extract(fp,fs);
need(fd.complete_data_snapshot.complete_boundary_local.complete_tool_events[0].complete_original_return===toolFunction,"unrecognized SDK function is preserved, never mistaken for an interface");
refused=false;try{fx.render(fp,fs);}catch{refused=true;}
need(refused&&fx.getLastExtraction().complete_data_packet!==null,"fresh extraction packet remains available on typed refusal");
need(fx.getLastExtraction().complete_data_packet.complete_original_primary.complete_original_throw===toolFunction,"full unsupported original remains after refusal");
return{schema:"heptatorch.public.tensor3908.driver-data-extractor-controls.v1",status:"PASS_EXPLICIT_NON_NATIVE_EXTRACTION_ONLY",checks,checks_count:checks.length,complete_typed_control_captures:captures,custom_getter_calls:getters,retained_interface_calls:interfaceCalls,actual_driver_calls:0,actual_tools:0,actual_payload_reads:0,actual_GO_START_or_refs:0};
}

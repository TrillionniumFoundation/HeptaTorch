function runArgumentAdmissionModel(definitions,oldDefinitions,engine,sessionCode,identity,options={}) {
 const need=(ok,why)=>{if(!ok)throw Error("argument compatibility model: "+why);};
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
 const tracked=["command_argument","scoped3204_previous_command_argument","rankn_previous_public_node",...Object.keys(definitions).filter(n=>n.startsWith("ranknmmad3128_"))];
 const VM=eval("("+engine+")"),vm0=VM(definitions,tracked);
 const initial=new Uint8Array(Number(139264n+vm0.run("so_state_size",[64n,131072n])));
 need(vm0.run("init_state",[initial,64n,131072n])===1n,"whole original initialization");
 const session=eval("("+sessionCode+")")(definitions,engine,initial,identity,tracked);
 const dtype=options.dtype??0,rank=options.rank??5,requiresGrad=options.requires_grad??false;
 need([0,4,5,6].includes(dtype)&&Number.isSafeInteger(rank)&&rank>=1&&rank<=64,"bounded case");
 const shape=[...Array(Math.max(0,rank-2)).fill(1),...(rank===1?[6]:[2,3])],strides=[];
 let stride=1;for(let i=shape.length-1;i>=0;i--){strides.unshift(stride);stride*=shape[i];}
 if(options.noncontiguous){need(rank>=2,"rank for original dense noncontiguous recipe");strides[rank-2]=1;strides[rank-1]=2;}
 const width=dtype===0?4:dtype===4?8:2,word=dtype===0?"0000803f":dtype===4?"000000000000f03f":dtype===5?"003c":"803f";
 const recipe={dtype,shape,strides,offset:0,storage_elements:6,width,physical_hex:word.repeat(6)};
 const created=session.create(recipe,"create-public-root");let handle=BigInt(created.value);
 let enabled=null;if(requiresGrad)enabled=session.enter([202,1,1,handle,0,0,0,0],new Uint8Array(0),"enable-direct-leaf",0);
 const setupHandles={root:String(handle)};
 if(options.derived) {
  need([5,6].includes(dtype)&&requiresGrad&&rank>=5,"existing complete TT/TDL domain");
  const root=handle,seedRecipe={...recipe,strides:recipe.strides.slice()};let ss=1;for(let i=rank-1;i>=0;i--){seedRecipe.strides[i]=ss;ss*=shape[i];}
  const seed=BigInt(session.create(seedRecipe,"create-typed-seed").value),triangle=BigInt(session.enter([60011,2,1,root,0,0,0,0],new Uint8Array(0),"original-typed-triangle",0).value);
  const backward=session.enter([217,3,1,triangle,seed,1,0,0],new Uint8Array(0),"original-typed-backward",0);
  need(backward.value==="1","whole original backward acknowledgement");
  const gradient=BigInt(session.enter([217,3,2,root,0,0,0,0],new Uint8Array(0),"original-gradient-publication",0).value);
  need(gradient!==0n,"actual original TDL gradient published");
  Object.assign(setupHandles,{seed:String(seed),triangle:String(triangle),gradient:String(gradient)});
  handle=options.derived==="gradient"?gradient:options.derived==="triangle"?triangle:root;
 }
 const node=session.vm.run("rankn_previous_public_node",[session.state,handle]);
 need(node!==0n&&session.get(session.state,0)===0n,"original full public resolver");
 const committed=identity(session.state),oldVM=VM(oldDefinitions,tracked),newVM=VM(definitions,tracked),rows=[];
 function completeDifference(base,current) {
  need(base.length===current.length,"entire state extent retained");const differences=[];let start=-1;
  for(let i=0;i<=base.length;i++){const changed=i<base.length&&base[i]!==current[i];if(changed&&start<0)start=i;if(!changed&&start>=0){differences.push({offset:start,before_hex:hex(base.slice(start,i)),after_hex:hex(current.slice(start,i))});start=-1;}}
  const restored=Uint8Array.from(base);
  for(const row of differences){const from=Uint8Array.from(row.before_hex.match(/../g)||[],x=>parseInt(x,16)),to=Uint8Array.from(row.after_hex.match(/../g)||[],x=>parseInt(x,16));need(from.length===to.length,"lossless same-extent delta");for(let i=0;i<from.length;i++)need(restored[row.offset+i]===from[i],"full recorded before bytes");restored.set(to,row.offset);}
  need(restored.every((v,i)=>v===current[i]),"entire after state exactly reconstructs");return{full_bytes_compared:base.length,base:committed,result:identity(current),complete_byte_differences:differences};
 }
 const probes=options.probes??[[32,1],[32,2],[32,0],[32,3],[31,1],[33,1],[9,1],[18,1],[19,1]];
 for(const [opcode,position]of probes) {
  const oldState=Uint8Array.from(session.state),newState=Uint8Array.from(session.state);
  const oldValue=oldVM.run("command_argument",[oldState,BigInt(opcode),BigInt(position),handle],100000000),oldSteps=oldVM.steps;
  const newValue=newVM.run("command_argument",[newState,BigInt(opcode),BigInt(position),handle],100000000),newSteps=newVM.steps;
  const oldError=session.get(oldState,0),newError=session.get(newState,0);
  const oldId=identity(oldState),newId=identity(newState);
  rows.push({opcode,position,handle:String(handle),node:String(node),old_value:String(oldValue),new_value:String(newValue),old_error:String(oldError),new_error:String(newError),old_state:oldId,new_state:newId,old_steps:oldSteps,new_steps:newSteps,old_complete_delta:completeDifference(session.state,oldState),new_complete_delta:completeDifference(session.state,newState),old_complete_bytes_unchanged:eq(oldId,committed),new_complete_bytes_unchanged:eq(newId,committed),whole_old_new_equal:eq(oldId,newId)&&oldValue===newValue});
 }
 return {schema:"heptatorch.scoped-main3204-typed2877.argument-source-model.v1",status:"SOURCE_MODEL_OBSERVED",recipe,requires_grad:requiresGrad,setupHandles,derived:options.derived??null,initial:identity(initial),whole_creation_history:session.history,complete_committed_state:committed,complete_committed_state_hex:hex(session.state),node:String(node),handle:String(handle),rows,coverage:{old:{blocks:[...oldVM.coverage.blocks].sort(),edges:[...oldVM.coverage.edges].sort(),calls:[...oldVM.coverage.calls].sort()},current:{blocks:[...newVM.coverage.blocks].sort(),edges:[...newVM.coverage.edges].sort(),calls:[...newVM.coverage.calls].sort()}},native_executed:false,actual_Torch_executed:false};
}
function runPortableForwardCase(definitions,engineCode,sessionCode,case_,identity,observeOwner,reference,delta,entryName){
 const need=(x,m)=>{if(!x)throw Error(case_.name+": "+m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
 const VM=eval("("+engineCode+")"),makeSession=eval("("+sessionCode+")"),tracked=Object.keys(definitions).filter(n=>n.startsWith("scoped3204_rankn_forward_v1_")||n.startsWith("ranknmmad3128_"));
 const vm0=VM(definitions,tracked),pool=BigInt(case_.initial_pool??524288),initial=new Uint8Array(Number(139264n+vm0.run("so_state_size",[64n,pool])));
 need(vm0.run("init_state",[initial,64n,pool])===1n,"whole original initialization");
 const entryAttempts=[],sessions=[],coverage={blocks:new Set(),edges:new Set(),calls:new Set()};
 function sessionFor(state){
  const session=makeSession(definitions,engineCode,state,identity,tracked),original=session.vm.run.bind(session.vm);
  session.vm.run=function(name,args,cap){
   if(name!=="entry")return original(name,args,cap);
   const before=Uint8Array.from(args[2]),value=original(name,args,cap),steps=session.vm.steps;
   entryAttempts.push({function:"entry",request:identity(args[0]),request_hex:hex(args[0]),cloned_state:delta(initial,before,identity),actual_trial_state:delta(initial,args[2],identity),returned:String(value),response:identity(args[1].slice(0,Number(value))),response_hex:hex(args[1].slice(0,Number(value))),source_instructions:steps});
   return value;
  };
  sessions.push(session);return session;
 }
 let session=sessionFor(initial),a=session.create(case_.a,case_.name+":create-left"),b=case_.same_handle?a:session.create(case_.b,case_.name+":create-right");
 if(case_.enable_left_grad)session.enter([202,1,1,a.value,0,0,0,0],new Uint8Array(0),case_.name+":enable-left-direct-leaf");
 const handles=[...new Set([a.value,b.value])],setup=Uint8Array.from(session.state),beforeOwner=observeOwner(setup,handles);
 let committed=Uint8Array.from(setup),slots=session.vm.run("so_rget",[committed,16n]),activePool=session.vm.run("so_rget",[committed,24n]),result=0n,observedStatus=-1n;
 const attempts=[];
 for(let ordinal=0;ordinal<8;ordinal++){
  const trial=new Uint8Array(Number(139264n+session.vm.run("so_state_size",[slots,activePool])));
  need(session.vm.run("clone_state",[committed,trial,slots,activePool])===0n,"original complete clone/migrate");
  const clone=Uint8Array.from(trial),value=session.vm.run(entryName,[trial,BigInt(a.value),BigInt(b.value)],1000000000),steps=session.vm.steps,error=session.get(trial,0),hintSlots=session.get(trial,48),hintPool=session.get(trial,56);
  const row={ordinal,slots:String(slots),pool:String(activePool),cloned_state:delta(initial,clone,identity),complete_trial_state:delta(initial,trial,identity),function:entryName,arguments:[a.value,b.value],returned:String(value),error:String(error),hint_slots:String(hintSlots),hint_pool:String(hintPool),source_instructions:steps};attempts.push(row);
  if(error===3n&&(hintSlots>slots||hintPool>activePool)){row.discarded_and_retried_from_complete_original=true;need(eq(identity(committed),identity(setup)),"discarded failed trial never mutates committed state");slots=hintSlots>slots?hintSlots:slots;activePool=hintPool>activePool?hintPool:activePool;continue;}
  observedStatus=error;result=value;
  if(error===0n){need(value>0n,"successful public result handle");committed=trial;row.committed=true;}else{need(value===0n,"refusal has no result handle");row.discarded=true;need(eq(identity(committed),identity(setup)),"whole committed atomic refusal");}
  break;
 }
 need(observedStatus===BigInt(case_.status??0),"actual HIA component status "+observedStatus+" expected "+(case_.status??0));
 const phases=[{label:"inputs",state:delta(initial,setup,identity),owner:beforeOwner}],expected=case_.status?null:reference(case_.a,case_.same_handle?case_.a:case_.b);
 let resultOwner=null;
 if(observedStatus===0n){
  const after=observeOwner(committed,[...handles,String(result)]);resultOwner=after.seen[String(result)];
  for(const h of handles)need(eq(beforeOwner.seen[h],after.seen[h]),"every entire input descriptor/storage/Version/geometry byte unchanged");
  need(expected.status===0&&eq(resultOwner.shape,expected.shape)&&eq(resultOwner.strides,expected.strides)&&resultOwner.numel===expected.numel&&resultOwner.logical_hex===expected.logical_hex,"all independent forward value bits and geometry");
  need(resultOwner.physical_hex===expected.logical_hex&&resultOwner.offset_bytes==="0"&&resultOwner.version_row[2]==="0","whole compact output physical storage and original version");
  need(handles.every(h=>after.seen[h].storage_token!==resultOwner.storage_token&&after.seen[h].version_handle!==resultOwner.version_handle),"independent result storage and Version");
  phases.push({label:"computed",state:delta(initial,committed,identity),owner:after});
  session=sessionFor(committed);
  const readBefore=identity(session.state),query=session.enter([147,1,2,result,0,0,0,0],new Uint8Array(0),case_.name+":query-output"),read=session.enter([147,1,3,result,0,0,0,0],new Uint8Array(0),case_.name+":read-output");
  need(eq(readBefore,identity(session.state)),"both whole public read-only states unchanged");
  const response=Uint8Array.from(read.response_hex.match(/../g),x=>parseInt(x,16));need(hex(response.slice(64))===expected.logical_hex,"whole original public read wire value bytes");
  const qr=Uint8Array.from(query.response_hex.match(/../g),x=>parseInt(x,16)),qw=Array.from({length:(qr.length-64)/8},(_,i)=>String(session.get(qr,64+8*i)));
  const want=["1",String(resultOwner.dtype),String(resultOwner.rank),resultOwner.numel,"0",String(expected.logical_hex.length/(2*resultOwner.width)),resultOwner.storage_token,resultOwner.version_handle,"0","0","0","0",resultOwner.geometry?resultOwner.geometry.hold:"0",resultOwner.geometry?String(64+16*resultOwner.rank):"0",...resultOwner.shape,...resultOwner.strides];
  need(eq(qw,want),"every public query field");
  const live=[...new Set([...handles,String(result)])],order=case_.inputs_first?[...handles,String(result)]:[String(result),...handles];
  for(const h of order){
   session.enter([147,1,5,h,0,0,0,0],new Uint8Array(0),case_.name+":release-"+h);
   live.splice(live.indexOf(h),1);
   const owner=observeOwner(session.state,live);
   phases.push({label:"released-"+h,state:delta(initial,session.state,identity),owner});
   session.enter([147,1,2,h,0,0,0,0],new Uint8Array(0),case_.name+":stale-"+h,1);
  }
  if(case_.reuse){
   const fresh=session.create(case_.a,case_.name+":reuse-retired-slot");need(![...handles,String(result)].includes(fresh.value)&&(BigInt(fresh.value)>>32n)>1n,"fresh generation after real reclamation");
   const owner=observeOwner(session.state,[fresh.value]);phases.push({label:"reused-generation",state:delta(initial,session.state,identity),owner});
   for(const h of [...handles,String(result)])session.enter([147,1,2,h,0,0,0,0],new Uint8Array(0),case_.name+":old-generation-"+h,1);
   session.enter([147,1,5,fresh.value,0,0,0,0],new Uint8Array(0),case_.name+":release-reused-generation");
  }
  const finalOwner=observeOwner(session.state,[]);phases.push({label:"all-reclaimed",state:delta(initial,session.state,identity),owner:finalOwner});committed=Uint8Array.from(session.state);
 }else{
  need(eq(beforeOwner,observeOwner(committed,handles))&&eq(identity(committed),identity(setup)),"complete rejection state and Owner objects unchanged");
  phases.push({label:"refused-uncommitted",state:delta(initial,committed,identity),owner:beforeOwner});
 }
 for(const v of vm0.coverage.calls)if(v.startsWith("NATIVE_SUPPORT_BINDING_AUDIT:"))coverage.calls.add(v);
 for(const s of sessions)for(const k of Object.keys(coverage))for(const v of s.vm.coverage[k])coverage[k].add(v);
 return{schema:"heptatorch.scoped-main3204-typed2877.portable-rankn-forward-case.v1",status:"PASS_COMPLETE_FINITE_SOURCE_MODEL_ONLY",case:case_,initial:identity(initial),complete_initial_state_hex:hex(initial),input_handles:handles,component_call:{entry:entryName,attempts,result:String(result),status:String(observedStatus),public_opcode32_dispatched:false,caller_transaction_model:"complete original clone_state/migrate; failed trial discarded; capacity retry restarts from committed original; success commits only after full function return"},independent_JS_reference:expected,complete_public_histories:sessions.flatMap(s=>s.history),complete_original_entry_attempts:entryAttempts,complete_owner_phases:phases,final:identity(committed),coverage:Object.fromEntries(Object.entries(coverage).map(([k,v])=>[k,[...v].sort()])),qualification:{source_model:true,native:false,Torch:false,production:"HOLD"}};
}
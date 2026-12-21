function createTrackedF64CumsumPeer(U,G){
  function id(raw){return {blob_sha:G(raw,U),...U.identity(raw)};}
  function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
  function abi(raw){const m=/^fn \w+\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)\n/.exec(raw);if(!m)throw Error("full HIA signature");return {parameters:m[1]?m[1].split(",").map(x=>x.split(":")[1]):[],results:m[2]?m[2].split(","):[],effects:m[3].split(",").sort()};}
  function block(raw,name){const re=new RegExp("^block "+name+"\\(([^\\n]*)\\)\\n","m"),m=re.exec(raw);if(!m)throw Error("block "+name);const tail=raw.slice(m.index+m[0].length),e=tail.search(/^(?:block |end$)/m);if(e<0)throw Error("block end");return {parameters:m[1].split(",").map(x=>x.split(":")[0]),raw:tail.slice(0,e)};}
  function fields(raw,words,node){
    const b=block(raw,"fields"),env=Object.create(null),trace=[];env[b.parameters[0]]="SOURCE_MEMORY_MODEL";env[b.parameters[1]]=BigInt(node);
    const value=x=>{if(!Object.prototype.hasOwnProperty.call(env,x))throw Error("unbound "+x);return env[x];};
    const repr=x=>typeof x==="bigint"?x.toString():x;
    for(const line of b.raw.trimEnd().split("\n")){
      const branch=/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line);
      if(branch){const take=value(branch[1]);if(typeof take!=="boolean")throw Error("branch bool");return {selected_block:take?branch[2]:branch[4],branch_instruction:line,condition:take,trace};}
      const m=/^  (\w+):(u64|bool) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);if(!m)throw Error("unsupported fields instruction "+line);
      const args=m[4]?m[4].split(",").map(value):[];let v;
      if(m[3]==="const"){const q=/"value":([0-9]+)/.exec(m[5]||"");if(!q)throw Error("integer constant");v=BigInt(q[1]);}
      else if(m[3]==="call"){const target=JSON.parse(m[5]).function;if(target==="dptr")v=args[1]*1024n;else if(target==="getw"||/^main3884calls_getw_\d+$/.test(target)){const offset=args[1]-BigInt(node)*1024n;v=BigInt(words[offset.toString()]||0);}else throw Error("fields has unexpected call "+target);}
      else if(m[3]==="int.add.wrap")v=BigInt.asUintN(64,args[0]+args[1]);
      else if(m[3]==="bit.or")v=args[0]|args[1];
      else if(m[3]==="bool.and")v=args[0]&&args[1];
      else if(m[3]==="bool.or")v=args[0]||args[1];
      else if(m[3]==="compare.eq")v=args[0]===args[1];
      else if(m[3]==="compare.ne")v=args[0]!==args[1];
      else if(m[3]==="compare.lt")v=args[0]<args[1];
      else if(m[3]==="compare.le")v=args[0]<=args[1];
      else if(m[3]==="compare.gt")v=args[0]>args[1];
      else if(m[3]==="compare.ge")v=args[0]>=args[1];
      else throw Error("unsupported arithmetic "+m[3]);
      env[m[1]]=v;trace.push({instruction:line,value:repr(v)});
    }throw Error("fields did not terminate");
  }
  async function review(input,readWhole){
    const checks=[],whole=[],resolved={};
    function check(label,ok,detail=null){checks.push({label,pass:!!ok,detail});if(!ok)throw Object.assign(Error(label),{complete_checks:checks});}
    function verify(pin,raw,label){const identity=id(raw);check(label,identity.blob_sha===pin.blob_sha&&identity.bytes===pin.bytes&&identity.sha256===pin.sha256,{expected:pin,actual:identity});return raw;}
    const cr=verify(input.component,await readWhole(input.component),"complete original candidate component");
    whole.push(input.component);const c=JSON.parse(cr);
    for(const pin of input.units){resolved[pin.blob_sha]=verify(pin,await readWhole(pin),"complete original provider "+pin.name);whole.push(pin);}
    const f={};const definitions=[];
    for(const pin of input.functions){
      const raw=resolved[pin.unit_blob_sha],body=raw.slice(pin.byte_offset,pin.byte_end);
      check("complete unique original "+pin.name,body.startsWith("fn "+pin.name+"(")&&body.endsWith("\nend\n")&&raw.indexOf(body)===raw.lastIndexOf(body));
      verify(pin.identity,body,"whole original function "+pin.name);check("typed ABI "+pin.name,same(abi(body),pin.ABI));f[pin.name]=body;definitions.push({...pin,complete_body:body});
    }
    check("candidate consists of six replacements and three new definitions",c.replacements.length===6&&c.additions.length===3&&Object.keys(c.body_map).length===9);
    const candidates=[];
    for(const r of c.replacements){verify(r.before_identity,r.complete_before,"component complete before "+r.name);verify(r.after_identity,r.complete_after,"component complete after "+r.name);check("replacement exact body map "+r.name,c.body_map[r.name]===r.complete_after);check("replacement ABI preserved "+r.name,same(abi(r.complete_before),abi(r.complete_after)));let current=r.complete_before;
      for(const e of r.edits){check("forward coordinate "+r.name+"/"+e.label,current.slice(e.offset,e.offset+e.before.length)===e.before);current=current.slice(0,e.offset)+e.after+current.slice(e.offset+e.before.length);}
      check("complete forward "+r.name,current===r.complete_after);
      for(const e of [...r.edits].reverse()){check("inverse coordinate "+r.name+"/"+e.label,current.slice(e.offset,e.offset+e.after.length)===e.after);current=current.slice(0,e.offset)+e.before+current.slice(e.offset+e.after.length);}
      check("complete inverse "+r.name,current===r.complete_before);candidates.push({name:r.name,identity:r.after_identity,complete_body:r.complete_after});
    }
    for(const r of c.additions){verify(r.identity,r.complete_body,"complete added body "+r.name);check("added exact body map "+r.name,c.body_map[r.name]===r.complete_body);candidates.push({name:r.name,identity:r.identity,complete_body:r.complete_body});}
    const b=c.body_map;
    const has=(raw,s)=>raw.includes(s);
    check("make uses full existing f64ad_node_valid",has(b.cumsumad_f64_v1_make,'call(s,source) {"function":"f64ad_node_valid"}'));
    check("make requires original tracked flag",has(b.cumsumad_f64_v1_make,"tracked:bool = compare.eq(req,one)"));
    check("original validator admits complete binary nodes",has(f.f64leafviewad_previous_node_valid_v1,'"function":"f64binaryad_node_valid"'));
    check("new validator retains original admission before scan",has(b.f64ad_node_valid,'call(start_s,start_node) {"function":"f64leafviewad_previous_node_valid_v1"}')&&has(b.f64ad_node_valid,"branch accepted yes() view(start_s,start_node)"));
    check("public binary selects two tracked F64 operands",has(f.binary,'v28:bool = compare.eq(v26,v27)')&&has(f.binary,'v33:bool = compare.eq(v31,v32)')&&has(f.binary,'v37:bool = bool.and(v36,v33)')&&has(f.binary,'branch v37 left_admit'));
    check("binary multiply has distinct original numeric/record path",has(f.binary,'"function":"f64binaryad_multiply_tensor"')&&has(f.binary,'"function":"f64inplacead_record"'));
    check("scan preflights chain before seed",b.f64ad_backward.indexOf('call(cps,cpn) {"function":"f64ad_chain_check"}')<b.f64ad_backward.indexOf('call(cms,cmn,cmseed) {"function":"f64ad_seed"}'));
    check("chain skips scan Saved and enters its parent",has(b.f64ad_chain_check,'cl_scan_tag:u64 = const() {"value":63290}')&&has(b.f64ad_chain_check,"branch cl_selected clone_edge")&&has(b.f64ad_chain_check,"jump loop(cl_s2,cl_parent)"));
    check("chain kind3 enters one tracked parent Saved checker",has(b.f64ad_chain_check,'fi_three:u64 = const() {"value":3}')&&has(b.f64ad_chain_check,"fi_mul:bool = compare.eq(fi_op,fi_three)")&&has(b.f64ad_chain_check,"branch fi_selected f64inplacead_saved")&&has(b.f64ad_chain_check,'"function":"f64inplacead_saved_check"'));
    check("selected Saved checker requires elementary node admission",has(f.f64inplacead_saved_check,'"function":"f64inplacead_node_valid"')&&has(f.f64inplacead_saved_check,"branch v3 kind(start_s,start_node) bad(start_s)")&&has(f.f64inplacead_saved_check,'v26:u64 = const() {"value":7}'));
    check("elementary node admission calls complete local fields validator",has(f.f64inplacead_node_valid,'"function":"f64elementary3112_local_node_valid"')&&has(f.f64inplacead_node_valid,"branch exact_elementary_root chain")&&has(f.f64inplacead_node_valid,'zero:u64 = const() {"value":0}'));
    const words={"0":1,"8":2,"32":1,"40":3,"48":1,"56":2,"72":1,"80":1,"208":1,"312":0,"328":0,"576":4};
    const models=[];
    for(const [name,rightFlag,expectedBinary,expectedElementary] of [["two tracked F64 operands",1,"binding","no"],["one tracked and constant right",0,"no","binding"],["invalid right-edge flag",2,"no","no"]]){
      const modelWords={...words,"80":rightFlag};
      const binary=fields(f.f64binaryad_node_valid,modelWords,3),elementary=fields(f.f64elementary3112_local_node_valid,modelWords,3);
      check("exact SOURCE fields predicate "+name,binary.selected_block===expectedBinary&&elementary.selected_block===expectedElementary);
      models.push({name,classification:"NON_NATIVE_SOURCE_INTEGER_FIELDS_PREDICATE",not_full_tensor_execution:true,full_field_words:modelWords,binary,elementary});
    }
    check("original binary backward has its own full Saved checker",has(f.f64binaryad_backward,'call(preflight_s,preflight_node) {"function":"f64binaryad_saved_check"}'));
    check("original binary Saved checker checks left and right plus freed state",has(f.f64binaryad_saved_check,'v15:u64 = const() {"value":280}')&&has(f.f64binaryad_saved_check,'v21:u64 = const() {"value":288}')&&has(f.f64binaryad_saved_check,'v10:u64 = const() {"value":328}')&&(f.f64binaryad_saved_check.match(/"function":"graph_saved_check"/g)||[]).length===2);
    check("old scan chain does not delegate binary Saved checker",!has(b.f64ad_chain_check,'"function":"f64binaryad_saved_check"'));
    check("F64 singleton uses exact incoming word",has(b.cumsumad_f64_v1_pullback,"direct_word:bool = compare.eq(we,direct_extent)")&&has(b.cumsumad_f64_v1_pullback,"contribution:u64 = select(direct_word,word,sum)")&&has(b.cumsumad_f64_v1_pullback,'width:u64 = const() {"value":8}'));
    check("legacy 63291 bias preflight remains explicit",has(b.f64ad_chain_check,'bias_tag:u64 = const() {"value":63291}')&&has(b.f64ad_chain_check,'"function":"linear_f64_bias_preflight"'));
    return {schema:"heptatorch.cumsum-f64-chain-preflight-independent-peer.v1",status:"CONFIRMED_SOURCE_FUNCTIONAL_BLOCKER",component:input.component,scope:input.candidate_scope,checks,check_count:checks.length,complete_input_reads:whole,complete_candidate_bodies:candidates,complete_original_functions:definitions,non_native_fields_models:models,finding:{title:"Scan preflight confuses two tracked F64 multiply with one tracked input and constant multiply",complete_route:["public binary kind3 with both requires_grad=1","complete f64binaryad_node_valid requires right edge +80=1","f64ad_node_valid admits that complete existing node","cumsumad_f64_v1_make admits and records scan","f64ad_backward.scan_preflight","f64ad_chain_check scan parent kind3","f64inplacead_saved_check","f64inplacead_node_valid","f64elementary3112_local_node_valid requires +80=0","SOURCE field predicate false -> return0 -> terror7 before pullback"],minimal_public_scenario:{dtype:"Float64",left_shape:[2],right_shape:[2],left_values:[1,2],right_values:[3,4],both_requires_grad:true,operations:["multiply left and right","cumsum dim0","backward with explicit Float64 seed [1,1]"],actual_executed:false},repair:input.suggested_fix,actual_result:"NOT_EXECUTED",qualifies_candidate:false},limitations:{SOURCE_only:true,native:false,Torch:false,CPython:false,old_math_suite_replayed:false,Owner_rollback_not_executed:true,graph_integration_by_Root_pending:true,public64_modified:false,refs_modified:false}};
  }
  return Object.freeze({review});
}


function createTypedCumsumGateSourceReview(U) {
  "use strict";
  const expectedNames=["population.py","actions.py","common.py","image.py","controls.py","records.py",
    "worker.py","readback.py","source_controls.py","check_source.py","run.py","binary.py"];
  const pin=(x)=>({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256});
  const same=(a,b)=>JSON.stringify(pin(a))===JSON.stringify(pin(b));
  const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function block(raw,name) {
    const re=new RegExp("^def "+name+"\\(","m"),m=re.exec(raw);
    if(!m)throw new Error("whole def missing "+name);
    const tail=raw.slice(m.index),next=/\n(?:def |class )/.exec(tail.slice(1));
    return next?tail.slice(0,next.index+1):tail;
  }
  async function review(I,readWhole,captureBeforeEquality) {
    const checks=[],reads=[],texts={},seen=new Set();
    function need(value,name,detail=null){if(!value)throw new Error("typed-cumsum SOURCE: "+name);checks.push({ordinal:checks.length,name,passed:true,detail});}
    function has(key,part,name){need(texts[key].includes(part),name);}
    need(I.schema==="heptatorch.cumsum-typed.complete-source-review-input.v3","exact input schema");
    need(typeof readWhole==="function"&&typeof captureBeforeEquality==="function","explicit complete read and capture callbacks");
    need(I.actual_CPython===false&&I.actual_native===false&&I.actual_Torch===false,"SOURCE-only declared scope");
    for(const row of I.files) {
      need(typeof row.name==="string"&&!seen.has(row.name),"unique fixed input role "+row.name);
      seen.add(row.name);
      const raw=await readWhole(pin(row));
      need(typeof raw==="string"&&same(U.identity(raw),row),"whole original bytes "+row.name);
      texts[row.name]=raw;reads.push({ordinal:reads.length,name:row.name,...pin(row)});
    }
    const C=JSON.parse(texts.contract),pending=JSON.parse(texts.pending),plan=JSON.parse(texts.plan);
    need(C.schema==="heptatorch.cumsum-typed.gate-source-contract.v1","whole new SOURCE contract");
    need(C.actual_CPython_qualification===null&&C.actual_native_qualification===null&&C.actual_Torch_qualification===null
      &&C.current_image_binding===null&&!C.old_image_qualification_transferred,"no actual qualification transferred or synthesized");
    need(equal(C.population,{legacy30:30,typed92:92,F64_new:80,F32_new:12,expected_refusals:4}),"original30 plus fixed92 remains unchanged");
    need(equal(C.combined_population,{cases:126,original122_comparisons:244,additional4_comparisons:8,total_comparisons:252,
      fresh_supervised_processes:10,native_workers:6,fixed_reference_workers:3,SOURCE_workers:1}),"separate new4 and total252/10");
    need(equal(C.additional_binary_population.names,I.binary_case_names)&&C.additional_binary_population.cases===4
      &&C.additional_binary_population.positive===2&&C.additional_binary_population.expected_Saved_refusals===2
      &&C.additional_binary_population.original122_unchanged,"separate complete binary regression population");
    const filesByPath={};
    for(const [path,p]of Object.entries({...C.production_files,...C.basis_files})){
      const row=I.files.find(r=>r.path===path);
      need(row&&same(row,p),"complete declared source joins fixed whole input "+path);
      filesByPath[path]=row;
    }
    need(Object.keys(C.production_files).length===15&&Object.keys(C.basis_files).length===13,"bounded complete source populations");
    const py=Object.keys(filesByPath).filter(p=>p.endsWith(".py")).sort();
    need(equal(py,C.python_compile_population)&&py.length===25,"future CPython compiles every whole Python source");
    for(const [role,p]of Object.entries(C.module_roles)){
      need(filesByPath[p.path]&&same(filesByPath[p.path],p),"explicit complete imported module role "+role);
    }
    const own=I.files.filter(x=>x.name.startsWith("code/"));
    need(equal(own.map(x=>x.name.slice(5)),expectedNames),"fixed twelve-code input order");
    const singleton=[],expectedFailures=["mutated-saved-exp-parent","invalid-dimension-1","invalid-dimension--2","implicit-nonscalar"];
    const foundFailures=[],names=[],ranks=new Set();let f64=0,f32=0,inputWords=0,seedWords=0,empty=0;
    const fields=["id","dtype","shape","words","parent","scans","input_stride","seed_stride","seed_words",
      "implicit_seed","retain_intermediates","release_intermediate_indexes","repeats","clear_after","sum_after",
      "mutate_saved_output","expected_reference_failure"];
    need(plan.reference_executed===false&&plan.native_executed===false&&plan.original224_replaced===false,"plan is not an oracle result");
    need(Array.isArray(plan.cases)&&plan.cases.length===92,"all92 original whole specifications");
    for(const [ordinal,s]of plan.cases.entries()){
      const label=ordinal+"/"+s.id;
      need(fields.every(k=>Object.hasOwn(s,k))&&Object.keys(s).every(k=>fields.includes(k)||k==="expected_native_status"||k==="required_raw_incoming_passthrough"),"complete fixture fields "+label);
      need(typeof s.id==="string"&&s.id.length>0&&!names.includes(s.id),"unique case "+label);names.push(s.id);
      need(Number.isInteger(s.dtype)&&(s.dtype===0||s.dtype===4)&&(ordinal<80?s.dtype===4:s.dtype===0),"exact dtype/order "+label);
      if(s.dtype===4)f64++;else f32++;
      need(Array.isArray(s.shape)&&s.shape.length<=4&&s.shape.every(n=>Number.isInteger(n)&&n>=0&&n<=16),"finite source rank and geometry "+label);
      ranks.add(s.shape.length);const n=s.shape.reduce((a,b)=>a*b,1);need(n<=128,"finite population bound only "+label);if(n===0)empty++;
      const width=s.dtype===4?8:4,wordRE=new RegExp("^[0-9a-f]{"+(2*width)+"}$");
      need(Array.isArray(s.words)&&s.words.length===n&&s.words.every(w=>typeof w==="string"&&wordRE.test(w)),"whole raw IEEE input words "+label);
      inputWords+=s.words.length;
      need(["leaf","clone","neg","exp","square","sum"].includes(s.parent)&&Array.isArray(s.scans)&&s.scans.length>=1&&s.scans.length<=2
        &&s.scans.every(d=>Number.isSafeInteger(d)),"complete parent and signed axes "+label);
      for(const k of["implicit_seed","retain_intermediates","clear_after","sum_after","mutate_saved_output","expected_reference_failure"])
        need(typeof s[k]==="boolean","real bool "+k+" "+label);
      need(s.retain_intermediates&&s.clear_after&&(s.repeats===1||s.repeats===2),"original lifecycle scope "+label);
      need(Array.isArray(s.release_intermediate_indexes)&&new Set(s.release_intermediate_indexes).size===s.release_intermediate_indexes.length
        &&s.release_intermediate_indexes.every(i=>Number.isInteger(i)&&i>=0&&i<s.scans.length-1),"consumed public intermediates only "+label);
      const outN=s.parent==="sum"||s.sum_after?1:n;
      if(s.implicit_seed)need(s.seed_words===null&&s.seed_stride===null,"explicit absent seed "+label);
      else{need(Array.isArray(s.seed_words)&&s.seed_words.length===outN&&s.seed_words.every(w=>typeof w==="string"&&wordRE.test(w)),"whole raw IEEE seed words "+label);seedWords+=s.seed_words.length;}
      for(const [key,shape,len]of[["input_stride",s.shape,n],["seed_stride",s.shape,s.implicit_seed?0:outN]]){
        const strides=s[key];if(strides===null)continue;
        need(Array.isArray(strides)&&strides.length===shape.length&&strides.every(x=>Number.isInteger(x)&&x>=0&&x<=128),"exact finite noncontiguous strides "+key+" "+label);
        const span=len===0?0:1+shape.reduce((v,size,i)=>v+(size-1)*strides[i],0),used=new Set();
        need(span<=128,"complete finite physical span "+key+" "+label);
        for(let at=0;at<len;at++){let rest=at,offset=0;for(let d=shape.length-1;d>=0;d--){offset+=(rest%shape[d])*strides[d];rest=Math.floor(rest/shape[d]);}need(!used.has(offset)&&offset>=0&&offset<span,"nonoverlap raw fixture index "+label+"/"+key+"/"+at);used.add(offset);}
      }
      if(s.expected_reference_failure){foundFailures.push(s.id);need(expectedFailures.includes(s.id)&&s.expected_native_status===(s.id==="mutated-saved-exp-parent"?5:2),"fixed refusal retained "+label);}
      else need(!Object.hasOwn(s,"expected_native_status"),"no invented successful refusal "+label);
      if(s.required_raw_incoming_passthrough){
        const dim=s.scans[0]<0?s.scans[0]+s.shape.length:s.scans[0];
        need(s.required_raw_incoming_passthrough===true&&s.shape.length>0&&s.parent==="leaf"&&s.scans.length===1
          &&s.shape[dim]===1&&!s.implicit_seed,"true positive-rank singleton passthrough "+label);
        singleton.push({ordinal,id:s.id,dtype:s.dtype,shape:s.shape,dim:s.scans[0],words:s.seed_words});
      }
    }
    need(f64===80&&f32===12&&equal(foundFailures,expectedFailures)&&singleton.length===24,"fixed full92 census and allfour original refusals");
    need(equal([...ranks].sort(),[0,1,2,3,4])&&empty>0,"rank0..4 and empty axes present");
    need(equal(plan.counts,{total:92,F64:80,F32_extent_one:12,expected_reference_failures:4}),"unchanged original declared plan census");
    const words=(hex,width)=>{const v=BigInt("0x"+hex),out=[];for(let i=0;i<width;i++)out.push(Number((v>>BigInt(8*i))&255n).toString(16).padStart(2,"0"));return out.join("");};
    need(words("8000000000000000",8)==="0000000000000080"&&words("80000000",4)==="00000080","explicit raw word convention preserves zero sign");
    need(words("7f800001",4)==="0100807f"&&words("7ff0000000000001",8)==="010000000000f07f","signalling NaN raw seed bits never enter JS float");
    const component=JSON.parse(texts.component),required={};
    for(const r of component.replacements)required[r.name]=U.identity(r.name==="f64ad_chain_check"?texts.chain:r.complete_after);
    for(const r of component.additions)required[r.name]=U.identity(r.complete_body);
    need(equal(required,C.required_HIA_bodies)&&Object.keys(required).length===9,"allnine fixed source bodies including corrected binary validator");
    need(equal(pending.required_HIA_bodies,required)&&pending.status==="HOLD_MISSING_NEW3963_SOURCE_NATIVE_PUBLIC_BINDING"
      &&pending.source_publication_commit===null&&pending.source_contract===null&&pending.native_contract===null&&pending.public_contract===null
      &&pending.installed_roles===null&&!pending.old_image_qualification_transferred,"whole explicit pending declaration has no imaginary actual image");
    has("chain","f64binaryad_node_valid","new actual chain recognizes original binary nodes");
    has("chain","f64binaryad_saved_check","new actual chain uses complete original binary Saved validator");
    has("torch","if (grad.sym_numel() <= 1 || grad.sym_size(dim) == 1)","whole fixed official Torch trivial backward predicate");
    has("torch","return grad.flip(dim).cumsum(dim).flip(dim);","whole fixed official nontrivial backward preserved");
    const M=[
      ["code/actions.py",'int(word,16)',false],
      ["code/population.py",'int(word,16).to_bytes(width,"little")',true],
      ["code/actions.py",'runtime.from_bytes(raw,physical_shape',true],
      ["code/actions.py",'torch.frombuffer(bytearray(raw)',true],
      ["code/actions.py",'phase in ("first-0","clear-rebound")',true],
      ["code/actions.py",'"existing-zero-plus-incoming"',true],
      ["code/actions.py",'same is grad',true],
      ["code/actions.py",'primary.add_note',true],
      ["code/worker.py",'reference_finish_entered=True\n            modules["private_reference"].finish(reference)',true],
      ["code/worker.py",'modules["records"].pack(C,report)',true],
      ["code/readback.py",'request[config[6]:].hex()==args["storage_hex"]',true],
      ["code/readback.py",'args["dim"]&((1<<64)-1)',true],
      ["code/readback.py",'expected=(2,1 if name=="add" else 3,handle(args["left"]),handle(args["right"]),0,0,0,0)',true],
      ["code/readback.py",'M["binary"].expected_case if family=="binary4" else None',true],
      ["code/records.py",'raw==C.encode(value)',true],
      ["code/records.py",'used==list(range(len(slots)))',true],
      ["code/records.py",'original_member_cap_bytes=1<<24',true],
      ["code/source_controls.py",'Q.unpack(FakeC,packed,Memory,root)',true],
      ["code/source_controls.py",'"primary-exception-identity-preserved"',true],
      ["code/source_controls.py",'"pending-is-one-metadata-read-only"',true],
      ["code/check_source.py",'compile(tree,path,"exec",dont_inherit=True,optimize=0)',true],
      ["code/check_source.py",'sys.addaudithook(audit)',true],
      ["code/check_source.py",'result["status"]="FAIL"',true],
      ["code/common.py",'len(raw)<=1<<24',true],
      ["code/common.py",'sys.modules["population"]=result["old_population"]',true],
      ["code/common.py",'inputs.read(relative(ROOT,path),pin)',true]
    ];
    for(const [k,s,want]of M)need(texts[k].includes(s)===want,"complete concrete SOURCE interface "+k+"/"+s);
    for(const name of I.binary_case_names)has("code/binary.py",'"'+name+'"',"exact added binary case "+name);
    has("code/binary.py",'def failure_contract(spec):\n    return ("backward",5,"RuntimeError") if spec["expected_reference_failure"] else None',"both fixed Saved errors remain original status5");
    has("code/binary.py",'self.backward("seed",False)',"actual binary leaf gradients use original backward");
    has("code/binary.py",'self.source_before=self.snapshot("source-before-expected-refusal","input")',"expected mutation remains distinct from refused backward");
    has("code/binary.py",'self.scalar_fact("failure/"+leaf+"-gradient-absent",gradient is None)',"both Saved-error leaf bindings actually observed");
    has("code/binary.py",'else 12}',"complete binary canonical and clear population");
    has("code/binary.py",'no tensor arithmetic in Python',"binary code scope explicit");
    const readCompare=block(texts["code/readback.py"],"compare");
    need(readCompare.indexOf("receipt=capture(")>=0&&readCompare.indexOf("receipt=capture(")<readCompare.indexOf("C.need(C.encode(left)==C.encode(right)"),"full original numerical views saved before any equality");
    has("code/run.py",'row["complete_return"]=C.write(directory/"complete-return.json",receipt)',"full original supervisor return captured");
    need(texts["code/run.py"].indexOf('row["complete_return"]=C.write')<texts["code/run.py"].indexOf('C.check_process(env,directory,receipt'),"process return saved before process acceptance");
    has("code/run.py",'for family in ("legacy30","typed92","binary4"):',"three fresh isolated families");
    has("code/run.py",'report["actual_comparisons"]==252',"complete252 comparison gate");
    for(const name of["SOURCE","legacy30-reference","legacy30-a","legacy30-b","typed92-reference","typed92-a","typed92-b","binary4-reference","binary4-a","binary4-b"])
      has("code/run.py",'"'+name+'"',"whole expected actual process label "+name);
    has("code/run.py",'M["private_reference"].read(','complete original private reference reader called');
    need(!texts["code/run.py"].includes(".read_reference_custody(")&&!texts["code/run.py"].includes('M["custody"].read('),"new gate does not call restrictive old script-specific reader");
    for(const token of["custody.read_reference(","custody.read_wheel_entities(","all original fixed eleven Torch predicates"])
      has("basis/private_reference",token,"unchanged strict private helper "+token);
    has("basis/process",'if channel=="stderr":need(data==b"","complete strict empty stderr")',"unchanged actual empty stderr predicate");
    has("basis/old_readback",'count==0',"original exact empty bootstrap gate remains present");
    has("code/image.py",'not pure_pending(binding)',"pending image refused before child work");
    has("code/image.py",'proof==I["complete_native_admission_report"]',"complete own-image native admission equality");
    has("code/image.py",'all nine fixed candidate bodies',"all new HIA actual source bodies required");
    has("code/image.py",'complete_counts"]["core_functions"]==3963',"future actual new3963 graph required");
    has("code/image.py",'candidate!=OLD_SOURCE',"old3960 source explicitly refused");
    need(texts["code/run.py"].indexOf('M["image"].load(')<texts["code/run.py"].indexOf('out.mkdir('),"pure exact-image admission precedes actual scope and children");
    const ledger=JSON.parse(texts.ledger);
    need(ledger.complete_replaced_sources.length===4&&ledger.new_source.path.endsWith("/binary.py"),"complete new4 consumer derivation scope");
    let editCount=0;
    for(const row of ledger.complete_replaced_sources){
      let current=row.complete_before;need(same(U.identity(current),row.before),"whole inverse starting body "+row.path);
      for(const e of row.complete_ordered_edits){
        need(same(U.identity(current),e.before_identity)&&current.slice(e.offset,e.offset+e.before.length)===e.before,"literal beforeimage "+row.path+"/"+editCount);
        current=current.slice(0,e.offset)+e.after+current.slice(e.offset+e.before.length);
        need(same(U.identity(current),e.after_identity),"literal afterimage "+row.path+"/"+editCount);editCount++;
      }
      need(current===row.complete_after&&same(U.identity(current),row.after)
        &&current===texts["code/"+row.path.split("/").at(-1)],"whole current consumer afterimage "+row.path);
      for(const e of [...row.complete_ordered_edits].reverse()){
        need(current.slice(e.offset,e.offset+e.after.length)===e.after,"strict reverse site "+row.path);
        current=current.slice(0,e.offset)+e.before+current.slice(e.offset+e.after.length);
      }
      need(current===row.complete_before,"whole original consumer reconstructed "+row.path);
    }
    need(editCount===29&&ledger.new_source.complete_body===texts["code/binary.py"],"all29 ordered edits and full added program");
    const activation=JSON.parse(texts.activation_fix);
    need(activation.schema==="heptatorch.cumsum-typed.immutable-template-consumer-fix.v1"
      &&activation.actual_CPython===false&&activation.actual_native===false&&activation.actual_Torch===false,
      "whole explicit template SOURCE repair does not claim actual activation");
    const A=activation.finding,oldPublic=JSON.parse(A.complete_original_public_declaration);
    need(same(U.identity(A.complete_original_activation),A.original_activation)
      &&same(U.identity(A.complete_original_public_declaration),A.original_public_declaration),
      "whole exact original activation and public declaration");
    need(same(oldPublic.native_contract,oldPublic.native_template)
      &&oldPublic.native_contract.path!==oldPublic.native_template.path,
      "original public template has same full storage identity at a separate immutable path");
    need(A.complete_original_activation.includes('os.replace(temporary, target)')
      &&A.complete_original_activation.includes('target = C.ROOT / spec["dependencies"]["native_template"]["path"]')
      &&A.complete_original_activation.includes('installed_template = spec["dependencies"]["package_template"]')
      &&A.complete_original_activation.includes('C.source_file(installed_template) == template_raw')
      &&A.original_failure_observed_in_actual_execution===false,
      "actual source shows replaced native path and unchanged package template; no invented actual failure");
    need(activation.complete_production_changes.length===4,"only image/control/contract/workflow repair closure");
    let activationEdits=0;
    for(const row of activation.complete_production_changes){
      let raw=row.complete_before;
      need(same(U.identity(raw),row.before),"template repair full before "+row.path);
      for(const ed of row.edits){
        need(same(U.identity(raw),ed.before_identity)&&raw.slice(ed.offset,ed.offset+ed.before.length)===ed.before,
          "template repair literal before "+row.path+"/"+activationEdits);
        raw=raw.slice(0,ed.offset)+ed.after+raw.slice(ed.offset+ed.before.length);
        need(same(U.identity(raw),ed.after_identity),"template repair literal after "+row.path+"/"+activationEdits);
        activationEdits++;
      }
      const key=row.path.endsWith("/contract.json")?"contract":row.path.endsWith(".yml")?"workflow":"code/"+row.path.split("/").at(-1);
      need(raw===row.complete_after&&same(U.identity(raw),row.after)&&raw===texts[key],
        "template repair whole current after "+row.path);
      for(const ed of row.edits.slice().reverse()){
        need(raw.slice(ed.offset,ed.offset+ed.after.length)===ed.after,"template repair exact inverse site "+row.path);
        raw=raw.slice(0,ed.offset)+ed.before+raw.slice(ed.offset+ed.after.length);
      }
      need(raw===row.complete_before,"template repair complete original restored "+row.path);
    }
    need(activationEdits===5,"complete five literal template/code/pin edits");
    const image=texts["code/image.py"],selector=block(image,"read_native_template");
    need(image.indexOf('public_raw=source(binding["public_contract"])')<image.indexOf('native_raw=read_native_template(C,source,binding,P)'),
      "complete public contract bound before immutable native template read");
    need(!image.includes('native_raw=source(binding["native_contract"])')
      &&selector.includes('raw=read_source(template)')
      &&selector.includes('template["path"]!=declared["path"]')
      &&selector.includes('for key in ("blob_sha","bytes","sha256")')
      &&selector.includes('public["native_contract"]==declared'),
      "actual load chooses separate package path and retains full declaration identity");
    need(selector.includes('C.identity(raw)=={key:declared[key] for key in ("bytes","sha256")}'),
      "complete original template bytes rechecked before native admission");
    const oldImage=activation.complete_production_changes[0].complete_before;
    need(block(oldImage,"recheck")===block(image,"recheck")
      &&image.includes('proof=A.admit(Path(I["native_gate"]),repo,C.identity(native_raw),candidate,template_contract=template)')
      &&oldImage.includes('proof=A.admit(Path(I["native_gate"]),repo,C.identity(native_raw),candidate,template_contract=template)'),
      "original active-contract and complete proof admission unchanged");
    need(activation.complete_template_control_names.length===8&&activation.CPython_NON_NATIVE_controls_executed===false,
      "eight real future CPython selector controls remain explicitly unexecuted");
    for(const name of activation.complete_template_control_names)
      has("code/source_controls.py",'"'+name+'"',"generated actual-selector NON_NATIVE case "+name);
    has("code/source_controls.py",'selected=I.read_native_template(C,package_read,binding,public)',
      "CPython controls call the same actual template selector");
    has("code/source_controls.py",'lambda:I.read_native_template(C,lambda pin:active_raw,binding,public)',
      "CPython controls reject active bytes substituted for immutable template");
    const recovery=JSON.parse(texts.recovery);
    need(recovery.old_scope.outcome==="UNKNOWN"&&!recovery.old_scope.old_CREATE_retried
      &&recovery.new_scope.actual_native===false&&recovery.new_scope.refs===false,"old source storage UNKNOWN not relabelled or retried");
    const wf=texts.workflow;
    need((wf.match(/^      - name:/gm)||[]).length===3&&wf.includes("permissions:\n  contents: read\n"),"three read-only SOURCE workflow steps");
    need(wf.includes("python3 -I -S -B tests/public_tensor_cumsum_typed_training_v1/check_source.py")
      &&wf.includes("--contract-sha256 "+U.identity(texts.contract).sha256)
      &&wf.includes("if: always()")&&!wf.includes("run.py"),"actual SOURCE entry and failure artifacts only, no native/Torch job");
    const runBlock=/        run: >-\n([\s\S]*?)      - name: Preserve/.exec(wf);
    need(runBlock!==null,"one complete YAML folded run scalar");
    const command=runBlock[1].split("\n").map(s=>s.trim()).filter(Boolean).join(" ");
    need(U.identity(command).bytes<=21000,"original current run scalar bound");
    for(const path of Object.keys(filesByPath)){
      const pattern=path.startsWith("tests/public_tensor_cumsum_typed_training_v1/")?"tests/public_tensor_cumsum_typed_training_v1":
        path.startsWith("tools/public_tensor_cumsum_typed_training_v1/")?"tools/public_tensor_cumsum_typed_training_v1":path;
      need(wf.includes("            /"+pattern+"\n"),"current checkout includes whole source "+path);
    }
    const result={schema:"heptatorch.cumsum-typed.complete-SOURCE-review.v3",
      status:"PASS_FINITE_SOURCE_CODE_AND_PLAN_ACTUAL_IMAGE_STILL_PENDING",
      complete_read_roster:reads,checks,check_count:checks.length,
      complete_case_population:{cases:92,F64:f64,F32:f32,rank_population:[...ranks].sort(),empty_cases:empty,
        input_words:inputWords,seed_words:seedWords,expected_reference_failures:foundFailures,
        complete_positive_rank_singleton_cases:singleton,complete_names:names},
      separate_binary_case_names:I.binary_case_names,old30_source_preserved:true,
      complete_compiler_population:py,complete_required_HIA_bodies:required,
      source_contract_identity:U.identity(texts.contract),workflow_run_scalar_bytes:U.identity(command).bytes,
      complete_activation_template_repair:U.identity(texts.activation_fix),literal_template_edits:activationEdits,
      old_source_freeze_outcome:"UNKNOWN_NOT_RECLASSIFIED",literal_consumer_edits:editCount,
      actual_CPython:false,actual_native:false,actual_Torch:false,CPython_NON_NATIVE_controls_executed:false,
      full_cumsum_qualification:false,new3963_actual_image_qualification:null,
      original224_qualification_transferred:false,refs_written:false};
    const raw=JSON.stringify(result,null,2)+"\n";
    await captureBeforeEquality({schema:"heptatorch.cumsum-typed.complete-original-SOURCE-return.v3",
      complete_original_return_raw:raw,identity:U.identity(raw),complete_read_roster:reads});
    return result;
  }
  return Object.freeze({review});
}

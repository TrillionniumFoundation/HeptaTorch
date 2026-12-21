function createTrainingCustodyRepair(U,G){
const ADAPTER_REPLACEMENTS=[
  {
    "before": "def read(repository,directory,execution,report,bind,script_relative,allow=False):",
    "after": "def read_reference_custody(H,repository,directory,execution,report,bind,*,reference_python,\n                           contract_sha256,installation,build,dtype_runtime,\n                           native_repository,population):"
  },
  {
    "before": "    \"\"\"Pure readback of raw installation entities, exact process intent, and EOF.\"\"\"",
    "after": "    \"\"\"Admit only this worker's real argv; retain the complete original custody reader.\"\"\"\n    import json\n    import stat\n    from pathlib import Path, PurePosixPath\n    require=H.require;normalized_absolute=H.normalized_absolute;sha=H.sha\n    BASE_ENVIRONMENT=H.BASE_ENVIRONMENT;SUPERVISOR=H.SUPERVISOR\n    read_reference=H.read_reference;read_wheel_entities=H.read_wheel_entities\n    script_relative=\"tests/public_tensor_training_main3908_v1/worker.py\"\n    allow=False\n    require(population in (\"optimizer\",\"linear\",\"cumsum\",\"training\")\n            and type(population) is str and type(contract_sha256) is str\n            and len(contract_sha256)==64\n            and all(ch in \"0123456789abcdef\" for ch in contract_sha256)\n            and normalized_absolute(str(reference_python)),\n            \"exact unified worker population, source contract and reference interpreter\")\n    require(sha(bind(Path(repository)/\"tools/public_tensor_training_main3908_v1/contract.json\"))\n            ==contract_sha256,\"complete current unified worker source contract\")"
  },
  {
    "before": "    require(script_relative.startswith('tests/') and script_relative.endswith('/reference.py')\n            and '..' not in PurePosixPath(script_relative).parts,'fixed reference script role')",
    "after": "    require(script_relative==\"tests/public_tensor_training_main3908_v1/worker.py\",\n            'fixed unified reference worker role')"
  },
  {
    "before": "    signbit=script_relative=='tests/signbit/reference.py'\n    expected=[argv[0],'-B',paths['repository']+'/'+script_relative]\n    if signbit:expected+=['--repository',paths['repository']]\n    expected+=['--output',paths['output']]\n    if allow:expected.append('--local-observed-oracle' if signbit else '--allow-unverified-local')",
    "after": "    expected=[str(reference_python),'-B',paths['repository']+'/'+script_relative,\n        '--contract-sha256',contract_sha256,'--installation',str(installation),\n        '--build',str(build),'--dtype-runtime',str(dtype_runtime),\n        '--repository',str(native_repository),'--backend','reference',\n        '--population',population,'--side','a','--output',paths['output']]"
  },
  {
    "before": "and intent['python']==actual['python'] and intent['timeout_seconds']==300,",
    "after": "and intent['python']==actual['python'] and intent['timeout_seconds']==600,"
  },
  {
    "before": "    helper=bind(Path(__file__))",
    "after": "    helper=bind(Path(H.__file__))"
  },
  {
    "before": "mode=stat.S_IMODE(Path(__file__).stat().st_mode)",
    "after": "mode=stat.S_IMODE(Path(H.__file__).stat().st_mode)"
  }
];
const CONTROLS_FUNCTION="def reference_custody_controls(C,inputs,spec):\n    \"\"\"Run the real consumer envelope on explicit NON_NATIVE process metadata.\"\"\"\n    import ast\n    import json\n    import stat\n    run_path=\"tests/public_tensor_training_main3908_v1/run.py\"\n    helper_pin=spec[\"reference_dependencies\"][\"custody\"]\n    runner=inputs.read(C.relative(C.ROOT,run_path),spec[\"production_files\"][run_path])\n    helper_raw=inputs.read(C.relative(C.ROOT,helper_pin[\"path\"]),helper_pin)\n    original=inputs.module(C.relative(C.ROOT,helper_pin[\"path\"]),helper_pin,\n                           \"training_original_custody_SOURCE_controls\")\n    selected=[node for node in ast.parse(runner).body\n              if isinstance(node,ast.FunctionDef) and node.name==\"read_reference_custody\"]\n    C.need(len(selected)==1 and not selected[0].decorator_list,\n           \"one complete actual consumer custody adapter\")\n    scope={}\n    exec(compile(ast.Module(body=selected,type_ignores=[]),\n                 \"<EXACT_CONSUMER_CUSTODY_NON_NATIVE>\",\"exec\",\n                 dont_inherit=True,optimize=0),scope)\n    adapter=scope[\"read_reference_custody\"]\n    contract_path=\"tools/public_tensor_training_main3908_v1/contract.json\"\n    contract=inputs.read(C.relative(C.ROOT,contract_path))\n    worker_path=\"tests/public_tensor_training_main3908_v1/worker.py\"\n    worker=inputs.read(C.relative(C.ROOT,worker_path),spec[\"production_files\"][worker_path])\n    supervisor_pin=spec[\"reference_dependencies\"][\"supervisor\"]\n    supervisor=inputs.read(C.relative(C.ROOT,supervisor_pin[\"path\"]),supervisor_pin)\n    results=[]\n    with tempfile.TemporaryDirectory(prefix=\"hepta-custody-NON_NATIVE-\") as name:\n        repo=Path(name).resolve(strict=True)\n        child=repo/\"captured\"/\"reference\"\n        execution=repo/\"process\"\n        capsule=child/\"reference-custody\"\n        static={repo/run_path:runner,repo/worker_path:worker,\n                repo/helper_pin[\"path\"]:helper_raw,\n                repo/supervisor_pin[\"path\"]:supervisor,repo/contract_path:contract}\n        for path,raw in static.items():\n            path.parent.mkdir(parents=True,exist_ok=True)\n            path.write_bytes(raw)\n        def entity(path,raw,mode=None):\n            return dict(path=str(path),bytes=len(raw),sha256=C.identity(raw)[\"sha256\"],\n                        mode=stat.S_IMODE(path.stat().st_mode) if mode is None else mode)\n        python_raw=b\"\\x7fELF\"+b\"EXPLICIT_NON_NATIVE_INTERPRETER_METADATA\"\n        python=entity(repo/\"model-python\",python_raw,0o755)\n        parent_python=entity(repo/\"model-parent-python\",python_raw,0o755)\n        flags=dict(isolated=0,no_site=0,no_user_site=0,ignore_environment=0,\n                   dont_write_bytecode=1,optimize=0)\n        base_environment=dict(original.BASE_ENVIRONMENT)\n        arguments=dict(reference_python=python[\"path\"],\n            contract_sha256=C.identity(contract)[\"sha256\"],\n            installation=repo/\"installation.json\",build=repo/\"build\",\n            dtype_runtime=repo/\"dtype\",native_repository=repo/\"native-repository\")\n        def model(population,change=None,legacy=False):\n            argv=[python[\"path\"],\"-B\",str(repo/worker_path),\n                \"--contract-sha256\",arguments[\"contract_sha256\"],\n                \"--installation\",str(arguments[\"installation\"]),\n                \"--build\",str(arguments[\"build\"]),\n                \"--dtype-runtime\",str(arguments[\"dtype_runtime\"]),\n                \"--repository\",str(arguments[\"native_repository\"]),\n                \"--backend\",\"reference\",\"--population\",population,\n                \"--side\",\"a\",\"--output\",str(child)]\n            initial=dict(schema=\"heptatorch.pinned-reference.actual-process.v1\",\n                name=\"fixed_reference\",pid=101,ppid=100,argv=argv,cwd=str(repo),\n                python=copy.deepcopy(python),script=entity(repo/worker_path,worker),\n                flags=copy.deepcopy(flags),environment=copy.deepcopy(base_environment),\n                python_runtime=dict(implementation=\"cpython\",version=[3,12],\n                                    full_version=\"EXPLICIT_NON_NATIVE\"),\n                platform=dict(sys_platform=\"linux\",machine=\"x86_64\"))\n            actual=copy.deepcopy(initial)\n            actual[\"environment\"]=dict(base_environment,ATEN_CPU_CAPABILITY=\"avx2\",\n                TORCHINDUCTOR_CACHE_DIR=str(capsule/\"torchinductor-cache\"))\n            context=dict(schema=\"heptatorch.pinned-reference.context.v1\",\n                local_observed_oracle=False,\n                paths=dict(repository=str(repo),output=str(child),script=str(repo/worker_path)),\n                initial_process=initial,initialized_process=actual,\n                helper=entity(repo/helper_pin[\"path\"],helper_raw))\n            parent=dict(schema=initial[\"schema\"],name=\"supervisor\",pid=100,ppid=99,\n                argv=[parent_python[\"path\"],\"-I\",\"-S\",\"-B\",str(repo/run_path)],\n                cwd=str(repo),python=parent_python,script=entity(repo/run_path,runner),\n                flags=dict(flags,isolated=1,no_site=1,no_user_site=1,ignore_environment=1),\n                environment=None,python_runtime=initial[\"python_runtime\"],\n                platform=initial[\"platform\"])\n            intent=dict(schema=\"heptatorch.pinned-reference.intent.v1\",\n                argv=list(argv),cwd=str(repo),environment=copy.deepcopy(base_environment),\n                timeout_seconds=600,python=copy.deepcopy(python),supervisor=parent,\n                source_supervisor=entity(repo/supervisor_pin[\"path\"],supervisor),\n                started=False,stdout_EOF=False,stderr_EOF=False)\n            process=dict(argv=list(argv),pid=101,timeout_seconds=600,started=True,exit_code=0,\n                stdout_EOF=True,stderr_EOF=True,forced_cleanup=False,timed_out=False,\n                error=None,execution_error=None,cleanup_errors=[],\n                running_descendants_after_cleanup=[],terminated_process_groups=[],\n                stdout_bytes=0,stdout_sha256=C.identity(b\"\")[\"sha256\"],\n                stderr_bytes=0,stderr_sha256=C.identity(b\"\")[\"sha256\"])\n            receipt=dict(distribution=dict(root=str(repo/\"installed\")))\n            receipt_raw=C.encode(receipt)\n            report=dict(actual_process=dict(pid=101,argv=list(argv),python=copy.deepcopy(python)),\n                oracle_provenance=dict(explicit_NON_NATIVE=True),\n                reference_custody=dict(path=\"reference-custody/reference-inputs.json\",\n                    sha256=C.identity(receipt_raw)[\"sha256\"],\n                    original_eleven_checks_recomputed_from_raw_inputs=True,\n                    full_installation_provenance_verified=True,production_oracle_qualified=True))\n            values=dict(context=context,intent=intent,process=process,runner=copy.deepcopy(process),\n                report=report,receipt=receipt,installed=dict(distribution_root=str(repo/\"installed\")),\n                stdout=b\"\",stderr=b\"\",core_refusal=False,wheel_refusal=False,\n                arguments=dict(arguments,population=population))\n            if change is not None:change(values)\n            table=dict(static)\n            table.update({\n                capsule/\"context.json\":C.encode(values[\"context\"]),\n                execution/\"reference-intent.json\":C.encode(values[\"intent\"]),\n                execution/\"supervisor-python.bin\":python_raw,\n                execution/\"supervisor-script.py\":runner,\n                execution/\"process.json\":C.encode(values[\"process\"]),\n                execution/\"runner.json\":C.encode(values[\"runner\"]),\n                execution/\"runner.stdout\":values[\"stdout\"],\n                execution/\"runner.stderr\":values[\"stderr\"],\n                capsule/\"reference-inputs.json\":C.encode(values[\"receipt\"]),\n                capsule/\"installed-before.json\":C.encode(values[\"installed\"]),\n                capsule/\"reference-inputs/python.bin\":python_raw,\n                capsule/\"reference-inputs/pip-install.json\":b\"NON_NATIVE_PIP\",\n                capsule/\"reference-inputs/numpy-pip-install.json\":b\"NON_NATIVE_NUMPY\"})\n            read_calls=[];delegates=[]\n            def bind(path,expected=None):\n                key=Path(path)\n                C.need(key in table,\"NON_NATIVE exact bound input role\")\n                raw=table[key];read_calls.append(key)\n                if expected is not None:\n                    C.need(type(expected) is str and C.identity(raw)[\"sha256\"]==expected,\n                           \"NON_NATIVE exact complete raw digest\")\n                return raw\n            def core(read_raw,core_report,core_context,observed):\n                delegates.append(\"original-eleven-and-wheel-provenance\")\n                C.need(core_context==dict(local_observed_oracle=False,\n                    paths=dict(repository=str(repo)),script_relative=worker_path)\n                    and core_report==dict(oracle_provenance=values[\"report\"][\"oracle_provenance\"],\n                                         allow_unverified_local=False)\n                    and observed==values[\"context\"][\"initialized_process\"],\n                    \"unchanged strict original provenance delegate arguments\")\n                C.need(read_raw(\"inputs/runtime/python.bin\")==python_raw\n                    and read_raw(\"inputs/repository/build/pytorch-install.json\")==b\"NON_NATIVE_PIP\"\n                    and read_raw(\"inputs/repository/build/pytorch-reference-support-install.json\")==b\"NON_NATIVE_NUMPY\"\n                    and read_raw(\"inputs/repository/\"+worker_path)==worker,\n                    \"complete unchanged raw role mapping\")\n                try:read_raw(\"UNSUPPORTED\")\n                except ValueError:pass\n                else:raise ValueError(\"unknown custody role was accepted\")\n                C.need(not values[\"core_refusal\"],\"explicit NON_NATIVE original core refusal\")\n                return dict(explicit_NON_NATIVE=True,qualification_granted=False)\n            def wheel(local_repo,local_capsule,callback,observed):\n                delegates.append(\"original-complete-installed-wheel\")\n                C.need(local_repo==repo and local_capsule==capsule and callback is bind\n                    and observed==values[\"context\"][\"initialized_process\"],\n                    \"unchanged whole installed-wheel delegate arguments\")\n                C.need(not values[\"wheel_refusal\"],\"explicit NON_NATIVE installed-wheel refusal\")\n                return dict(explicit_NON_NATIVE_installed_delegate=True)\n            H=types.SimpleNamespace(__file__=str(repo/helper_pin[\"path\"]),\n                require=original.require,sha=original.sha,\n                normalized_absolute=original.normalized_absolute,\n                BASE_ENVIRONMENT=original.BASE_ENVIRONMENT,SUPERVISOR=original.SUPERVISOR,\n                read_reference=core,read_wheel_entities=wheel)\n            if legacy:\n                return original.read(repo,child,execution,report,bind,worker_path,False)\n            result=adapter(H,repo,child,execution,values[\"report\"],bind,**values[\"arguments\"])\n            C.need(delegates==[\"original-eleven-and-wheel-provenance\",\"original-complete-installed-wheel\"]\n                and result[\"qualification_granted\"] is False\n                and result[\"native_executed_by_reader\"] is False\n                and result[\"Torch_executed_by_reader\"] is False\n                and result[\"actual_supervisor_intent_verified\"] is True,\n                \"real envelope reached both explicitly NON_NATIVE original delegate doubles\")\n            return dict(population=population,delegates=delegates,complete_reads=len(read_calls))\n        def positive(population):\n            value=model(population)\n            results.append(dict(name=\"exact-worker-\"+population,status=\"PASS\",\n                classification=\"NON_NATIVE_EXACT_CUSTODY_ENVELOPE\",result=value))\n        def reject(label,change=None,legacy=False):\n            try:model(\"training\",change,legacy)\n            except ValueError as error:\n                results.append(dict(name=label,status=\"EXPECTED_REFUSAL\",\n                    classification=\"NON_NATIVE_EXACT_CUSTODY_ENVELOPE\",\n                    error_type=type(error).__name__,complete_error=str(error)))\n            else:raise ValueError(\"missing custody envelope refusal: \"+label)\n        for population in (\"optimizer\",\"linear\",\"cumsum\",\"training\"):positive(population)\n        reject(\"original-reference-py-contract-rejects-real-worker\",legacy=True)\n        def argv_change(index,value):\n            def mutate(v):\n                for row in (v[\"intent\"],v[\"context\"][\"initial_process\"],\n                            v[\"context\"][\"initialized_process\"],v[\"process\"],v[\"runner\"],\n                            v[\"report\"][\"actual_process\"]):\n                    row[\"argv\"][index]=value\n            return mutate\n        for label,index,value in (\n            (\"foreign-python\",0,str(repo/\"foreign-python\")),\n            (\"reference-basename-spoof\",2,str(repo/\"tests/public_tensor_training_main3908_v1/reference.py\")),\n            (\"foreign-source-contract\",4,\"0\"*64),\n            (\"foreign-installation\",6,str(repo/\"foreign-installation.json\")),\n            (\"native-backend\",14,\"native\"),\n            (\"wrong-population\",16,\"optimizer\"),\n            (\"wrong-side\",18,\"b\")):\n            reject(label,argv_change(index,value))\n        def missing_argument(v):\n            for row in (v[\"intent\"],v[\"context\"][\"initial_process\"],\n                        v[\"context\"][\"initialized_process\"],v[\"process\"],v[\"runner\"],\n                        v[\"report\"][\"actual_process\"]):\n                del row[\"argv\"][9:11]\n        reject(\"missing-real-worker-argument\",missing_argument)\n        def wrong_timeout(v):\n            for key in (\"intent\",\"process\",\"runner\"):v[key][\"timeout_seconds\"]=300\n        reject(\"legacy300-does-not-admit-worker600\",wrong_timeout)\n        def wrong_flags(v):\n            for key in (\"initial_process\",\"initialized_process\"):\n                v[\"context\"][key][\"flags\"][\"isolated\"]=1\n        reject(\"foreign-reference-isolation-flags\",wrong_flags)\n        reject(\"undeclared-environment\",lambda v:v[\"context\"][\"initialized_process\"][\"environment\"].update(EXTRA=\"1\"))\n        reject(\"helper-identity\",lambda v:v[\"context\"][\"helper\"].update(sha256=\"0\"*64))\n        reject(\"parent-process\",lambda v:v[\"intent\"][\"supervisor\"].update(pid=98))\n        reject(\"parent-runner-source\",lambda v:v[\"intent\"][\"supervisor\"][\"script\"].update(sha256=\"0\"*64))\n        reject(\"supervisor-source\",lambda v:v[\"intent\"][\"source_supervisor\"].update(bytes=1))\n        def process_change(field,value):\n            def mutate(v):\n                for key in (\"process\",\"runner\"):v[key][field]=value\n            return mutate\n        for label,field,value in (\n            (\"stdout-no-EOF\",\"stdout_EOF\",False),\n            (\"stderr-no-EOF\",\"stderr_EOF\",False),\n            (\"timeout\",\"timed_out\",True),\n            (\"nonzero-exit\",\"exit_code\",1),\n            (\"forced-cleanup\",\"forced_cleanup\",True),\n            (\"cleanup-error\",\"cleanup_errors\",[\"NON_NATIVE\"]),\n            (\"living-descendant\",\"running_descendants_after_cleanup\",[102]),\n            (\"terminated-group\",\"terminated_process_groups\",[103]),\n            (\"incomplete-stream\",\"stdout_bytes\",1)):\n            reject(label,process_change(field,value))\n        def dirty_stderr(v):\n            v[\"stderr\"]=b\"NON_NATIVE_DIAGNOSTIC\"\n            for key in (\"process\",\"runner\"):\n                v[key][\"stderr_bytes\"]=len(v[\"stderr\"])\n                v[key][\"stderr_sha256\"]=C.identity(v[\"stderr\"])[\"sha256\"]\n        reject(\"nonempty-stderr\",dirty_stderr)\n        reject(\"original-eleven-refusal-propagates\",lambda v:v.update(core_refusal=True))\n        reject(\"whole-installed-wheel-refusal-propagates\",lambda v:v.update(wheel_refusal=True))\n        reject(\"distribution-identity-mismatch\",lambda v:v[\"installed\"].update(distribution_root=str(repo/\"foreign-installed\")))\n        reject(\"report-custody-identity\",lambda v:v[\"report\"][\"reference_custody\"].update(sha256=\"0\"*64))\n    return dict(schema=\"heptatorch.training-unified.reference-worker-custody-controls.v1\",\n        status=\"PASS_EXPLICIT_NON_NATIVE_REFERENCE_CUSTODY_ENVELOPE\",\n        complete_results=results,cases=len(results),\n        complete_runner_source=C.identity(runner),complete_original_helper_source=C.identity(helper_raw),\n        original_core_functions_unchanged=True,original_core_functions_executed=False,\n        actual_Python_SOURCE=True,actual_Torch=False,actual_native=False,\n        actual_process_started=False,actual_tensor_math=False,qualification_granted=False)\n\n\n";

const ROOT="tools/public_tensor_training_main3908_v1/",TEST="tests/public_tensor_training_main3908_v1/";
const RUN=TEST+"run.py",CONTROLS=TEST+"protocol_controls.py",CONTRACT=ROOT+"contract.json";
const ACTIVATION=ROOT+"activation/contract.json",WF=".github/workflows/hia-public-training3960-native.yml";
const INDEX=ROOT+"source-derivations/index.json",HELPER="tests/pinned_reference_custody.py";
const INTERFACE=ROOT+"basis/unified-source-native-interface.json";
const SPEC=ROOT+"package/heptatorch/profiles/training-source-spec.json";
const PENDING=ROOT+"package/heptatorch/profiles/training-runtime.json";
const TEMPLATE=ROOT+"package/heptatorch/profiles/training-native-source-contract.json";
const RUNTIME=ROOT+"package/heptatorch/tensors.py";
const json=value=>JSON.stringify(value,null,2)+"\n",clone=value=>JSON.parse(JSON.stringify(value));
const pin=(path,raw)=>({path,blob_sha:G(raw,U),...U.identity(raw)});
const whole=raw=>({blob_sha:G(raw,U),...U.identity(raw),complete_utf8:raw});
function exact(p,raw){return typeof raw==="string"&&G(raw,U)===p.blob_sha&&U.identity(raw).bytes===p.bytes&&U.identity(raw).sha256===p.sha256;}
function edit(text,before,after,list){
 const at=text.indexOf(before);
 if(at<0||text.indexOf(before,at+before.length)!==-1)throw Error("unique coordinate literal");
 list.push({ordinal:list.length,offset:at,before,after});
 return text.slice(0,at)+after+text.slice(at+before.length);
}
function inverse(text,edits){
 for(const e of [...edits].reverse()){
  if(text.slice(e.offset,e.offset+e.after.length)!==e.after)throw Error("whole inverse coordinate");
  text=text.slice(0,e.offset)+e.before+text.slice(e.offset+e.after.length);
 }
 return text;
}
function span(before,after){
 let a=0;while(a<before.length&&a<after.length&&before[a]===after[a])a++;
 let b=0;while(b<before.length-a&&b<after.length-a&&before[before.length-1-b]===after[after.length-1-b])b++;
 return [{ordinal:0,offset:a,before:before.slice(a,before.length-b),after:after.slice(a,after.length-b)}];
}
function pins(value,updates,changes,coordinates=[]){
 if(Array.isArray(value))return value.map((v,i)=>pins(v,updates,changes,coordinates.concat(i)));
 if(value&&typeof value==="object"){
  if(typeof value.path==="string"&&updates[value.path]&&typeof value.sha256==="string"){
   const after={...value,...updates[value.path]};
   if(JSON.stringify(after)!==JSON.stringify(value))changes.push({coordinates,before:clone(value),after:clone(after)});
   return after;
  }
  const out={};for(const [k,v] of Object.entries(value))out[k]=pins(v,updates,changes,coordinates.concat(k));return out;
 }
 return value;
}
function inverseFields(after,changes){
 const out=clone(after);
 for(const c of [...changes].reverse()){
  let at=out;for(const key of c.coordinates.slice(0,-1))at=at[key];
  const key=c.coordinates.at(-1);
  if(JSON.stringify(at[key])!==JSON.stringify(c.after))throw Error("whole metadata inverse field");
  at[key]=clone(c.before);
 }
 return out;
}
async function build(fixed,readWhole,onBody){
 const checks=[];
 function need(label,ok,evidence=null){checks.push({label,ok:ok===true,evidence});if(ok!==true)throw Error(label);}
 need("SOURCE-only repair of fixed published parent",fixed.schema==="heptatorch.training-unified.reference-custody-repair-input.v1"&&fixed.parent_publication==="0a586036f08446653a827bca65b7b7b6fd5afafd");
 const texts={},reads=new Array(fixed.inputs.length);
 const settled=await Promise.allSettled(fixed.inputs.map(async(p,i)=>{
  const raw=await readWhole(p);if(!exact(p,raw))throw Error("complete fixed source "+p.path);
  texts[p.path]=raw;reads[i]={...p,whole_read:true};
 }));
 for(let i=0;i<settled.length;i++)need("whole fixed input "+fixed.inputs[i].path,settled[i].status==="fulfilled",
  settled[i].status==="rejected"?String(settled[i].reason):reads[i]);
 const beforePins=new Map(fixed.production.paths.map(r=>[r.path,r.after]));
 need("original64 public paths retained",beforePins.size===64&&fixed.production.paths.length===64);
 const nativeProof=JSON.parse(texts[fixed.native_proof.path]);
 need("exact three-file native repair only",nativeProof.rows.length===3&&nativeProof.ledger.length===4&&nativeProof.actual_CPython===false&&nativeProof.units_changed===0);
 const nativeRows=[],updates={};
 for(const row of nativeProof.rows){
  need("whole native before "+row.path,exact(row.before,row.complete_before));
  need("whole native after "+row.path,exact(row.after,row.complete_after)&&texts[row.path]===row.complete_after);
  let value=row.complete_before;const edits=[];
  for(const e of nativeProof.ledger){
   if(G(value,U)===e.complete_before.blob_sha){
    need("native exact coordinate "+e.label,value.slice(e.offset,e.offset+e.before.length)===e.before);
    value=value.slice(0,e.offset)+e.after+value.slice(e.offset+e.before.length);
    need("native complete derived identity "+e.label,exact(e.complete_after,value));
    edits.push({ordinal:edits.length,offset:e.offset,before:e.before,after:e.after});
   }
  }
  need("native full forward and inverse "+row.path,value===row.complete_after&&inverse(value,edits)===row.complete_before);
  updates[row.path]={path:row.path,...row.after};
  nativeRows.push({path:row.path,before:row.before,after:{path:row.path,...row.after},complete_edits:edits});
 }
 const nativeContractRow=nativeProof.rows.find(r=>r.path.endsWith("/contract.json"));
 need("native original template exact",nativeContractRow.before.blob_sha==="4bdbaccb68c98e01cf9245722afffd5b1426e732"&&texts[TEMPLATE]===nativeContractRow.complete_before);

 const original=texts[HELPER],start=original.indexOf("\ndef read(")+1,end=original.indexOf("\ndef main(",start)+1;
 need("one entire original helper read",start>0&&end>start&&original.indexOf("\ndef read(",start)<0);
 const oldRead=original.slice(start,end);let adapter=oldRead;const readerEdits=[];
 for(const item of ADAPTER_REPLACEMENTS)adapter=edit(adapter,item.before,item.after,readerEdits);
 need("entire original reader inverse",readerEdits.length===7&&inverse(adapter,readerEdits)===oldRead);
 const beforeRun=texts[RUN],marker="\n\ndef main():",at=beforeRun.indexOf(marker);
 need("unique original runner main",at>=0&&beforeRun.indexOf(marker,at+1)<0);
 const insertion="\n\n"+adapter.trimEnd();
 let afterRun=beforeRun.slice(0,at)+insertion+beforeRun.slice(at);
 const runEdits=[{ordinal:0,offset:at,before:"",after:insertion}];
 const oldCall='                    custody=H.read(ROOT,child,process_root,value,bound,\n                        "tests/public_tensor_training_main3908_v1/worker.py",False)';
 const newCall='                    custody=read_reference_custody(H,ROOT,child,process_root,value,bound,\n                        reference_python=str(a.reference_python.resolve(strict=True)),\n                        contract_sha256=a.contract_sha256,installation=a.installation,\n                        build=a.build,dtype_runtime=a.dtype_runtime,\n                        native_repository=a.repository,population=population)';
 afterRun=edit(afterRun,oldCall,newCall,runEdits);
 need("whole runner inverse",inverse(afterRun,runEdits)===beforeRun);
 const beforeControls=texts[CONTROLS],controlsEdits=[];
 const header='    return dict(schema="heptatorch.optimizer3924.typed-state.protocol-source-controls.v1",';
 const fields='        complete_controls=rows,controls=len(rows),';
 let afterControls=edit(beforeControls,header,'    custody=reference_custody_controls(C,inputs,spec)\n'+header,controlsEdits);
 afterControls=edit(afterControls,fields,fields+'\n        complete_reference_custody_controls=custody,',controlsEdits);
 const suffix="\n\n"+CONTROLS_FUNCTION;
 controlsEdits.push({ordinal:controlsEdits.length,offset:afterControls.length,before:"",after:suffix});
 afterControls+=suffix;
 need("all original protocol controls preserved by whole inverse",inverse(afterControls,controlsEdits)===beforeControls);
 const newBodies={[RUN]:afterRun,[CONTROLS]:afterControls,[TEMPLATE]:nativeContractRow.complete_after};
 const publicEdits={[RUN]:runEdits,[CONTROLS]:controlsEdits,
  [TEMPLATE]:nativeRows.find(r=>r.path===nativeContractRow.path).complete_edits};
 const interfaceBefore=JSON.parse(texts[INTERFACE]),interfaceEdits=[];
 const newInterface=pins(interfaceBefore,updates,interfaceEdits);
 need("complete lowlevel interface inverse",json(inverseFields(newInterface,interfaceEdits))===texts[INTERFACE]);
 newBodies[INTERFACE]=json(newInterface);updates[INTERFACE]=pin(INTERFACE,newBodies[INTERFACE]);
 publicEdits[INTERFACE]=span(texts[INTERFACE],newBodies[INTERFACE]);
 const specBefore=JSON.parse(texts[SPEC]),specEdits=[];
 const sourceSpec=pins(specBefore,updates,specEdits);
 const oldTemplateIdentity=clone(sourceSpec.native_contract_template.identity);
 sourceSpec.native_contract_template.identity=U.identity(nativeContractRow.complete_after);
 specEdits.push({coordinates:["native_contract_template","identity"],before:oldTemplateIdentity,after:clone(sourceSpec.native_contract_template.identity)});
 need("complete source-spec inverse",json(inverseFields(sourceSpec,specEdits))===texts[SPEC]);
 newBodies[SPEC]=json(sourceSpec);publicEdits[SPEC]=span(texts[SPEC],newBodies[SPEC]);
 const oldSpecIdentity=U.identity(texts[SPEC]),newSpecIdentity=U.identity(newBodies[SPEC]);
 need("source-spec finite byte count unchanged",oldSpecIdentity.bytes===newSpecIdentity.bytes);
 const runtimeEdits=[];
 newBodies[RUNTIME]=edit(texts[RUNTIME],oldSpecIdentity.sha256,newSpecIdentity.sha256,runtimeEdits);
 publicEdits[RUNTIME]=runtimeEdits;
 need("all Runtime methods and cleanup unchanged",inverse(newBodies[RUNTIME],runtimeEdits)===texts[RUNTIME]&&runtimeEdits.length===1);
 const pendingEdits=[];
 newBodies[PENDING]=edit(texts[PENDING],oldSpecIdentity.sha256,newSpecIdentity.sha256,pendingEdits);
 publicEdits[PENDING]=pendingEdits;
 const pending=JSON.parse(newBodies[PENDING]);
 need("installation pending/null boundary unchanged",pending.activation===null&&pending.native===null);
 for(const [path,raw] of Object.entries(newBodies))updates[path]=pin(path,raw);
 const oldIndex=JSON.parse(texts[INDEX]),oldLedgerRaw=oldIndex.parts.map(p=>texts[p.path]).join("");
 need("original complete lineage",exact(oldIndex.whole,oldLedgerRaw)&&oldIndex.parts.length===3);
 let offset=0;for(const [i,p] of oldIndex.parts.entries()){
  need("original ordered lineage part "+i,p.ordinal===i&&p.offset===offset&&exact(p,texts[p.path]));offset+=p.bytes;
 }
 const oldLedger=JSON.parse(oldLedgerRaw),ledger=clone(oldLedger);
 need("all original14 derivations and42 edits",oldLedger.rows.length===14&&oldIndex.complete_edits===42&&json(oldLedger)===oldLedgerRaw);
 for(const row of oldLedger.rows){
  need("original whole before "+row.label,exact(row.before,row.before.complete_utf8));
  need("original whole after "+row.label,exact(row.after,row.after.complete_utf8));
  need("original complete inverse "+row.label,inverse(row.after.complete_utf8,row.complete_edits)===row.before.complete_utf8);
 }
 const lineageChanges=[];
 for(const [path,raw] of Object.entries(newBodies)){
  const edits=publicEdits[path];
  need("exact public body inverse "+path,inverse(raw,edits)===texts[path]);
  const rows=ledger.rows.map((r,i)=>({r,i})).filter(x=>x.r.path===path&&x.r.current);
  need("at most one original current lineage row "+path,rows.length<=1);
  if(rows.length){
   const {r,i}=rows[0];need("complete immediate lineage parent "+path,r.after.complete_utf8===texts[path]);
   const originalEdits=r.complete_edits.length;
   r.complete_edits.push(...edits.map((e,k)=>({...e,ordinal:originalEdits+k})));
   r.after=whole(raw);
   lineageChanges.push({path,index:i,action:"append-exact-edits",original_edit_count:originalEdits,
    before:beforePins.get(path),after:pin(path,raw),complete_edits:edits});
  }else{
   const i=ledger.rows.length;
   ledger.rows.push({label:"native ELF dependency precise public successor "+path,path,current:true,
    before:whole(texts[path]),after:whole(raw),complete_edits:edits});
   lineageChanges.push({path,index:i,action:"new-whole-before-after",before:beforePins.get(path),
    after:pin(path,raw),complete_edits:edits});
  }
 }
 const restored=clone(ledger);
 for(const change of [...lineageChanges].reverse()){
  const row=restored.rows[change.index];
  if(change.action==="new-whole-before-after")restored.rows.splice(change.index,1);
  else{
   row.after=whole(inverse(row.after.complete_utf8,change.complete_edits));
   row.complete_edits.splice(change.original_edit_count);
  }
 }
 need("entire original lineage restored byte-for-byte",json(restored)===oldLedgerRaw);
 for(const row of ledger.rows){
  need("successor full lineage inverse "+row.label,inverse(row.after.complete_utf8,row.complete_edits)===row.before.complete_utf8);
  if(row.current&&newBodies[row.path]!==undefined)need("complete current lineage "+row.path,row.after.complete_utf8===newBodies[row.path]);
 }
 const newLedgerRaw=json(ledger),newIndex=clone(oldIndex);
 need("bounded complete successor three-piece lineage",U.identity(newLedgerRaw).bytes<=1500000&&U.identity(newLedgerRaw).bytes===newLedgerRaw.length);
 newIndex.parts=[];offset=0;
 for(let i=0;offset<newLedgerRaw.length;i++){
  const part=newLedgerRaw.slice(offset,offset+500000),path=oldIndex.parts[i]?.path;
  need("reuse exact original lineage path "+i,typeof path==="string");
  newBodies[path]=part;updates[path]=pin(path,part);
  newIndex.parts.push({ordinal:i,offset,...updates[path]});offset+=part.length;
 }
 newIndex.whole={blob_sha:G(newLedgerRaw,U),...U.identity(newLedgerRaw)};
 newIndex.rows=ledger.rows.length;newIndex.complete_edits=ledger.rows.reduce((n,r)=>n+r.complete_edits.length,0);
 newBodies[INDEX]=json(newIndex);updates[INDEX]=pin(INDEX,newBodies[INDEX]);

 const oldContract=JSON.parse(texts[CONTRACT]),contractEdits=[];
 const contract=pins(oldContract,updates,contractEdits);
 need("whole original public contract inverse",json(inverseFields(contract,contractEdits))===texts[CONTRACT]);
 newBodies[CONTRACT]=json(contract);updates[CONTRACT]=pin(CONTRACT,newBodies[CONTRACT]);
 const oldActivation=JSON.parse(texts[ACTIVATION]),activationEdits=[];
 const activation=pins(oldActivation,updates,activationEdits);
 need("whole original automatic contract inverse",json(inverseFields(activation,activationEdits))===texts[ACTIVATION]);
 newBodies[ACTIVATION]=json(activation);updates[ACTIVATION]=pin(ACTIVATION,newBodies[ACTIVATION]);
 let workflow=texts[WF];const workflowEdits=[];
 for(const [before,after,count,label] of [
  [beforePins.get(CONTRACT).sha256,updates[CONTRACT].sha256,2,"public contract"],
  [beforePins.get(ACTIVATION).sha256,updates[ACTIVATION].sha256,5,"activation contract"],
  [nativeContractRow.before.sha256,nativeContractRow.after.sha256,2,"native contract"]]){
  need("exact current workflow references "+label,workflow.split(before).length-1===count);
  for(let i=0;i<count;i++){
   const at=workflow.indexOf(before);
   workflowEdits.push({ordinal:workflowEdits.length,offset:at,before,after});
   workflow=workflow.slice(0,at)+after+workflow.slice(at+before.length);
  }
 }
 newBodies[WF]=workflow;updates[WF]=pin(WF,workflow);
 need("whole original workflow inverse",inverse(workflow,workflowEdits)===texts[WF]);
 need("all workflow run lengths remain unchanged",workflow.length===texts[WF].length&&workflowEdits.length===9&&workflowEdits.every(e=>e.before.length===64&&e.after.length===64));
 need("all original SOURCE/native step and time limits",activation.original_source_steps===3&&activation.original_source_minutes===15&&activation.original_native_steps===42&&activation.original_native_minutes===360);
 need("all original135 cases and270 comparisons unchanged",JSON.stringify(contract.populations)===JSON.stringify(oldContract.populations)&&JSON.stringify(contract.actual_gate)===JSON.stringify(oldContract.actual_gate)&&contract.actual_gate.exact_comparisons===270);
 need("all original source/native qualification boundaries",JSON.stringify(contract.candidate_source)===JSON.stringify(oldContract.candidate_source)&&contract.native_execution_enabled===false&&contract.actual_native_qualification===null&&contract.actual_Torch_qualification===null);
 need("all original helper and supervisor complete pins",JSON.stringify(contract.reference_dependencies)===JSON.stringify(oldContract.reference_dependencies)&&!newBodies[HELPER]);
 need("exact new native template through all public contracts",contract.native_contract.blob_sha===nativeContractRow.after.blob_sha&&
  contract.native_template.blob_sha===nativeContractRow.after.blob_sha&&
  contract.installed_package["heptatorch/profiles/training-native-source-contract.json"].blob_sha===nativeContractRow.after.blob_sha&&
  activation.dependencies.native_template.blob_sha===nativeContractRow.after.blob_sha&&
  activation.dependencies.package_template.blob_sha===nativeContractRow.after.blob_sha);
 need("full native ELF identity and public interface align",newInterface.native_contract.blob_sha===nativeContractRow.after.blob_sha&&
  newInterface.native_files.find(x=>x.name==="elf.py").blob_sha===nativeProof.rows.find(x=>x.role==="elf"||x.path.endsWith("/elf.py")).after.blob_sha);
 const changed=[],unchanged=[];
 for(const row of fixed.production.paths){
  const raw=newBodies[row.path],after=raw===undefined?row.after:pin(row.path,raw);
  if(after.blob_sha!==row.after.blob_sha)changed.push({path:row.path,before:row.after,after});
  else unchanged.push({path:row.path,whole_before_and_after:row.after});
 }
 for(const row of changed){
  need("all changes retain exact existing public paths "+row.path,beforePins.has(row.path));
  await onBody(row.path,newBodies[row.path],row.after);
 }
 for(const row of nativeProof.rows)await onBody(row.path,row.complete_after,{path:row.path,...row.after});
 const preservedSegments=[
  ["environment", "    context=json.loads(bind(capsule/'context.json'))", "    intent=json.loads(bind(execution/'reference-intent.json'))"],
  ["parent-supervisor-process-EOF", "    parent=intent['supervisor'];", "    def read_raw("],
  ["original-provenance-and-installed-wheel", "    def read_raw(", "    return result"]
 ];
 for(const [name,left,right] of preservedSegments){
  const a=oldRead.indexOf(left),b=oldRead.indexOf(right,a),c=adapter.indexOf(left),d=adapter.indexOf(right,c);
  need("entire unchanged original "+name,a>=0&&b>a&&c>=0&&d>c&&oldRead.slice(a,b)===adapter.slice(c,d));
 }
 const helperBodies=[];
 for(const name of ["read_reference","read_wheel_entities","supervise","begin","finish_reference","finish_capture"]){
  const hit=new RegExp("^def "+name+"\\(","m").exec(original);
  need("full original helper definition "+name,!!hit);
  const rest=original.slice(hit.index),next=/\n(?:def |if __name__)/.exec(rest),body=next?rest.slice(0,next.index+1):rest;
  helperBodies.push({name,offset:hit.index,...U.identity(body),complete_utf8:body});
 }
 return {
  schema:"heptatorch.training-unified.reference-custody-repair-result.v1",
  status:"PASS_COMPLETE_FINITE_SOURCE_REPAIR_NOT_ACTUAL_REFERENCE",
  parent_publication:fixed.parent_publication,original_finding:fixed.finding,native_repair:fixed.native_ready,
  complete_inputs:reads,checks,checks_count:checks.length,
  production:{changed:[...changed,...nativeRows],unchanged_public:unchanged,total_public_paths:64,
   public_changed:changed.length,native_changed:nativeRows.length},
  complete_reader_projection:{before:whole(oldRead),after:whole(adapter),complete_edits:readerEdits,
   original_helper:fixed.inputs.find(x=>x.path===HELPER),complete_original_delegates:helperBodies},
  complete_public_body_edits:Object.entries(publicEdits).map(([path,edits])=>({path,before:beforePins.get(path),
   after:pin(path,newBodies[path]),complete_edits:edits})),
  complete_interface_field_edits:interfaceEdits,complete_spec_field_edits:specEdits,
  complete_public_contract_field_edits:contractEdits,complete_activation_contract_field_edits:activationEdits,
  complete_workflow_edits:workflowEdits,
  complete_lineage:{before:oldIndex,after:newIndex,complete_exact_edits:lineageChanges,
   all_original14_beforeimages_and42_edit_prefixes_preserved:true,full_original_inverse_equal:true},
  explicit_generated_CPython_controls:{cases:34,positive:4,refusal:30,
   executes_exact_consumer_adapter_body:true,original_core_replaced_only_by_explicit_NON_NATIVE_test_doubles:true,
   original_core_qualification_not_claimed:true,executed:false},
  actual_CPython:false,actual_Torch:false,actual_native:false,actual_processes:0,refs_written:0
 };
}
return {build};
}

function reviewBoolHistoricalConsumerPaths(I,G,C,U){
 const checks=[],need=(v,label)=>{if(!v)throw Error(label);checks.push({label,pass:true});},pin=x=>U.identity(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const rows=JSON.parse(I.complete_sources.roster).files,base="tests/main3777_bool25_v1/",old="tests/bool_not25_existing_images3435_v1/";
 const wanted=rows.filter(r=>r.path.endsWith(".py")&&(r.path.startsWith(base)||r.path.startsWith("tools/current_runtime/main3777_matrix_native_v1/")));
 need(wanted.length===27&&Object.keys(C.complete_sources).length===27,"all27 current Python consumers");
 for(const r of wanted){need(eq(pin(C.complete_sources[r.path]),{bytes:r.bytes,sha256:r.sha256}),"whole consumer "+r.path);need(!C.complete_sources[r.path].includes(old),"no literal old path "+r.path);need(r.path===base+"check.py"||G.complete_83_unchanged_production_files.some(x=>x.path===r.path&&x.blob===r.blob),"whole consumer retained "+r.path);}
 const before=JSON.parse(I.complete_sources.new_contract),contract=JSON.parse(G.complete_files[base+"contract.json"]),prov=JSON.parse(G.complete_files[base+"source-provenance.json"]);
 for(const key of ["producer_inputs","original_stage_inputs"]){need(eq(before[key],contract[key]),"unchanged entire "+key);need(Object.keys(contract[key]).every(p=>!p.startsWith(old)),"no old Bool path in "+key);}
 const native=JSON.parse(I.complete_sources.native_contract);
 for(const key of ["local_inputs","repository_inputs","base_inputs"])need(Object.keys(native[key]).every(p=>!p.startsWith(old)),"native map no old Bool path "+key);
 const check=G.complete_files[base+"check.py"],wf=G.complete_files[".github/workflows/hia-main3777-three-application-matrix.yml"];
 const required=['historical_root = args.historical_bool25_root','historical_root == relative(args.producer_root, checkout["path"]).resolve(strict=True)','source_root = historical_root if path.startswith(prefix) else args.producer_root','raw = reads.bind(original, pin)','result = module.main()','finally:\n        sys.argv = old_argv','complete_namespace_inputs=historical_namespace_inputs','"historical-bool25-root", "output"','"historical_bool25_root"):'];
 for(const x of required)need(check.includes(x),"actual source interface "+x);
 need(!check.includes("complete_namespace_inputs=expected,"),"namespace report does not alias original checker pin");
 need(eq(contract.local_inputs["check.py"],pin(check))&&eq(prov.complete_authored_files["check.py"],pin(check)),"full checker contract and provenance agree");
 need(eq(contract.source_provenance,pin(G.complete_files[base+"source-provenance.json"])),"full provenance pin");
 need(C.complete_sources[base+"stage.py"].includes('for name, expected in value["local_inputs"].items():')&&C.complete_sources[base+"stage.py"].includes('sources[prefix + "contract.json"] = (HERE / "contract.json"'),"real stage copies all actual changed local files and full contract");
 need(C.complete_sources[base+"common.py"].includes('value = parse(C.read(HERE / "contract.json")[0])'),"real common accepts actual full contract");
 for(const x of ['"--historical-bool25-root", str(producer / ".toolchain/main3777-bool25-historical")','path = historical_root / name if name.startswith(historical_namespace) else Path(name)','for name, pin in current_repaired_inputs.items():','G.C.stage(supervisor, staged, root, "source-admission", argv, 900)'])need(wf.includes(x),"actual workflow interface "+x);
 need(!/^    env:/m.test(wf),"no job-level runner context");
 need(G.workflow_steps.original===38&&G.workflow_steps.current===39&&G.workflow_steps.old_steps_byte_identical===36,"all unrelated workflow stages unchanged");
 return {schema:"heptatorch.main3777-bool25.consumer-source-review.v1",status:"PASS_FINITE_SOURCE_INTERFACES_ONLY",checks:checks.length,complete_checks:checks,complete_consumer_pins:wanted,original_historical_namespace_files:29,other_historical_inputs:Object.keys(contract.historical_inputs).length-29,current_repaired_files:5,producer_inputs:Object.keys(contract.producer_inputs).length,stage_inputs:Object.keys(contract.original_stage_inputs).length,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"SOURCE_ONLY"};
}
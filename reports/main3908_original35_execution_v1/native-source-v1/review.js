function reviewOriginal35ExecutionSource(input,raws,U,gitBlob) {
  "use strict";
  const checks=[],objects={},derivations=[];
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const canonical=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?
    "["+x.map(canonical).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";
  const equivalent=(a,b)=>canonical(a)===canonical(b);
  const id=raw=>({blob_sha:gitBlob(raw),...U.identity(raw)});
  function need(ok,label,detail) {
    const row={check:label,pass:ok===true};
    if(detail!==undefined)row.detail=detail;
    checks.push(row);if(!row.pass)throw Error(label);
  }
  function take(role) {
    if(Object.prototype.hasOwnProperty.call(objects,role))return objects[role];
    need(Object.prototype.hasOwnProperty.call(input.roles,role)&&typeof raws[role]==="string",role+" complete fixed original");
    const pin=input.roles[role],raw=raws[role];
    need(equivalent(id(raw),pin),role+" whole bytes/SHA256/Git",{identity:pin});
    objects[role]=raw;return raw;
  }
  function obj(role){return JSON.parse(take(role));}
  function fn(raw,name) {
    const match=new RegExp("^def "+name+"\\(([\\s\\S]*?)\\):\\n","m").exec(raw);
    need(match!==null,"complete actual Python function "+name);
    const tail=raw.slice(match.index+match[0].length),next=/^(?:def |class |if __name__)/m.exec(tail);
    return {signature:match[1].replace(/\s+/g," ").trim(),body:raw.slice(match.index,next===null?raw.length:match.index+match[0].length+next.index)};
  }
  function has(raw,needles,label){for(const needle of needles)need(raw.includes(needle),label+" exact source span",needle);}
  function ledger(row,label) {
    need(typeof row.complete_before==="string"&&typeof row.complete_after==="string"&&Array.isArray(row.complete_edits),label+" complete source and ordered edit list");
    let raw=row.complete_before;
    for(let ordinal=0;ordinal<row.complete_edits.length;ordinal++) {
      const e=row.complete_edits[ordinal],at=e.character_offset;
      need(Number.isSafeInteger(at)&&at>=0&&(e.byte_offset===undefined||e.byte_offset===at)&&
        raw.slice(at,at+e.before.length)===e.before,label+" ordered before "+ordinal);
      if(e.complete_input)need(equivalent(U.identity(raw),e.complete_input),label+" whole before identity "+ordinal);
      raw=raw.slice(0,at)+e.after+raw.slice(at+e.before.length);
      if(e.complete_output)need(equivalent(U.identity(raw),e.complete_output),label+" whole after identity "+ordinal);
    }
    need(raw===row.complete_after,label+" complete first forward");
    for(const e of row.complete_edits.slice().reverse()){
      const at=e.character_offset;
      need(raw.slice(at,at+e.after.length)===e.after,label+" exact inverse span");
      raw=raw.slice(0,at)+e.before+raw.slice(at+e.after.length);
    }
    need(raw===row.complete_before,label+" complete ordered inverse");
    for(const e of row.complete_edits)raw=raw.slice(0,e.character_offset)+e.after+raw.slice(e.character_offset+e.before.length);
    need(raw===row.complete_after,label+" second complete forward");
    const record={label,before:id(row.complete_before),after:id(row.complete_after),edits:row.complete_edits.length,
      whole_forward:true,whole_reverse:true,whole_second_forward:true};
    derivations.push(record);return row.complete_after;
  }
  let result={schema:"heptatorch.main3908.original35.execution-source-review.v1",status:"FAIL_SOURCE_REVIEW",
    scope:"Complete frozen Python source, generators, reversible edits and cross-file CLI/manifest/workflow interfaces only.",
    Python_executed:false,native_executed:false,Torch_executed:false,archive_decoded:false,workflow_dispatched:false,refs_changed:false};
  try {
    need(input.schema==="heptatorch.main3908.original35.execution-source-review-input.v1","one fixed source-review input");
    for(const role of Object.keys(input.roles))take(role);
    const P=obj("package-input"),C=obj("contract-result"),W=obj("workflow-result");
    const contractFactory=new Function(take("contract-generator")+"\nreturn deriveOriginal35ExecutionContract;")();
    const workflowFactory=new Function(take("workflow-generator")+"\nreturn deriveOriginal35ExecutionWorkflow;")();
    const freshC=contractFactory(P,U,gitBlob),freshW=workflowFactory(freshC,U,gitBlob);
    need(JSON.stringify(freshC,null,2)+"\n"===take("contract-result"),"entire contract generator result is byte-identical");
    need(JSON.stringify(freshW,null,2)+"\n"===take("workflow-result"),"entire workflow generator result is byte-identical");
    const ns="tools/current_runtime/main3908_original35_execution_v1";
    const files={...C.complete_files,[W.path]:W.complete_source};
    need(Object.keys(files).length===12&&Object.keys(C.complete_files).length===11,"all twelve concrete execution outputs");
    for(const [path,raw] of Object.entries(files)){
      need(raw===take("production:"+path),"whole separately frozen production "+path);
      const pin=path===W.path?W.identity:C.complete_identities[path];
      need(equivalent(id(raw),pin),"complete generated production identity "+path);
    }
    const spec=C.complete_contract,parent=JSON.parse(P.parent_coordinator.raw),genParent=JSON.parse(P.parent_Generator.raw);
    need(spec.execution_enabled===false&&spec.actual_source_activation===null&&P.activation===null&&P.execution_enabled===false,
      "the published candidate has no invented receipt or enabled native entry");
    need(parent.complete_source_file_count===402&&Object.keys(parent.original_files).length===285&&Object.keys(parent.package_files).length===117,
      "original source census is 285 plus117");
    need(spec.original_groups===35&&spec.original_comparisons===16365&&spec.separate_F64_view_comparisons===1124&&spec.separate_F64_view_sessions===1175,
      "all original numeric obligations stay separate and complete");
    need(equivalent(spec.original_group_order,parent.original_groups),"entire original35 order is unchanged");
    need(equivalent(spec.fixed402_original_inputs,parent.original_files)&&equivalent(spec.fixed402_parent_package_inputs,parent.package_files)&&
      equivalent(spec.active402_package_inputs,parent.package_files),"pending package preserves every original402 pin");
    const e=input.expected_candidate;
    for(const field of Object.keys(e))need(equivalent(spec[field],e[field]),"exact original3908 contract field "+field);
    for(const [current,old] of [["Generator_original_packing_limits","packing_limits"],["Generator_original_native_limits","native_limits"],
      ["Generator_original_source_builder_limits","original_source_builder_limits"],["Generator_original_process_limits","process_limits"]])
      need(equivalent(spec[current],genParent[old]),"entire original Generator resource limit "+old);
    need(spec.Generator_preparation_process_obligations===9&&spec.Generator_original_compile_obligations===11&&
      spec.Generator_original_process_obligations===71&&spec.Generator_original_comparison_obligations===131,
      "nine preparations do not replace original11/71/131");
    need(spec.Generator_reordered_original_objects===64&&spec.Generator_joint_original_objects===63&&spec.Generator_joint_object===1&&
      spec.Generator_joint_source_calls===43591&&spec.Generator_joint_external_calls===32739&&spec.strict_global_relocation_limit===32768,
      "original64, reversed64, and independent63-plus-joint1 retain their exact source boundary");
    const AP=obj("activation-input"),plan=new Function(take("activation-generator")+"\nreturn deriveOriginal35ReceiptActivation;")()(AP,U.identity,gitBlob);
    need(JSON.stringify(plan,null,2)+"\n"===take("pending-activation-result"),"actual pending activation result whole replay");
    need(plan.native_execution_enabled===false&&plan.active_files===null&&same(plan.missing_complete_receipts,["original402"]),
      "only the real original402 receipt remains missing; no fabricated positive activation");
    const q=JSON.parse(P.Generator64_template.raw);
    need(equivalent(id(P.Generator64_template.raw),P.Generator64_template.pin)&&q.qualification.publication==="a8b6407fea42c129ba1ddadbfb778d7a87bc7835",
      "whole actual published Generator storage qualification");
    need(equivalent(AP.Generator64_qualification,q.qualification)&&equivalent(AP.Generator64_semantic,q.semantic_evidence),
      "same complete original11 qualification and independent semantics feed activation");
    need(q.qualification.native_qualified===false&&q.qualification.source_run_id===50569940649&&q.qualification.source_job_id===156039285540,
      "actual source tuple grants no Generator native qualification");
    let partCount=0,total=0;
    for(const [name,row] of Object.entries(q.qualification.complete_original_files)){
      let at=0;
      for(const [index,part] of row.parts.entries()){
        need(part.index===index&&part.byte_offset===at&&part.bytes>0&&part.bytes<=900000,"contiguous original storage part "+name+"/"+index);
        need(/^[0-9a-f]{40}$/.test(part.blob_sha)&&/^[0-9a-f]{64}$/.test(part.sha256),"complete immutable original storage identity "+name+"/"+index);
        at+=part.bytes;partCount++;
      }
      need(at===row.identity.bytes&&equivalent(row.identity,{bytes:q.complete_original_reports[name].bytes,sha256:q.complete_original_reports[name].sha256}),
        "all storage ranges equal their original complete report "+name);total+=at;
    }
    need(Object.keys(q.qualification.complete_original_files).length===11&&partCount===25&&total===14349252,
      "eleven original whole reports and25 consumer storage parts remain distinct from transport");
    const publication=obj("Generator-publication-delta");
    need(ledger(publication,"single real Generator storage publication")===P.Generator64_template.raw&&publication.complete_edits.length===1,
      "the actual publication was the only qualification-template change");
    const f64=new Function(take("F64-repair-generator")+"\nreturn deriveOriginal35F64ProofComparison;")()(obj("F64-repair-input"),U,gitBlob);
    need(JSON.stringify(f64,null,2)+"\n"===P.F64_boundary_repair.raw,"entire exact F64 proof repair generated from its original");
    ledger(f64,"F64 single complete proof expression");
    need(f64.complete_edits.length===1&&f64.original_public_cases===1124&&f64.original_native_sessions===1175&&
      f64.original_numerical_and_resource_predicates_changed===false,"F64 change retains all original numeric and physical fields");
    need(ledger(obj("activation-consumer-proof"),"activation consumer explicit F64 boundary")===P.sources["activation.py"].raw,
      "complete current activation consumer derived from recorded beforeimage");
    need(ledger(obj("reference-proof"),"external private reference environment")===P.sources["reference.py"].raw,
      "complete current reference installer derived from recorded beforeimage");
    need(ledger(obj("archive-linkcount-proof"),"archive retains legal original hardlink facts")===P.sources["archive.py"].raw,
      "one archive-only physical predicate has the exact final source");
    need(ledger(obj("run-physical-proof"),"original Generator string physical-row boundary")===P.sources["run.py"].raw,
      "one explicit caller representation boundary has the exact final source");
    ledger(obj("activation-generator-proof"),"activation generator three-file derivation");
    const cascade=obj("run-dependent-cascade");
    need(ledger(cascade.complete_contract,"dependent execution contract")===files[ns+"/contract.json"],"complete contract correction cascade");
    need(ledger(cascade.complete_workflow,"dependent eighteen-step workflow")===W.complete_source,"complete workflow correction cascade");
    const receiptProof=obj("receipt-proof"),v5=obj("receipt-v5-proof");
    ledger({...receiptProof.initial,complete_edits:receiptProof.initial.complete_edits.concat(receiptProof.initial.additional_edits||[])},"source receipt exact Generator joins");
    ledger(receiptProof.root_and_complete_text,"source receipt Root and complete joint text");
    need(ledger(v5,"source receipt actual Generator field spelling")===P.sources["source_receipts.py"].raw,
      "complete final source receipt consumer matches its final exact inverse");

    const py={};for(const [name,row] of Object.entries(P.sources))py[name]=row.raw;
    const common=py["common.py"],run=py["run.py"],activation=py["activation.py"],reference=py["reference.py"],
      archive=py["archive.py"],checker=py["check_source.py"],receipts=py["source_receipts.py"];
    const expectedAPIs={
      "run.py":{receipts:"args, spec, inputs, invoke",active_source:"args, spec, inputs, invoke",
        reference:"args, spec, inputs, invoke",cold:"args, spec, inputs, invoke",
        inputs_phase:"args, spec, inputs, invoke",generator_phase:"args, spec, inputs, invoke, phase",
        f64:"args, spec, inputs, invoke",original35:"args, spec, inputs, invoke",finalize:"args, spec, inputs"},
      "activation.py":{activate:"C, repository, spec, inputs",
        F64_complete_proof_controls:"C, repository, active, inputs",admit_fresh_active402:"C, repository, path, active, inputs"},
      "reference.py":{install:"C, repository, output, spec, inputs, invoke, environment"},
      "source_receipts.py":{admit_original402:"repository, qualification, parent_contract_raw, inputs",
        admit_Generator64:"repository, active_contract_raw, common, inputs, qualification, semantic_evidence"},
      "archive.py":{package:"args, spec, inputs"}};
    for(const [name,defs] of Object.entries(expectedAPIs))for(const [name2,signature] of Object.entries(defs))
      need(fn(py[name],name2).signature===signature,"actual exact cross-file Python signature "+name+"/"+name2);
    for(const name of Object.keys(py))need(!py[name].includes("\t"),"unambiguous spaces in full Python source "+name);
    for(const name of ["run.py","archive.py","check_source.py"]){
      const m=/^COMMON = (\{[^\n]+\})$/m.exec(py[name]);
      need(m!==null&&equivalent(JSON.parse(m[1]),{bytes:P.sources["common.py"].pin.bytes,sha256:P.sources["common.py"].pin.sha256}),
        "complete actual common loader pin "+name);
      has(py[name],["common_raw = (HERE / \"common.py\").read_bytes()","compile(common_raw"],"loader uses entire bound original common "+name);
    }
    has(common,[
      'FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")',
      'before.st_nlink == 1','old == new and len(raw) == before.st_size',
      'object_pairs_hook=pairs, parse_constant=invalid','allow_nan=False',
      'raw[offset:offset + 900000]','"original_whole_preserved":True',
      '"storage_parts_are_not_transport_streams":True',
      'spec["execution_enabled"] is True and spec["actual_source_activation"] is not None'
    ],"complete fixed input/report/source-only guard");
    const phases=["receipts","active-source","reference","cold","inputs","generator-source","generator-prepare","f64","original35"];
    const pMatch=/^PHASES = \(([\s\S]*?)\)\nCONTEXT/m.exec(run);
    need(pMatch!==null&&same([...pMatch[1].matchAll(/"([^"]+)"/g)].map(m=>m[1]),phases),"exact nine ordered execution phases");
    const originalGenCommon=take("original-Generator-common"),originalGenRun=take("original-Generator-run");
    has(originalGenCommon,[
      'observed = [tuple(str(getattr(row, field)) for field in FIELDS)',
      '"physical": dict(zip(FIELDS, observed[0]))','"mode": stat.S_IMODE(before.st_mode)'
    ],"the original Generator actually emits decimal physical strings");
    has(common,['old, new = ({key:getattr(row,key) for key in FIELDS} for row in (before,after))'],
      "new common retains actual native integer physical facts");
    const gen=fn(run,"generator_phase").body;
    has(gen,['inputs.bind(Path(name), row["identity"])',
      'physical_input = inputs.rows[name]',
      '{**physical_input, "physical":{key:str(physical_input["physical"][key])',
      'for key in C.FIELDS}} == row',
      'result["after"] == {name:True for name in result["complete_inputs"]}',
      '"preparation9_is_not_original11_or_original71":True',
      '"aggregate_preparation_deadline_invented":False'
    ],"exact whole Generator record boundary retains every field");
    need(!gen.includes('C.need(inputs.rows[name] == row,'),"the known incompatible physical representation comparison is absent");
    has(originalGenRun,[
      'choices=("source", "prepare", "run", "qualify", "custody")',
      'sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode',
      'report["after"] = inputs.recheck()','report["complete_inputs"] = inputs.rows'
    ],"original five isolated Generator phases and report shape");
    const manifest=obj("package-input").parent_coordinator;
    need(equivalent(manifest.pin,id(manifest.raw)),"whole original402 manifest pinned by the new package");
    const checkpoint=fn(run,"checkpoint").body;
    has(checkpoint,[
      'value["status"] == "PASS"','value["execution_contract_sha256"] == args.contract_sha256',
      'for filename, before in value["complete_input_rechecks"].items():',
      'inputs.rows[filename] == before'
    ],"every preceding phase is same-workspace and physically rechecked");
    has(fn(run,"receipts").body,[
      '"PASS_COMPLETE_EXECUTION_PACKAGE_SOURCE_ONLY"','"PASS_COMPLETE_F64_PROOF_REPRESENTATION_CONTROLS_ONLY"',
      'source["CPython_executed"] is True','R.admit_original402','R.admit_Generator64',
      'source["complete_input_rechecks"] == source["complete_inputs"]','assets["asset_count"]'
    ],"both original receipts and actual new proof controls precede runtime");
    has(fn(run,"active_source").body,[
      '"-I", "-S", "-B"','A["active_coordinator_identity"]["sha256"]',
      'invoke("active402-complete-CPython"','admit_fresh_active402'
    ],"all changed402 inputs are freshly compiled before native");
    has(fn(activation,"admit_fresh_active402").body,[
      'custody["complete_file_count"] == 402','custody["original_file_count"] == 285',
      'custody["current_package_file_count"] == 117','set(custody["complete_files"]) == set(expected)',
      'set(compiled) == {name for name in expected if name.endswith(".py")}',
      'interfaces["Generator_contract_native_enabled"] is True',
      '"original402_report_reused_as_active":False'
    ],"fresh source report consumes actual changed inputs and exact all-source physical custody");
    has(fn(activation,"F64_complete_proof_controls").body,[
      'ast.dump(node, include_attributes=False) == expected_ast',
      'stored != fresh and accepted(stored) is True',
      'for path,value in leaves(stored):','accepted(changed) is False',
      'accepted(reordered) is False','accepted(missing) is False','accepted(extra) is False',
      'except ValueError:','"actual_runtime_proof_claimed":False','"original1124_numerical_cases_executed":False'
    ],"future CPython tests the actual full F64 equality expression without a native claim");
    has(fn(run,"cold").body,[
      '"--profile", "main3908"','"--baseline-root"','"--upstream-root"',
      'args.output / "native/public-cli.json"'
    ],"the unchanged explicit public launcher constructs both original cold images");
    has(take("original-public-launcher"),[
      'def verify_completed(','def command(','main3908'
    ],"real unchanged public launcher APIs are retained");
    has(take("original-provider"),[
      'self.public.verify_completed(self.plan)','public_proof["whole_cold_products_compared"] == 132',
      'public_proof["fresh_runtime_children"] == 130','public_proof["fresh_linker_children"] == 8',
      'public_proof["actual_ELF_relocation_rows_per_cold"] == 32732',
      'public_proof["original_strict_global_relocation_limit"] == 32768',
      'public_proof["all_source_call_sites"] == 43583','return built'
    ],"the unchanged complete provider retains physical cold/ELF/stack readback");
    has(fn(run,"inputs_phase").body,[
      'provider.from_context(context_path, inputs.bind)','candidate.admit_build(candidate.build,',
      'len(built["units"]) == 64','candidate.recheck()',
      'fixtures.restore_original26(','fixtures.restore_candidate(',
      '"streamed-linker/toolchain/hepta-stack-budget"'
    ],"one whole actual candidate plus original source restorers and distinct stack source build");
    const ip=fn(run,"inputs_phase").body;
    const cx=/context = (\{[\s\S]*?\})\n    context_path/.exec(ip);
    need(cx!==null&&same([...cx[1].matchAll(/"([a-z_]+)":/g)].map(m=>m[1]),
      ["schema","profile","repository","baseline","upstream","build_root","side","python"]),
      "exact original eight-field candidate context");
    has(fn(run,"f64").body,[
      '"--candidate-context"','"--build-directory"','"--expected-build-sha256"',
      '"--torch-python"','"--directory"','"physical-qualification.json"',
      'physical["cases"] == 1124 and physical["native_sessions"] == 1175',
      'physical["complete_raw_physical_replay"] is True',
      'physical["original_eleven_provenance_checks_recomputed"] is True'
    ],"all separate F64 producer/reader/physical/provenance gates");
    has(take("original-F64-reader"),['--candidate-context','--build-directory','--expected-build-sha256','--directory','--output'],
      "separate unchanged F64 pure reader accepts the actual CLI");
    has(fn(run,"original35").body,[
      '"--coordinator-contract-sha256"','"--generator-prepared-directory"','"--stack-build"',
      '"--f64-view-directory"','"PASS_MAIN3908_ORIGINAL35_AND_F64_VIEW_ONLY"',
      'result["required_cases_total"] == result["executed_cases_total"] == 16365',
      'len(result["suites"]) == 35','[row["name"] for row in result["suites"]] == spec["original_group_order"]'
    ],"complete original35 body execution and exact ordered numerical denominators");
    has(take("original-coordinator"),[
      'parser.add_argument("--generator-prepared-directory"','parser.add_argument("--stack-build"',
      'parser.add_argument("--f64-view-directory"','required_cases_total": 16365',
      '"PASS_MAIN3908_ORIGINAL35_AND_F64_VIEW_ONLY"'
    ],"all existing original35 coordinator paths and final predicates remain callable");

    has(fn(receipts,"admit_Generator64").body,[
      'common.actual_source_gate(repository, active, inputs)','563950','"cc135f4fbc651456f0faf4cf95dbceddf25722ac"',
      '"f45d1236c7404477b06f62878ba939a2458538c0"',
      'qualification["complete_original_files"][row["name"]]["identity"]',
      'root["all11_reports_joined_to_Root_original_byte_reception"]',
      'joint.decode("utf-8", "strict")','joint_text.encode("utf-8", "strict") == joint',
      'serialized["joint_source"] = joint_text','"Generator131_numerical_qualified":False'
    ],"complete real Generator original11/source/Root join and lossless joint bytes");
    has(fn(receipts,"admit_original402").body,[
      'process_starts','Torch_imports','network_connections','FFI_calls',
      '"native_qualified":False','"numeric_qualified":False',
      '"current_activation_same_bytes_claimed":False'
    ],"original402 source consumer keeps exact scope and audit keys");
    const ref=fn(reference,"install").body,lock=obj("reference-lock");
    need(lock.oracle.python.implementation==="cpython"&&same(lock.oracle.python.version,[3,12])&&
      lock.oracle.platform.sys_platform==="linux"&&lock.oracle.platform.machine==="x86_64",
      "the actual original reference platform remains CPython3.12 Linux x86_64");
    has(ref,[
      'expected = lock["oracle"]','"--copies", str(venv)','"--index-url", "https://download.pytorch.org/whl/cpu"',
      'expected["wheel"]["url"] + "#sha256=" + expected["wheel"]["sha256"]',
      '"-B", "-W", "error", "-c", "import numpy; import torch"',
      'repository, output, 60)','observed["stdout"]["bytes"] == 0','observed["stderr"]["bytes"] == 0',
      '"--prepare-installed", "--repository"', 'len(wheel_raw) == 209530490',
      '"original_eleven_provenance_checks_still_required_by_every_original_oracle":True',
      '"private_environment_in_application_archive":False'
    ],"complete original private reference installation and provenance obligations");
    has(take("reference-wheel-preparer"),['--repository','custody.WHEEL_ARCHIVE_PATH'],
      "the unchanged official-wheel preparation accepts the explicit repository");
    has(take("original-reference-custody"),['--prepare-installed','def main(',"WHEEL_ARCHIVE_PATH='build/pytorch-reference-wheel.whl'"],
      "the unchanged installed wheel custody program exposes the original actual preparation CLI");
    const outer=fn(run,"subprocess_runner").body;
    has(outer,[
      'module.ProcessTree(child.pid)','start_new_session=True','stdin=subprocess.DEVNULL',
      'env=os.environ.copy()','tree.track()','tree.stop()','tree.running()','tree.cleanup_errors',
      'child.wait(timeout=30)','"outer_wrapper_is_not_an_original_inner_process":True',
      '"regular_streams_closed_after_child_wait"','"complete_environment_claimed":False',
      'record["exit_code"] == 0','not record["remaining_owned_processes"]','not record["cleanup_errors"]'
    ],"outer real subprocess custody and exit/cleanup preserve original inner process counts");
    has(take("original-process-tree"),['class ProcessTree','def track(','def running(','def stop(','cleanup_errors'],
      "the fixed original process supervisor exposes every actual invoked API");
    has(fn(run,"finalize").body,[
      'for name in PHASES:','"complete phase report is missing"','checkpoint(args,name,inputs)',
      '"other_side_numerical_qualified":False','"dptr_candidate_qualified":False',
      '"outer_wrapper_records_not_added_to_original_process_denominators":True',
      '"full_project_status":"HOLD"'
    ],"final result retains all failures and a precise single-image numeric boundary");
    const archiveBody=fn(archive,"package").body;
    has(archive,[
      'stat.S_ISREG(before.st_mode) and before.st_nlink >= 1',
      'old == new and count == before.st_size','mode="w|",format=tarfile.PAX_FORMAT',
      'gzip.GzipFile(filename="",mode="wb",fileobj=target,mtime=0)',
      'member.uid = member.gid = member.mtime = 0',
      'member.mode = row["mode"]','"evidence/" + name'
    ],"all actual output bytes and original physical link facts are archived without relabeling");
    has(archiveBody,[
      'tar.addfile(member,content)','tar.extractfile(member)',
      '{"bytes":count,"sha256":digest.hexdigest()} == before[name]["identity"]',
      'next(names,None) is None','not any(tail)','inventory(args.output) == before and verified == list(before)',
      '"all_output_files_including_failures_preserved":True',
      '"archive_success_transfers_no_numerical_qualification":True',
      'len(summary_raw) <= 16384','"inline_complete_case_reports_claimed":False'
    ],"full gzip EOF/TAR member readback and bounded pointer do not omit whole reports");
    has(checker,[
      'sys.addaudithook(audit)','compile(tree,str(path),"exec",dont_inherit=True,optimize=0)',
      'inspect.signature(getattr(modules[module_name],name))','C.enabled(disabled)',
      '"execution_disabled_without_actual_receipts":rejected',
      '"runtime_archive_payloads_decoded":False','"native_or_Torch_executed":False',
      'modules["activation.py"].F64_complete_proof_controls'
    ],"short CPython entry compiles the actual complete sources and rejects missing activation");
    const lineW=W.complete_source.split("\n");
    const start=lineW.findIndex(x=>x==="          pins = {"),end=lineW.findIndex((x,i)=>i>start&&x==="          for name,pin in pins.items():");
    need(start>=0&&end>start,"entire workflow pin dictionary has an explicit complete boundary");
    const literal=[lineW[start].slice("          pins = ".length),...lineW.slice(start+1,end).map(x=>x.slice(10))].join("\n");
    const actualPins=JSON.parse(literal);
    need(equivalent(actualPins,W.complete_source_pins)&&Object.keys(actualPins).length===469&&W.source_pin_count===469,
      "all469 actual workflow input pins match the exact whole generator result");
    for(const [path,pin] of Object.entries(C.complete_workflow_input_pins)){
      need(equivalent(actualPins[path],{bytes:pin.bytes,sha256:pin.sha256}),"entire fixed workflow path "+path);
      need(lineW.includes("            /"+path),"the current checkout contains fixed workflow input "+path);
    }
    const stepNames=lineW.filter(x=>x.startsWith("      - name: ")).map(x=>JSON.parse(x.slice(14)));
    need(stepNames.length===18&&W.exact_step_count===18,"exact eighteen workflow steps");
    need(lineW.filter(x=>x.startsWith("    if: ")).length===1&&lineW.includes("    if: false"),"the sole job activation is explicitly disabled");
    need(lineW.filter(x=>x==="        if: always()").length===3,"terminal, complete archive and upload each run on failure");
    const phaseLines=lineW.filter(x=>x.includes("/run.py")&&x.includes("--phase "));
    need(same(phaseLines.map(x=>/--phase ([a-z0-9-]+)/.exec(x)[1]),phases.concat(["finalize"])),
      "all actual native phase CLI invocations have the declared order");
    const requiredArgs=["--repository","--baseline","--upstream","--canonical-parent","--reference-environment",
      "--output","--execution-source-report","--contract-sha256"];
    for(const [index,line] of phaseLines.entries())for(const flag of requiredArgs)
      need(line.includes(flag+" "),"complete phase argument "+index+" "+flag);
    const finalContract=C.complete_identities[ns+"/contract.json"];
    need((W.complete_source.match(/--contract-sha256 [0-9a-f]{64}/g)||[]).every(x=>x.endsWith(finalContract.sha256)),
      "all executable Python CLI contract pins select the same whole new contract");
    has(W.complete_source,[
      'actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803',
      'actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02',
      'timeout-minutes: 360','retention-days: 14','compression-level: 6',
      'persist-credentials: false','include-hidden-files: true',
      'main3908-original35-execution-source/','main3908-original35-artifact/'
    ],"fixed complete workflow source/always-archive custody");
    need(spec.parent14_publication==="31e2b01c57b1965f75beb2e89fbe2c5c35129cee"&&
      spec.baseline_commit==="6c31c2b753f923276a2e9138709f6cb3974bcfda"&&
      spec.upstream_commit==="f33d8da316de8fdf27b504371f1a5310997ff548"&&
      spec.canonical_parent_commit==="5d19332f36bbc7b6a8193c1098c64d0bc96ec287",
      "all concrete source ancestry remains distinct");
    const history=obj("authoring-history");
    need(history.complete_records.length===2&&history.complete_records[0].remote_IO===0&&
      history.complete_records[0].source_program_executed===false&&history.complete_records[1].remote_IO===false&&
      history.complete_records[1].native_executed===false,
      "both host authoring failures remain explicit and did not invoke a process");
    result={...result,status:"PASS_COMPLETE_DISABLED_EXECUTION_SOURCE_INTERFACES_ONLY",
      complete_production_identities:Object.fromEntries(Object.entries(files).map(([path,raw])=>[path,id(raw)])),
      source_input_roles:Object.keys(input.roles).length,complete_derivations:derivations,
      workflow_steps:18,workflow_pins:469,original402_source_inputs:402,
      complete_numeric_obligations:{groups:35,comparisons:16365,F64_comparisons:1124,F64_sessions:1175,
        Generator_preparation:9,Generator_compiles:11,Generator_processes:71,Generator_comparisons:131},
      missing_actual_receipts:plan.missing_complete_receipts,
      native_execution_enabled:false,active_branch_executed:false,active402_CPython_executed:false,
      F64_proof_control_CPython_executed:false,
      original402_semantic_ready_concrete_shape_join:"Pending the actual Root receipt; not invented or admitted by this SOURCE review.",
      original_Generator11_reports_redecoded:false,original_numeric_or_resource_predicates_changed:false,
      full_project_status:"HOLD",error:null};
  } catch(error) {result.error={name:error.name,message:String(error.message),stack:String(error.stack)};}
  result.complete_checks=checks;
  result.check_count=checks.length;
  result.passed_checks=checks.filter(x=>x.pass).length;
  result.failed_checks=checks.filter(x=>!x.pass).length;
  return result;
}

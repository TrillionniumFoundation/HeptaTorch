function generateAutogradReferenceImportPreflight(input, U) {
  const checks=[];
  function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw new Error(label);}
  const stable=x=>JSON.stringify(x);
  const json=x=>JSON.stringify(x,null,2)+"\n";
  const R="tests/public_tensor_autograd_reference_v1/";
  const NS="tools/public_tensor_autograd_reference_import_preflight_v1";
  const REPORT="reports/public_tensor_autograd_reference_helper_repair_v1";
  const WF=".github/workflows/hia-public-tensor-autograd-reference-import-preflight.yml";
  const candidate=REPORT+"/candidate-tree", before=REPORT+"/before-tree";
  const OLD="eb10e0788db1974108d9c131b202884ff6c9b97f4b94e3112f1ca6e35dd9513b";
  const NEW="66f28c4abba0fc4749a05865605cced4e3e21b7496c3fa15abcf4786009f6ecc";
  const original=input.repair_source_input.complete_original_files, repaired=input.repair.files;
  need(input.repair_source_input.source_head==="8dbdcb4315f2427afa0bac002c84a3985a14b355","fixed original failing producer");
  need(Object.keys(repaired).length===7,"exact seven production candidates");
  need(input.production_pins.length===7,"seven full candidate pin rows");
  const production=input.production_pins.map(row=>{
    need(typeof repaired[row.path]==="string","complete candidate "+row.path);
    need(stable(U.identity(repaired[row.path]))===stable({bytes:row.bytes,sha256:row.sha256}),"actual frozen candidate "+row.path);
    return {...row};
  });
  const files={}, candidateFiles={}, beforeFiles={}, inputFiles={};
  for(const [path,raw] of Object.entries(repaired)){
    candidateFiles[path]=U.identity(raw);files[candidate+"/"+path]=raw;
  }
  for(const name of ["common.py","fixtures.json"]){
    const path=R+name,raw=original[path];
    need(typeof raw==="string","whole unchanged "+name);
    candidateFiles[path]=U.identity(raw);files[candidate+"/"+path]=raw;
  }
  for(const name of ["common.py","reference.py","read.py","run.py"]){
    const path=R+name,raw=original[path];beforeFiles[path]=U.identity(raw);files[before+"/"+path]=raw;
  }
  need(candidateFiles[R+"common.py"].sha256===NEW,"current helper identity remains unchanged");
  need(stable(beforeFiles[R+"common.py"])===stable(candidateFiles[R+"common.py"]),"old and candidate trees use identical current helper");
  for(const [path,raw] of Object.entries(files))inputFiles[path]=U.identity(raw);
  need(Object.keys(inputFiles).length===13,"all thirteen complete snapshot files");
  const importers=[
    {path:R+"run.py",action:"helper",original_error:"complete finite reference helper"},
    {path:R+"read.py",action:"helper",original_error:"complete reference helper"},
    {path:R+"reference.py",action:"top-level-C",original_error:"complete source-owned reference helper"}
  ];
  for(const item of importers){
    const old=original[item.path],now=repaired[item.path];
    need(old.split(OLD).length===2 && now.split(NEW).length===2,"single helper literal "+item.path);
    need(old.replace(OLD,NEW)===now && now.replace(NEW,OLD)===old,"complete exact source inverse "+item.path);
    need(old.includes('raise ValueError("'+item.original_error+'")'),"exact original refusal "+item.path);
  }
  const checker=input.complete_check_source;
  need(typeof checker==="string" && checker.endsWith("\n"),"complete CPython checker source");
  need(checker.includes('common.module(path, name, dict(bytes=expected["bytes"], sha256=expected["sha256"]))'),"actual original common.module API");
  need(checker.includes("helper = module.helper()") && checker.includes("helper = module.C"),"three actual source-owned importer actions");
  need(!checker.includes("module.main(") && !checker.includes("subprocess") && !checker.includes("import torch"),"no main, process, or Torch invocation in preflight");
  need(checker.includes('raw = (json.dumps(report, sort_keys=True, ensure_ascii=True, allow_nan=False,') && checker.includes('AUTOGRAD_IMPORT_PREFLIGHT_RESULT '),"whole exact actual output and failure report");
  const historical={
    run:50547036279,job:155967438716,head:input.repair_source_input.source_head,attempt:1,
    workflow_id:460478916,workflow_path:".github/workflows/hia-public-tensor-autograd-frontend.yml",
    first_failed_step:49,original_Torch_child_started:false,
    complete_log:{blob_sha:"22203683839da0116ba1cbc3506654b4c985a97e",bytes:2236603,sha256:"7773fb0ab677465693b7ee6c94cac939184c9bf08029021e245b557e6db9a219"}
  };
  const lock={
    schema:"heptatorch.autograd-reference-helper-import-preflight.v1",
    source_status:"SOURCE_PREPARED_ACTUAL_CPYTHON_PENDING",
    candidate_root:candidate,before_root:before,check_source:U.identity(checker),
    old_common_sha256:OLD,current_common_sha256:NEW,
    historical_failure:historical,production_targets:production,
    candidate_files:candidateFiles,before_files:beforeFiles,input_files:inputFiles,importers,
    required_execution:{implementation:"cpython",version:[3,12],flags:["-I","-S","-B"],old_exact_refusals:3,new_complete_importers:3,
      required_status:"PASS_ACTUAL_CPYTHON_THREE_REFERENCE_IMPORTERS_ONLY",Torch_main:false,native_execution:false},
    actual_preflight:{run:null,head:null,job:null,attempt:null,result:null},
    long_gate:{publish_exact_seven_candidates_only_after_complete_actual_preflight_received:true,original_long_workflow_changed_only_by_six_pin_updates:true}
  };
  files[NS+"/check.py"]=checker;files[NS+"/source-lock.json"]=json(lock);
  const bootPins={};
  for(const path of [NS+"/check.py",NS+"/source-lock.json"])bootPins[path]=U.identity(files[path]);
  const oldWF=original[".github/workflows/hia-public-tensor-autograd-frontend.yml"];
  const checkout="d23441a48e516b6c34aea4fa41551a30e30af803";
  const upload="ea165f8d65b6e75b540449e92b4886f43607fa02";
  const GITOPEN="$"+"{{";
  need(oldWF.includes("uses: actions/checkout@"+checkout) && oldWF.includes("uses: actions/upload-artifact@"+upload),"complete original pinned actions");
  const lines=[
    "name: CPython Autograd three reference importer preflight",
    "on:","  push:","    branches:","      - main","      - hia/continuation-20261215","    paths:",
    "      - "+WF,"      - "+NS+"/**","      - "+candidate+"/**","      - "+before+"/**",
    "permissions:","  contents: read","concurrency:",
    "  group: hia-autograd-reference-import-preflight-"+GITOPEN+" github.ref }}","  cancel-in-progress: false",
    "jobs:","  importers:","    runs-on: ubuntu-24.04","    timeout-minutes: 10","    defaults:","      run:","        shell: bash",
    "    steps:","      - name: Check out the complete immutable candidate and before trees",
    "        uses: actions/checkout@"+checkout,"        with:","          ref: "+GITOPEN+" github.sha }}",
    "          persist-credentials: false","          fetch-depth: 1","          filter: blob:none",
    "          sparse-checkout-cone-mode: false","          sparse-checkout: |",
    "            /"+NS+"/","            /"+candidate+"/","            /"+before+"/",
    "      - name: Verify the complete short preflight program and source lock","        run: |",
    "          python3.12 -I -S -B - <<'PY'","          from pathlib import Path","          import hashlib",
    "          pins = "+JSON.stringify(bootPins),
    "          for name, expected in pins.items():",
    "              path = Path(name)","              raw = path.read_bytes()",
    "              assert path.resolve().is_file() and len(raw) == expected['bytes']",
    "              assert hashlib.sha256(raw).hexdigest() == expected['sha256']",
    "          PY",
    "      - name: Execute all three original refusals and corrected real imports","        run: |",
    "          python3.12 -I -S -B "+NS+"/check.py \\",
    "            --source-root \"$GITHUB_WORKSPACE\" \\",
    "            --output \"$RUNNER_TEMP/hia-autograd-reference-import-preflight\"",
    "      - name: Preserve the complete actual PASS or failure report","        if: always()",
    "        uses: actions/upload-artifact@"+upload,"        with:",
    "          name: hia-autograd-reference-import-preflight-"+GITOPEN+" github.run_id }}-"+GITOPEN+" github.run_attempt }}",
    "          path: "+GITOPEN+" runner.temp }}/hia-autograd-reference-import-preflight",
    "          if-no-files-found: error","          compression-level: 6","          retention-days: 14",""
  ];
  files[WF]=lines.join("\n");
  files[NS+"/README.md"]=[
    "# Autograd reference importer preflight",
    "",
    "The fixed Autograd run 50547036279 stopped before its Torch child because run.py still required the earlier common.py SHA256. The complete current reference.py and read.py carried the same stale helper identity. This package keeps the seven corrected production files under a separate candidate tree until the short CPython job has produced and preserved its complete result.",
    "",
    "The job uses CPython 3.12 with -I -S -B. It executes the original whole common.module loader and the actual run.helper, read.helper, and reference.C import paths. Each old importer must still raise its exact original ValueError against the current complete helper; each corrected importer must load that exact helper successfully. The modules have non-main names. The Torch/native entrypoints and pure numerical reader are not called.",
    "",
    "The nine candidate files and four before-tree files are checked before and after the imports, including complete bytes, SHA256 and seven stat fields. The unchanged 32-case fixture remains byte-identical. All seven repaired production files retain their complete forward and reverse source record in the repair evidence.",
    "",
    "Publication is deliberately two-stage. First publish this independent short workflow, check.py, source-lock.json and the candidate/before trees. None of those paths matches the existing long Autograd workflow push filter. After receiving the complete actual preflight PASS with the exact candidate identities, publish the same seven candidate byte strings to their original production paths. That separate publication runs the existing long gate; it does not reuse any old numerical or native qualification.",
    "",
    "The original failing run/log and all its numerical fixtures remain intact. Actual preflight run/head/job/result are unknown in this source package. The candidate long workflow is an ordinary file below reports/, not an active .github workflow.",
    ""
  ].join("\n");
  const longRoots=["tools/public_tensor_autograd_frontend_v1/","tests/public_tensor_autograd_frontend_v1/","tests/public_tensor_autograd_reference_v1/"];
  const oldActiveWF=".github/workflows/hia-public-tensor-autograd-frontend.yml";
  for(const path of Object.keys(files)){
    need(path!==oldActiveWF && !longRoots.some(root=>path.startsWith(root)),"short publication does not match long gate "+path);
  }
  need(lines.filter(line=>/^      - name: /.test(line)).length===4,"exact four short workflow steps");
  need(!files[WF].includes("workflow_dispatch") && !files[WF].includes("--phase") && !files[WF].includes("pip "),"no dispatch/native/build/dependency stage");
  need(files[WF].includes("if: always()") && files[WF].includes("if-no-files-found: error"),"complete short failure evidence preserved");
  need(Object.keys(files).length===17,"seventeen complete first-publication files");
  const source_review={
    schema:"heptatorch.autograd-reference-import-preflight.source-review.v1",
    status:"PASS_SOURCE_INTERFACES_ONLY_ACTUAL_CPYTHON_PENDING",
    checks,check_count:checks.length,
    files:Object.entries(files).map(([path,raw])=>({path,...U.identity(raw)})),
    original_long_workflow:U.identity(oldWF),complete_candidate_long_workflow:U.identity(repaired[oldActiveWF]),
    helper:commonExpected(candidateFiles[R+"common.py"]),complete_fixture:candidateFiles[R+"fixtures.json"],
    actual_python_executed:false,native_executed:false,Torch_executed:false,
    original_failures_preserved:true,
    publication_order:{first:17,second:7,second_requires_complete_actual_short_preflight:true},
    final_production_targets:production
  };
  function commonExpected(row){return {bytes:row.bytes,sha256:row.sha256};}
  return {schema:"heptatorch.autograd-reference-import-preflight.preparation.v1",files,source_lock:lock,
    source_review,first_publication_paths:Object.keys(files),second_publication:production};
}

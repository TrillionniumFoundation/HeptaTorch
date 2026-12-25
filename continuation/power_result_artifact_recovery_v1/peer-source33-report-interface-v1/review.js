const FIXED = {
  "schema": "heptatorch.power-artifact-recovery.peer-source33.input.v1",
  "roles": {
    "consumer": {
      "path": "continuation/power_result_artifact_recovery_v1/recover_evidence.py",
      "blob_sha": "609c3b8dd1c7fc9e95f7dc9d298d4df639231675",
      "bytes": 68939,
      "sha256": "7efb40714ef1a8aeff25c0426f6cd469e37c278fbadd99871a9162d6e8a71a8c"
    },
    "request": {
      "path": "continuation/power_result_artifact_recovery_v1/request.json",
      "blob_sha": "4c255acf6b29c470c7d0bb302fbb641e607e511c",
      "bytes": 2848,
      "sha256": "bd9f254e4ec1842e2461cbeffcc77c5ad9ddae2c33412c87558aaf54f9be82ec"
    },
    "selection": {
      "path": "continuation/actual_collector_terminal_recovery_v1/actual-power-private-import-success-v1/artifact-recovery-selection.json",
      "blob_sha": "fc29d059737aca52bbc88d2ad78d37b9ff8a7051",
      "bytes": 412950,
      "sha256": "a258b75b2cda0b5316597e0ea52497296990fb25a4d1f78ff7b13db1bcfd686b"
    },
    "recovery_workflow": {
      "path": ".github/workflows/hia-power-fixed-artifact-evidence-recovery.yml",
      "blob_sha": "b83607bfbdf05f89e652b982e952d74d4b28c6a9",
      "bytes": 7785,
      "sha256": "b44b77211b89fe319b639ef291e4302a406cca7c6282f66ac161dcf538b84bc3"
    },
    "original_workflow": {
      "path": ".github/workflows/hia-i64-power-portable-root-seed-native.yml",
      "blob_sha": "c562fc74d99d5152e2692967f1e8c93dd46bf667",
      "bytes": 30640,
      "sha256": "f4ba1cc0f032e337a503ccfc57941a8633363c4c9c263626f7877ecc0df36d2b"
    },
    "original_actions_input": {
      "path": "continuation/i64_tensor_power_v1/portable-private-import-actions-v1/workflow-input.json",
      "blob_sha": "f25171de922b1f9c2135f8a94c332aa3de2ab04e",
      "bytes": 169823,
      "sha256": "a3ebc8d61aa43a5db7a85faa6a7a0478e54320907a68175cee7f62b5418a2182"
    },
    "functional_input": {
      "blob_sha": "4d797f0897fc42d0492a9ed71e504908beb84063",
      "bytes": 69253,
      "path": "continuation/i64_tensor_power_v1/portable-private-import-functional-v1/functional-input.json",
      "sha256": "e78f3d75598ab20b537a748550c72a9c717f8dee67b4a13627df9ebf26788bd2"
    },
    "native": {
      "blob_sha": "fa61e2621448185812603949fa67a1d0b6587f7a",
      "bytes": 30760,
      "path": "continuation/i64_tensor_power_v1/portable-private-import-functional-v1/native_power.py",
      "sha256": "e48ced18fe732d88cba4840effb6a311224dbfc5b2872fdbdba673bb605054f4"
    },
    "reference": {
      "blob_sha": "a878709be6fb692512f4dd76bcdd528099d659ec",
      "bytes": 15997,
      "path": "continuation/i64_tensor_power_v1/portable-private-import-functional-v1/reference_power.py",
      "sha256": "e95e09b9c0aa5270244d61e969762f2b2742752444317c7f59e7c40fe0541cf8"
    },
    "functional": {
      "blob_sha": "b51672a18c278ef685ebea07442e3206b3eddb62",
      "bytes": 29494,
      "path": "continuation/i64_tensor_power_v1/portable-private-import-functional-v1/run_functional.py",
      "sha256": "60db4dad57089c8a6e3ecd4c1ab66dc90fc69c608f061b84532092ffa4fd3992"
    },
    "support": {
      "blob_sha": "716e9539168a446bebe24eea08f4ec6932d06938",
      "bytes": 23528,
      "path": "continuation/i64_tensor_power_v1/portable-private-import-functional-v1/support.py",
      "sha256": "1d19299a48a4970c23110f315b2a564495ff7f05815d439af18e032fb23f8882"
    },
    "cases": {
      "blob_sha": "959cb89c7c4774fd51ac67920cd1076c317e1a65",
      "bytes": 30123,
      "path": "continuation/i64_tensor_power_v1/functional-v1/cases.json",
      "sha256": "a5aec47157d911263b9657080c84ef8f5e3b364acce28dc3bab2d437277f1381"
    }
  }
};


async function reviewPowerArtifactRecovery(IO,H) {
 const checks=[],inputs=[],B={};
 function need(ok,id){if(!ok)throw Error("Power artifact roster peer: "+id);checks.push(id);}
 function equal(a,b){if(typeof a!==typeof b||Array.isArray(a)!==Array.isArray(b))return false;if(a===null||b===null)return a===b;if(typeof a!=="object")return a===b;if(Array.isArray(a))return a.length===b.length&&a.every((x,i)=>equal(x,b[i]));const k=Object.keys(a).sort(),l=Object.keys(b).sort();return equal(k,l)&&k.every(x=>equal(a[x],b[x]));}
 function pin3(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
 for(const [role,pin]of Object.entries(FIXED.roles)){const raw=await IO.read(pin);need(equal(H.identity(raw),pin3(pin)),"whole3ID "+role);B[role]=raw;inputs.push({role,pin});}
 const R=JSON.parse(B.request),S=JSON.parse(B.selection),W=JSON.parse(B.recovery_workflow),OW=JSON.parse(B.original_workflow),AW=JSON.parse(B.original_actions_input),FI=JSON.parse(B.functional_input),C=JSON.parse(B.cases),P=B.consumer;
 function has(role,label,needles){for(let i=0;i<needles.length;i++)need(B[role].includes(needles[i]),label+"."+String(i+1));}
 function section(text,from,to){const a=text.indexOf(from);need(a>=0,"section starts "+from);const b=text.indexOf(to,a+from.length);need(b>a,"section ends "+from);return text.slice(a,b);}
 function constant(name){const match=P.match(new RegExp("^"+name+" = json\\.loads\\((\"[^\\n]+\")\\)$","m"));need(!!match,"fixed JSON constant "+name);return JSON.parse(JSON.parse(match[1]));}
 function canonical(name){return typeof name==="string"&&name.length>0&&!name.startsWith("/")&&!name.includes("\\")&&!name.includes(":")&&name.split("/").every(x=>x!==""&&x!=="."&&x!=="..");}
 need(R.schema==="heptatorch.fixed-power-artifact-evidence-recovery.v1.request","request schema");
 need(R.repository==="TrillionniumFoundation/HeptaTorch","fixed repository");
 need(equal(R.program,FIXED.roles.consumer),"request actual consumer");
 for(const k of ["selection","functional_input","cases"])need(equal(R.sources[k],FIXED.roles[k]),"fixed original source "+k);
 need(equal(R.target,constant("TARGET"))&&equal(R.artifact,constant("ARTIFACT"))&&equal(R.sources,constant("FIXED_SOURCES"))&&equal(R.transport_limits,constant("LIMITS")),"complete request constants");
 need(R.artifact.id===17857324446&&R.artifact.bytes===5913947156&&R.artifact.sha256==="471e0528d7715829eb7856915127b456964abaf08c4944b8ec328d777dc97a62","one new Power artifact");
 need(R.artifact.name==="portable-power-root-seed-51796478080-1"&&R.target.run_id===51796478080&&R.target.run_attempt===1&&R.target.job_id===160129559641&&R.target.head_sha==="925abe07557abfe4e9829b0860a51eafcccce428","original run job head");
 need(equal(FI.cases,R.sources.cases)&&C.case_count===37&&C.primary_calls===111&&C.cases.length===37&&FI.case_count===37&&FI.primary_calls===111,"fixed original37/111");
 need(equal(FI.forms,["method","function","operator"])&&equal(C.forms,FI.forms),"original three form order");
 need(C.no_protocol_or_memory_test_population===true&&C.no_scalar_overload===true&&FI.requires_grad===false,"unchanged population boundaries");
 for(const [r,k]of [["native","native"],["reference","reference"],["functional","runner"],["support","support"]])need(equal(FI.programs[k],FIXED.roles[r]),"original FI program "+r);
 for(const r of ["functional_input","native","reference","functional","support"])need(AW.files.some(p=>equal(p,FIXED.roles[r])),"original actual AW program "+r);
 need(equal(S.observed.workflow_source,FIXED.roles.original_workflow),"selection actual original YAML");
 need(S.observed.run_id===R.target.run_id&&S.observed.job_id===R.target.job_id&&S.observed.head_sha===R.target.head_sha&&S.observed.run_attempt===R.target.run_attempt,"selection context");
 for(const k of ["id","name","bytes","sha256"])need(S.new_power_artifact_metadata_supplied_by_root[k]===R.artifact[k],"selection artifact "+k);
 const oldJob=OW.jobs[R.target.job_name],upload=oldJob.steps.filter(s=>s.uses&&s.uses.startsWith("actions/upload-artifact@"));
 need(upload.length===1&&OW.name===R.target.workflow_name,"one original upload");
 const roots=upload[0].with.path.split("\n").map(x=>x.replace("$"+"{{ runner.temp }}/","").replaceAll("$"+"{{ github.run_id }}",String(R.target.run_id)).replaceAll("$"+"{{ github.run_attempt }}",String(R.target.run_attempt))).sort();
 need(equal(roots,S.archive_layout.expected_upload_roots)&&roots.length===12,"exact12 original ZIP root names");
 need(S.archive_layout.declared_common_physical_parent==="/home/runner/work/_temp","original common parent");
 const roles=new Map(),members=new Map(),availability={};let seedBytes=0;
 for(const row of S.recorded_roles){
  need(!roles.has(row.role),"unique role "+row.role);roles.set(row.role,row);
  need(!members.has(row.expected_zip_member)&&canonical(row.expected_zip_member),"canonical unique member "+row.role);members.set(row.expected_zip_member,row);
  need(row.physical_path==="/home/runner/work/_temp/"+row.expected_zip_member&&roots.includes(row.expected_zip_member.split("/")[0]),"original physical member "+row.role);
  availability[row.availability]=(availability[row.availability]||0)+1;
  if(row.availability==="MISSING")need(row.identity===null,"missing original identity stays absent "+row.role);
  else{need(["WHOLE_UTF8","INDEX_ONLY"].includes(row.availability)&&typeof row.identity.bytes==="number"&&row.identity.bytes>=0&&/^[a-f0-9]{40}$/.test(row.identity.blob_sha)&&/^[a-f0-9]{64}$/.test(row.identity.sha256),"existing role3ID "+row.role);seedBytes+=row.identity.bytes;}
 }
 need(roles.size===415&&availability.WHOLE_UTF8===71&&availability.INDEX_ONLY===332&&availability.MISSING===12,"captured415 partition");
 const extras=new Set();for(const x of S.extra_outer_process_files){need(canonical(x.expected_zip_member)&&!members.has(x.expected_zip_member)&&!extras.has(x.expected_zip_member),"distinct outer member");extras.add(x.expected_zip_member);seedBytes+=x.identity.bytes;}
 need(extras.size===3&&seedBytes===55900598,"403 plus3 original bytes");
 for(const r of S.first_report_roles)need(roles.has(r),"initial report "+r);
 need(S.first_report_roles.length===15&&S.observed_owner_carriers.complete_population===false&&S.observed_owner_carriers.source_case_count===28&&S.observed_owner_carriers.source_operation_count===84&&S.observed_owner_carriers.files.length===168,"visible Owner subset not full37");
 const ids=C.cases.map(x=>x.id);need(new Set(ids).size===37,"unique original37 IDs");
 for(const id of ids){
  for(const pre of ["values-","reference-case-","native-case-"])need(roles.has(pre+id),"recipe role "+pre+id);
  for(const form of FI.forms)for(const post of ["before","actual"])need(roles.has("reference-"+id+"-"+form+"-"+post),"paired original reference "+id+"/"+form+"/"+post);
 }


 has("native","native full original interface",[
  'pins = report["artifacts"]','sorted(["REPORT.json"] + [p["path"] for p in pins])',
  'set(item) == {"label", "pointer", "length", "live", "raw", "compressed"}',
  'name == "owners/" + item["raw"]["sha256"] + ".bin.gz"','A.same(item["compressed"], by_name[name])',
  'len(report["records"]) == 111 and len(report["cases"]) == 37',
  '"transport/requests.frames.bin"','"transport/responses.frames.bin"','"transport/frames.jsonl"']);
 has("reference","reference original output files",[
  'actual_power_calls=0','report["actual_power_calls"] += 1',
  'stem = "observations/%03d-%s" % (number, form)',
  'A.put(output / (stem + "-before.json"), A.encode(before))',
  'A.put(output / (stem + "-actual.json"), A.encode(observed))',
  'report["case_files"].append(dict(path=relative, **A.identity(saved_raw)))',
  'report["artifacts"] = S.artifacts(A, custody, output)']);
 has("support","original route and artifact helpers",[
  'def routes(case):','case_id=case["id"]','for form in ("method", "function", "operator")',
  'def artifacts(A, custody, output, exclude=("REPORT.json",)):',
  'result.append(dict(path=name, **A.identity(raw)))']);
 has("functional","original whole collector report",[
  'schema="heptatorch.i64-tensor-power.portable-functional.v1"',
  'status="PASS_PORTABLE_EXACT31A_POWER37_NATIVE_COMPARISON"',
  'report["artifacts"] = S.artifacts(A, custody, output)','calls_each=111',
  '"all original actual collector outputs retained without omissions"']);
 has("consumer","fixed member admission",[
  'existing == 403 and len(missing) == 12','len(store.wanted) == 406',
  'self.files[name].file_size == expected["bytes"]',
  'same(self.wanted[name]["identity"], expected)','same(got, expected) and count == item.file_size',
  'crc & 0xffffffff == item.CRC','same(current["physical"], row["recovered_physical"])']);
 has("consumer","three report tree expansions",[
  'native_pins = store.original_tree(native_prefix, native["artifacts"], "native")',
  'reference_pins = store.original_tree(reference_prefix, reference["artifacts"], "reference")',
  'store.original_tree(collector_prefix, functional["artifacts"], "functional")',
  'actual == sorted(["REPORT.json"] + names)',
  'set(pin) == {"path", "blob_sha", "bytes", "sha256"}',
  'names == sorted(set(names)) and "REPORT.json" not in by_name',
  'self.add(prefix + "/" + name, pin, label + ".artifacts")',
  'len(native["records"]) == 111 and len(native["cases"]) == 37',
  'reference["actual_power_calls"] == 111']);
 has("consumer","all37 whole case pairing",[
  'native["cases"][index]["path"] == name and reference["case_files"][index]["path"] == name',
  'same(native["cases"][index], native_pins[name])',
  'same(reference["case_files"][index], reference_pins[name])',
  'same(ncase["input"], case) and same(rcase["input"], case)',
  'same(rcase, reference["cases"][index])','ncase["record_first"] == index * 3',
  'ncase["record_end"] == (index + 1) * 3','[row["form"] for row in rcase["results"]] == forms']);
 has("consumer","all111 original record pairings",[
  'same(record["expected_reference"], expected)','record["route"]["case_id"] == case["id"]',
  'record["route"]["method"] == form','record["route"]["opcode"] == 150 and record["route"]["action"] == 8',
  'stem = "observations/%03d-%s" % (index, form)',
  'before_name, actual_name = stem + "-before.json", stem + "-actual.json"',
  'before_name in reference_pins and actual_name in reference_pins',
  'same(actual, expected) and same(before["input"], case)',
  'same(before["left"], rcase["left"])','same(before["right"], rcase["right"])',
  'same(before["input_versions"], [rcase["left_version"], rcase["right_version"]])',
  'reference_observation_files == 222']);
 has("consumer","original cross-report pin and physical path",[
  'same(pin3(report[field]), store.wanted[roles[role]]["identity"])',
  'report[field]["path"] == historical_path(roles[role])',
  'same(native["client14"], functional_input["client14"])',
  'same(report["source_runtime"], functional_input["source_runtime"])']);
 has("consumer","full Owner inventory",[
  'for item in native["owners"]:',
  'set(item) == {"label", "pointer", "length", "live", "raw", "compressed"}',
  '0 < int(item["pointer"]) < 1 << 64',
  'item["length"] == pin3(item["raw"])["bytes"]',
  'name == "owners/" + item["raw"]["sha256"] + ".bin.gz"',
  'name in native_pins and same(compressed, native_pins[name])',
  'same(owners[name]["raw_identity"], pin3(item["raw"]))',
  'set(owners) == {name for name in native_pins if name.startswith("owners/")}']);
 has("consumer","Owner gzip exact complete bytes",[
  'zipped = store.raw(native_prefix + "/" + name)','decoder = zlib.decompressobj(31)',
  'decoder.decompress(zipped, LIMITS["owner_raw_member_bytes"] + 1)',
  'decoder.eof and decoder.unused_data == b"" and decoder.unconsumed_tail == b""',
  'len(raw) <= LIMITS["owner_raw_member_bytes"]','same(identity(raw), pin3(item["raw"]))',
  'compressed_identity=pin3(compressed)','raw_identity=identity(raw)',
  'entire_gzip_and_original_bytes_verified=True','original_raw_bytes_retained=True',
  'same(owners[name]["compressed_identity"], prior["compressed_identity"])',
  'same(owners[name]["raw_identity"], prior["original_identity"])','memory_semantics_replayed=False']);
 need(S.original_native_transport_payloads.length===3&&S.original_native_transport_payloads.every(x=>x.identity.blob_sha===null),"original transport Git identity not invented");
 has("consumer","frame originals receive full report pin",[
  'known["expected_zip_member"]','member in store.wanted',
  'store.wanted[member]["identity"]["bytes"] == known["identity"]["bytes"]',
  'store.wanted[member]["identity"]["sha256"] == known["identity"]["sha256"]']);
 has("consumer","original bytes publication interface",[
  'published = publisher.logical(name, store.raw(name), "original-ZIP-member")',
  'same(published["original_identity"], row["original_identity"])',
  'published = publisher.logical(name, raw, "original-Owner-raw-from-fixed-gzip", force_base64=True)',
  'original_bytes_not_reserialized=True','original_identity=original',
  'encoding=encoding, encoded_identity=encoded_identity',
  'force_base64 or b"\\0" in raw or raw.startswith(b"\\x7fELF")',
  '(".bin", ".gz", ".zip", ".whl", ".o", ".elf", ".so")',
  'base64.b64encode(raw), "base64"',
  'while end > start and encoded[end] & 0xc0 == 0x80:',
  'sum(row["encoded_bytes"] for row in rows) == len(encoded)',
  'same(identity(restored), expected) and restored == raw',
  'path_is_manifest_locator_not_created_tree=True']);
 const restore=section(P,"def restore_original_rosters(","\n\nclass BlobPublisher:");
 need(!/\b(?:exec|eval)\s*\(/.test(restore)&&!restore.includes("read_native(")&&!restore.includes("Memory(")&&!restore.includes("import torch"),"report restore does not execute original numerical or memory readers");
 const recover=section(P,"def run_recovery(","\ndef main(");
 need(recover.indexOf("restore_original_rosters(")<recover.indexOf("store.verify_every_crc()")&&recover.indexOf("store.verify_every_crc()")<recover.indexOf("publish_originals("),"all full report expansion and complete ZIP CRC precede publication");
 has("consumer","complete retention failure boundaries",[
  'already_published_complete_logical_files=','already_published_verified_physical_parts=',
  'no_failed_or_partial_original_is_marked_complete=True','exception_message_and_locals_omitted=True',
  'original_SOURCE_executed=False','original_Torch_executed=False','original_HIA_executed=False',
  'original_tests_rerun=False','new_test_cases=0','Owner_memory_semantics_replayed=False',
  'native_numeric_qualification=False','full_PyTorch_qualification=False']);


 const L=R.transport_limits;
 need(L.selected_member_bytes===33554432&&L.selected_total_bytes===268435456&&L.owner_raw_member_bytes===33554432&&L.owner_raw_total_bytes===268435456&&L.published_unique_bytes===268435456,"fixed original recovery byte caps");
 need(L.part_bytes===400000&&L.max_selected_files===4096&&L.max_git_blobs===4096&&L.receipt_bytes===65536&&L.console_bytes===2097152,"fixed publication and receipt bounds");
 has("consumer","bounded complete original restoration",[
  'expected["bytes"] <= LIMITS["selected_member_bytes"]','self.selected_bytes <= LIMITS["selected_total_bytes"]',
  'raw_total <= LIMITS["owner_raw_total_bytes"]',
  'store.selected_bytes + raw_total <= LIMITS["selected_total_bytes"]',
  'len(raw) <= LIMITS["part_bytes"]',
  'self.unique_bytes + len(raw) <= LIMITS["published_unique_bytes"]',
  'same(got, pin3(expected))','same(current["physical"], row["recovered_physical"])']);
 const job=W.jobs["recover-power-artifact"];
 need(Object.keys(W.jobs).length===1&&job["timeout-minutes"]===135,"prepared one job identity");
 need(equal(job.steps.map(s=>s["timeout-minutes"]),[5,127,1]),"prepared5/127/1 limits");
 const checkout=job.steps[0].with["sparse-checkout"].split("\n").map(x=>x.slice(1)).sort();
 need(equal(checkout,[FIXED.roles.consumer.path,FIXED.roles.request.path,...Object.values(R.sources).map(p=>p.path)].sort()),"exact five original authorities and consumer files");
 need(job.steps[1].run.includes('--request-sha256 "'+FIXED.roles.request.sha256+'"')&&job.steps[1].run.includes('>"$driver/consumer.stdout" 2>"$driver/consumer.stderr"'),"request exact SHA and original consumer stdout stderr retained");
 need(job.steps[2].if==="$"+"{{ always() }}"&&job.steps[2].run.includes('exits.get("preflight") == 0 and exits.get("consumer") == 0'),"receipt success still requires original process exit");
 const sections=[
  ["original_tree",section(P,"    def original_tree(","    def verify_every_crc(")],
  ["selection",section(P,"def seed_selection(","def restore_original_rosters(")],
  ["report_roster_and_Owner",restore],
  ["publication",section(P,"def publish_originals(","def run_recovery(")]
 ].map(([name,raw])=>({name,complete_source_span:H.identity(raw)}));
 return {
  schema:"heptatorch.power-artifact-recovery.peer-source33.roster-interface.v1",
  status:"PASS_LIMITED_INDEPENDENT_STATIC_REPORT_INTERFACE_REVIEW",complete:true,
  inputs,whole_inputs:inputs.length,whole_input_bytes:inputs.reduce((n,x)=>n+x.pin.bytes,0),
  check_count:checks.length,checks,complete_source_sections:sections,
  independent_scope:"New recover_evidence.py report-roster/whole-byte interfaces and fixed request. Prepared YAML exact5-file/CLI shape checked. Network/ZIP security and Git write endpoint audit is separately assigned to native_activation; no claim to replace that peer.",
  reviewer_relationship:"Reviewer authored earlier portable Power functional/controller identity binding and later Batch-cache/Q work. native_held_review authored this new recovery consumer/request/YAML. Independence is limited to the new recovery interfaces; no independent claim about original numerical code.",
  reviewed_contracts:[
   {name:"Fixed authorities",result:"Actual new artifact17857324446, final fc29 selection, original FI4d797 and unchanged cases959cb."},
   {name:"Captured selection",result:"415 exact roles,403 existing plus3 outer files;12 MISSING remain unconstructed. Twelve member roots derived from original fixed upload YAML."},
   {name:"Complete original report trees",result:"All native/reference/functional artifacts are read from original pinned reports, each entry has all3ID, and each exact subtree must equal REPORT.json plus the full original list."},
   {name:"111 calls",result:"37 ordered case files on both sides,3 original forms,111 exact original native/reference records and222 reference before/actual originals. Only recorded-copy relationships are checked, no operations are rerun."},
   {name:"Owner",result:"Every original Owner descriptor and complete compressed member is admitted from the native report; bounded single-member gzip must finish without suffix, then original raw3ID is checked and retained separately."},
   {name:"Transport",result:"Three frame files whose captured Git IDs are absent obtain full identities from the pinned original artifact roster; binary/base64 and UTF8 split preserve entire original bytes."},
   {name:"Scope",result:"Original reports, including their historical qualification claims, remain intact. Recovery and this peer grant no numerical or whole-PyTorch qualification."}
  ],
  original_selection:{roles:415,whole_utf8:71,index_only:332,missing:12,selected_existing:403,additional_outer_files:3,seed_original_bytes:seedBytes,visible_Owner_files:168,visible_Owner_raw_bytes:73395840,visible_recipes:28,visible_calls:84,known_seed_plus_visible_Owner_bytes:seedBytes+73395840,not_full37_111_evidence:true},
  intended_complete_original_population:{recipes:37,forms:FI.forms,native_call_records:111,reference_calls:111,before_actual_files:222,new_cases:0},
  configured_limits:L,prepared_step_minutes:[5,127,1],prepared_job_minutes:135,
  pending:["Actual fixed ZIP acquisition and full report-driven restore","Actual complete Owner bytes and independent semantic/evidence replay after recovery","Actual memory/disk/time/publication-cap fit; no limits relaxed","No qualification transferred to main64/4397 or full PyTorch"],
  no_execution:{CPython:true,Torch:true,HIA:true,numerical_or_memory_test:true,old_CLOSED_entry:true,artifact_download:true,Actions_or_logs_read:true,Git_ref_write:true},
  definite_interface_blockers:[],native_numeric_qualification:false,full_PyTorch_qualification:false
 };
}

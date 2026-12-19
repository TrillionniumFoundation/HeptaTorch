function reviewMain3722SourceControllerInterfaces(input, U) {
"use strict";
const rows = [];
function canonical(x) {
  if (Array.isArray(x)) return "["+x.map(canonical).join(",")+"]";
  if (x && typeof x === "object") return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";
  return JSON.stringify(x);
}
function check(label, value, evidence) {
  const row = {ordinal:rows.length,label,pass:value===true,evidence};
  rows.push(row); if (!row.pass) throw new Error(JSON.stringify(row));
}
function same(a,b) { return canonical(a)===canonical(b); }
function positions(raw, needle) {
  if (!needle) throw new Error("empty edit needle");
  const out=[]; for(let i=0;(i=raw.indexOf(needle,i))!==-1;i+=needle.length) out.push(i);
  return out;
}
function body(raw, name) {
  const start=raw.indexOf("def "+name+"(");
  if(start<0 || (start>0 && raw[start-1]!=="\n")) throw new Error("missing whole Python definition "+name);
  const rest=raw.slice(start), match=/\n(?:def |class |if __name__)/.exec(rest);
  return match ? rest.slice(0,match.index+1) : rest;
}
function has(label, raw, snippets) {
  check(label,snippets.every(s=>raw.includes(s)),{required_complete_source_fragments:snippets});
}
const pins = {
  controller:{bytes:152137,sha256:"1197a7fa896138ec9b64776a8c8c1627e2c172ea6ea6446ef61784d17232e679"},
  compose:{bytes:18891,sha256:"d20438706bb37009a68029db2be35f449e0222067974340c52a4f7a58c3f9e1d"},
  source:{bytes:21025,sha256:"c4fcd8a215f84e7a7c51bc1ffe74b45d38d91d5484dba158c22b62b1bd2e29dc"},
  lock:{bytes:137527,sha256:"314470f8cb3d5a076695deb60215c5e1fcbd38f38aab747a9f03db845b14044a"},
  original_cold:{bytes:47620,sha256:"17456ce937635a5fe69ab15e16153a3108ba4ed94ee6aea451f0b39e6f609810"},
  original_supervisor:{bytes:9586,sha256:"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},
  original_source:{bytes:15285,sha256:"b02bee95e11c6623027a2b8527d795c1cedfac7ba3513beafe071616b74a3778"}
};
for(const [key,pin] of Object.entries(pins)) {
  check("complete fixed source "+key,same(U.identity(input[key+"_raw"]),pin),{actual:U.identity(input[key+"_raw"]),expected:pin});
}
const p=JSON.parse(input.controller_raw), c=p.complete_current_files, o=p.complete_original_files;
const s=input.source_raw, m=input.compose_raw, lock=JSON.parse(input.lock_raw);
check("exact seven controller filenames",same(Object.keys(c).sort(),["archive.py","cold.py","common.py","native-build-edits.json","native_build.py","run.py","stage.py"].sort()),Object.keys(c));
const transformations=[];
for(const [file,ledger] of Object.entries(p.complete_derivations)) {
  let current=o[file];
  check(file+" complete original",same(U.identity(current),ledger.original),ledger.original);
  for(const [ordinal,row] of ledger.edits.entries()) {
    const found=positions(current,row.before);
    check(file+" edit "+ordinal+" full original and exact coordinates",
      same(U.identity(current),row.original)&&same(found,row.positions)&&found.length===row.occurrences,
      {label:row.label,original:U.identity(current),positions:found,occurrences:found.length});
    current=current.split(row.before).join(row.after);
    check(file+" edit "+ordinal+" complete result",same(U.identity(current),row.derived),{derived:U.identity(current)});
  }
  check(file+" complete frozen result",current===c[file]&&same(U.identity(current),ledger.derived),ledger.derived);
  let global=current, coordinate=current;
  for(const [index,row] of [...ledger.edits].reverse().entries()) {
    const starts=row.positions.map((at,i)=>at+i*(row.after.length-row.before.length));
    check(file+" inverse "+index+" both whole contexts",
      same(U.identity(global),row.derived)&&same(U.identity(coordinate),row.derived)
      && positions(global,row.after).length===row.occurrences
      && starts.every(at=>coordinate.slice(at,at+row.after.length)===row.after),
      {after_positions:starts,derived:row.derived});
    global=global.split(row.after).join(row.before);
    for(let i=starts.length-1;i>=0;i--) coordinate=coordinate.slice(0,starts[i])+row.before+coordinate.slice(starts[i]+row.after.length);
    check(file+" inverse "+index+" whole parents",same(U.identity(global),row.original)&&global===coordinate,{original:U.identity(global)});
  }
  check(file+" both complete inverses",global===o[file]&&coordinate===o[file],{original:U.identity(o[file]),current:U.identity(c[file])});
  transformations.push({file,edits:ledger.edits.length,original:U.identity(o[file]),current:U.identity(c[file]),complete_global_inverse:true,complete_coordinate_inverse:true});
}
const currentLedger=JSON.parse(c["native-build-edits.json"]);
const oldLedger=JSON.parse(o["native-build-edits.json"]);
check("only old fifth retained Owner edit omitted",oldLedger.edits.length===5&&currentLedger.edits.length===4&&same(oldLedger.edits.slice(0,4),currentLedger.edits)&&same(oldLedger.edits[4],p.removed_Owner_support_pin_edit),{old:U.identity(o["native-build-edits.json"]),current:U.identity(c["native-build-edits.json"]),removed:p.removed_Owner_support_pin_edit});
check("actual four original argument observations retained",same(currentLedger,p.ordinary_native_recording_ledger)&&same(oldLedger,p.original_native_recording_ledger)&&same(currentLedger.current,p.recorded_builder)&&same(currentLedger.original,oldLedger.original),{recorded:currentLedger.current,original:currentLedger.original,labels:currentLedger.edits.map(x=>x.label)});
check("removed Owner edit old pin is exact ordinary Owner",p.removed_Owner_support_pin_edit.before.includes(lock.Owner.sha256)&&same(p.removed_Owner_support_pin_edit.before_source,currentLedger.current)&&lock.Owner.bytes===19708,{Owner:lock.Owner,old_source:p.removed_Owner_support_pin_edit.before_source});
for(const name of ["identity","unique","decode","canonical","state","read","relative","save","write_new","environment","apply_edits"]) {
 check("original common "+name+" body unchanged",body(c["common.py"],name)===body(o["common.py"],name),{body:U.identity(body(c["common.py"],name))});
}
check("source originals entire original body retained",body(s,"originals")===body(input.original_source_raw,"originals"),{body:U.identity(body(s,"originals"))});
const expectedCommon={bytes:6221,sha256:"926f7291dc25ab101ccda7003ccfa5ec9effcedcfa3f2e2363da9f1ba3a6a9b8"};
check("source compose and all controller imports bind one exact common",same(U.identity(c["common.py"]),expectedCommon)&&[s,m,...Object.entries(c).filter(([n])=>n.endsWith(".py")&&n!=="common.py").map(([,v])=>v)].every(raw=>raw.includes('if hashlib.sha256(_common_raw).hexdigest() != "'+expectedCommon.sha256+'":')),expectedCommon);
has("strict common entire target and finite counts",c["common.py"],['SOURCE = dict(bytes=11977298, sha256="ebefba25924a7b1e169ff2e83b5d22778a869b2ee9fe19751ce658691095a0be")','type(contract["units"]) is int and 3 <= contract["units"] <= 64','contract["cold_builds"] == 2','contract["expected_application_compiler_linker_children"] == 2 * (contract["units"] + 1)']);
has("all input maps and contract bound with original complete custody",c["common.py"],['((base, "base_inputs"), (HERE, "local_inputs"), (ROOT, "repository_inputs"))','inputs.read(relative(root, path), expected)','inputs.read(HERE / "contract.json")']);
has("complete original physical rereads",c["common.py"],['state(before) == state(after) == state(path.lstat())','need(self.raw[key] == raw and self.facts[key] == fact','need(current == original and fact == self.facts[path]']);
has("source stage exact API",c["stage.py"],['report = source.admit(output, base, contract)','report = cold.execute(output, base, contract, compiler, linker, report)','old, _ = source.originals(inputs, base, contract)','old.custody(output, root, report)']);
has("source API signature",s,['def admit(output, base, contract):','def bind(admission, base, contract):','def check_partition(directory, contract, proof, candidate):','return proof, binding']);
has("source exact three subprocesses and compose CLI",s,['("main-compose", [sys.executable, "-I", "-S", "-B", str(HERE / "compose.py"),','("affinity-partition", [sys.executable, "-I", "-S", "-B",','("affinity-independent", [sys.executable, "-I", "-S", "-B",','"--parent", str(output / "complete-main/aggregate.hepta")','"--base", str(base), "--output", str(output / "main-composition")']);
has("composer CLI same three required inputs",m,['parser.add_argument("--parent", type=Path, required=True)','parser.add_argument("--output", type=Path, required=True)','parser.add_argument("--base", type=Path, required=True)','result = compose(args.parent.absolute(), args.output.absolute(), args.base.absolute(), contract)']);
has("same source output path at writer and cold caller",s,['common.write_new(output / "complete-source/composed.hepta", raw)','admission / "complete-source/composed.hepta"']);
has("same complete source read by cold and native builder",c["cold.py"],['candidate = admission / "complete-source" / "composed.hepta"','proof, source_binding = SOURCE_MODULE.bind(admission, ROOT, contract)','partitions[side] = check_partition(source, contract, proof, candidate)']);
has("original process receipt and all output streams preserved",s,['receipt = supervisor.execute(argv, directory, contract["outer_phase_timeout_seconds"], cwd=base)','old.check_receipt(receipt, directory)','receipt["argv"] == argv and receipt["timeout_seconds"] == 1800']);
has("actual original supervisor signature and no shell",input.original_supervisor_raw,['def execute(command, directory, timeout_seconds, *, cwd, mirror_stderr=True):','subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,','start_new_session=True','env={\'PATH\': os.defpath, \'LANG\': \'C.UTF-8\', \'LC_ALL\': \'C.UTF-8\'}','receipt[\'exit_code\'] = child.returncode','receipt[name + \'_EOF\'] = True']);
has("old receipt exact success tree and complete streams",body(input.original_cold_raw,"check_receipt"),['persisted == receipt','receipt["exit_code"] == 0','receipt["stdout_EOF"] is True','receipt["stderr_EOF"] is True','receipt["forced_cleanup"] is False','receipt["running_descendants_after_cleanup"] == []','receipt["cleanup_errors"] == []','"execution_error" not in receipt','receipt["stderr_bytes"] == 0']);
has("cold executes original check_native and check_receipt",c["cold.py"],['check_receipt, check_partition, check_native = old.check_receipt, SOURCE_MODULE.check_partition, old.check_native','reports[side], snapshots[side] = check_native(native, contract)','check_native(output / side / "native", contract)']);
has("old native original target and actual units remain contract bound",body(input.original_cold_raw,"check_native"),['report["functions"] == report["complete_core_bodies_matched"] == contract["functions"]','report["units_planned"] == len(report["units"]) == contract["units"]','report["source_sha256"] == contract["candidate"]["sha256"]','report["limits"] == contract["limits"] and report["link_exit"] == 0','report["stack"]["maximum_path_bytes"] <= contract["limits"]["stack_path_bytes"]']);
has("old native complete native output and both EOF remain exact",body(input.original_cold_raw,"check_native"),['row["stdout_EOF"] is True and row["stderr_EOF"] is True','and not row.get("timed_out", False)','identity(payload) == dict(bytes=row["input_bytes"], sha256=row["input_sha256"])','identity(stdout) == dict(bytes=row["stdout_bytes"], sha256=row["stdout_sha256"])','identity(stderr) == dict(bytes=row["stderr_bytes"], sha256=row["stderr_sha256"])','len(stderr) == 0','need(identity(raw) == expected, "all original native inputs remain byte-identical")']);
has("old native full body uses generic counts not 62",body(input.original_cold_raw,"check_native"),['[row["name"] for row in report["processes"]] == [row["name"] for row in units] + ["link"]','row["compiler_exit"] == 0 and row["compiler_stderr_bytes"] == 0','report["objects_reused"] is False','report["result_executable_executed"] is False']);
has("shared proof exact cold read and source write",s,['complete_partition=dict(current=dict(complete_original_source_check=source_fields))','wanted = proof["complete_partition"]["current"]["complete_original_source_check"]','need(checked == wanted']);
has("cold consumes unchanged full source proof",c["cold.py"],['proof["complete_partition"]["current"]["complete_original_source_check"].items()','need(check_partition(source, contract, proof, candidate) == partitions[side]','SOURCE_MODULE.bind(admission, ROOT, contract) == (proof, source_binding)']);
has("source exact original eight checker fields",s,['SOURCE_FIELDS = ("functions", "blocks", "instructions", "units_planned",','"complete_core_bodies_matched", "global_exports", "module_dependencies", "source_sha256")','checked_source, units, checked = builder.check_sources(manifest, directory, bind_file)','and {key: partition[key] for key in SOURCE_FIELDS} == checked','{key: independent[key] for key in SOURCE_FIELDS} == source_fields']);
has("strict future complete plan and original native bound",s,['plan["schema"] == "heptatorch.main-ordinary.complete-grouping-emission.v1"','plan["status"] == "PASS_COMPLETE_EMISSION_AND_STRICT_REPARSE_ONLY"','and identity(manifest_raw) == plan["manifest_identity"]','external_calls < contract["source_call_prediction"]["linker_original_relocation_limit"] == 32768','builder.LIMITS == contract["source_partition_limits"]']);
has("native build same future plan full manifest",c["native_build.py"],['manifest_raw = inputs.read(manifest_path, plan["manifest_identity"])','need(decode(manifest_raw) == plan["manifest"]','for row in plan["unit_roster"]:','inputs.read(common.relative(source_root, row["path"]), row["source"])']);
has("same partitioner six named arguments source and cold",s,['"--runtime", str(output / "complete-source/composed.hepta")','"--rng", str(common.relative(common.ROOT, contract["rng_path"]))','"--owners", str(common.relative(common.ROOT, contract["owners_path"]))','"--name", contract["partition_name"], "--prefix", contract["partition_prefix"]','"--output", str(output / "affinity")']);
has("same partitioner six named arguments cold",c["cold.py"],['"--runtime", str(candidate)','"--rng", str(common.relative(common.ROOT, contract["rng_path"]))','"--owners", str(common.relative(common.ROOT, contract["owners_path"]))','"--name", contract["partition_name"]','"--prefix", contract["partition_prefix"], "--output", str(source)']);
has("native builder exact five forwarded pairs and result return",c["native_build.py"],['need(len(forwarded) == 10 and forwarded[::2] ==','["--manifest", "--source-root", "--compiler", "--linker", "--output"]','result = implementation.main(forwarded)','inputs.finish()\n        return result','raise SystemExit(main())']);
has("native original limits support and unmodified actual process source",c["native_build.py"],['original_module.LIMITS == contract["limits"]','implementation.LIMITS == contract["limits"]','implementation.SUPPORT["owners"] == contract["Owner_source"]["sha256"]','implementation.SUPPORT["rng03"] == contract["repository_inputs"][contract["rng_path"]]["sha256"]','recorded = common.apply_edits(derived, ledger)','Owner_support_source_unchanged=True']);
has("native full implementation and ledger retained on failure",c["native_build.py"],['finally:','common.write_new(output / "complete-original-image16-builder.py", derived)','common.write_new(output / "complete-recorded-image16-builder.py", recorded)','save(output / "complete-native-argument-derivation.json", proof)']);
has("cold original unchanged native argv environment timeout",c["cold.py"],['row["argv"] == [str(tool)] and row["cwd"] == str(output)','row["environment"] == {"PATH": ""} and row["timeout_seconds"] == 120','row["tool_identity"] == expected and identity(read(tool)[0]) == expected']);
has("cold exact populations and unchanged original Owner",c["cold.py"],['len(report["processes"]) == contract["units"] + 1','contract["Owner_source"] == contract["original_Owner_source"]','total == contract["expected_application_compiler_linker_children"] == 2 * (contract["units"] + 1)','independently_produced_objects=2 * contract["units"]']);
has("both cold bytes physically independent and same native scalar proof fields",c["cold.py"],['for side in ("a", "b"):','"native_sha256", "native_bytes", "stack", "linker_image16_derivation")','need(a == b and (fa["stat"]["st_dev"], fa["stat"]["st_ino"])','!= (fb["stat"]["st_dev"], fb["stat"]["st_ino"])','need(read(admission / "result.json") == (admitted_raw, admitted_fact)']);
has("fixed source stage status producer and controller match",s,['status="PASS_MAIN_ORDINARY3722_AFFINITY_SOURCE_ADMISSION_ONLY"']);
has("fixed stage status checks and no inherited qualification",c["run.py"],['("admission/result.json", "PASS_MAIN_ORDINARY3722_AFFINITY_SOURCE_ADMISSION_ONLY")','("cold/result.json", "PASS_EXACT_MAIN_ORDINARY3722_AFFINITY_DOUBLE_COLD_BUILD_ONLY")','need(produced["status"] == EXPECTED[phase][1]','registry["earlier_failure_conclusions_changed"] = False']);
has("run only five builds and optional custody with full previous reports",c["run.py"],['NORMAL = ("source", "toolchain", "linker32", "linker16", "cold")','need(not any(row["phase"] == phase for row in registry["phases"])','prior["complete_producer_report"]','old.check_receipt(prior["process_receipt"], root / "processes" / required)']);
has("run and stage failures rethrow and persist original conclusions",c["run.py"],['except BaseException as error:','row.update(status="FAIL"','common.write_new(directory / "controller-failure.txt", traceback.format_exc().encode())','raise\n    finally:','save(registry_path, registry)']);
has("stage complete original failure report retained",c["stage.py"],['except BaseException as error:','execution_error=dict(type=type(error).__name__, message=str(error))','common.write_new(output / "failure.txt", traceback.format_exc().encode())','raise\n    finally:\n        save(output / "result.json", report)']);
has("run preserves three original timeouts",c["run.py"],['timeout == 1800','contract["original_toolchain_phase_timeout_seconds"] == 600','contract["native_tool_timeout_seconds"] == 120']);
check("parent index corrected complete published path",lock.parent_index.path==="reports/main3692_exact_recovery_v1/source-v1/stages/main3692/source-index.json",lock.parent_index);
check("all four exact fixed published parent-part paths",lock.parent_parts.every((r,i)=>r.path==="reports/main3692_exact_recovery_v1/source-v1/main3692/aggregate.part-"+i+".hepta"),lock.parent_parts.map(x=>({path:x.path,bytes:x.bytes,sha256:x.sha256})));
check("source identity and ordinary Owner not latest retained",lock.functions===3722&&lock.parent_functions===3692&&lock.Owner.bytes===19708&&Object.keys(lock.Owner_imports).length===19&&lock.latest_retained_layer_included===false,{source:lock.source,Owner:lock.Owner,owner_imports:Object.keys(lock.Owner_imports)});
const verify=body(m,"verify_report_parts"), writer=body(m,"save_report_with_parts"), reader=body(c["archive.py"],"main_composition_report_members");
for(const literal of ['"heptatorch.complete-report-ordered-parts.v1"','"source-admission.json"','"utf-8"','"concatenate complete part bytes in ordinal order without separators"','900000']) {
 check("producer validator and archive agree literal "+literal,[verify,writer,reader].every(x=>x.includes(literal)),{literal});
}
for(const literal of ['"source-admission.parts/index.json"','"source-admission.parts/part-"','str(ordinal).zfill(3) + ".txt"','type(row["ordinal"]) is int','type(row["offset"]) is int','type(row["bytes"]) is int','0 < row["bytes"] <= 900000','raw.decode("utf-8")']) {
 check("producer verifier and archive agree part field "+literal,verify.includes(literal)&&reader.includes(literal),{literal});
}
has("sidecar writer full original and UTF8 safe exact splitting",writer,['save(output / "source-admission.json", report)','original, original_fact = read(output / "source-admission.json")','while end < len(original) and (original[end] & 192) == 128:','end -= 1','need(end > offset','raw = original[offset:end]','common.write_new(common.relative(output, path), raw)','verify_report_parts(check, output, original)','read(output / "source-admission.json") == (original, original_fact)']);
has("archive resolves exact producer directory and whole first",reader,['directory = root / "admission/main-composition"','index_path = directory / "source-admission.parts/index.json"','if not index_path.exists():\n        return []','whole = read(directory / "source-admission.json")[0]','index["whole"] == identity(whole)','offset == len(whole) and b"".join(pieces) == whole']);
has("source binds whole report with all fields plus parts",s,['composition_raw = inputs.read(admission / "main-composition/source-admission.json")','report_parts = composer.verify_report_parts(inputs, admission / "main-composition", composition_raw)','composition["complete_original_body_checks"] == body_checks','complete_result_path="main-composition/source-admission.json"','complete_result_parts_index_path="main-composition/source-admission.parts/index.json"','complete_result_parts=report_parts, all_complete_report_fields_verified=True']);
has("whole source original report still complete",m,['complete_source_stages=stage_facts, complete_original_body_checks=body_checks','complete_inputs=inputs.finish()','save_report_with_parts(output, report)']);
has("archive keeps both old hard inline limits and exact new member list",c["archive.py"],['need(len(raw) <= 1048576','need(total <= 4194304','names.extend(main_composition_report_members(root))','("affinity/manifest.json", "affinity/partition.json")','"admission/processes/main-compose/"','compressed = zlib.compress(raw, 9)','zlib.decompress(compressed) == raw']);
has("archive original whole evidence TAR and physical readback",c["archive.py"],['names = files_below(root)','for name in names:','member = tarfile.TarInfo("evidence/" + name)','member.mode = fact["mode"]','need(files_below(root) == names','[m.name for m in members] == ["evidence/" + r["path"] for r in roster]','raw == original and identity(raw) == row["identity"]','fact["stat"] == row["physical"]','save(output / "complete-archive.json", result)\n    if inline_preparation_error is not None:\n        raise inline_preparation_error\n    emit(root)']);
check("archive original complete files enumeration unchanged",body(c["archive.py"],"files_below")===body(o["archive.py"],"files_below"),{body:U.identity(body(c["archive.py"],"files_below"))});
check("no current source promotes native/Torch/retained qualification",p.Python_executed===false&&p.native_executed===false&&p.Torch_executed===false&&p.actual_legal_plan_pending===true&&p.qualification==="HOLD", {Python_executed:p.Python_executed,native_executed:p.native_executed,Torch_executed:p.Torch_executed,actual_legal_plan_pending:p.actual_legal_plan_pending,qualification:p.qualification});
return {
 schema:"heptatorch.main_ordinary3722.source-controller-interface-peer.v1",
 status:"PASS_COMPLETE_SOURCE_INTERFACES_ONLY_FINAL_PARTITION_PENDING",
 sources:Object.fromEntries(Object.keys(pins).map(k=>[k,U.identity(input[k+"_raw"])])),
 complete_controller_file_identities:Object.fromEntries(Object.entries(c).map(([k,v])=>[k,U.identity(v)])),
 checks:rows.length,complete_checks:rows,complete_controller_derivation_replays:transformations,
 whole_original_process_observations_unchanged:4,retained_Owner_pin_edit_not_included:true,
 exact_source_interfaces:["originals","check_partition","bind","admit"],
 exact_source_phases:["main-compose","affinity-partition","affinity-independent"],
 source_report:{whole:"admission/main-composition/source-admission.json",index:"admission/main-composition/source-admission.parts/index.json",part_prefix:"admission/main-composition/source-admission.parts/part-",maximum_part_bytes:900000,whole_preserved_in_original_archive:true},
 inline_limits:{maximum_raw_member_bytes:1048576,maximum_complete_encoded_characters:4194304,actual_encoded_total:null,actual_archive_success:null},
 no_confirmed_source_interface_blocker:true,
 pending:["actual legal <=64-unit frozen partition and exact plan schema","final contract and source/plan pins","actual original Python block/call/SSA and check_sources","actual native compiler/linker and archive bounded size"],
 Python_executed:false,whole_HIA_loaded:false,HIA_VM_executed:false,partitioner_executed:false,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"
};
}
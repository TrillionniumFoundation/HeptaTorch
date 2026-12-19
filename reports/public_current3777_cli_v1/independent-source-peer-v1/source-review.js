function reviewPublicCurrent3777CLI(I,U){
"use strict";const checks=[];const N="tools/current_runtime/main3777_streamed_linker_native_v1/";
function canon(x){if(Array.isArray(x))return x.map(canon);if(x&&typeof x==="object"){const r={};for(const k of Object.keys(x).sort())r[k]=canon(x[k]);return r;}return x;}
const eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
function ck(ok,name,details){if(!ok)throw Error("SOURCE_REVIEW_FAIL: "+name);checks.push({name,passed:true,...(details===undefined?{}:{details})});}
function has(raw,text,name){const at=raw.indexOf(text);ck(at>=0,name,{character_offset:at,complete_snippet:text});}
function seq(raw,parts,name){let at=-1;for(const p of parts){const k=raw.indexOf(p,at+1);ck(k>at,name+" / "+p,{character_offset:k});at=k;}}
function fn(raw,name){const m=new RegExp("^def "+name+"\\(","m").exec(raw);ck(!!m,"whole function exists "+name);const tail=raw.slice(m.index+1),end=/\n(?:def |class |@dataclass|if __name__)/.exec(tail);return raw.slice(m.index,end?m.index+1+end.index:raw.length);}
const qs=s=>[...s.matchAll(/["']([^"']+)["']/g)].map(m=>m[1]);
function tup(raw,name){const m=new RegExp("\\b"+name+"\\s*=\\s*\\(([\\s\\S]*?)\\)").exec(raw);ck(!!m,"literal tuple "+name);return qs(m[1]);}
ck(I.schema==="heptatorch.public-current3777.cli-peer.input.v1","fixed input schema");
ck(I.fixed_original_publication==="a0b7ae64fce40fba737d2f3e75ad9ee39aef4c82","fixed original publication");
for(const[k,v]of Object.entries(I.subject))ck(eq(U.identity(v.complete_source),v.identity),"whole subject input "+k,v.identity);
const raw=I.subject.current.complete_source,old=I.subject.original_draft.complete_source;
ck(eq(U.identity(raw),{bytes:17317,sha256:"b8a2f4b26196904b9b03590ccf41f0525c24858f2730d8a64e6bf58c1e8bd543"}),"final current.py fixed");
const e=I.subject_single_edit;
ck(old.slice(e.at,e.at+e.before.length)===e.before&&old.slice(0,e.at)+e.after+old.slice(e.at+e.before.length)===raw,"complete postread guard edit forward");
ck(raw.slice(e.at,e.at+e.after.length)===e.after&&raw.slice(0,e.at)+e.before+raw.slice(e.at+e.after.length)===old,"whole original draft coordinate inverse");
ck(raw.split(e.after).length===2&&raw.replace(e.after,e.before)===old,"whole original draft global inverse");
const C=JSON.parse(I.subject.catalog.complete_source),P=C.profiles.main3777,O=I.complete_original_files;
ck(eq(JSON.parse(/CATALOG_IDENTITY = (\{[^\n]+\})/.exec(raw)[1]),I.subject.catalog.identity),"whole catalog pin");
ck(C.default_profile===null&&eq(Object.keys(C.profiles),["main3777"]),"explicit profile/no default");
ck(eq(Object.keys(O).sort(),Object.keys(P.fixed_controller_inputs).sort())&&Object.keys(O).length===15,"all fifteen original inputs");
for(const[path,row]of Object.entries(O)){ck(/^[a-f0-9]{40}$/.test(row.blob_sha),"immutable original locator "+path);ck(eq(U.identity(row.complete_source),row.identity)&&eq(row.identity,P.fixed_controller_inputs[path]),"whole original source equals catalog "+path,row.identity);}
const get=n=>O[N+n].complete_source,run=get("run.py"),cold=get("cold.py"),common=get("common.py"),stage=get("stage.py"),custody=get("custody.py"),source=get("source.py"),K=JSON.parse(get("contract.json"));
ck(P.controller===N+"run.py"&&P.contract===N+"contract.json","original controller paths");
ck(eq(P.source,K.candidate)&&P.source.sha256==="038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42","exact baseline3777 current source");
ck(eq(P.native,{bytes:13737984,sha256:"8492f4f85a287332f01fa81be95cf321a75894a6e1b0df86413668edde80e0cd"}),"exact admitted8492 native");
ck(P.functions===3777&&P.units===63&&K.functions===3777&&K.units===63&&K.cold_builds===2,"both full63 builds");
ck(K.native_execution_enabled===true,"original activated native controller");
ck(P.baseline_commit===K.baseline_commit&&P.upstream_commit===K.upstream_commit,"complete baseline/upstream refs");
ck(eq(P.limits,K.limits),"whole original limits table");
for(const[k,v]of Object.entries(K.limits))ck(P.limits[k]===v,"original native limit "+k,v);
ck(P.outer_phase_timeout_seconds===K.outer_phase_timeout_seconds&&P.outer_phase_timeout_seconds===1800,"original1800 outer budget");
ck(P.toolchain_phase_timeout_seconds===K.original_toolchain_phase_timeout_seconds&&P.toolchain_phase_timeout_seconds===600,"original600 toolchain budget");
ck(P.native_tool_timeout_seconds===K.native_tool_timeout_seconds&&P.native_tool_timeout_seconds===120,"original120 child budget");
ck(K.expected_application_compiler_linker_children===128&&K.current_fresh_linker_native_children===8,"original128+8 populations");
const phases=tup(raw,"PHASES"),normal=tup(run,"NORMAL");
ck(eq(phases,[...normal,"custody"])&&normal.length===7,"seven original phases plus custody");
const expected=[.../EXPECTED = \{([\s\S]*?)\n\}/.exec(run)[1].matchAll(/"([^"]+)": \("([^"]+)", "([^"]+)"\)/g)].map(m=>({name:m[1],path:m[2],status:m[3]}));
ck(eq(P.phases,expected)&&expected.length===8,"all original report paths and terminal statuses");
ck(eq(P.phases.map(r=>r.name),phases),"complete phase ordering");
const F={};for(const n of ["parser","make_plan","read_file","relative","check_inputs","check_unchanged","run_phases","exit_status","verify_completed","write_result","execute","main"])F[n]=fn(raw,n);

const rules=[
["parser","allow_abbrev=False","no abbreviated flags"],["parser",'choices=("main3777",)',"only main3777"],["make_plan",'args.profile in profiles',"explicit profile selection"],
["make_plan",'("baseline_root", "upstream_root", "output")',"all source/output inputs required"],
["check_inputs",'path.is_dir() and path.resolve(strict=True) == path',"existing canonical source roots"],
["check_inputs",'not plan.output.exists() and not plan.output.is_symlink()',"fresh output excludes existing symlink"],
["check_inputs",'plan.output.resolve(strict=False) == plan.output',"output canonical"],
["check_inputs",'plan.python.is_file() and os.access(plan.python, os.X_OK)',"chosen interpreter executable"],
["check_inputs",'for name, expected in plan.profile["fixed_controller_inputs"].items():',"all controller inputs read"],
["check_inputs",'snapshots[name] = physical',"complete before physical facts"],
["check_unchanged",'need(after == before',"whole after physical/source equal"],
["read_file",'stat.S_ISREG(before.st_mode) and path.resolve(strict=True) == path',"ordinary canonical file"],
["read_file",'state(os.fstat(stream.fileno())) == state(before)',"opened file physical binding"],
["read_file",'state(before) == state(after) == state(path.lstat())',"all physical observations unchanged"],
["read_file",'and len(raw) == before.st_size',"complete actual size"],
["read_file",'identity(raw) == expected',"complete expected SHA"],
["relative",'not path.is_absolute()',"no absolute member"],
["relative",'".." not in path.parts',"no parent traversal"],
["relative",'"." not in path.parts',"no dot path"],
["relative",'str(path) == name',"canonical relative spelling"],
["run_phases",'if not plan.output.is_dir():',"custody skipped only if no output"],
["run_phases",'"status": "NOT_ATTEMPTED"',"unattempted phases explicit"],
["run_phases",'code = 130',"interrupt exit130"],
["run_phases",'status="COULD_NOT_START", exit_status=code',"launch errors retained"],
["run_phases",'return primary, rows',"primary failure retained"],
["exit_status",'return returncode if returncode >= 0 else 128 - returncode',"128+signal convention"],
["execute",'"status": "FAIL_ORIGINAL_CURRENT_NATIVE_BUILD"',"default failure before verify"],
["execute",'status="FAIL_CURRENT_NATIVE_RESULT_READBACK"',"readback failure separate"],
["write_result",'with path.open("xb") as stream:',"no overwrite launcher report"],
["main",'return code',"exit code propagated"],
["verify_completed",'registry["schema"] == p["run_schema"] and registry["status"] == p["run_status"]',"whole original registry admission"],
["verify_completed",'[row["phase"] for row in rows] == list(PHASES)',"actual complete ordered phases"],
["verify_completed",'cold["original_build_reports"][side]',"both original build report identities"],
["verify_completed",'len(builds[side]["processes"]) == units + 1',"all64 childrecords perbuild"],
["verify_completed",'builds[side]["units_planned"] == units',"new directunits postcheck"],
["verify_completed",'builds[side]["complete_core_bodies_matched"] == p["functions"]',"new all3777 core postcheck"],
["verify_completed",'builds[side]["limits"] == p["limits"]',"new entirelimits postcheck"],
["verify_completed",'builds[side]["native_bytes"] == p["native"]["bytes"]',"new knownnative size postcheck"],
["verify_completed",'builds[side]["native_sha256"] == p["native"]["sha256"]',"new knownnative SHA postcheck"],
["verify_completed",'len(names) == len(set(names)) == units',"distinct complete unitnames"],
["verify_completed",'re.fullmatch(r"[A-Za-z0-9_-]+", name)',"safe actual unit names"],
["verify_completed",'[row["path"] for row in products] == expected_names',"complete original product ordering"],
["verify_completed",'a == b and af["physical"][:2] != bf["physical"][:2]',"whole paired bytes and distinct actual inodes"],
["verify_completed",'identity(a) == p["native"] and a.startswith(b"\\x7fELF")',"whole fixed ELF identity"],
["verify_completed",'af["physical"][2] & 0o111 and bf["physical"][2] & 0o111',"both physical image executable bits"]];
for(const[n,s,label]of rules)has(F[n],s,label);
for(const flag of ["--profile","--baseline-root","--upstream-root","--output","--repo-root","--python","--dry-run"])has(F.parser,flag,"public flag "+flag);
has(raw,'return [str(self.python), "-I", "-S", "-B",',"original isolated child invocation");
has(raw,'str(relative(self.repository, self.profile["controller"]))',"whole fixed run.py invoked");
has(raw,'"--phase", phase, "--root", str(self.output),\n                "--base", str(self.baseline), "--upstream", str(self.upstream)]',"original command parameter mapping");
for(const flag of ["--phase","--root","--base","--upstream"])has(run,'parser.add_argument("'+flag+'"',"original parser accepts "+flag);
has(common,'sys.version_info[:2] == (3, 12)',"original child CPython version retained");
ck(eq(tup(raw,"STAT_FIELDS"),tup(common,"STAT_FIELDS")),"original full seven physical fields");
seq(F.main,["values = catalog()","if args.list_profiles:","plan = make_plan(args","if args.dry_run:","snapshots = check_inputs(plan)","code, result = execute(plan, snapshots)"],"list/dry-run before build execution");
has(F.main,'need(not any(value is not None and value is not False for value in flags)',"list rejects build flags");
for(const claim of ['"status": "PLAN_ONLY"','"input_bytes_verified": False','"builder_executed": False'])has(raw,claim,"dry-run boundary "+claim);
for(const s of ['contract["native_execution_enabled"] is True','contract["candidate"] == plan.profile["source"]','contract["cold_builds"] == 2','contract["expected_application_compiler_linker_children"] == 128','contract["limits"] == plan.profile["limits"]','contract["outer_phase_timeout_seconds"] == 1800','contract["original_toolchain_phase_timeout_seconds"] == 600','contract["native_tool_timeout_seconds"] == 120'])has(F.check_inputs,s,"fixed contract before execution "+s);
seq(F.run_phases,['for phase in PHASES:','if phase == "custody":','elif primary:','argv = plan.command(phase)','completed = runner(argv, cwd=plan.baseline, stdin=subprocess.DEVNULL, check=False)','except KeyboardInterrupt:','except OSError as error:','rows.append(row)','if code and not primary:','primary = code'],"controlled failure and always-custody flow");
seq(F.execute,['code, rows = run_phases(plan, runner)','check_unchanged(plan, snapshots)','if code == 0:','result.update(verifier(plan))','except (OSError, ValueError, KeyError, TypeError) as error:','if code == 0:','code = 1','result["exit_status"] = code','write_result(plan.output / "public-cli.json", result)','return code, result'],"aftercheck/verification/firstfailure/save flow");
has(F.main,'except OSError as error:\n        print("could not preserve public launcher result: " + str(error), file=sys.stderr)\n        return 1',"failed report write exitsnonzero");
has(run,'schema="'+P.run_schema+'"',"original real run schema");
has(run,'registry["status"] = ("'+P.run_status+'"',"original real terminalstatus");
for(const s of ['registry["source"] == p["source"]','registry["failed_phases"] == []','registry["runtime_qualified"] is False','registry["full_pytorch_rewrite_complete"] is False','registry["application_executed"] is False','registry["Torch_executed"] is False','row["status"] == "PASS"','row["report_path"] == expected["path"]','row["producer_status"] == expected["status"]','row["all_fixed_inputs_unchanged"] is True','row["complete_producer_report"]'])has(F.verify_completed,s,"complete registry/phase predicate "+s);
has(run,'row.update(status="PASS", complete_producer_report=identity(report_raw),',"original producer full report pin");
has(run,'producer_status=produced["status"], complete_fixed_inputs=inputs.finish(),',"original producer emits checkedfields");
has(run,'old.check_receipt(receipt, directory)',"original full supervisor acceptance retained");
for(const s of ['cold["native"] == p["native"]','cold["source"] == p["source"]','cold["functions"] == p["functions"]','cold["units_per_cold"] == units','cold["independently_produced_objects"] == 2 * units','cold["application_compiler_linker_children"] == 2 * (units + 1)','cold["separately_recorded_fresh_linker_children"] == 8','cold["original_global_source_prediction_accepted"] is False','cold["application_executed"] is False','cold["Torch_executed"] is False','cold["runtime_qualified"] is False'])has(F.verify_completed,s,"actual cold predicate "+s);
for(const s of ['source=contract["candidate"]','functions=3777, units_per_cold=63, independently_produced_objects=126','separately_recorded_fresh_linker_children=8','application_compiler_linker_children=total','original_global_source_prediction_accepted=False'])has(cold,s,"real original cold producer "+s);
has(source,'common.write_new(output / "complete-source/composed.hepta", raw)',"real source path produced");
has(F.verify_completed,'read_file(root / "admission/complete-source/composed.hepta", p["source"])',"whole source path read back");
has(cold,'original_build_reports={side: identity(read(output / side / "native/build.json")[0])',"both build pins produced");
const bf=/for field in \(([\s\S]*?)\):/.exec(cold),pf=/fields = \(([\s\S]*?)\)/.exec(F.verify_completed);
ck(!!bf&&!!pf&&eq(qs(bf[1]),qs(pf[1])),"all original deterministic buildfield names",qs(pf[1]));
has(F.verify_completed,'builds["a"][key] == builds["b"][key]',"all actual cold deterministic fields compare");
for(const body of[cold,F.verify_completed])has(body,'["heptatorch", "runtime.hepta", "manifest.json", "link.request.bin"]',"original/public four product prefix");
has(cold,'[row["name"] + suffix for row in left["units"] for suffix in (".hepta", ".o")]',"original complete product source/object suffixes");
has(F.verify_completed,'[name + suffix for name in names for suffix in (".hepta", ".o")]',"public identical perunit product suffixes");
ck(4+2*P.units===130,"all130 full paired products from63-unit roster");
has(F.verify_completed,'"fresh_runtime_children": 2 * (units + 1)',"actual checked128 child count");
has(F.verify_completed,'"fresh_linker_children": 8',"eight separate freshlinker children");
has(F.verify_completed,'"whole_cold_products_compared": len(products)',"reported productcount derived fromactual rows");
for(const s of ['"runtime_qualified": False','"application_executed": False','"Torch_executed": False','"full_pytorch_rewrite_complete": False','"canonical_default_changed": False'])has(F.verify_completed,s,"completed public qualification boundary "+s);
has(custody,'need(read(source) == (original, fact), "original build report never modified")',"custody preserves original build.json");
has(custody,'earlier_failure_conclusions_changed=False',"custody preserves priorfailures");
has(run,'for required in NORMAL[:NORMAL.index(phase)]:',"original complete phase dependencies retained");
has(run,'root.mkdir(parents=True, exist_ok=False)',"original fresh-output independently enforced");
has(run,'need(not any(row["phase"] == phase for row in registry["phases"]),',"original phase overwrite forbidden");
ck(!raw.includes("shell=True")&&!raw.includes("os.system("),"no shell/native implementation substitutions");

const tests=I.subject.tests.complete_source,W=JSON.parse(I.subject.workflow.complete_source),job=W.jobs.cli,steps=job.steps,gh="$"+"{{";
ck(W.permissions.contents==="read"&&Object.keys(W.permissions).length===1,"source test WF read-only permission");
ck(job["runs-on"]==="ubuntu-24.04"&&job["timeout-minutes"]===10,"source test fixed platform/boundedjob");
ck(steps.length===3,"source test checkout/test/always archive");
ck(steps[0].with.ref===gh+" github.sha }}"&&steps[0].with["persist-credentials"]===false,"source test samecommit no persisted credentials");
for(const path of ["tools/runtime_cli","tests/runtime_cli","tools/current_runtime/main3777_streamed_linker_native_v1",".github/workflows"])ck(steps[0].with["sparse-checkout"].split("\n").includes(path),"test checkout complete namespace "+path);
const shell=steps[1].run,pins=JSON.parse(shell.slice(shell.indexOf("pins = ")+7,shell.indexOf("\noutput=")));
ck(Object.keys(pins).length===20,"workflow twenty complete declared source pins");
for(const[path,pin]of Object.entries(P.fixed_controller_inputs))ck(eq(pins[path],pin),"workflow original pin "+path);
for(const[name,path]of Object.entries({current:"tools/runtime_cli/current.py",catalog:"tools/runtime_cli/current-profiles.json",tests:"tests/runtime_cli/test_current.py"}))ck(eq(pins[path],I.subject[name].identity),"workflow exact new source pin "+name);
has(shell,'ast.parse(raw,filename=name)',"actual WF parses all Python source");
has(shell,'compile(raw,name,"exec",dont_inherit=True,optimize=0)',"WF compile-only per source before tests");
has(shell,'argv=[sys.executable,"-I","-S","-B","tests/runtime_cli/test_current.py"]',"single isolated Python protocol test command");
has(shell,'timeout=120,check=False',"test process fixed120 timeout");
for(const name of ["stdout.bin","stderr.bin","source-before.json","source-after.json","result.json"])has(shell,name,"whole test evidence file "+name);
has(shell,'unchanged=after==before',"source afterwhole equality");
has(shell,'if code==0 and unchanged:',"WF PASS requires actual tests and fullinputunchanged");
has(shell,'"native_executed":False,"Torch_executed":False,"new_native_build_qualified":False',"WF scope excludes native qualification");
ck(steps[2].if==="always()"&&steps[2].with.path===gh+" runner.temp }}/hia-public-current-cli/","always archive same complete output directory");
ck(steps[2].with["include-hidden-files"]===true&&steps[2].with["if-no-files-found"]==="error","archive all produced files and refuse nofiles");
ck(steps[1].env.CLI_TEST_OUTPUT===gh+" runner.temp }}/hia-public-current-cli","step-scoped isolated output");
const testNames=[...tests.matchAll(/^    def (test_[A-Za-z0-9_]+)\(/gm)].map(m=>m[1]);
ck(testNames.length===15&&new Set(testNames).size===15,"fifteen actual protocol fixture test definitions");
for(const n of ["test_each_original_failure_stops_later_work_and_preserves_its_exit","test_custody_cannot_replace_primary_failure","test_failed_start_creates_no_output_and_signal_is_preserved","test_same_inode_cannot_serve_as_two_cold_products","test_missing_phase_and_changed_native_limits_are_refused","test_changed_source_and_image_are_refused"])ck(testNames.includes(n),"meaningful public boundary fixture "+n);
has(tests,'p["units"] = 1',"bounded synthetic one-unit readback fixture");
has(tests,'b"\\x7fELF bounded synthetic bytes; never executed\\n"',"fixture ELF explicitly synthetic neverexecuted");
has(tests,'M.verify_completed(plan)',"actual public reader function tested");
has(tests,'build["limits"] = dict(build["limits"], image_bytes=33554432)',"test changes both build limits while rebinding complete metadata");
has(tests,'cold["original_build_reports"][side] = put_json(',"both fullbuild pins updated in changedlimit fixture");
has(tests,'registry["phases"][6]["complete_producer_report"] = put_json(',"actual phasepin rebound so negative targets limitpredicate");
has(tests,'os.link(a, b)',"actual sameinode readback fixture");
has(tests,'M.execute(plan, {}, runner, reject_reader)',"failure fixture injects runner and rejects post-success verifier");
has(tests,'planned = subprocess.run(command + ["--profile", "main3777",',"real CLI dryrun invocation exists");
has(tests,'"--output", str(out), "--dry-run"]',"actual subprocess onlydryrun for build-shapedflags");
has(tests,'listed = subprocess.run(command + ["--list"]',"real list subprocess exists");
const functionPins={};for(const[n,b]of Object.entries(F))functionPins[n]=U.identity(b);
return {schema:"heptatorch.public-current3777.cli-peer.result.v1",status:"PASS_FINITE_SOURCE_INTERFACES",checks:checks.length,complete_checks:checks,source_publication:I.fixed_original_publication,subjects:Object.fromEntries(Object.entries(I.subject).map(([k,v])=>[k,v.identity])),complete_current_function_identities:functionPins,original_files:15,whole_original_bytes:Object.values(O).reduce((n,r)=>n+r.identity.bytes,0),populations:{normal_phases:7,custody_phases:1,cold_units_each:63,runtime_children:128,separate_linker_children:8,whole_cold_product_pairs:130},test_method_names:testNames,findings:[],limits:["Only complete fixed source/interface/control-flow reviewed. Python tests have not been run by this peer.","Original pinned controller continues to implement full child, ABI, stack, upstream, custody and source gates; public reader reopens all whole phase reports, both build reports and both copies of130 products.","Always-custody source scope covers ordinary child return and caught runner KeyboardInterrupt/OSError when output exists, not external process termination or arbitrary asynchronous faults.","Whole archive/HIA/native/application bodies were not reloaded. Main/default and all fifteen original files remain unchanged.","The two documentation files have fixed workflow pins but are outside this finite peer text-review input."],exploratory_reader_note:I.exploratory_reader_note,Python_executed:false,native_executed:false,Torch_executed:false,default_modified:false,refs_written:false};
}

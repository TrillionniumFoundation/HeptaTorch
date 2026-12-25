return async function review(IO,H) {
"use strict";
const C={"pins":[{"path":"continuation/pytorch_frozen_source_oracle_v1/probe_oracle.py","blob_sha":"ec9afe95beb8dcf780ba7d4a009d2b44ad335fd5","bytes":6968,"sha256":"ea3cb099c911eb185f18e4586eefedf00b82c74d9c6f650e11d0dd6112f904b2"},{"path":"continuation/actual_collector_terminal_recovery_v1/actual-canonical-CPU-import-failure-v1/root-observation.json","blob_sha":"5660bbcf02301010498a4af366f42fa7fd10f462","bytes":9240,"sha256":"2582aa9995f75675f03bd2f9b5b1b702bfb7a0d0572d873b310cb77def0578e3"},{"path":"continuation/pytorch_private_import_origin_oracle_v1/probe_oracle.py","blob_sha":"ba97397e078780006005dcb1ecfd90f7d44bac8d","bytes":12002,"sha256":"4134cc1c5595fbad6fdd393d6f00199587cc7cdd44c63f392da591b132917c28"},{"path":"continuation/pytorch_private_import_origin_oracle_v1/build_oracle.py","blob_sha":"d649840933d8334e7faee9e35b6328d4d2ea5978","bytes":72722,"sha256":"d578511f95d93903218a09298bc5d1b76b6658446a64666657658d107a29d24c"},{"path":"continuation/pytorch_private_import_origin_oracle_v1/workflow.py","blob_sha":"ccdfaf7f5107ff1a4d8de44106052bfbd70962da","bytes":14851,"sha256":"5359ca7e12234bafed0a2b5e2cb658342617e9efb4aa836728e33f957e28e182"},{"path":"continuation/pytorch_private_import_origin_oracle_v1/input.json","blob_sha":"411ce82094d1bba20a6b6cadcca00aa598fc5cc4","bytes":27713,"sha256":"541a59c5df349666d6ecda3604ced1c7b08c85dea5a746059af9f81dc77a834a"},{"path":".github/workflows/hia-pytorch-frozen-source-cpu-private-imports.yml","blob_sha":"3426c2e1e24481145d4a9393c987373620e2c9d1","bytes":10700,"sha256":"aa80d6e21ed392354c1bfe9e58fd173b4169fe96b373450ac8f7c67b6543453d"},{"path":"continuation/pytorch_private_import_origin_oracle_v1/upstream/torch/__init__.py","blob_sha":"c2b2908922116f997b7dfeb92f0fdd8e18bf1a6d","bytes":133486,"sha256":"7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db"},{"path":"continuation/pytorch_private_import_origin_oracle_v1/upstream/torch/_classes.py","blob_sha":"a811c7c30be612bf0a89e5c8a5473e9d54d02ba3","bytes":1786,"sha256":"0db3dc302e28fd085065ea2883ce33fa4af406b9fd1439f2a431f053e9a764b9"},{"path":"continuation/pytorch_private_import_origin_oracle_v1/upstream/torch/_ops.py","blob_sha":"481846f08673facc383ec003294d8cfc40c428c9","bytes":67363,"sha256":"55e4d9a86949d4960649283a43d2a09e20340f7d5fd8e83621646be5806cd72a"},{"path":"continuation/pytorch_canonical_wheel_metadata_oracle_v1/build_oracle.py","blob_sha":"fd281d6120bc6d1636e25057a0edc35e6e5d162f","bytes":69026,"sha256":"5ab07c2f8cac2978958033ca3e576155000efbe0e90506e202b36a1ee528a7c6"},{"path":"continuation/pytorch_canonical_wheel_metadata_oracle_v1/workflow.py","blob_sha":"b093e81213fcd109934636d21b81349de88b34ef","bytes":14854,"sha256":"be1bb48a6af609165e1f04a20ff73daea46fa83bed3bd1105f06a88d558b7047"},{"path":"continuation/pytorch_canonical_wheel_metadata_oracle_v1/input.json","blob_sha":"d4b6347fdc121c84a7569ea80a426fdad13452ff","bytes":24021,"sha256":"17b7f10275a085e721999a8ed285bdc9e91647e35f205d57625b32b37ce6ee5f"},{"path":".github/workflows/hia-pytorch-frozen-source-cpu-wheel-metadata.yml","blob_sha":"1778bc1c4dab5742d3693216d3117d277c03988b","bytes":10481,"sha256":"563ec8e05ce053da7df2573c82ca39b16a9d0986e4d6aeb0ccd85d7d566ef49c"}],"namespace":"continuation/pytorch_private_import_origin_oracle_v1/","builder_routes":[{"old":"PREFIX = \"continuation/pytorch_canonical_wheel_metadata_oracle_v1/\"","new":"PREFIX = \"continuation/pytorch_private_import_origin_oracle_v1/\""},{"old":"    cache, _ = read_bytes(output / \"build-records/CMakeCache.txt\", REPORT_LIMIT)\n    verify_cache(cache, value[\"cmake_expected\"])\n    need(report[\"source_archive\"]","new":"    import_origins = read_private_import_origins(probe, installed, output / \"work/installed\",\n                                                value[\"private_import_origins\"])\n    cache, _ = read_bytes(output / \"build-records/CMakeCache.txt\", REPORT_LIMIT)\n    verify_cache(cache, value[\"cmake_expected\"])\n    need(report[\"source_archive\"]"},{"old":"                identity=probe[\"version\"], actual_Torch_executed=True,","new":"                identity=probe[\"version\"], private_import_origins=import_origins,\n                actual_Torch_executed=True,"},{"old":"def clean_environment(output):","new":"def read_private_import_origins(probe, installed, environment, contract):\n    need(contract[\"schema\"] == \"heptatorch.frozen-pytorch.private-import-origins.v1\"\n         and contract[\"source_commit\"] == probe[\"version\"][\"git_version\"],\n         \"fixed private import contract and exact source identity\")\n    need(probe[\"import_origin_contract\"] == contract\n         and probe[\"import_origin_scan_complete\"] is True,\n         \"complete original private namespace inspection\")\n    owners = probe[\"import_origin_owner_files\"]\n    need(set(owners) == set(contract[\"source_files\"]), \"exact frozen namespace owner population\")\n    site = environment / \"lib/python3.12/site-packages\"\n    for name, descriptor in contract[\"source_files\"].items():\n        relative_name = descriptor[\"relative\"]\n        expected = installed[\"files\"][relative_name]\n        need(owners[name] == expected\n             and expected[\"path\"] == str(site / relative_name)\n             and simple(expected) == descriptor[\"identity\"]\n             and file_fact(expected[\"path\"], 1 << 20) == expected,\n             \"whole stopped namespace owner and installed wheel membership: \" + name)\n    synthetic = probe[\"synthetic_torch_modules\"]\n    need(set(synthetic) == set(contract[\"synthetic_namespaces\"]),\n         \"exact complete synthetic namespace population\")\n    for name, spec in contract[\"synthetic_namespaces\"].items():\n        expected = dict(owner=spec[\"owner\"], class_name=spec[\"class_name\"],\n                        export_name=spec[\"export_name\"], torch_attribute=spec[\"torch_attribute\"],\n                        sentinel=spec[\"sentinel\"], owner_file=owners[spec[\"owner\"]],\n                        exact_registered_object=True, exact_owner_class=True,\n                        class_filename_sentinel=True, no_physical_loader_origin=True)\n        need(synthetic[name] == expected, \"complete stopped synthetic namespace origin: \" + name)\n    imported = probe[\"imported_torch_modules\"]\n    need(isinstance(imported, dict) and set(owners) <= set(imported),\n         \"all frozen physical owner modules remain in the ordinary import roster\")\n    for name, location in imported.items():\n        need((name == \"torch\" or name.startswith(\"torch.\")) and name not in synthetic,\n             \"ordinary and synthetic namespace populations are distinct\")\n        path = Path(location)\n        need(path.is_absolute() and path.resolve() == path and path.is_relative_to(site),\n             \"every ordinary imported Torch file is privately installed: \" + name)\n        relative_name = str(path.relative_to(site))\n        need(relative_name in installed[\"files\"]\n             and installed[\"files\"][relative_name][\"path\"] == location,\n             \"every ordinary imported Torch file belongs to the whole verified wheel: \" + name)\n    for name, role in ((\"torch\", \"torch_init\"), (\"torch._C\", \"torch_extension\"),\n                       (\"torch.version\", \"torch_version\")):\n        need(imported[name] == probe[\"files\"][role][\"path\"],\n             \"ordinary import roster retains each original identity file: \" + name)\n    return dict(ordinary_modules=len(imported), synthetic_namespaces=len(synthetic),\n                whole_frozen_owner_files=len(owners), every_ordinary_file_in_complete_wheel=True)\n\ndef clean_environment(output):"},{"old":"             and identity_value[\"actual_Torch_executed\"] is True, \"real installed Torch identity report\")","new":"             and identity_value[\"actual_Torch_executed\"] is True\n             and identity_value[\"import_origin_scan_complete\"] is True\n             and identity_value[\"import_origin_contract\"] == value[\"private_import_origins\"],\n             \"real installed Torch identity report and exact private namespace origins\")"}],"input_changed_fields":["file_bytes","file_count","files","private_import_origins","programs","python_files","upstream_files"],"workflow_changed_paths":["$.concurrency.group","$.jobs.frozen-pytorch-cpu-canonical.steps[0].with.sparse-checkout","$.jobs.frozen-pytorch-cpu-canonical.steps[2].run","$.jobs.frozen-pytorch-cpu-canonical.steps[3].name","$.jobs.frozen-pytorch-cpu-canonical.steps[3].run","$.jobs.frozen-pytorch-cpu-canonical.steps[4].run","$.jobs.frozen-pytorch-cpu-canonical.steps[5].run","$.jobs.frozen-pytorch-cpu-canonical.steps[6].with.name","$.name","$.on.push.paths[0]","$.on.push.paths[1]"]};
let count=0; const checks=[],whole=[];
function need(v,label){count++; if(!v)throw Error("private-import interface review: "+label); checks.push(label);}
function sorted(v){if(Array.isArray(v))return v.map(sorted);if(v&&typeof v==="object"){const r={};for(const k of Object.keys(v).sort())r[k]=sorted(v[k]);return r;}return v;}
const same=(a,b)=>JSON.stringify(sorted(a))===JSON.stringify(sorted(b));
const pinof=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
const raw={};
for(const p of C.pins){need(!raw[p.blob_sha],"unique targeted whole input "+p.path);const s=await IO.read(p);need(typeof s==="string"&&same(H.identity(s),pinof(p)),"whole three identities "+p.path);raw[p.blob_sha]=s;whole.push(p);}
const B=raw.d649840933d8334e7faee9e35b6328d4d2ea5978,O=raw.fd281d6120bc6d1636e25057a0edc35e6e5d162f;
const P=raw.ba97397e078780006005dcb1ecfd90f7d44bac8d,OP=raw.ec9afe95beb8dcf780ba7d4a009d2b44ad335fd5;
const I=JSON.parse(raw["411ce82094d1bba20a6b6cadcca00aa598fc5cc4"]),OI=JSON.parse(raw.d4b6347fdc121c84a7569ea80a426fdad13452ff);
const W=JSON.parse(raw["3426c2e1e24481145d4a9393c987373620e2c9d1"]),OW=JSON.parse(raw["1778bc1c4dab5742d3693216d3117d277c03988b"]);
const D=raw.ccdfaf7f5107ff1a4d8de44106052bfbd70962da,OD=raw.b093e81213fcd109934636d21b81349de88b34ef;
function once(s,a,b,label){need(a.length>0&&s.split(a).length===2,"one complete literal "+label);return s.replace(a,b);}
function route(before,after,routes,label){let a=before;for(let i=0;i<routes.length;i++)a=once(a,routes[i].old,routes[i].new,label+" forward "+i);need(a===after,label+" complete forward");for(let i=routes.length-1;i>=0;i--)a=once(a,routes[i].new,routes[i].old,label+" inverse "+i);need(a===before,label+" complete inverse");}
route(O,B,C.builder_routes,"builder five groups");
const OPRE="continuation/pytorch_canonical_wheel_metadata_oracle_v1/",NPRE=C.namespace;
route(OD,D,[{old:'PREFIX = "'+OPRE+'"',new:'PREFIX = "'+NPRE+'"'}],"driver namespace only");
const added=P.slice(OP.indexOf("def main():"),P.indexOf("def main():"));
need(P.startsWith(OP.slice(0,OP.indexOf("def main():"))),"probe original imports and five original whole helpers unchanged");
need(added.startsWith("ORIGIN_CONTRACT = {")&&added.includes("def imported_origins(torch, environment, result):"),"new origin contract and explicit helper insertion");
const oldscan=OP.slice(OP.indexOf("        imported = {}"),OP.indexOf("        distributions = sorted("));
const newscan='        result.update(version=version, torch_config=config, parallel_config=parallel)\n        imported, synthetic = imported_origins(torch, environment, result)\n';
route(OP,P,[{old:"def main():",new:added+"def main():"},{old:oldscan,new:newscan}],"probe insertion and scan replacement only");
function defs(s){const out={},m=[...s.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)[(:]/gm)];for(let i=0;i<m.length;i++){let e=i+1<m.length?m[i+1].index:s.length;let z=s.indexOf("\nif __name__",m[i].index);if(z>=0&&z<e)e=z+1;out[m[i][1]]=s.slice(m[i].index,e).trimEnd()+"\n";}return out;}
const bf=defs(B),of=defs(O),df=defs(D),odf=defs(OD);
const unchanged=Object.keys(of).filter(k=>bf[k]===of[k]);
need(unchanged.length===36,"36 original builder top-level definitions complete unchanged");
need(same(Object.keys(of).filter(k=>bf[k]!==of[k]).sort(),["read_complete","run"]),"only two original builder definitions changed");
need(same(Object.keys(bf).filter(k=>!of[k]),["read_private_import_origins"]),"one explicit stopped reader helper added");
for(const k of Object.keys(odf))need(df[k]===odf[k],"original driver definition unchanged "+k);
for(const name of ["context","bind","Supervisor","collect_source","read_checkout_materializations","wheel_details","installed_wheel_files","stopped_processes","retained_files","main"])
need(bf[name]===of[name],"original production input/source/lifetime function "+name);
const contractStart=P.indexOf("ORIGIN_CONTRACT = ")+18,contractEnd=P.indexOf("\n\ndef imported_origins(");
const contract=JSON.parse(P.slice(contractStart,contractEnd));
need(same(contract,I.private_import_origins),"whole probe contract exactly equals fixed input contract");
need(contract.source_commit===I.source.commit&&I.source.commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457","exact frozen source commit");
const owners=contract.source_files,synthetic=contract.synthetic_namespaces;
need(same(Object.keys(owners).sort(),["torch","torch._classes","torch._ops"]),"exact three physical frozen owner files");
need(same(Object.keys(synthetic).sort(),["torch.classes","torch.ops"]),"exact two synthetic names only");
for(const [name,d]of Object.entries(owners)){
 const row=I.upstream_files.find(x=>x.upstream_path===d.relative);
 need(row&&same(pinof(row.pin),d.identity),"frozen fixture equals complete probe owner identity "+name);
 need(same(H.identity(raw[row.pin.blob_sha]),d.identity),"actual whole owner bytes "+name);
 need(I.files.some(x=>same(x,row.pin)),"owner fixture in complete runtime "+name);
}
const classes=raw.a811c7c30be612bf0a89e5c8a5473e9d54d02ba3,ops=raw["481846f08673facc383ec003294d8cfc40c428c9"],init=raw.c2b2908922116f997b7dfeb92f0fdd8e18bf1a6d;
need(classes.includes('class _Classes(types.ModuleType):\n    __file__ = "_classes.py"')&&classes.includes('super().__init__("torch.classes")')&&classes.includes('classes = _Classes()'),"whole frozen classes constructor, sentinel and exported object");
need(ops.includes('class _Ops(types.ModuleType):\n    __file__ = "_ops.py"')&&ops.includes('super().__init__("torch.ops")')&&ops.includes('ops: _Ops = _Ops()'),"whole frozen ops constructor, sentinel and exported object");
need(init.includes('from torch._ops import ops as ops')&&init.includes('from torch._classes import classes as classes')&&init.includes('sys.modules.setdefault(f"{__name__}.ops", ops)')&&init.includes('sys.modules.setdefault(f"{__name__}.classes", classes)'),"whole frozen init registration aliases both exact exported objects");
for(const fragment of [
 'module is vars(torch)[spec["torch_attribute"]]',
 'module is vars(owner)[spec["export_name"]]',
 'type(module) is cls and cls.__module__ == spec["owner"]',
 'vars(cls)["__file__"] == spec["sentinel"] and "__file__" not in instance',
 'instance.get("__name__") == name','instance.get("__spec__") is None',
 'instance.get("__loader__") is None','instance.get("__package__") is None',
 '"__path__" not in instance','set(synthetic) == set(ORIGIN_CONTRACT["synthetic_namespaces"])'
])need(P.includes(fragment),"explicit synthetic object/owner constraint "+fragment);
need(P.includes('location = getattr(module, "__file__", None)')&&P.includes("resolved = Path(location).resolve()")&&P.includes("need(resolved.is_relative_to(environment)"),"ordinary physical import predicate retained");
for(const fragment of [
 'result["import_origin_scan_complete"] = False','result["last_imported_module"] = dict(name=name',
 'result["import_origin_scan_complete"] = True',
 'except BaseException as error:','traceback=traceback.format_exc()'
])need(P.includes(fragment),"complete scan/failure retention "+fragment);
for(const fragment of [
 'owners[name] == expected','simple(expected) == descriptor["identity"]',
 'file_fact(expected["path"], 1 << 20) == expected',
 'synthetic[name] == expected',
 'path.is_absolute() and path.resolve() == path and path.is_relative_to(site)',
 'relative_name in installed["files"]',
 'installed["files"][relative_name]["path"] == location',
 'set(owners) <= set(imported)',
 'name not in synthetic'
])need(bf.read_private_import_origins.includes(fragment),"stopped whole-origin validation "+fragment);
need(bf.read_complete.indexOf('if report["status"] != PASS:')<bf.read_complete.indexOf("read_private_import_origins("),"failed original report retains original stopped-failure path");
need(bf.read_complete.includes("whole stopped installed payload")&&bf.read_complete.includes("complete stopped built wheel and all CRC-checked members"),"complete installed roster and built wheel independently read before origin helper");
need(bf.read_complete.includes('probe["request"] == request_fact')&&bf.read_complete.includes('probe["process"]["pid"] == child["pid"]')&&bf.read_complete.includes('value["programs"]["probe"]["path"]'),"original child PID, exact request and actual probe argv retained");
const oldPrograms=new Set(Object.values(OI.programs).map(x=>x.path)),oldNon=OI.files.filter(x=>!oldPrograms.has(x.path));
need(oldNon.length===19&&oldNon.every(x=>I.files.some(y=>same(x,y))),"all 19 previous non-program descriptors exact");
need(I.files.length===25&&I.file_count===25&&I.files.reduce((n,x)=>n+x.bytes,0)===2984626&&I.file_bytes===2984626,"complete 25-file byte census");
need(I.python_files===9&&I.files.filter(x=>x.path.endsWith(".py")).length===9,"all nine Python paths declared");
need(new Set(I.files.map(x=>x.path)).size===25,"all input paths unique");
need(I.upstream_files.length===16&&same(I.upstream_files.slice(0,13),OI.upstream_files),"13 old source fixtures preserved and three explicit frozen owners appended");
for(const [role,p]of Object.entries(I.programs))need(I.files.some(x=>same(x,p)),"new program whole input membership "+role);
const changed=Object.keys(I).filter(k=>!same(I[k],OI[k])).sort();
need(same(changed,C.input_changed_fields),"exact seven changed input fields");
let inverse=JSON.parse(JSON.stringify(I));for(const k of changed){if(k in OI)inverse[k]=OI[k];else delete inverse[k];}
need(same(inverse,OI),"complete input inverse restores every previous field");
for(const k of ["authority","budgets","build_environment","build_version","cmake_expected","limitations","locks","requirements","requirements_file","scope","source","source_evidence","canonical_source_materialization"])need(same(I[k],OI[k]),"original input domain unchanged "+k);
function differences(a,b,p="$"){if(same(a,b))return[];if(a&&b&&typeof a==="object"&&typeof b==="object"&&!Array.isArray(a)&&!Array.isArray(b)){let out=[];for(const k of [...new Set([...Object.keys(a),...Object.keys(b)])].sort())out.push(...differences(a[k],b[k],p+"."+k));return out;}if(Array.isArray(a)&&Array.isArray(b)&&a.length===b.length)return a.flatMap((x,i)=>differences(x,b[i],p+"["+i+"]"));return[{path:p,before:a,after:b}];}
const wdiff=differences(OW,W);
need(same(wdiff.map(x=>x.path),C.workflow_changed_paths),"workflow exact eleven changed fields");
const job="frozen-pytorch-cpu-canonical",nj=W.jobs[job],oj=OW.jobs[job],steps=nj.steps;
need(Object.keys(W.jobs).length===1&&nj["runs-on"]===oj["runs-on"]&&nj["timeout-minutes"]===360,"original job/root runner and 360 minute cap");
need(same(steps.map(x=>x["timeout-minutes"]??null),oj.steps.map(x=>x["timeout-minutes"]??null)),"all original per-step limits unchanged");
need(steps.reduce((n,x)=>n+(x["timeout-minutes"]||0),0)===354,"354 non-checkout minutes, no implicit enlarged checkout allocation");
const checkout=steps[0].with["sparse-checkout"].split("\n");
need(same([...checkout].sort(),[...I.files.map(x=>x.path),C.namespace+"input.json",".github/workflows/hia-pytorch-frozen-source-cpu-private-imports.yml"].sort()),"checkout exactly 25 inputs plus immutable input and workflow");
for(const index of [2,3,4,5]){
 let script=oj.steps[index].run.split(OPRE).join(NPRE).split("hia-pytorch-frozen-source-cpu-wheel-metadata.yml").join("hia-pytorch-frozen-source-cpu-private-imports.yml").split("17b7f10275a085e721999a8ed285bdc9e91647e35f205d57625b32b37ce6ee5f").join("541a59c5df349666d6ecda3604ced1c7b08c85dea5a746059af9f81dc77a834a");
 need(script===steps[index].run,"workflow script only explicit namespace/input identity routing "+index);
}
need(steps[4].if===oj.steps[4].if&&steps[5].if===oj.steps[5].if&&steps[6].if===oj.steps[6].if,"all stopped read/failure emission/artifact conditions retained");
need(steps[6].with.path===oj.steps[6].with.path&&steps[6].with["include-hidden-files"]===true,"complete original source/dependency/wheel/stream artifacts retained");
const observation=JSON.parse(raw["5660bbcf02301010498a4af366f42fa7fd10f462"]);
need(observation.actual_job_conclusion==="failure"&&observation.exact_offending_module_retained===false,"earlier failure did not retain exact offending module name");
need(observation.actual_identity_report.actual_Torch_executed===true&&observation.actual_identity_report.error.message==="all imported Torch files installed privately","limited observed failure boundary preserved");
const report={
 schema:"heptatorch.frozen-pytorch.private-import-origin.independent-interface-review.v1",
 status:"PASS_LIMITED_STATIC_INTERFACE_REVIEW_NO_CONFIRMED_BLOCKER",
 scope:"Complete old/new probe, builder, driver, input and workflow identities plus all three fixed upstream owner modules; no CPython or build execution.",
 independence:{candidate_author:false,reviewer_role:"independent ordinary interface and fixed-source semantic review",prior_related_review:"previous CPU source-build interface reviewer"},
 counts:{checks:count,whole_files:whole.length,whole_bytes:whole.reduce((n,x)=>n+x.bytes,0)},
 whole_inputs:whole,
 exact_derivation:{builder_literal_groups:5,original_builder_definitions_unchanged:unchanged,probe_literal_groups:2,driver_literal_groups:1,input_changed_fields:changed,workflow_changed_fields:wdiff.map(x=>x.path)},
 conclusions:{
 previous_failure:"Old probe treats the fixed synthetic class filename sentinels as physical paths. The earlier report records no exact offending module name; this review does not claim that the log named torch.classes.",
 synthetic_binding:"Only torch.classes and torch.ops take the synthetic branch, through exact registered/exported object identity, exact owner class, frozen filename sentinel and full installed owner bytes.",
 ordinary_file_scope:"Every ordinary truthy module file still resolves inside the private environment. The stopped reader additionally requires private site-packages membership in the complete verified installed wheel roster.",
 stopped_readback:"The unchanged stopped-source failure branch remains nonqualifying. Successful readback retains original request/PID/argv/source/wheel/process gates and adds whole owner and complete synthetic record validation.",
 runtime_inputs:{files:25,python_files:9,bytes:2984626,unchanged_nonprogram_descriptors:19,nonprogram_contents_reread_this_review:false,source_fixtures:16},
 budgets:{job_minutes:360,explicit_noncheckout_step_minutes:354,checkout_remaining_minutes:6,original_parent_seconds:18000,original_read_seconds:1200,original_build_seconds:10800,actual_fit_demonstrated:false}
 },
 qualifications:{
 actual_CPython_executed:false,actual_Torch_executed:false,actual_new_CPU_build:false,
 numerical_or_full_PyTorch_qualification:false,new_protocol_or_memory_tests:false,
 Actions_log_or_artifact_access:false,refs_written:false
 },
 limits:[
 "The fresh probe's __spec__/__loader__/__package__ None and absent instance __path__ gates agree with the two frozen constructors and direct sys.modules registration. No runtime success is claimed.",
 "The dynamic __getattr__ methods can cache subsequently requested names; this review does not generalize absent __path__ to arbitrary user-mutated or later import contexts. Normal fresh-execution fit remains pending.",
 "The 19 old non-program descriptors were preserved exactly but were not all reread in this narrow peer; the actual preflight and producer still whole-read them.",
 "No claim is made that the earlier failed build selected a successful oracle, or that a class sentinel found in source was named by its incomplete error record.",
 "All original timeouts remain. Static arithmetic does not establish successful completion within the existing source, build, install or read limits."
 ],
 check_labels:checks
};return report;
};

function reviewPublicDtypeFrontend(input, assembled, U) {
  const rows=[];
  const id=raw=>U.identity(raw), eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function check(ok,label,detail){if(!ok)throw Error("dtype frontend source review: "+label);rows.push({label,...(detail===undefined?{}:{detail})});}
  const F=assembled.complete_files, C=assembled.complete_contract;
  const old=input.complete_original_sources;
  function source(path){check(typeof F[path]==="string","complete production source "+path);return F[path];}
  function inherited(path){check(typeof old[path]?.raw==="string","complete original source "+path);return old[path].raw;}
  function has(raw,fragments,label){for(const part of fragments)check(raw.includes(part),label+": "+part);}
  check(Object.keys(F).length===15,"exact15production");
  check(C.schema==="heptatorch.public-dtype-frontend.source.v1"&&C.original_source_commit==="670904d2fa16aa29a18d986ae4f2b7d1a0842bf4","fixed original source");
  for(const [path,pin] of Object.entries(C.production_files))check(eq(id(source(path)),pin),"whole current contract pin "+path);
  for(const [path,pin] of Object.entries(C.original_files)){
    check(eq(id(inherited(path)),pin),"whole original contract pin "+path);
    check(path===".github/workflows/hia-public-dtype-object.yml"||C.original_workflow_complete_sha256_pins[path]===pin.sha256,"same exact old workflow pin "+path);
  }
  const init=source("heptatorch/__init__.py"), values=source("heptatorch/values.py");
  check(init==='"""Native-backed HeptaTorch value-object entry points."""\nfrom . import values\n\n__all__ = ("values",)\n',"normal importable public package");
  const specRaw=source("heptatorch/profiles/dtype-spec.json"), spec=JSON.parse(specRaw);
  const profile=JSON.parse(source("heptatorch/profiles/public_dtype_object_v1.json"));
  check(eq(profile.spec,id(specRaw))&&profile.activation===null&&profile.artifacts===null,"published source-owned pending profile");
  check(spec.artifact_roles.join(",")==="library,call_adapter,object_adapter"&&Object.keys(spec.sources).length===7,"three roles seven whole original native sources");
  for(const [path,pin] of Object.entries(spec.sources))check(eq(id(inherited(path)),pin),"fixed public native/adaptor source "+path);
  const installer=source("tools/public_dtype_frontend_v1/profile.py");
  const admitted=values.match(/^_ADMITTER = (\{[^\n]+\})$/m);
  check(admitted&&eq(JSON.parse(admitted[1]),id(installer)),"loader fixes whole source-owned installer");
  has(values,[
    "def load_dtype(runtime, *, receipts, profile=_PROFILE):",
    "spec, selected, catalogue_files = _catalogue()",
    "and active[\"admitter\"] == _ADMITTER",
    "active[\"source_commit\"] == spec[\"original_source_commit\"]",
    "and active[\"original_success_reclassified\"] is False",
    "profile[\"activation\"] is not None and profile[\"artifacts\"] is not None",
    "path.resolve(strict=True).is_relative_to(runtime)",
    "source_bytes[relative] = raw","namespace = bridge.load(paths[\"library\"]",
    "namespace._heptatorch_profile_token = _TOKEN","return namespace",
    "current == fact","native_owner_not_cached_globally=True, caller_hashes_accepted=False",
    "admission = receipts.with_name(receipts.name + \".public-loader.json\")",
    "_write_new(admission, dict(","def pickle_context(namespace):",
    "threading.current_thread() is threading.main_thread()",
    "getattr(namespace, \"_heptatorch_profile_token\", None) is _TOKEN",
    "previous is _MISSING or previous is namespace","yield namespace",
    "finally:\n            if previous is _MISSING:\n                sys.modules.pop(\"torch\", None)\n            else:\n                sys.modules[\"torch\"] = previous"
  ],"public native/ownership/serialization interface");
  check(!/^def load_dtype.*(?:sha256|image_sha|adapter_sha)/m.test(values),"public caller supplies no hashes");
  check(!/^\s*(?:import torch|from torch |DTYPES\s*=|SCALAR_IDS\s*=|PROMOTION\s*=)/m.test(values),"no parallel dtype table or Torch implementation");
  has(installer,[
    "root != FRONTEND and not destination.exists()",
    "contract[\"original_source_commit\"] == \"670904d2fa16aa29a18d986ae4f2b7d1a0842bf4\"",
    "original[\"source_preflight\"] == pure[\"source_preflight\"]",
    "for mapping in (original[\"inputs\"], pure[\"inputs\"]):",
    "set(expected) == {\"bytes\", \"sha256\", \"mode\"}",
    "original_expected=expected","stat.S_IMODE(after.st_mode) == expected[\"mode\"]",
    "hash_whole(path, fact[\"original_expected\"]) == fact",
    "received[\"complete_argument_readback\"][\"actual_public_cases\"] == 30186",
    "received[\"complete_argument_readback\"][\"actual_native_calls\"] == 361866",
    "received[\"complete_object_readback\"][\"actual_owner_modes\"] == 4",
    "received[\"invalid_object_controls\"] == 41","received[\"no_space_controls\"] == 6",
    "received[\"exact_capacity_controls\"] == 1","received[\"owned_processes\"] == 11",
    "artifacts is None or rows == artifacts","pending[\"activation\"]",
  ].filter(x=>x!=='pending["activation"]'),"installer exact whole original gate");
  for(const text of [
    "old_image_qualification_transferred","public_API_total_qualified","pure_HIA_CPython_frontend_qualified",
    "native_schema_promoted","production_registry_changed","global_torch_installation_or_pickle_qualified",
    "public_acceptance_promoted","all_raw_words_reference_records_loader_maps_and_owned_processes_revalidated"
  ])check(installer.includes(text)&&inherited("tests/public_dtype_object_v1/readback.py").includes(text),"real original pure field "+text);
  has(installer,[
    "activated[\"artifacts\"] = artifacts","activated[\"activation\"] = dict",
    "recovered[\"activation\"], recovered[\"artifacts\"] = None, None",
    "need(recovered == pending","source_package_profile_unchanged=True, original_sources_unchanged=True",
    "public_entry_executed=False","failure.json","traceback=traceback.format_exc()"
  ],"complete profile forward/inverse and failure evidence");
  const bridge=inherited("tools/public_dtype_object_v1/bridge.py");
  const adapter=inherited("tools/public_dtype_object_v1/object_adapter.c");
  has(bridge,["def load(","def close(","def __del__("],"original native lifetime methods");
  has(adapter,["Py_VISIT(state->backend)","Py_VISIT(state->dtype_type)","Py_VISIT(state->values)",
    "Py_VISIT(Py_TYPE(self))","PyType_FromModuleAndSpec","dtype_reduce","\"torch\""],"original C owner/reducer chain");
  const route=source("tests/public_dtype_frontend_v1/route.py");
  has(route,[
    "import heptatorch","sys.path[:] = before_path",
    "namespace = self._public.load_dtype(self._runtime, receipts=directory)",
    "return namespace","return getattr(self._original, name)",
    "loaded = original_load(path, module_name, raw)",
    "return ReceivingBridge(loaded, public, runtime, calls)",
    "setattr(observer, hook, receiving_module)","observer.run.__code__.co_filename",
    "result.__dict__[\"_public_entry_argv\"] = command",
    "whole_global_inverse=True, whole_positional_inverse=True",
    "original_values_refusals_raw_trace_and_Owner_assertions_unchanged=True"
  ],"exact original dependency receiving route");
  check(!/self\._(?:namespace|native|context|owner)\s*=/.test(route),"dependency proxy stores no returned Owner");
  const ledger=JSON.parse(source("tests/public_dtype_frontend_v1/reader-edits.json"));
  check(Object.keys(ledger).join(",")==="arguments,objects","only two reader argv edits");
  for(const [kind,row] of Object.entries(ledger)){
    const path="tests/public_dtype_object_v1/"+(kind==="arguments"?"compare.py":"object_readback.py");
    check(row.complete_original===inherited(path),"complete original reader "+kind);
    check(row.complete_original.split(row.before).length===2&&row.complete_current.split(row.after).length===2,"single unique receiving expression "+kind);
    check(row.complete_original.replace(row.before,row.after)===row.complete_current,"whole original reader forward "+kind);
    check(row.complete_current.replace(row.after,row.before)===row.complete_original,"whole original reader reverse "+kind);
    check(eq(id(row.complete_original),row.original)&&eq(id(row.complete_current),row.current),"both entire reader identities "+kind);
    check(row.after===(kind==="arguments"?'_public_entry_argv("arguments", capture.ROOT, library.parent, directory, full=False)':'_public_entry_argv("objects", capture.ROOT, library.parent, directory, full=True)'),"exact real child argv expression "+kind);
  }
  const observe=source("tests/public_dtype_frontend_v1/observe.py");
  has(observe,[
    "helper.import_public(args.legacy_root)","helper.route_observer(args.legacy_root, args.kind, public, args.runtime, calls)",
    "observer.run(argparse.Namespace(output=output, **options))",
    "len(calls) == (5 if args.kind == \"objects\" else 1)",
    "original_case_objects_or_expected_values_changed=False",
    "with public.pickle_context(namespace):","for protocol in range(6):",
    "primary = value.__reduce__()","payload = pickle.dumps(value, protocol=protocol)",
    "restored = pickle.loads(payload)","restored is value",
    "payload = pickle.dumps(namespace.dtype, protocol=protocol)","restored is namespace.dtype",
    "len(rows) == 342 and len(type_rows) == 6","native._index == 0",
    "foreign_module_refused_without_mutation=True","original_body_exception_preserved=True",
    "reference_pickle_byte_parity_claimed=False","traceback.format_exc()"
  ],"complete original observation and bounded actual serialization");
  const common=source("tests/public_dtype_frontend_v1/common.py");
  has(common,[
    'ENVIRONMENT = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8", "TZ": "UTC"}',
    "SECONDS = 180","fact[\"original_expected\"]",
    "len(reference_rows) == 30186 and len(primary_rows) == 4418",
    'original_input("actual-property-reference-packed.raw")',
    'original_input("actual-object-reference-packed.raw")',
    "modules[\"shared\"].owned(process, record[\"actual\"], inputs, base, argv, runtime,",
    "modules[\"elf\"].shared_library(library_raw, object_raw)",
    "modules[\"compare\"].bridge(directory, library, inspection,",
    "modules[\"object_readback\"].read(directory, library, inspection,",
    "original_pid == record[\"actual\"][\"qualification_pid\"]",
    "value[\"process\"] == entry[\"process\"]",
    "path = target.with_name(target.name + \".public-loader.json\")",
    "plan = modules[\"traces\"].initial(words, False)",
    "plan += modules[\"traces\"].text(0, scalar, index, words) * 2",
    "modules[\"traces\"].read(directory, library, inputs, words, expected=plan)",
    "raw == ctx[\"inputs\"].read(original / relative)",
    "complete_original_journal_preservation=preservation",
    "native_counts[0] == native_counts[1]",
    "left[\"rows\"] == right[\"rows\"] and left[\"type_rows\"] == right[\"type_rows\"]",
    "ctx[\"inputs\"].recheck()"
  ],"complete comparison raw-census and all-input custody");
  const rawOwner=inherited("tools/current_runtime/public_dtype_sysv_v1/build.py");
  has(rawOwner,["fact = dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(after.st_mode))",
    "def completed_owner(receipt,directory,inputs,expected=0):","receipt[\"cleanup\"][\"complete\"] is True",
    "actual = inputs.json(directory / \"owner.json\")"],"real original Inputs/process schema");
  const shared=inherited("tests/public_dtype_shared_linker_v1/readback.py");
  has(shared,["def owned(directory,receipt,inputs,builder,argv,cwd,seconds,upstream,expected=0,environment=None):",
    "receipt[\"subreaper_enabled\"] is True","receipt[\"cleanup\"][\"observed_echild\"] is True",
    "request[\"cleanup_seconds\"] == 3","return raw"],"actual original supervised-process API");
  const runner=source("tests/public_dtype_frontend_v1/run.py");
  has(runner,[
    "from tools import hia_selfhost_process_owner as owner",
    "Path(owner.__file__).resolve() == owner_path",
    "for kind in (\"arguments\", \"objects\", \"pickle\"):",
    "owner.run_owned(argv, cwd=str(runtime), env=c.ENVIRONMENT,",
    "receipt_path=process / \"owner.json\", qualification_seconds=c.SECONDS)",
    "record.update(actual=receipt","conclusion = c.review_case(ctx, record, upstream)",
    "c.join(ctx, report[\"records\"], report[\"complete_readback\"])",
    "report[\"inputs\"] = c.finish(ctx)","report[\"actual_processes_started\"] == 6",
    "report[\"traceback\"] = traceback.format_exc()","native_library_rebuilt_here=False"
  ],"real six-child complete execution route");
  const readback=source("tests/public_dtype_frontend_v1/readback.py");
  has(readback,[
    "for ordinal, record in enumerate(report[\"records\"]):",
    "actual = c.review_case(ctx, record, upstream)",
    "c.canonical(actual) == c.canonical(report[\"complete_readback\"][ordinal])",
    "joined == report[\"complete_two_cold_join\"]",
    "ctx[\"reader_edits\"] == report[\"complete_reader_derivations\"]",
    "for path, expected in report[\"inputs\"].items():",
    "native_executed=False, Torch_executed=False, producer_executed=False",
    "result[\"traceback\"] = traceback.format_exc()"
  ],"independent whole pure readback");
  check(!readback.includes("run_owned(")&&!common.includes("run_owned("),"pure receivers do not start children");
  const checker=source("tests/public_dtype_frontend_v1/check.py");
  has(checker,["compile(raw, str(path), \"exec\", dont_inherit=True, optimize=0)",
    "marshal.dumps(original.run.__code__) == marshal.dumps(routed.run.__code__)",
    "public.load_dtype(directory, receipts=directory / \"receipts\")",
    "list(directory.iterdir()) == []","native_executed=False, Torch_executed=False, compiler_executed=False"],
    "actual CI source syntax/CodeType/pending gates");
  const wf=source(".github/workflows/hia-public-dtype-frontend.yml");
  const oldWF=inherited(".github/workflows/hia-public-dtype-object.yml");
  let recovered=wf;
  for(const edit of [...assembled.complete_report.complete_workflow_derivation.edits].reverse()){
    check(recovered.split(edit.after).length-1===edit.count,"workflow exact inverse count "+edit.label);
    recovered=recovered.split(edit.after).join(edit.before);
    check(eq(id(recovered),edit.original),"whole workflow reverse identity "+edit.label);
  }
  check(recovered===oldWF,"entire original27-step workflow restored");
  const split=w=>[...w.matchAll(/^      - name: (.*)$/gm)].map((m,i,a)=>({name:m[1],raw:w.slice(m.index,a[i+1]?.index??w.length)}));
  const os=split(oldWF),ns=split(wf),byName=Object.fromEntries(ns.map(x=>[x.name,x.raw]));
  check(os.length===27&&ns.length===32,"27 original and five new workflow steps");
  const modified=new Set([1,24,25,26]);
  for(let i=0;i<os.length;i++){
    const item=os[i];check(byName[item.name]!==undefined,"original workflow step retained "+(i+1));
    if(!modified.has(i+1))check(byName[item.name]===item.raw,"whole unmodified original workflow step "+(i+1));
  }
  check(ns.filter(x=>os.some(y=>x.name===y.name)).map(x=>x.name).join("\n")===os.map(x=>x.name).join("\n"),"entire original step order");
  for(const [path,pin] of Object.entries(C.production_files))check(wf.includes(JSON.stringify(path)+":"+JSON.stringify(pin)),"actual new workflow whole source pin "+path);
  check(wf.includes(JSON.stringify("tools/public_dtype_frontend_v1/source-contract.json")+":"+JSON.stringify(id(F["tools/public_dtype_frontend_v1/source-contract.json"]))),"actual workflow whole contract pin");
  check(wf.includes("timeout-minutes: 360")&&wf.includes("cancel-in-progress: false"),"unchanged time and concurrency behavior");
  check(!wf.includes("continue-on-error: true\n        run:"),"no computation gate made optional");
  check(wf.includes("ref: 670904d2fa16aa29a18d986ae4f2b7d1a0842bf4")&&wf.includes("path: .frontend"),"separate fixed original and new current checkouts");
  check(wf.indexOf("Independently read every native word public outcome object identity and lifetime")<wf.indexOf("Install the source owned public dtype profile"),"complete original pure qualification precedes public installation");
  check(wf.indexOf("Independently read every public entry result")<wf.indexOf("Archive every source, original ZIP"),"actual independent public readback precedes archive");
  has(wf,["present_complete_paths=public_present, absent_paths_preserved=public_missing",
    'includes += ["runner-temp/hia-public-dtype-frontend"]',
    'assert not manifest["missing_inputs"]',
    'assert helper.sha256_file(target / "native-evidence.tar") == manifest["archive"]["sha256"]',
    "if-no-files-found: error","qualification=\"transport-only\""],"whole mode-preserving original and new failure archive");
  for(const [path,raw] of Object.entries(F)){
    check(!raw.includes("__ADMITTER_PIN__")&&!raw.includes("__GHOPEN__"),"no unresolved generation placeholder "+path);
    if(path.endsWith(".py")){
      check(!raw.includes("\t")&&!raw.includes("\r"),"consistent literal Python indentation "+path);
      check(raw.endsWith("\n"),"whole Python EOF "+path);
    }
  }
  return {schema:"heptatorch.public-dtype-frontend.source-review.v1",
    status:"PASS_FINITE_SOURCE_INTERFACE_REVIEW_ONLY",checks:rows.length,complete_checks:rows,
    complete_production:Object.entries(F).map(([path,raw])=>({path,...id(raw)})),
    complete_original_workflow: id(oldWF), complete_new_workflow:id(wf),
    complete_29_original_sources:Object.entries(old).map(([path,row])=>({path,...id(row.raw)})),
    current_entry_source_implemented:true, complete_original_regression_wired:true,
    actual_Python_syntax_compilation_performed_here:false,actual_new_Python_executed:false,
    actual_new_native_executed:false,actual_new_Torch_executed:false,
    actual_new_public_entry_qualification:"PENDING_REAL_WORKFLOW",
    native_runtime_profile:{activation:null,artifacts:null},
    no_original_semantic_predicates_weakened:true,
    full_frontend_qualified:false,canonical_registry_changed:false};
}
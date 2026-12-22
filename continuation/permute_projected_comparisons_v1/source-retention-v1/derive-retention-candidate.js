function createPermuteComparisonRetention(H) {
 "use strict";
 const INSERTION = "              try:\n                  import types as _retention_types\n                  _retention_pin = {\"path\":\"tests/public_tensor_permute_native_v1/retain_projected_comparisons.py\",\"blob_sha\":\"f37a8e53ae22084bec3b1a86f8130d1ac418208f\",\"bytes\":9924,\"sha256\":\"d956745152ca9ade6edfb8156136bbf8dc88dc828f7633eb99089b8018593b2f\"}\n                  _retention_path = Path(os.environ[\"GITHUB_WORKSPACE\"]) / _retention_pin[\"path\"]\n                  _retention_raw, _retention_fact = whole(_retention_path, _retention_pin)\n                  _retention_module = _retention_types.ModuleType(\"complete_fixed27_projected_retention\")\n                  _retention_module.__file__ = str(_retention_path)\n                  exec(compile(_retention_raw, str(_retention_path), \"exec\",\n                               dont_inherit=True, optimize=0), _retention_module.__dict__)\n                  _retention_module.retain(report, fact, PINS, D, plan,\n                      root / \"permute27-projected-comparisons\",\n                      source_pin=_retention_pin, source_raw=_retention_raw)\n              except Exception as _retention_error:\n                  _retention_failure = dict(status=\"PERMUTE_PROJECTED_COMPARISON_CAPTURE_FAILED\",\n                      original_gate_changed=False, original_report_status=report.get(\"status\"),\n                      type_module=type(_retention_error).__module__,\n                      type_name=type(_retention_error).__qualname__, message=str(_retention_error),\n                      complete_traceback=traceback.format_exc())\n                  try:\n                      _retention_error_path = root / \"permute27-comparison-capture-error.json\"\n                      _retention_error_raw = (json.dumps(_retention_failure, sort_keys=True,\n                          indent=2, allow_nan=False) + \"\\n\").encode(\"utf-8\")\n                      with _retention_error_path.open(\"xb\") as _retention_stream:\n                          assert _retention_stream.write(_retention_error_raw) == len(_retention_error_raw)\n                          _retention_stream.flush()\n                          os.fsync(_retention_stream.fileno())\n                      assert whole(_retention_error_path)[0] == _retention_error_raw\n                  except Exception as _retention_persistence_error:\n                      _retention_failure[\"complete_persistence_error\"] = dict(\n                          type_name=type(_retention_persistence_error).__qualname__,\n                          message=str(_retention_persistence_error), complete_traceback=traceback.format_exc())\n                  try:\n                      print(\"HEPTATORCH_PERMUTE_COMPARISON_CAPTURE_ERROR_V1 \" +\n                          json.dumps(_retention_failure, sort_keys=True, allow_nan=False), flush=True)\n                  except Exception:\n                      pass\n";
 const ANCHOR = '              gate["complete_report_identity"]=fact\n';
 const GUARD = '              need(report["schema"]=="heptatorch.permute.fixed27.actual-join.v1"\n                  and report["status"]=="MATCH_OBSERVED_DIAGNOSTIC_ONLY"\n                  and report["primary_present"] is False,\n                  "actual complete supervisor returned an observed match without primary failure")\n';
 const encode=x=>JSON.stringify(x,null,2)+"\n";
 function run(I,B) {
  const checks=[];function need(ok,label){if(!ok)throw Error(label);checks.push({label,passed:true});}
  function read(p){const raw=B[p.blob_sha];need(typeof raw==="string"&&["blob_sha","bytes","sha256"].every(k=>H.identity(raw)[k]===p[k]),"actual whole fixed input "+p.path);return raw;}
  need(I.schema==="heptatorch.permute.complete-projected-retention-input.v1","fixed whole input schema");
  const before=read(I.workflow_before),module=read(I.module),sources={};
  for(const[role,pin]of Object.entries(I.unchanged_sources))sources[role]=read(pin);
  need(I.module_production.path==="tests/public_tensor_permute_native_v1/retain_projected_comparisons.py"&&["blob_sha","bytes","sha256"].every(k=>I.module_production[k]===H.identity(module)[k]),"one fixed new diagnostic module");
  need(before.split(ANCHOR).length===2&&before.split(GUARD).length===2&&before.indexOf(ANCHOR)<before.indexOf(GUARD),"one actual report boundary before unchanged strict match gate");
  need(!before.includes(INSERTION)&&INSERTION.includes("_retention_pin = "+JSON.stringify(I.module_production)),"fresh insertion binds the exact new physical module");
  const after=before.replace(ANCHOR,ANCHOR+INSERTION);
  need(after.split(INSERTION).length===2&&after.replace(INSERTION,"")===before,"whole workflow exact insertion inverse");
  need(["blob_sha","bytes","sha256"].every(k=>I.expected_workflow_after[k]===H.identity(after)[k]),"actual saved whole workflow afterimage");
  need(after.slice(after.indexOf(GUARD))===before.slice(before.indexOf(GUARD)),"all original subsequent acceptance/error/archive/upload bytes remain exact");
  need(INSERTION.includes('root / "permute27-projected-comparisons"')&&before.includes('"runner-temp/"+root.relative_to(runner).as_posix()'),"new independent output is covered by existing whole-root archive");
  need(INSERTION.includes('Path(os.environ["GITHUB_WORKSPACE"]) / _retention_pin["path"]'),"new module is bound from checkout without changing installed runtime union");
  need(!/^\s*(report|gate)\s*\[.*\]\s*=/m.test(INSERTION),"no assignment to original report or gate");
  need(INSERTION.includes("except Exception as _retention_error:")&&INSERTION.includes("complete_traceback=traceback.format_exc()")&&INSERTION.includes("except Exception as _retention_persistence_error:"),"capture failures are separately preserved without replacing original verdict");
  need(module.includes('FIELDS = ("side", "ordinal", "name", "equal", "complete_native", "complete_Torch")')&&module.includes("selected.append({key: row[key] for key in FIELDS})"),"all six original fields and whole inner projections without filtering");
  need(module.includes("len(original) == 54")&&module.includes('for side in ("a", "b") for case in population["cases"]'),"complete ordered original54 population");
  need(module.includes('row["equal"] == (row["complete_native"] == row["complete_Torch"])')&&module.includes('"SEMANTIC_DIFFERENCE_OBSERVED"'),"original equality flags and honest difference status remain");
  need(module.includes('retained["complete_return"]["complete_checks"]] == selected'),"whole projected returned and retained comparisons agree");
  need(module.includes('complete_comparison_envelope={key: value for key, value in compared.items() if key != "complete_checks"}'),"every original remaining comparison metadata field retained");
  need(module.includes("PART_BYTES = 32768")&&module.includes('base64=base64.b64encode(part).decode("ascii")')&&module.includes('kind="begin"')&&module.includes('kind="end"')&&module.includes("offset_bytes=offset")&&module.includes("**identity(part)"),"complete bounded raw byte parts, ordering, offsets and all identities");
  need(module.includes("complete_identity=got")&&module.includes("need(whole(path) == (raw, got)"),"whole transfer identity and final file readback");
  need(module.includes('write(output / "complete-capture-source.py", source_raw)'),"exact loaded source also retained inside archived output");
  need(!module.includes("import torch")&&!module.includes("import subprocess")&&!module.includes("ctypes"),"no native/Torch/subprocess execution");
  need(sources.supervisor.includes('report["actual_comparisons"]=54')&&sources.supervisor.includes('print(report["status"],flush=True)'),"actual unchanged supervisor emits honest complete comparison status");
  need(sources.diagnostic.includes("equal=ap == ep, complete_native=ap, complete_Torch=ep")&&sources.diagnostic.includes("complete_native_original=a, complete_Torch_original=e"),"fields are the original actual comparison objects");
  const names=s=>[...s.matchAll(/^\s+- name: (.+)$/gm)].map(x=>x[1]);
  need(JSON.stringify(names(before))===JSON.stringify(names(after)),"all existing workflow step names and order unchanged");
  return {schema:"heptatorch.permute.complete-projected-retention-component.v1",inputs:I,checks,check_count:checks.length,
   new_module:{canonical:I.module_production,evidence:I.module,complete_UTF8:module},
   workflow:{before:I.workflow_before,after:I.expected_workflow_after,complete_before_UTF8:before,complete_after_UTF8:after,complete_restored_UTF8:after.replace(INSERTION,""),
    exact_edits:[{kind:"insert",offset_bytes:H.utf8(before.slice(0,before.indexOf(ANCHOR)+ANCHOR.length)).length,anchor_before:ANCHOR,complete_inserted_UTF8:INSERTION}],original_step_names:names(before)},
   comparison_production_sources_unchanged:I.unchanged_sources,
   physical_mutations:[{before:null,after:I.module_production},{before:I.workflow_before,after:I.expected_workflow_after}],
   runtime_public_native_declarations_changed:false,original_error_or_numeric_rules_changed:false,
   actual_CPython:false,actual_native:false,actual_Torch:false,SOURCE_execution_required:true};
 }
 return {run,encode};
}

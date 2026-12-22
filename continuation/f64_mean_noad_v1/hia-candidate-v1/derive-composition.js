"use strict";
function deriveF64MeanComposition(I, B, H) {
  const checks = [];
  function need(ok, label) { if (!ok) throw new Error(label); checks.push(label); }
  function equal(a, b) { return JSON.stringify(a) === JSON.stringify(b); }
  function encode(x) { return JSON.stringify(x, null, 2) + "\n"; }
  function bind(pin) {
    const raw = B[pin.blob_sha];
    need(typeof raw === "string", "complete input exists: " + pin.path);
    need(equal(H.identity(raw), {blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}),
         "whole input identity: " + pin.path);
    return raw;
  }
  function one(raw, before, after, label) {
    const at = raw.indexOf(before);
    need(at >= 0 && raw.indexOf(before, at + before.length) < 0, "unique literal: " + label);
    return raw.slice(0, at) + after + raw.slice(at + before.length);
  }
  function functionSource(raw, name) {
    const headers = [...raw.matchAll(/^fn ([^(]+)\([^\n]*$/gm)];
    const matches = headers.filter(m => m[1] === name && m[0].includes(" entry("));
    need(matches.length === 1, "one function: " + name);
    const start = matches[0].index;
    const next = headers.find(m => m.index > start);
    return {offset:start, source:raw.slice(start, next ? next.index : raw.length)};
  }
  const parentRaw = bind(I.parent_component), parent = JSON.parse(parentRaw);
  const returnRaw = bind(I.parent_source_return), sourceReturn = JSON.parse(returnRaw);
  const beforeUnit = bind(I.original_unit58);
  const afterUnit = bind(I.candidate_unit58);
  const helper = bind(I.helper);
  need(parentRaw === encode(parent), "parent exact JSON encoding");
  need(parent.changed_functions.length === 6 && parent.added_functions.length === 5,
       "parent six changed and five helpers");
  need(parent.counts.core_functions === 4010 && parent.counts.native_definitions === 4038,
       "current 4010 baseline");
  need(sourceReturn.complete_unit_inverses.length === 64, "parent complete 64 units");
  const parent58 = sourceReturn.complete_unit_inverses.find(x => x.name === I.unit_name);
  need(parent58 && parent58.after.blob_sha === I.original_unit58.blob_sha,
       "current parent unit58 is exact original");
  need(!parent.candidate_units.some(x => x.name === I.unit_name), "unit58 absent from prior five changed units");
  const beforeFn = functionSource(beforeUnit, I.function_name);
  const afterFn = functionSource(afterUnit, I.function_name);
  const expectedFn = one(beforeFn.source, I.call_before, I.call_after, "one original reduce call");
  need(expectedFn === afterFn.source, "only original caller callee changed");
  need(functionSource(afterUnit, I.helper_name).source === helper, "complete helper source inserted");
  const oldExports = beforeUnit.match(/^exports\([^\n]*\)$/m);
  need(oldExports !== null, "original export row");
  const newExports = oldExports[0].slice(0, -1) + "," + I.helper_name + ")";
  let generated = one(beforeUnit, oldExports[0], newExports, "export append");
  const imports = [...generated.matchAll(/^fn [^\n]+ external\(\)\n/gm)];
  need(imports.length === 183, "original 183 imports");
  const start = imports[0].index, end = imports.at(-1).index + imports.at(-1)[0].length;
  need(generated.slice(start, end) === imports.map(m => m[0]).join(""), "contiguous original imports");
  const mergedImports = imports.map(m => m[0]).concat(I.new_imports);
  need(new Set(mergedImports.map(x=>x.slice(3,x.indexOf("(")))).size === 186, "three distinct new imported callees");
  mergedImports.sort((a,b)=> {
    const an=a.slice(3,a.indexOf("(")), bn=b.slice(3,b.indexOf("("));
    return an < bn ? -1 : an > bn ? 1 : 0;
  });
  generated = generated.slice(0,start) + mergedImports.join("") + generated.slice(end);
  generated = one(generated, beforeFn.source, helper + expectedFn, "helper and caller insertion");
  const originalNames = [...beforeUnit.matchAll(/^fn ([^(]+)\([^\n]* entry\([^\n]*$/gm)].map(m=>m[1]);
  const roots = originalNames.concat([I.helper_name]), local = new Set(roots);
  const sources = new Map(roots.map(name=>[name,functionSource(generated,name).source]));
  const calls = source => [...source.matchAll(/"function"\s*:\s*"([^"]+)"/g)].map(m=>m[1]);
  const done = new Set(), active = new Set(), ordered = [];
  function visit(name) {
    if (done.has(name)) return;
    need(!active.has(name), "local acyclic definition: " + name);
    active.add(name);
    for (const target of calls(sources.get(name))) if (local.has(target)) visit(target);
    active.delete(name); done.add(name); ordered.push(name);
  }
  for (const name of roots) visit(name);
  const importMap = new Map(mergedImports.map(row=>[row.slice(3,row.indexOf("(")),row]));
  const imported = [...new Set(roots.flatMap(name=>calls(sources.get(name))).filter(name=>!local.has(name)))].sort();
  need(imported.length === 186, "complete actual nonlocal import set");
  for (const name of imported) need(importMap.has(name), "actual callee ABI declaration: " + name);
  generated = beforeUnit.slice(0,beforeUnit.indexOf("\n")+1) + newExports + "\n"
    + imported.map(name=>importMap.get(name)).join("") + ordered.map(name=>sources.get(name)).join("");
  need(generated === afterUnit, "complete unit58 DFS forward exact");
  let restored = one(afterUnit, helper, "", "helper inverse");
  restored = one(restored, expectedFn, beforeFn.source, "caller inverse");
  restored = one(restored, newExports, oldExports[0], "export inverse");
  for (const addedImport of I.new_imports) restored = one(restored, addedImport, "", "import inverse");
  need(restored === beforeUnit, "complete unit58 inverse exact");
  const oldHeaders = [...beforeUnit.matchAll(/^fn ([^(]+)\([^\n]* entry\([^\n]*$/gm)];
  need(oldHeaders.length === 65, "original 65 unit functions");
  for (const match of oldHeaders) {
    if (match[1] !== I.function_name)
      need(functionSource(beforeUnit, match[1]).source === functionSource(afterUnit, match[1]).source,
           "unchanged complete function: " + match[1]);
  }
  const out = JSON.parse(parentRaw);
  out.schema = "heptatorch.f64.mean-noad.complete-composed-functions.v1";
  out.parent_4010_component = I.parent_component;
  out.parent_4010_source_return = I.parent_source_return;
  out.changed_functions.push({
    name:I.function_name, unit:I.unit_name,
    unit_before:{blob_sha:I.original_unit58.blob_sha,bytes:I.original_unit58.bytes,sha256:I.original_unit58.sha256},
    offset:beforeFn.offset,
    before:{source:beforeFn.source,...H.identity(beforeFn.source)},
    after:{source:afterFn.source,...H.identity(afterFn.source)},
    parent_component:I.parent_component,
    literal_edits:[{offset:beforeFn.source.indexOf(I.call_before),before:I.call_before,after:I.call_after}]
  });
  out.added_functions.push({
    name:I.helper_name, unit:I.unit_name, raw:helper, ...H.identity(helper),
    structure:{blocks:11,SSA:83}
  });
  out.candidate_units.push({
    name:I.unit_name,production_path:I.original_unit58.path,
    before:{blob_sha:I.original_unit58.blob_sha,bytes:I.original_unit58.bytes,sha256:I.original_unit58.sha256},
    after:I.candidate_unit58
  });
  out.scope.F64_mean_noAD = {
    opcode:4,operation:8,dtype:4,requires_grad:0,rank_max:4,numel_max:256,
    output:"independent scalar F64 Storage and Version, no AD history",
    logical_iteration:"existing tget for every input element",
    arithmetic:"existing sequential half_addsub_f64 then half_div_f64",
    empty:"original scalar 0/0 division semantics",
    original_F32_mean_F64_sum_and_other_reduce_operations:"delegated to unchanged reduce",
    axis_mean_implemented:false,
    public_frontend_F64_mean_rejection_unchanged:true,
    original_Version_and_retained_functions_preserved_verbatim:true,
    full_Torch_numerical_equivalence_claimed:false,
    fixed_actual_cancellation_cases_required:true
  };
  out.scope.changed_original_functions = 7;
  out.scope.added_helpers = 6;
  out.scope.all_other_original_functions_unchanged = 3998;
  out.counts = {core_functions:4011,native_definitions:4039,global_exports:4022,
                all_calls:45379,external_calls:31812,objects:64};
  need(equal(out.changed_functions.slice(0,6),parent.changed_functions), "parent six changed function objects exact");
  need(equal(out.added_functions.slice(0,5),parent.added_functions), "parent five helper objects exact");
  need(equal(out.candidate_units.slice(0,5),parent.candidate_units), "parent five complete unit rows exact");
  const inverse = JSON.parse(encode(out));
  inverse.schema = parent.schema;
  delete inverse.parent_4010_component;
  delete inverse.parent_4010_source_return;
  inverse.changed_functions.pop(); inverse.added_functions.pop(); inverse.candidate_units.pop();
  inverse.scope = parent.scope; inverse.counts = parent.counts;
  need(encode(inverse) === parentRaw, "complete component inverse exact current parent");
  const rows = sourceReturn.complete_unit_inverses.map(x => {
    const pin = x.name === I.unit_name ? {name:x.name,...I.candidate_unit58} : x.after;
    return {name:x.name,parent:x.after,candidate:pin,changed_from_4010:x.name === I.unit_name};
  });
  need(rows.filter(x=>x.changed_from_4010).length===1, "only current unit58 replaced");
  for (const row of rows)
    if (!row.changed_from_4010) need(equal(row.parent,row.candidate), "current complete unit retained: "+row.name);
  const componentRaw = encode(out);
  const units = {
    schema:"heptatorch.f64.mean-noad.complete-64-unit-inputs.v1",
    parent_component:I.parent_component,parent_source_return:I.parent_source_return,
    component:{path:I.component_path,...H.identity(componentRaw)},
    core_functions:4011,native_definitions:4039,global_exports:4022,
    main_calls:45379,main_external_calls:31812,probe_calls:45387,probe_external_calls:31819,
    counts_are_source_delta_expectations_pending_complete_constructor:true,
    complete_units:rows,
    unchanged_current_4010_units:63,
    actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false
  };
  return {
    component:{path:I.component_path,...H.identity(componentRaw),raw:componentRaw},
    complete_units:{path:I.complete_units_path,...H.identity(encode(units)),raw:encode(units)},
    checks,
    source_only:true,
    actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false
  };
}

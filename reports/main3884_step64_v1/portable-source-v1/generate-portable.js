function generateStep64_3884PortableSource(input, identity) {
  const checks=[],ledgers=[],files={}; const need=(v,m)=>{checks.push({check:m,pass:!!v});if(!v)throw Error(m);};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const P=input.original_sources, C=input.identities;
  for(const [name,row] of Object.entries(P))need(same(identity(row.raw),row.identity),"whole original Python "+name);
  const pyPin=p=>'dict(bytes='+p.bytes+', sha256="'+p.sha256+'")';
  function derive(name,work){
    const before=P[name].raw,steps=[];let raw=before;
    function edit(a,b,count){
      need(a!==b&&a.length>0,"nonempty distinct "+name+" edit");
      const positions=[];for(let i=raw.indexOf(a);i>=0;i=raw.indexOf(a,i+a.length))positions.push(i);
      need(positions.length===count,"exact "+name+" edit population "+steps.length);
      const prev=raw;raw=raw.split(a).join(b);
      const afterPositions=positions.map((p,i)=>p+i*(b.length-a.length));
      let inverse="",cursor=0;for(const p of afterPositions){need(raw.slice(p,p+b.length)===b,"coordinate exact "+name);inverse+=raw.slice(cursor,p)+a;cursor=p+b.length;}inverse+=raw.slice(cursor);
      need(inverse===prev,"coordinate inverse "+name);
      const global=raw.split(b).join(a);
      need(global===prev,"global inverse "+name);
      steps.push({ordinal:steps.length,before:a,after:b,count,before_offsets:positions,after_offsets:afterPositions,before_source:identity(prev),after_source:identity(raw),global_inverse:true,coordinate_inverse:true});
    }
    work(edit,()=>raw);
    let inverse=raw;for(const s of steps.slice().reverse())inverse=inverse.split(s.after).join(s.before);
    need(inverse===before,"whole Python global inverse "+name);
    files[name]=raw;ledgers.push({path:name,complete_before:before,complete_after:raw,before:identity(before),after:identity(raw),edits:steps,whole_inverse:true});
  }
  const helpers=String.raw`def replay_body_edits(row, basis):
    need(basis == row["complete_before"].encode("ascii"), "entire donor basis body")
    current, events = basis, []
    for ordinal, edit in enumerate(row["edits"]):
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        need(before and before != after and edit["ordinal"] == ordinal
             and pin(current) == edit["before_source"], "ordered full donor source edit")
        positions = []
        at = current.find(before)
        while at >= 0:
            positions.append(at)
            at = current.find(before, at + len(before))
        need(len(positions) == edit["count"] and positions == edit["before_offsets"],
             "complete donor edit occurrence census")
        previous = current
        current = current.replace(before, after)
        after_positions = [p + i * (len(after) - len(before)) for i, p in enumerate(positions)]
        need(after_positions == edit["after_offsets"] and pin(current) == edit["after_source"],
             "complete changed donor source identity and coordinates")
        need(current.replace(after, before) == previous, "whole donor global inverse")
        pieces, cursor = [], 0
        for start in after_positions:
            need(current[start:start + len(after)] == after, "exact donor inverse range")
            pieces.extend((current[cursor:start], before))
            cursor = start + len(after)
        pieces.append(current[cursor:])
        need(b"".join(pieces) == previous, "whole donor coordinate inverse")
        events.append(dict(ordinal=ordinal, before=pin(previous), after=pin(current),
                           occurrences=len(positions), global_inverse=True, coordinate_inverse=True))
    need(current == row["complete_after"].encode("ascii"), "complete derived donor result")
    return current, events

`;
  const composeBody=String.raw`def compose(parent, output, inputs):
    composition = document(inputs["composition.json"])
    facts = document(inputs["parent-facts.json"])
    current_facts = document(inputs["facts.json"])
    donors = document(inputs["donor-inputs.json"])
    old = read(parent)
    need(pin(old) == PARENT and facts["source"] == PARENT, "whole exact current3870 parent")
    need(composition["schema"] == "heptatorch.current3884-step64.component.v1"
         and composition["parent"] == PARENT and composition["parent_functions"] == 3870
         and composition["functions"] == 3884 and composition["new_protocol"] == "HTOPT067"
         and composition["protocol_magic_decimal"] == "3978420459511174216"
         and composition["legacy_protocols_unchanged"] == ["HTOPT064", "HTOPT065", "HTOPT066"],
         "entire fixed scalar67 component and unchanged three prior protocol domains")
    need(current_facts["source"] == SOURCE and pin(encode(current_facts)) == CURRENT_FACTS_CANONICAL,
         "whole current facts retain separate raw and canonical JSON identities")
    B = module(HERE / "checkers/basis-dense-builder.py", "step64_original_dense")
    S = module(HERE / "checkers/basis-source-checker.py", "step64_original_source")
    A = module(HERE / "checkers/basis-ssa-slot-checker.py", "step64_original_ssa")
    before = B.parse_source(old)
    need(before["functions"] == 3870 and list(before["definitions"]) ==
         [row["name"] for row in facts["core"]], "all3870 current names and order")
    fact_by_name = {row["name"]: row for row in facts["core"]}
    need(len(fact_by_name) == len(facts["core"]) == 3870, "unique entire parent fact population")
    for name, body in before["definitions"].items():
        need(pin(body) == fact_by_name[name]["body"] and
             [list(x) for x in before["signatures"][name]] ==
             [[t.encode("ascii") for t in x] for x in fact_by_name[name]["ABI"]],
             "whole original body and ABI: " + name)
    need(old.startswith(composition["old_header_preserved"].encode("ascii")),
         "complete original aggregate header retained")
    need(donors["donor_publication"] == composition["donor_publication"]
         and set(donors["complete_donor_files"]) == set(composition["donor_files"])
         and len(composition["donor_files"]) == 39, "fixed complete39 donor inputs")
    for name, wanted in composition["donor_files"].items():
        row = donors["complete_donor_files"][name]
        need(row["blob_sha"] == wanted["blob_sha"] and row["ref"] == composition["donor_publication"]
             and pin(row["raw"].encode("ascii")) == {k:wanted[k] for k in ("bytes", "sha256")}
             and row["identity"] == {k:wanted[k] for k in ("bytes", "sha256")},
             "entire fixed original donor: " + name)
    need(set(donors["parent_complete_basis"]) == set(composition["complete_original_basis_identities"])
         and len(composition["complete_original_basis_identities"]) == 19,
         "complete nineteen original current basis bodies")
    for name, wanted in composition["complete_original_basis_identities"].items():
        row = donors["parent_complete_basis"][name]
        need(before["definitions"][name] == row["raw"].encode("ascii")
             and pin(before["definitions"][name]) == wanted == row["identity"]
             and fact_by_name[name] == row["complete_parent_fact"],
             "whole current basis and exact original fact: " + name)
    need(len(composition["complete_direct_dependency_facts"]) == 68
         and len({row["name"] for row in composition["complete_direct_dependency_facts"]}) == 68,
         "complete68 direct original dependency fact population")
    for row in composition["complete_direct_dependency_facts"]:
        need(row == fact_by_name[row["name"]], "whole direct dependency body and ABI: " + row["name"])
    order = composition["append_order"]
    need(len(order) == len(set(order)) == len(composition["complete_additions"]) == 14
         and set(order) == set(composition["complete_additions"])
         and [r["name"] for r in composition["complete_derivations"]] == order,
         "complete fourteen ordered nonduplicated new functions")
    derivations = []
    for row in composition["complete_derivations"]:
        name = row["name"]
        expected = composition["complete_additions"][name].encode("ascii")
        donor = donors["complete_donor_files"][row["donor_path"]]["raw"].encode("ascii")
        need(expected == donor == row["complete_after"].encode("ascii") and name not in before["definitions"],
             "complete unmodified donor addition: " + name)
        if "basis" in row:
            result, events = replay_body_edits(row, before["definitions"][row["basis"]])
            need(result == expected, "complete donor derivation reproduced: " + name)
            derivations.append(dict(name=name, basis=row["basis"], whole_body=pin(result), edits=events))
        else:
            literal = donors["complete_donor_files"]["compose.py"]["raw"].encode("ascii")
            start, size = row["literal_offset"], row["literal_bytes"]
            need(pin(literal) == row["literal_source"] and literal[start:start + size] == expected
                 and size == len(expected) and literal.count(expected) == 1,
                 "whole original literal-source donor function: " + name)
            derivations.append(dict(name=name, literal_source=pin(literal),
                                    literal_offset=start, literal_bytes=size, whole_body=pin(expected)))
    dispatch = composition["complete_dispatch_edits"]
    need([r["name"] for r in dispatch] == ["entry", "frame_valid"]
         and set(composition["complete_old_dispatchers"]) ==
             set(composition["complete_replacements"]) == {"entry", "frame_valid"},
         "only the two complete public protocol dispatchers")
    for row in dispatch:
        name = row["name"]
        need(before["definitions"][name] == composition["complete_old_dispatchers"][name].encode("ascii"),
             "whole parent dispatcher before replacement")
        result, events = replay_body_edits(row, before["definitions"][name])
        need(result == composition["complete_replacements"][name].encode("ascii")
             == donors["complete_donor_files"]["source-v3/functions/" + name + ".hepta"]["raw"].encode("ascii"),
             "entire fixed donor dispatcher")
        derivations.append(dict(name=name, whole_body=pin(result), edits=events))
    edits = [dict(name=row["name"], before=row["complete_before"], after=row["complete_after"]) for row in dispatch]
    core, coordinates = replace_bodies(old, edits, "before", "after")
    suffix = b"".join(composition["complete_additions"][name].encode("ascii") for name in order)
    need(pin(suffix) == composition["append_identity"], "complete14 original donor suffix")
    current = core + suffix
    need(pin(current) == SOURCE and current.endswith(suffix), "exact complete3884 source")
    restored, _ = replace_bodies(core, edits, "after", "before")
    need(restored == old, "entire original3870 global inverse")
    pieces, cursor = [], 0
    for row in coordinates:
        edit = next(e for e in edits if e["name"] == row["name"])
        at, size = row["after_offset"], row["after_bytes"]
        need(core[at:at + size] == edit["after"].encode("ascii"), "exact whole dispatcher inverse coordinate")
        pieces.extend((core[cursor:at], edit["before"].encode("ascii")))
        cursor = at + size
    pieces.append(core[cursor:])
    need(b"".join(pieces) == old, "entire original3870 coordinate inverse")
    after = B.parse_source(current)
    need(after["functions"] == 3884 and list(after["definitions"]) == list(before["definitions"]) + order,
         "all3884 complete function definitions and exact append order")
    changed_names = [name for name in before["definitions"]
                     if after["definitions"][name] != before["definitions"][name]]
    need(changed_names == ["entry", "frame_valid"], "exact two changed original full bodies in source order")
    for name in before["definitions"]:
        need(after["signatures"][name] == before["signatures"][name], "all3870 original ABIs retained")
        if name not in changed_names:
            need(after["definitions"][name] == before["definitions"][name], "all3868 other complete bodies retained")
    for name, text in {**composition["complete_replacements"], **composition["complete_additions"]}.items():
        need(after["definitions"][name] == text.encode("ascii"), "whole frozen final body: " + name)
    need([row["name"] for row in current_facts["core"]] == list(after["definitions"]),
         "complete ordered new source facts")
    for ordinal, (name, body) in enumerate(after["definitions"].items()):
        call_names = [v.decode("ascii") for v in B.CALL.findall(body)]
        actual = dict(name=name, ordinal=ordinal, body=pin(body),
                      header=body[:body.index(b"\n") + 1].decode("ascii"),
                      ABI=[[v.decode("ascii") for v in part] for part in after["signatures"][name]],
                      instructions=body.count(b" = "), blocks=len(re.findall(rb"^block ", body, re.M)),
                      calls=[[target, call_names.count(target)] for target in sorted(set(call_names))],
                      call_sites=len(call_names))
        need(actual == current_facts["core"][ordinal], "complete independently recomputed current fact: " + name)
    support = {"rng03": B.parse_source(inputs["rng03.hepta"], unit=True),
               "owners": B.parse_source(inputs["owners.hepta"], unit=True)}
    need(support["rng03"]["functions"] == 18 and support["owners"]["functions"] == 10
         and len(support["owners"]["imports"]) == 21
         and composition["Owner_source"] == OWNER and composition["RNG_source"] == RNG,
         "entire original support functions and21 Owner imports")
    rows = []
    for scope, parsed in {"aggregate": after, **support}.items():
        for name, body in parsed["definitions"].items():
            S.check_function(name, body)
            highest = A.highest_slot(body)
            need(highest <= 2047, "original SSA ceiling: " + scope + "::" + name)
            rows.append(dict(scope=scope, function=name, whole_body=pin(body),
                             highest_ssa_slot=highest, original_structural_checker=True))
    calls = scoped_calls({"aggregate": after, **support})
    need(sum(row["calls"] for row in calls) == 43559
         and sum(row["calls"] for row in calls if row["scope"] == "aggregate") == 43454,
         "all actual core and scoped source call sites")
    stage = dict(name="scalar67-step-word", before=PARENT, after=SOURCE, coordinates=coordinates,
                 suffix=pin(suffix), global_inverse=True, coordinate_inverse=True)
    write(output / "aggregate.hepta", current)
    write(output / "composition.json", encode(dict(source=SOURCE, stages=[stage],
                                                   complete_body_derivations=derivations)))
    need(read(parent) == old, "entire parent remains unchanged")
    for name, raw in inputs.items():
        need(read(HERE / name) == raw and stat.S_IMODE((HERE / name).stat().st_mode) == 0o644,
             "all immutable source package files remain unchanged")
    report = dict(
        schema="heptatorch.main3884-step64.actual-Python-source-admission.v1",
        status="PASS_COMPLETE_3884_STEP64_CPYTHON_SOURCE_ONLY",
        parent=PARENT, source=SOURCE, functions=3884, parent_functions=3870,
        unchanged_parent_functions=3868, changed_parent_functions=changed_names,
        added_functions=order, complete_stage_inverses=[stage],
        complete_original_donor_derivations=derivations, complete_parent_inverse=True,
        all_original_ABIs_preserved=True, complete_current_facts_recomputed=True,
        parent_facts_raw=pin(inputs["parent-facts.json"]),
        current_facts_raw=pin(inputs["facts.json"]),
        current_facts_canonical=pin(encode(current_facts)),
        complete_original_source_and_SSA_checks=rows, complete_scoped_calls=calls,
        complete_support=dict(owners=OWNER, rng03=RNG, Owner_imports=21),
        source_inputs={n:pin(r) for n,r in sorted(inputs.items())},
        original_native_limits=composition["original_native_limits"],
        original_packing_limits=composition["original_packing_limits"],
        original_Python_checkers_executed=True, complete_source_inputs_unchanged=True,
        all_original_case_objects_unchanged=True, original_Adam16_gate_unchanged=True,
        original_protocols_64_65_66_unchanged=True, new_protocol="HTOPT067",
        step_domain=composition["step_domain"],
        previous_four_platform_math_differences_preserved=composition["prior_four_platform_math_differences_identity"],
        compiler_executed=False, linker_executed=False, HIA_executed=False, native_executed=False,
        Torch_executed=False, partition_64_objects_verified=False, native_image=None,
        previous_numerical_qualification_transferred=False, qualification="HOLD")
    raw = encode(report)
    write(output / "source-admission.json", raw)
    parts = write_report_parts(output, "source-admission.json", raw)
    return report, parts

`;
  derive("compose.py",(edit,get)=>{
    edit('"""Compose the fixed c55d runtime with frozen wide Adam components; source only."""','"""Compose the fixed3870 runtime with original scalar67 step-word bodies; source only."""',1);
    for(const [key,pin] of [["PARENT",C.parent],["SOURCE",C.source],["COMPONENT",C.component],["FACTS",C.parent_facts],["DONORS",C.donors]]){
      const line=get().split("\n").find(x=>x.startsWith(key+" = "));
      edit(line,key+" = "+pyPin(pin),1);
    }
    edit("OWNER = ", "CURRENT_FACTS = "+pyPin(C.current_facts)+"\nCURRENT_FACTS_CANONICAL = "+pyPin(C.current_facts_canonical)+"\nOWNER = ",1);
    edit('"heptatorch.current-c55d-wide-adam.source-lock.v1"','"heptatorch.main3884-step64.source-lock.v1"',1);
    edit('"donor-inputs.json": DONORS, "owners.hepta": OWNER, "rng03.hepta": RNG,','"donor-inputs.json": DONORS, "facts.json": CURRENT_FACTS,\n        "owners.hepta": OWNER, "rng03.hepta": RNG,',1);
    edit('need(len(done) == 3898, "all3870+18+10 complete scoped functions")','need(len(done) == 3912, "all3884+18+10 complete scoped functions")',1);
    const start=get().indexOf("def compose(parent, output, inputs):"),end=get().indexOf("def main():",start);
    need(start>=0&&end>start,"whole original compose boundary");
    edit(get().slice(start,end),helpers+composeBody,1);
    edit('functions=3870, source_report=parts["whole"],','functions=3884, source_report=parts["whole"],',1);
    edit('"heptatorch.current-c55d-wide-adam.source-failure.v1"','"heptatorch.main3884-step64.source-failure.v1"',1);
  });
  derive("partition.py",(edit,get)=>{
    edit('"""Reproduce the fixed wide Adam3870 63-unit source plan; streamed native qualification remains separate."""','"""Reproduce the fixed step-word3884 63-unit source plan; streamed native qualification remains separate."""',1);
    edit('len(PLAN_RAW) == 2336530 and build.sha(PLAN_RAW) == "7028754f749c04a1f496b9f26598edc69ef6e43d012f0579019b5a8f390e039d"','len(PLAN_RAW) == '+C.plan.bytes+' and build.sha(PLAN_RAW) == "'+C.plan.sha256+'"',1);
    edit('"whole frozen wide Adam3870 complete63 emitted source plan"','"whole frozen step-word3884 complete63 emitted source plan"',1);
    edit('{"bytes":12638503,"sha256":"a7f0b9c2bb670dd1cf950f880b58a8c6c8d1d1b0df16637b41a1f19a6289635d"}',JSON.stringify(C.source),1);
    edit('PLAN["complete_function_count"] == 3870','PLAN["complete_function_count"] == 3884',1);
    edit('PLAN["total_native_defined_functions"] == 3898','PLAN["total_native_defined_functions"] == 3912',1);
    edit('len(assigned) == 3870','len(assigned) == 3884',1);
    edit('total_definitions == 3898 and total_calls == 43366','total_definitions == 3912 and total_calls == 43559',1);
    edit('external_calls == 39504','external_calls == 40265',1);
  });
  derive("prepare.py",(edit,get)=>{
    edit('"""Prepare exact current c55d -> wide Adam3870 source and check all63 units; start no native processes."""','"""Prepare exact current3870 -> step-word3884 source and check all63 units; start no native processes."""',1);
    edit(get().split("\n").find(x=>x.startsWith("COMPOSER = ")),"COMPOSER = "+JSON.stringify(identity(files["compose.py"])),1);
    const start=get().indexOf("PARENT_PARTS = "),end=get().indexOf("\nPHYSICAL = ",start);
    edit(get().slice(start,end),"PARENT_PARTS = "+JSON.stringify(input.parent_parts,null,2),1);
    for(const [a,b] of [
      ["fixed_wide3870_composer","fixed_step3884_composer"],
      ["frozen c55d parent part","frozen3870 parent part"],
      ["whole c55d parent before source composition","whole3870 parent before source composition"],
      ["PASS_COMPLETE_3870_WIDE_ADAM_CPYTHON_SOURCE_ONLY","PASS_COMPLETE_3884_STEP64_CPYTHON_SOURCE_ONLY"],
      ["actual complete3870 source composition","actual complete3884 source composition"],
      ["fixed_wide3870_partition","fixed_step3884_partition"],
      ["main-wide-adam3870-complete-v1","main-step64-3884-complete-v1"],
      ["main_wide_adam3870_v1","main_step64_3884_v1"],
      ['partition_report["functions"] == 3870','partition_report["functions"] == 3884'],
      ['partition_report["complete_source_call_sites"] == 43366','partition_report["complete_source_call_sites"] == 43559'],
      ['partition_report["predicted_external_source_call_sites"] == 39504','partition_report["predicted_external_source_call_sites"] == 40265'],
      ['build_report["functions"] == 3870','build_report["functions"] == 3884'],
      ["heptatorch.main3870-wide-adam.complete-CPython-source-preparation.v1","heptatorch.main3884-step64.complete-CPython-source-preparation.v1"],
      ["PASS_WIDE_ADAM3870_CPYTHON_SOURCE_AND63_CHECK_ONLY","PASS_STEP_WORD3884_CPYTHON_SOURCE_AND63_CHECK_ONLY"],
      ['"source":C.SOURCE,"functions":3870','"source":C.SOURCE,"functions":3884'],
      ['"source_external_call_prediction":39504','"source_external_call_prediction":40265'],
      ['"functions":3870,"units":63','"functions":3884,"units":63'],
      ["heptatorch.main3870-wide-adam.source-preparation-failure.v1","heptatorch.main3884-step64.source-preparation-failure.v1"]
    ])edit(a,b,1);
  });
  files["build_portable.py"]=P["build_portable.py"].raw;
  need(same(identity(files["build_portable.py"]),P["build_portable.py"].identity),"entire original portable builder unchanged");
  need(files["partition.py"].includes("original_global_prediction_accepted = external_calls < 32768"),"original strict global bound kept false");
  need(files["prepare.py"].includes("finally:\n            sys.argv = original_argv"),"same-process argv restoration kept");
  need(files["compose.py"].includes('pin(encode(current_facts)) == CURRENT_FACTS_CANONICAL'),"canonical facts identity separate from raw identity");
  need(files["compose.py"].includes('need(highest <= 2047')&&files["compose.py"].includes('signature[0]')&&files["compose.py"].includes('signature[1]'),"original complete structural SSA and typed call checks retained");
  return {schema:"heptatorch.main3884-step64.portable-source-generation.v1",status:"PASS_COMPLETE_SOURCE_GENERATION_ONLY",files,complete_python_derivations:ledgers,checks,check_count:checks.length,Python_executed:false,compiler_executed:false,native_executed:false,Torch_executed:false,native_image:null,qualification:"HOLD"};
}
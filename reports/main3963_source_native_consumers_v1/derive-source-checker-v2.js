function deriveUnified3963SourceChecker(I,U,G,D) {
 D.check(I.before,I.before_pin,"original source checker");
 D.check(I.contract_raw,I.contract_pin,"new source contract");
 D.check(I.helpers,I.helpers_pin,"complete source extension");
 D.check(I.snippets_raw,I.snippets_pin,"physical-parts source insertions");
 const C=JSON.parse(I.contract_raw),S=JSON.parse(I.snippets_raw);
 const E=D.editor(I.before,I.before_pin);
 E.population({"3960":"3963","3988":"3991","3971":"3974","44405":"44529","31812":"31933","3989":"3992","3972":"3975","44413":"44537","31819":"31940"});
 E.many("main3908_unified_f64_headroom_v1","main3908_unified_f64_cumsum_v1","independent source namespace");
 E.once("heptatorch.unified-training3963.source-contract.v1",C.schema,"independent source contract schema");
 E.once("main3908-unified-training-headroom-v1",C.profile,"independent source profile");
 E.once('CONTRACT = {"bytes":56858,"sha256":"909c6c3b001b9fb4a666983d3a43117f372bb994ef85752d49811e403dcda777"}',
        "CONTRACT = "+JSON.stringify(D.simple(I.contract_pin)),"exact new whole contract");
 E.once('SOURCE = {"bytes":13070319,"sha256":"611b4dbf98bfe91db3c6cf91607b2b8c25431b058cef689564eb57a293002dea"}',
        "SOURCE = "+JSON.stringify(C.source),"exact new whole image source");
 E.once('"changed_units":58,"whole_unchanged_units":6','"changed_units":4,"whole_unchanged_units":60',"four unit changes");
 const begin=E.get().indexOf('    need(C["packing_strategy"]');
 const end=E.get().indexOf('    units, parts =',begin);
 D.need(begin>=0&&end>begin,"entire original strategy predicate");
 const parentKeys=["immediate_parent_contract","immediate_parent_checker","ancestor_model","ancestor_plan_manifest","tracked_cumsum_component","source_interface"];
 const parentGuard="    need("+parentKeys.map(k=>'C['+JSON.stringify(k)+'] == '+D.python(C[k])).join("\n         and ")+',\n         "exact two-layer ancestor and corrected nine-body component identities")\n';
 E.once(E.get().slice(begin,end),'    need(C["packing_strategy"] == '+D.python(C.packing_strategy)+',\n         "one exact unchanged-placement strategy and all original hard bounds")\n'+parentGuard,"complete packing and two-layer lineage predicate");
 E.once("len(parts) == 18","len(parts) == 20","twenty physical aggregate pieces");
 E.once('== 82,','== 84,',"unique64 plus20 source paths");
 E.once('"complete unique64 units and18 raw aggregate pieces"','"complete unique64 units and20 raw aggregate pieces"',"complete source pieces label");
 E.once('str(i).zfill(4) + ".txt" for i in range(18)','str(i).zfill(5) + ".utf8" for i in range(20)',"actual storage names");
 E.many("range(18)","range(20)","all20 aggregate ordinals");
 E.many("750000","675000","actual bounded physical-parts cap");
 E.once("\ndef run(output):","\n"+I.helpers+"\n"+S.read_saved_parts+"def run(output):","full original3960 SOURCE runner and immediate inverse helpers");
 const aggregate='        aggregate = b"".join(bind(p) for p in C["aggregate_parts"])\n        need(identity(aggregate) == SOURCE, "whole source reassembled exactly once")\n';
 E.once(aggregate,S.aggregate,"complete root storage/interface binding");
 const p0=E.get().indexOf('        pm = decode(bind(C["complete_plan_manifest"]))');
 const p1=E.get().indexOf("        plan = decode(plan_raw)\n",p0)+"        plan = decode(plan_raw)\n".length;
 D.need(p0>=0&&p1>p0,"whole original saved plan block");
 E.once(E.get().slice(p0,p1),S.plan,"all seven physical plan parts and EOF");
 E.once("prior_definitions, prior_signatures, prior_units = {}, {}, {}",
        "prior_definitions, prior_signatures, prior_units, prior_placements = {}, {}, {}, {}","retain every actual parent placement");
 E.once('                prior_signatures[name] = old["signatures"][name]',
        '                prior_signatures[name] = old["signatures"][name]\n                prior_placements[name] = old_pin["name"]',"complete original placement map");
 E.once("len(prior_definitions) == len(original_order) == 3940","len(prior_definitions) == len(original_order) == 3960","entire immediate parent population");
 E.once("len(set(original_order)) == 3940","len(set(original_order)) == 3960","unique immediate parent order");
 E.once('"entire original3940 inverse"','"entire immediate3960 inverse before complete3940 ancestor execution"',"two complete inverse layers");
 E.once('len(model["changed_original"]) == 25 and len(model["new_functions"]) == 20',
        'len(model["changed_original"]) == 6 and len(model["new_functions"]) == 3',"exact six replacements and three additions");
 E.once('"only twenty declared new native functions"','"only three declared new native functions"',"exact additions label");
 const a0=E.get().indexOf('        alias = "f64leafviewad_previous_node_valid_v1"');
 const a1=E.get().indexOf('        for name in model["changed_original"]:',a0);
 D.need(a0>=0&&a1>a0,"entire original alias predicate");
 E.once(E.get().slice(a0,a1),'        alias = "f64leafviewad_previous_node_valid_v1"\n        need(current["definitions"][alias] == prior_definitions[alias],\n             "complete inherited3940 alias remains byte-identical to3960")\n',"immediate alias equality plus original ancestor alias gate");
 const q='        Q = source_module(C["probe_composer"], "unified3963_original_probe_composer")\n';
 E.once(q,S.two_layers+q,"whole immediate inverse then unchanged full ancestor source gate");
 E.once('        report["actual_native_qualification"] = "HOLD"\n','        report["actual_native_qualification"] = "HOLD"\n        validate_two_layer_source_report(report,C)\n',"validate the producer complete two-layer report");
 D.need(E.get().includes('status="PASS_COMPLETE3963_SOURCE_ONLY"'),"new source-only result identity");
 D.need(E.get().includes("44537")&&E.get().includes("31940")&&E.get().includes("strict_limit=32768"),"separate corrected probe strict census");
 return E.finish("tools/current_runtime/main3908_unified_f64_cumsum_v1/check_source.py");
}

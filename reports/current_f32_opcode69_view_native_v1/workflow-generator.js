return (function generateWorkflow(original, producerInputs, applicationInputs, identity, derive) {
 const specs=[];let current=original;
 function edit(before,after,label,expectedCount) {
  const count=current.split(before).length-1;
  if(expectedCount!==undefined&&count!==expectedCount)throw Error(label+" expected "+expectedCount+" got "+count);
  const d=derive(current,[[before,after,count,label]],identity);current=d.current_text;specs.push([before,after,count,label]);
 }
 edit('"name": "HIA exact3204 and3205 bounded F32 native and AVX2 reference"','"name": "HIA original13 F32 opcode69 view3206 native and AVX2 reference"',"dedicated workflow label",1);
 for(const [before,after] of [
 ["current_f32_small_reduce_validation_v1","current_f32_opcode69_view_validation_v1"],
 ["current_f32_small_reduce_cold_v1","current_f32_opcode69_view_cold_v1"],
 ["current_f32_small_reduce_native_v1","current_f32_opcode69_view_native_v1"],
 ["current-f32-small-reduce-cold","current-f32-opcode69-view-cold"],
 ["current-f32-small-reduce-native","current-f32-opcode69-view-native"]
 ])edit(before,after,"dedicated paths "+before);
 edit('      - "tools/current_runtime/current_f32_small_reduce_order_v1/**"\n','      - "tools/current_runtime/current_f32_small_reduce_order_v1/**"\n      - "tools/current_runtime/current_f32_opcode69_view_v1/**"\n',"new source component trigger",1);
 edit('"name": "Checkout the three complete current source and cold packages"','"name": "Checkout the complete original and opcode69 source cold and native packages"',"complete checkout label",1);
 const oldSparse=`            /tools/current_runtime/current_f32_small_reduce_order_v1/
            /tools/current_runtime/current_f32_opcode69_view_validation_v1/
            /tools/current_runtime/current_f32_opcode69_view_cold_v1/
            /.github/workflows/hia-current-f32-opcode69-view-cold.yml
            /tests/current_f32_opcode69_view_native_v1/
            /.github/workflows/hia-current-f32-opcode69-view-native.yml
`;
 const newSparse=`            /tools/current_runtime/current_f32_small_reduce_order_v1/
            /tools/current_runtime/current_f32_small_reduce_validation_v1/
            /tools/current_runtime/current_f32_small_reduce_cold_v1/
            /tools/current_runtime/current_f32_opcode69_view_v1/
            /tools/current_runtime/current_f32_opcode69_view_validation_v1/
            /tools/current_runtime/current_f32_opcode69_view_cold_v1/
            /tests/current_f32_opcode69_view_native_v1/
            /.github/workflows/hia-current-f32-opcode69-view-native.yml
`;
 edit(oldSparse,newSparse,"all original44 producer and17 application paths",1);
 const expected=[...current.matchAll(/^          expected = (\{[^\n]+\})$/gm)];
 if(expected.length!==2)throw Error("two exact whole pin maps");
 if(Object.keys(JSON.parse(expected[0][1])).length!==22||Object.keys(JSON.parse(expected[1][1])).length!==17)throw Error("old complete pin census");
 edit(expected[0][1],JSON.stringify(producerInputs),"all44 exact complete producer pins",1);
 edit(expected[1][1],JSON.stringify(applicationInputs),"all17 exact complete application pins",1);
 edit("assert len(expected) == 22","assert len(expected) == 44","complete producer input census",1);
 edit("PASS_COMPLETE22_CURRENT_AND625_FIXED_INPUTS_AND_ARCHIVE_INVERSE","PASS_COMPLETE44_CURRENT_AND625_FIXED_INPUTS_AND_ARCHIVE_INVERSE","complete additional inputs status",1);
 edit('"name": "Reexecute the exact registered3128 to3204 to3205 source lineage"','"name": "Reexecute exact registered3128 to3204 to3205 and strict opcode69 view3206"',"complete source lineage label",1);
 const d=derive(original,specs,identity);
 const stages=[...d.current_text.matchAll(/^      -\n        "name": .+$/gm)].map(m=>m[0].split("\n")[1].trim());
 const oldStages=[...original.matchAll(/^      -\n        "name": .+$/gm)];
 if(stages.length!==12||oldStages.length!==12)throw Error("whole twelve original stages retained");
 if(/^    "env":/m.test(d.current_text)||!d.current_text.includes('"timeout-minutes": 360'))throw Error("original workflow budget/environment");
 return {...d,original_steps:oldStages.map(m=>m[0].split("\n")[1].trim()),current_steps:stages,
  original_baseline_checkout_unchanged:original.slice(original.indexOf('        "name": "Checkout all625'),original.indexOf('        "name": "Checkout the original fixed Hepta'))===d.current_text.slice(d.current_text.indexOf('        "name": "Checkout all625'),d.current_text.indexOf('        "name": "Checkout the original fixed Hepta'))};
});

function deriveMain3777PortableAdapters(input, identity) {
  const need=(ok,message)=>{if(!ok)throw new Error(message);};
  const original=input.complete_files;
  const partition=original.find(row=>row.path.endsWith("/partition.py")).content;
  const builder=original.find(row=>row.path.endsWith("/build_portable.py")).content;
  const planRaw=input.complete_plan_raw, plan=JSON.parse(planRaw);
  need(identity(planRaw).bytes===1093944&&identity(planRaw).sha256==="abb89dffc7bfcbdb64a444b1b93706b8a133ad9ab7b31ed1f82f5b9a7bf88888","exact actually emitted3777 plan");
  need(plan.complete_function_count===3777&&plan.units_planned===63&&plan.complete_grouping.complete_groups.length===61,"actual63 object plan");
  function derive(raw,operations) {
    let current=raw; const edits=[];
    for(const operation of operations) {
      const [before,after,count]=operation;
      const offsets=[];for(let at=0;(at=current.indexOf(before,at))>=0;at+=before.length)offsets.push(at);
      need(offsets.length===count,"exact original population: "+before);
      const changed=current.split(before).join(after), afterOffsets=[];let shift=0;
      for(const at of offsets){afterOffsets.push(at+shift);shift+=after.length-before.length;}
      need(changed.split(after).length-1===count&&changed.split(after).join(before)===current,"whole global inverse: "+before);
      let inverse=changed;
      for(let j=afterOffsets.length-1;j>=0;j--){const at=afterOffsets[j];need(inverse.slice(at,at+after.length)===after,"coordinate inverse source");inverse=inverse.slice(0,at)+before+inverse.slice(at+after.length);}
      need(inverse===current,"whole coordinate inverse: "+before);
      edits.push({before,after,occurrences:count,offsets,after_offsets:afterOffsets,original:identity(current),candidate:identity(changed)});
      current=changed;
    }
    let inverse=current;for(const row of [...edits].reverse())inverse=inverse.split(row.after).join(row.before);
    need(inverse===raw,"entire source inverse");
    return {complete_original:raw,complete_candidate:current,original:identity(raw),candidate:identity(current),complete_edits:edits,whole_forward_and_two_inverses:true};
  }
  const p=derive(partition,[
    ["3727","3777",4],["64-unit","63-unit",1],["complete64","complete63",1],
    ["1913694","1093944",1],
    ["5b4975cf4d4d2245ac91c040801ee12a51e456c1e979dc16f2a1929f2913198a","abb89dffc7bfcbdb64a444b1b93706b8a133ad9ab7b31ed1f82f5b9a7bf88888",1],
    ["11992049","12194906",1],
    ["98d165ad55f57230f8c56617aca23fde128e73682375fbddfc945ba818d36836","038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42",1],
    ['PLAN["units_planned"] == 64','PLAN["units_planned"] == 63',1],
    ["3755","3805",2],["len(frozen) == 62","len(frozen) == 61",1],
    ["sixty-two","sixty-one",1],['len(PLAN["unit_roster"]) == 64','len(PLAN["unit_roster"]) == 63',1],
    ["41525","42250",1],["34942","38026",1]
  ]);
  const b=derive(builder,[["eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e","09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19",1]]);
  need(p.complete_candidate.includes("external_calls < 32768"),"old strict prediction preserved");
  need(b.complete_candidate.replace("09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19","eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e")===builder,"every other original builder byte unchanged");
  return {schema:"heptatorch.main3777.portable-source-adapters.derivation.v1",status:"PASS_SOURCE_DERIVATION_ONLY",namespace:"tools/current_runtime/main3777_streamed_linker_source_v1",complete_files:{"partition.py":p.complete_candidate,"build_portable.py":b.complete_candidate},complete_derivations:{"partition.py":p,"build_portable.py":b},complete_actual_plan:identity(planRaw),Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
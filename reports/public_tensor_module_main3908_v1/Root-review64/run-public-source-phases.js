async function runRootModulePublicSourcePhase64(input, phase, readWhole, U, C, createCapture) {
  if (input.schema !== "heptatorch.module.Root64.public-source-input.v1" ||
      !["runtime","public"].includes(phase)) throw Error("fixed independent SOURCE phase required");
  const capture = createCapture(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096});
  let snapshot, value;
  const read = pin => capture.tool("whole-fixed-source",pin,readWhole);
  try {
    value = await capture.run(async () => {
      capture.required("complete-fixed-phase-input",{input,phase});
      const code = await read(input.program), fixed = await read(input.fixed_input);
      const replay = new Function(code+";return replayModuleStateFinal;")();
      return await replay(JSON.parse(fixed),phase,read,async(name,raw) => {
        capture.required("complete-original-source-output",{name,raw});
      });
    }, saved => {snapshot=saved;});
  } catch (error) {
    throw Object.assign(new Error("Root Module SOURCE phase stopped; complete original throw retained"),
      {complete_capture_raw:C.render(C.pack(snapshot||capture.snapshot()))});
  }
  const raw=JSON.stringify(value,null,2)+"\n", saved=C.render(C.pack(snapshot));
  if(value.status!=="PASS_COMPLETE_SOURCE_PHASE_ONLY"||value.phase!==phase||
     value.summary.source_checks!==(phase==="runtime"?146:950)||
     value.actual_CPython_executed!==false||value.actual_native_executed!==false||value.Torch_executed!==false)
    throw Object.assign(new Error("complete Module source phase scope mismatch"),{complete_original_raw:raw,complete_capture_raw:saved});
  return {complete_original_raw:raw,complete_capture_raw:saved,phase,source_checks:value.summary.source_checks,
    CPython_executed:false,native_executed:false,Torch_executed:false};
}

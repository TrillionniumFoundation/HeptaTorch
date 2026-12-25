async function runPortablePowerControllerReviewEntry(IO,H) {
  const pin={"path":"continuation/i64_tensor_power_v1/portable-workflow-v1/review_controller.js","blob_sha":"cb5d71593335d85ab09cc2962b7beb6cb21b6719","bytes":10957,"sha256":"ea6b77ce262e0042f064db4ca3971400bb8578bcce38acf2ef1a6ba447534300"};
  const raw=await IO.read(pin);
  const observed=H.identity(raw);
  for(const key of ["blob_sha","bytes","sha256"])if(observed[key]!==pin[key])throw Error("complete reviewer identity");
  const run=Function("return ("+raw+")")();
  return await run(p=>IO.read(p),raw=>H.identity(raw));
}

return async function(IO,H){
  const pin={"path":"continuation/main64_nll_public_api_component_v1/review_component.js","blob_sha":"5404ca73771e247b28246f2bd7bf93722fbfd92f","bytes":5424,"sha256":"ebedc0f28978d3fb915ce5040e7fa9100159d55b98839fcda5e6f1e27a3db775"};
  const raw=await IO.read(pin);
  const got=H.identity(raw);if(got.blob_sha!==pin.blob_sha||got.bytes!==pin.bytes||got.sha256!==pin.sha256)throw Error('NLL review program whole identity');
  return await Function('return ('+raw+'\n)')()(IO,H,{"path":"continuation/main64_nll_public_api_component_v1/review-input.json","blob_sha":"989f2b248667c1583db7b835c1af8540c3a962a6","bytes":9424,"sha256":"6236f38762a415a8013878c8631767f51fba9cfcc1903205a4f202840ee4626d"});
};

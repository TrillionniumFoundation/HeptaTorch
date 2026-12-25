return async function replayConvParametersDraftInterface(IO,H){
  const reviewer={"path":"continuation/main_f32_current86_conv_parameters_v1/draft-interface-v1/peer-independent-interface-review.js","blob_sha":"ced77b30d4878d01ed3867111a9e40298c6bcbac","bytes":38932,"sha256":"7a1d057fa492cda2b4c1d99a398467ef0e79adb93e201f8d2fdc5c0c62279554"};
  const finding={"path":"continuation/main_f32_current86_conv_parameters_v1/draft-interface-v1/peer-independent-interface-review.json","blob_sha":"0f0c1ee247240e711c0b996b9e1bdc05acb461b4","bytes":217588,"sha256":"0c01c4ca880e9cb6ce59faa693dbfba455a5348616481ef13b11fa8ea61b20a3"};
  async function whole(pin){const got=await IO.read(pin),raw=typeof got==='string'?got:got.raw;if(typeof raw!=='string')throw Error('whole UTF8 required');const id=H.identity(raw);for(const k of ['blob_sha','bytes','sha256'])if(id[k]!==pin[k])throw Error('complete fixed identity '+pin.path);return raw;}
  const program=await whole(reviewer),sealed=await whole(finding);
  const value=await Function(program)()(IO,H),raw=JSON.stringify(value,null,2)+'\n';
  if(raw!==sealed)throw Error('complete limited peer finding differs');
  const id=H.identity(raw);for(const k of ['blob_sha','bytes','sha256'])if(id[k]!==finding[k])throw Error('complete peer identity differs');
  return value;
};

return async function runSharedUAEntrySourceReview(IO,H) {
  const reviewer={"path":"continuation/main64_shared_ua_entry_source_v1/review_source.js","blob_sha":"151df4cfbf855ba8159ea22677a1e5b43e38b4e3","bytes":24862,"sha256":"ab33cffe62af92c298adad9fc7e2dfc114def14c5b239bc3f803c89ab45fedfc"};
  const finding={"path":"continuation/main64_shared_ua_entry_source_v1/complete-source-review.json","blob_sha":"f7aa249d14788fbb32bc9e30ce585169461fe481","bytes":610223,"sha256":"4848a5bea3add0dc6ec5372008bd1fa60c1c4942ce80fa3d5151e45a2021ba67"};
  const exact=(raw,pin)=>{const id=H.identity(raw);if(id.blob_sha!==pin.blob_sha||id.bytes!==pin.bytes||id.sha256!==pin.sha256)throw Error("complete sealed review identity "+pin.path);return raw;};
  const code=exact(await IO.read(reviewer),reviewer);
  const review=Function(code+";return reviewSharedUAEntrySource")();
  const result=await review(IO,H);
  const expected=exact(await IO.read(finding),finding);
  const actual=JSON.stringify(result,null,2)+"\n";
  if(actual!==expected)throw Error("complete shared-UA source review differs from sealed author result");
  return result;
};

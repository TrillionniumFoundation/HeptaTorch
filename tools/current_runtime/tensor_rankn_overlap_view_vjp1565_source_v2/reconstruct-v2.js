(function revise(U,parent,before,after,edits){
const need=(v,m)=>{if(!v)throw Error(m)};
need(U.pin(parent).git_blob_sha1==="6822fa96610d656705f99d36300dda49eb098e34","whole original1565 identity");
let text=before;for(const e of edits){need(text.split(e.before).length===2,"unique edit");text=text.replace(e.before,e.after)}need(text===after,"whole fill forward");
for(const e of [...edits].reverse()){need(text.split(e.after).length===2,"unique inverse");text=text.replace(e.after,e.before)}need(text===before,"whole fill inverse");
need(parent.split(before).length===2,"unique complete function");const candidate=parent.replace(before,after);need(candidate.replace(after,before)===parent,"whole parent inverse");
need(U.pin(candidate).git_blob_sha1==="cb27712233b401b9112c8e2c7c693a42720a7bef","whole revised candidate identity");return candidate;
})
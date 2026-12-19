async function replayMain3692SevenEntryDraft(readBlob, fixed, builderCode, identityCode, parserCode) {
  const identity=new Function(identityCode)().identity;
  const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
  if(!same(identity(identityCode),fixed.utilities.identity)||!same(identity(parserCode),fixed.utilities.parser)||!same(identity(builderCode),fixed.builder))throw Error("exact complete original utility/builder bytes");
  const P=new Function(parserCode+"\nreturn makeRetainProductionReviewPrimitives;")()(identity);
  const raws={};
  for(const [name,pin] of Object.entries(fixed.input_pins)){
    const raw=await readBlob(pin.blob);
    if(typeof raw!=="string"||!same(identity(raw),pin))throw Error("complete source input "+name);
    raws[name]=raw;
  }
  const out=new Function(builderCode+"\nreturn buildMain3692SevenEntryDraft;")()(raws,identity,P);
  for(const [name,raw] of Object.entries({draft:JSON.stringify(out.draft,null,2)+"\n",report:JSON.stringify(out.report,null,2)+"\n",fragment:out.fragment}))
    if(!same(identity(raw),fixed.expected[name]))throw Error("complete replay output mismatch "+name);
  return out;
}
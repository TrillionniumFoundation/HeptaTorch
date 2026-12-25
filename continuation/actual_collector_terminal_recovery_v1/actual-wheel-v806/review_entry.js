async function runActualWheelObservedReviewEntry(IO,H) {
 const input={"path":"continuation/actual_collector_terminal_recovery_v1/actual-wheel-v806/review-input.json","blob_sha":"e755fcafb972cbbba48b6df3e79b48533a57a895","bytes":7812,"sha256":"3c38607769b7c5ad2742abcf2af3b7d9cdbe501bbc9dd37de86c05e844d0a25c"};
 const program={"path":"continuation/actual_collector_terminal_recovery_v1/actual-wheel-v806/review_observed.js","blob_sha":"791b4c92f1aa7f02778b2be018eabd4143c34c7a","bytes":46187,"sha256":"4c4b5452689c9229438fdeaf46a2bff03dfb3706d93120272030e61ffeb46e97"};
 const raw=await IO.read(input),body=await IO.read(program);
 for (const [text,pin] of [[raw,input],[body,program]]) {
  const got=H.identity(text);
  if (!["blob_sha","bytes","sha256"].every(k=>got[k]===pin[k])) throw Error("complete fixed observed reviewer binding");
 }
 return await Function("return ("+body+")")()(IO,H,JSON.parse(raw));
}

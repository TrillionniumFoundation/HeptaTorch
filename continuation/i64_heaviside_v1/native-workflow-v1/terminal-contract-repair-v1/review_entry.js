async function runHeavisideTerminalContractEntry(IO,H) {
  const program={"path":"continuation/i64_heaviside_v1/native-workflow-v1/terminal-contract-repair-v1/review.js","blob_sha":"25740846c0fecd70b53ca0d890e2214e0708bae9","bytes":15527,"sha256":"dde749734440b846c7bd83c5d244c07338acc067f0ce8eed3b71e3b7b6c1b5b1"}, sealed={"path":"continuation/i64_heaviside_v1/native-workflow-v1/terminal-contract-repair-v1/complete-review.json","blob_sha":"28ce7e35eac18a6741b85737369a733a3a44a09c","bytes":146475,"sha256":"e9e4f6f70e143bd5ecbcd36fefa7894dfb19e726ff0580e3f5fea83100cf0104"};
  const raw=await IO.read(program), expected=await IO.read(sealed);
  const result=await Function(raw+";return runHeavisideTerminalContractReview")()(IO,H);
  const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
  if(JSON.stringify(canonical(result),null,2)+"\n"!==expected)throw Error("whole sealed terminal review mismatch");
  return result;
}

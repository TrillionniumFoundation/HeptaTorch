return function reconstruct(parent, completeInput, hash) {
  if (JSON.stringify(hash(parent)) !== JSON.stringify(completeInput.parent)) throw new Error("exact parent");
  let source=parent;
  for (const m of completeInput.changes) {
    if(source.split(m.before.text).length!==2) throw new Error("unique whole old body");
    source=source.replace(m.before.text,m.after.text);
  }
  const tail=Object.values(completeInput.added).join("");
  source+=tail;
  let inverse=source.slice(0,-tail.length);
  for(const m of [...completeInput.changes].reverse()) {
    if(inverse.split(m.after.text).length!==2) throw new Error("unique whole new body");
    inverse=inverse.replace(m.after.text,m.before.text);
  }
  if(inverse!==parent) throw new Error("whole parent inverse");
  const pin=hash(source),c=completeInput.candidate;
  for(const k of ["bytes","sha256","git_blob_sha1"]) if(pin[k]!==c[k]) throw new Error("candidate "+k);
  return source;
};

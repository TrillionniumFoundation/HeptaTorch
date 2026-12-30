function consumeStreamPart(index,bytes){
 const q=load("r54Original32V2PageReport"),p=q.parts[index],B=eval("("+load("byteTools")+")")(),S=eval("("+load("r54Original32StreamingSHA256Code")+")")();
 if(!p||p.part_index!==index||bytes.length!==p.raw.bytes||B.sha256(bytes)!==p.raw.sha256)throw Error("exact stream input");
 const prior=load("r54Original32V2StreamRecord:"+index);
 if(prior){if(prior.raw.bytes!==bytes.length||prior.raw.sha256!==B.sha256(bytes))throw Error("changed repeated stream part");return prior;}
 const before=load("r54Original32V2StreamState")||S.initial();if(before.n!==p.offset)throw Error("ordered contiguous stream");
 const after=S.update(before,bytes),row={part_index:index,offset:p.offset,raw:p.raw,before,after,prefix_sha256:S.finish(after),source_unchanged:q.source,decoded_result_not_constructed:true};
 store("r54Original32V2StreamState",after);store("r54Original32V2StreamRecord:"+index,row);
 return row;
}
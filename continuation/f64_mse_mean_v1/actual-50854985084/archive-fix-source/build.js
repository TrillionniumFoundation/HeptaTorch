function deriveMseArchiveSelection(U,G,input,readRaw,capture){
"use strict";
const checks=[];
function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw new Error(label);}
function pin(raw,path){return {path,blob_sha:G(raw,U),...U.identity(raw)};}
function equal(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function occurrences(raw,part){return raw.split(part).length-1;}
const before=readRaw(input.before);
need(equal(pin(before,input.before.path),input.before),"complete fixed workflow beforeimage");
let after=before;const edits=[];
for(const relative of input.remove){
 const old='              "'+relative+'",\n';
 need(occurrences(after,old)===1,"unique exact selected child "+relative);
 const offset=after.indexOf(old);after=after.slice(0,offset)+after.slice(offset+old.length);
 edits.push({label:"remove redundant child already covered by complete parent",offset,before:old,after:""});
}
const start='          source_paths = ',index=after.indexOf(start);
need(index>=0&&after.indexOf(start,index+1)<0,"one named archive selection");
const end=after.indexOf(']\n',index);need(end>index,"complete selected list");
const oldIndex=before.indexOf(start),oldEnd=before.indexOf(']\n',oldIndex);
const oldList=JSON.parse(before.slice(oldIndex+start.length,oldEnd+1));
const newList=JSON.parse(after.slice(index+start.length,end+1));
need(oldList.length===31&&newList.length===27,"31 selections become 27 complete selections");
need(equal(newList,oldList.filter(x=>!input.remove.includes(x))),"only four named children removed with original order");
for(const child of input.remove)need(newList.some(parent=>child.startsWith(parent+"/")),"removed child remains wholly covered "+child);
for(let i=0;i<newList.length;i++)for(let j=0;j<i;j++)need(newList[i]!==newList[j]&&!newList[i].startsWith(newList[j]+"/")&&!newList[j].startsWith(newList[i]+"/"),"remaining selections are distinct and do not overlap "+i+"/"+j);
let restored=after;
for(const edit of edits.slice().reverse())restored=restored.slice(0,edit.offset)+edit.before+restored.slice(edit.offset);
need(restored===before,"four inverse insertions restore every original workflow byte");
let forwarded=before;
for(const edit of edits){need(forwarded.slice(edit.offset,edit.offset+edit.before.length)===edit.before,"ordered forward exact old bytes");forwarded=forwarded.slice(0,edit.offset)+forwarded.slice(edit.offset+edit.before.length);}
need(forwarded===after,"four forward deletions reproduce complete afterimage");
need(occurrences(after,"manifest = helper.pack(target,roots,includes)")===occurrences(before,"manifest = helper.pack(target,roots,includes)")&&occurrences(before,"manifest = helper.pack(target,roots,includes)")>0,"all original pack calls remain exact");
const output={schema:"heptatorch.mse3991.archive-selection-source-derivation.v1",source_only:true,actual_Python:false,actual_archive:false,production_workflow_before:input.before,production_workflow_after:pin(after,input.before.path),complete_before:before,complete_after:after,ordered_edits:edits,original_selections:oldList,remaining_selections:newList,all_removed_sources_retained_by_selected_parent:true,archive_helper_changed:false,workflow_only_four_lines_removed:true,checks};
const raw=JSON.stringify(output,null,2)+"\n";capture("complete-source-derivation",raw);return raw;
}

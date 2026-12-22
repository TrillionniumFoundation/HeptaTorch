function deriveRetainedPermuteLayout(I,B,H) {
  const checks=[]; function need(v,m){checks.push({name:m,passed:!!v});if(!v)throw Error(m);}
  function id(raw,p){const a=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])need(a[k]===p[k],"identity "+p.path+" "+k);return a;}
  function structure(name,body){
    const h=/^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \([^\n]*\) effects\([^\n]*\) entry\(([^\n]*)\)\n/.exec(body);
    need(h&&h[1]===name&&body.endsWith("\nend\n"),"whole named entry "+name);
    const rows=[...body.matchAll(/^block ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\)$/gm)];
    const blocks=new Map(rows.map(r=>[r[1],r[2]?r[2].split(","):[]]));
    need(blocks.size===rows.length,"unique labels "+name);
    const defs=[...body.matchAll(/^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =/gm)].map(r=>r[1]);
    const params=rows.flatMap(r=>r[2]?r[2].split(",").map(x=>x.split(":")[0]):[]);
    need(new Set(defs.concat(params)).size===defs.length+params.length,"unique SSA "+name);
    need(rows.every(r=>!r[2]||r[2].split(",").length<=16),"max16 args "+name);
    need(rows.filter(r=>r[1]===h[3]).length===1&&blocks.get(h[3]).join(",")===h[2],"exact entry parameters "+name);
    for(const line of body.split("\n")){
      const jump=line.startsWith("  jump "),branch=line.startsWith("  branch ");
      if(!jump&&!branch)continue;
      const t=[...line.matchAll(/([A-Za-z_][A-Za-z0-9_]*)\(([^()]*)\)/g)];
      need(t.length===(jump?1:2),"whole branch syntax "+name);
      for(const q of t)need(blocks.has(q[1])&&blocks.get(q[1]).length===(q[2]?q[2].split(",").length:0),"target arity "+name+" "+q[1]);
    }
    return {blocks:blocks.size,SSA:defs.length+params.length};
  }
  const outputs=[],rows=[];
  for(const row of I.rows){
    const raw=B[row.unit.blob_sha];id(raw,row.unit);
    const expr=new RegExp("^fn "+row.name+"\\([^\\n]* entry\\([^\\n]+\\)\\n","m");
    const match=expr.exec(raw);need(!!match,"source entry exists "+row.name);
    const end=raw.indexOf("\nend\n",match.index);need(end>=0,"whole end "+row.name);
    const before=raw.slice(match.index,end+5);let after=before;const changes=[];
    structure(row.name,before);
    for(const e of row.edits){const pos=after.indexOf(e.before);need(pos>=0&&after.indexOf(e.before,pos+1)<0,"unique literal "+row.name);after=after.slice(0,pos)+e.after+after.slice(pos+e.before.length);changes.push({offset:pos,before:e.before,after:e.after});}
    const after_structure=structure(row.name,after);
    let inv=after;for(const e of changes.slice().reverse()){need(inv.slice(e.offset,e.offset+e.after.length)===e.after,"inverse literal "+row.name);inv=inv.slice(0,e.offset)+e.before+inv.slice(e.offset+e.after.length);}
    need(inv===before,"complete function inverse "+row.name);
    const output=raw.slice(0,match.index)+after+raw.slice(end+5);
    const inverse=output.slice(0,match.index)+before+output.slice(match.index+after.length);
    need(inverse===raw,"whole unit inverse "+row.name);
    need(raw.slice(0,match.index)===output.slice(0,match.index)&&raw.slice(end+5)===output.slice(match.index+after.length),"all other unit bytes unchanged "+row.name);
    const unitPin={path:row.after_path,...H.identity(output)},fnPin={path:row.function_path,...H.identity(after)};
    outputs.push({pin:unitPin,raw:output},{pin:fnPin,raw:after});
    rows.push({name:row.name,unit_before:row.unit,unit_after:unitPin,function_after:fnPin,unit_offset:match.index,complete_before:before,complete_after:after,complete_inverse:inv,literal_edits:changes,after_structure});
  }
  return {schema:"heptatorch.permute-retained-layout.complete-source-component.v1",status:"COMPLETE_TWO_FUNCTION_CANDIDATE_SOURCE_ONLY",source_contract:I.source_contract,rows,checks,check_count:checks.length,output_pins:outputs.map(x=>x.pin),outputs,scope:I.scope,original_comparison_verdict_unchanged:true,full_graph_reconstruction:false,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false};
}

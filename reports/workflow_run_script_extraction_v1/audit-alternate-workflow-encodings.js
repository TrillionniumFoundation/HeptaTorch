async function auditAlternateWorkflowEncodings(pins,fetchBlob,U,G) {
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const need=(v,m)=>{if(!v)throw new Error(m);};
 const returned=await Promise.allSettled(pins.map(async pin=>{
  const response=await fetchBlob(pin);
  if(response.isError||typeof response.structuredContent?.content!=="string")return{pin,status:"SOURCE_READ_FAILURE",complete_response:response};
  const raw=response.structuredContent.content,actual=identity(raw);
  for(const key of ["blob_sha","bytes","sha256"])if(pin[key]!==undefined)need(actual[key]===pin[key],"whole alternate source "+key);
  const scalarRows=[],jobs=[];let steps=0,format;
  if(raw.trimStart().startsWith("{")){
   format="complete JSON document (valid YAML subset)";const value=JSON.parse(raw);
   need(value&&typeof value.jobs==="object"&&!Array.isArray(value.jobs),"complete JSON jobs");
   for(const [job,detail] of Object.entries(value.jobs)){
    jobs.push(job);
    if(!Array.isArray(detail.steps))continue;
    steps+=detail.steps.length;
    for(let ordinal=0;ordinal<detail.steps.length;ordinal++){
     const step=detail.steps[ordinal];if(!Object.prototype.hasOwnProperty.call(step,"run"))continue;
     need(typeof step.run==="string","actual JSON run is complete string");
     scalarRows.push({job,step_ordinal:ordinal,name:step.name??null,id:step.id??null,characters:[...step.run].length,identity:identity(step.run),kind:"JSON-string"});
    }
   }
  }else{
   format="indentless sequence YAML, fixed complete literal scalar scanner";
   const lines=raw.match(/[^\n]*\n|[^\n]+$/g)||[];let job=null,name=null,inJobs=false;
   for(let i=0;i<lines.length;i++){
    const line=lines[i].replace(/\n$/,"");
    if(line==="jobs:"){inJobs=true;continue;}
    if(inJobs){const m=/^  ([A-Za-z0-9_-]+):[ \t]*$/.exec(line);if(m){job=m[1];jobs.push(job);}}
    const step=/^    -[ \t]+name:[ \t]*(.*)$/.exec(line);if(step){name=step[1];steps++;}
    const m=/^( +)run:[ \t]*(\|[+-]?)[ \t]*$/.exec(line);if(!m)continue;
    const level=m[1].length;let indent=null,j=i+1;const body=[];
    for(;j<lines.length;j++){
     const text=lines[j].replace(/\n$/,""),blank=!text.trim(),leading=/^ */.exec(text)[0].length;
     if(!blank&&leading<=level)break;
     if(!blank&&indent===null)indent=leading;
     if(!blank)need(leading>=indent,"complete fixed alternate literal indentation");
     body.push(lines[j]);
    }
    need(indent!==null,"nonempty alternate literal");
    let scalar=body.map(line=>{const lf=line.endsWith("\n")?"\n":"",s=lf?line.slice(0,-1):line;return(!s.trim()&&s.length<indent?"":s.slice(indent))+lf;}).join("");
    if(m[2]==="|")scalar=scalar.replace(/\n+$/,"\n");else if(m[2]==="|-")scalar=scalar.replace(/\n+$/,"");
    scalarRows.push({job,name,line:i+1,kind:"literal",header:m[2],characters:[...scalar].length,identity:identity(scalar)});
    i=j-1;
   }
   need(scalarRows.length===[...raw.matchAll(/^[ ]+run:[ \t]*\S[^\n]*/gm)].length,"every nonempty alternate run key covered");
  }
  need(scalarRows.length>0,"actual alternate run population is nonempty");
  return{pin:{...pin,...actual},status:"WHOLE_SOURCE_SCANNED_ALL_RUN_SCALARS",format,jobs,steps,run_scalars:scalarRows.length,maximum_characters:Math.max(...scalarRows.map(x=>x.characters)),oversized:scalarRows.filter(x=>x.characters>21000),complete_scalar_source_identities:scalarRows,scope:"SOURCE_ONLY_NO_EXECUTION"};
 }));
 return returned.map((result,i)=>result.status==="fulfilled"?result.value:{pin:pins[i],status:"ALTERNATE_SOURCE_AUDIT_THROW",complete_error:{type:typeof result.reason,name:result.reason?.name,message:result.reason?.message,stack:result.reason?.stack}});
}
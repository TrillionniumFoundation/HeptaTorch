function compareFixed1071ReplayReadOrder(expectedRaw,actualRaw,U){
 "use strict";
 function need(v,m){if(!v)throw Error("fixed1071 replay order: "+m);}
 const keys=["label","blob_sha","bytes","sha256"];
 const order=(a,b)=>{for(const k of keys){if(a[k]<b[k])return -1;if(a[k]>b[k])return 1;}return 0;};
 function render(rows){return JSON.stringify(rows,null,2).replace(/\n/g,"\n  ");}
 function split(raw,label){
  need(typeof raw==="string",label+" complete raw text");
  const starts=[...raw.matchAll(/^  "complete_read_roster": /gm)];
  need(starts.length===1,label+" one exact top-level read roster");
  const at=starts[0].index+starts[0][0].length;
  need(raw[at]==="[",label+" exact array opening");
  let depth=0,string=false,escape=false,end=-1;
  for(let i=at;i<raw.length;i++){
   const c=raw[i];
   if(string){if(escape)escape=false;else if(c==="\\")escape=true;else if(c==='"')string=false;continue;}
   if(c==='"'){string=true;continue;}
   if(c==="[")depth++;else if(c==="]"){depth--;if(depth===0){end=i+1;break;}}
  }
  need(end>=0&&!string,label+" complete array EOF");
  const arrayRaw=raw.slice(at,end),rows=JSON.parse(arrayRaw);
  need(Array.isArray(rows)&&rows.length===33,label+" all33 rows retained");
  for(const row of rows){
   need(row&&typeof row==="object"&&!Array.isArray(row)&&JSON.stringify(Object.keys(row))===JSON.stringify(keys),label+" all four ordered fields per row");
   need(typeof row.label==="string"&&row.label.length>0&&/^[0-9a-f]{40}$/.test(row.blob_sha)&&Number.isSafeInteger(row.bytes)&&row.bytes>=0&&/^[0-9a-f]{64}$/.test(row.sha256),label+" exact typed whole row");
  }
  need(render(rows)===arrayRaw,label+" exact original serialization; no duplicate field or numeric normalization");
  return{before:raw.slice(0,at),after:raw.slice(end),rows,canonical:raw.slice(0,at)+render(rows.slice().sort(order))+raw.slice(end)};
 }
 const a=split(expectedRaw,"expected"),b=split(actualRaw,"actual");
 need(a.before===b.before&&a.after===b.after,"every byte outside the one roster array unchanged");
 need(a.canonical===b.canonical,"complete row multiset including multiplicity unchanged");
 return{
  schema:"heptatorch.main3908.fixed1071.complete-replay-read-order-comparison.v1",
  status:"PASS_ONLY_COMPLETE_READ_ROSTER_PERMUTATION",
  complete_expected_identity:U.identity(expectedRaw),complete_actual_identity:U.identity(actualRaw),
  complete_canonical_identity:U.identity(a.canonical),rows:33,
  complete_original_expected_rows:a.rows,complete_original_actual_rows:b.rows,
  complete_stable_rows:a.rows.slice().sort(order),
  full_bytes_outside_roster_equal:true,duplicate_multiplicity_preserved:true,
  original_raw_outputs_retained:true,production_host_sources_changed:false,
  actual_window_or_archive_decoded:false
 };
}
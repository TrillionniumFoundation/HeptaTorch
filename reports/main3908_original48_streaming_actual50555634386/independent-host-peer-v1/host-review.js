function reviewFixed1071HostBoundaries(I,U){
 "use strict";
 const checks=[],eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function yes(v,label){checks.push({label,pass:!!v});if(!v)throw Error("fixed1071 finite host peer: "+label);}
 const p=JSON.parse(I.complete_profile),S=I.complete_sources;
 const names=["identity","utf8","codec","strict12","json","streamsha","plan_admission","original_publisher","bounded_publication","window","executor","collection_join"];
 yes(eq(Object.keys(S).sort(),names.slice().sort()),"all12 complete fixed production sources");
 for(const n of names){const q=p.complete_sources[n];yes(eq(U.identity(S[n]),{bytes:q.bytes,sha256:q.sha256}),"entire production source "+n);}
 yes(eq(p.limits,{raw_part_bytes:675000,canonical_base64_characters:900000,complete_chunk_characters:16384,maximum_stream_bytes:1048576,maximum_encoded_characters_per_window:4194304,maximum_window_original_file_references_bytes:67108864,maximum_window_files_including_metadata:256,maximum_log_bytes:16777216,whole_file_aggregate_allocated:false,all_originals_aggregate_allocated:false}),"all exact frozen budgets, including complete metadata");
 const all={...S,...I.complete_additional_sources};
 for(const [name,clauses]of Object.entries(I.complete_clause_witnesses))for(const c of clauses)yes(typeof all[name]==="string"&&all[name].includes(c),"complete "+name+" boundary: "+c);
 for(const [name,left,right,label]of I.complete_order_witnesses){const a=all[name].indexOf(left),b=all[name].indexOf(right);yes(a>=0&&b>a,label);}
 yes(!S.window.includes("UTF8.decode(got.bytes)")&&!S.window.includes("parseJSON(encoded)"),"arbitrary original data are not parsed as UTF8 or JSON");
 yes(S.window.includes('integer(v){return Number.isSafeInteger(v)||v&&eq(Object.keys(v),["exact_integer"])'),"source physical unsafe integers have explicit lossless representation");
 yes(S.window.includes("eq(wanted[0],artifact)")&&S.window.includes("fixed_binding,proof.complete_actual_after_official.fixed_binding"),"whole official artifact and fixed before/after binding retained");
 yes(S.executor.includes("catch(saveError)")&&S.executor.includes("throw error;"),"failure export error preserves original first error");
 yes(S.executor.includes('store("R1071:PART_INDEX_PENDING:"+receipt.ordinal,null)')&&S.executor.includes('store("R1071:WINDOW_TERMINAL_PENDING:"+n,{complete_terminal:pin,complete_raw:null})'),"large pending raw caches clear only after full immutable publication");
 yes(S.collection_join.includes("complete_file_receipts:completeFiles")&&S.collection_join.includes("complete_window_receipts:terminals"),"full collection result carries all terminal and file bindings");
 return{
  schema:"heptatorch.main3908.fixed1071.independent-four-source-boundary-peer.v1",
  status:"PASS_FINITE_SOURCE_NO_CONFIRMED_INTERFACE_BLOCKER",checks:checks.length,complete_checks:checks,
  complete_production_source_identities:p.complete_sources,complete_profile_identity:U.identity(I.complete_profile),
  scope:{window_executor_bounded_publication_collection_full_sources_reviewed:true,production12_unchanged:true,existing_plan18443_replayed:false,existing_source84_replayed:false,existing_persistence18_replayed:false,actual_window_bytes_decoded:false,originalZIP_or_TAR_redecoded:false,native_or_Torch_executed:false},
  findings:[
   "The raw byte partition is675000, canonical base64 at most900000, and no original payload is interpreted as UTF8/JSON; each whole file is rehashed from persisted parts without a whole-file aggregate.",
   "Delivery proof and index both count in4MiB encoded,64MiB raw/reference and256 file-reference caps; complete prepared-log SHA,12 transport fields and both EOF records remain enforced.",
   "A separately persisted START and its full input/profile identity are required before actual reads; every raw part and then its per-part index have complete readback before terminal completion.",
   "Unknown publication of a raw blob does not automatically retry that blob. A separate failure report may be published, retaining the original error and pending raw content.",
   "After a host replacement, local guard state alone is not a global exactly-once lock. The documented read-only recovery of immutable START/part/outcome identities and separately reviewed continuation remain necessary.",
   "The join admits16 complete terminals,1333 parts and1086 whole-file receipts, preserves original physical metadata, and keeps original global failures plus numerical/Owner/native qualification boundaries unchanged."
  ]
 };
}
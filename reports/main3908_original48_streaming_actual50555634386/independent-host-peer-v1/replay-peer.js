function replayFixed1071IndependentPeer(packet){
 const U=new Function(packet.complete_identity_source)(),id=x=>U.identity(x);
 const yes=(v,s)=>{if(!v)throw Error("fixed1071 peer replay: "+s);};
 for(const [k,r]of Object.entries(packet.complete_sources))yes(JSON.stringify(id(r))===JSON.stringify(packet.source_identities[k]),"whole source "+k);
 const h=new Function(packet.complete_sources.host_review+";return reviewFixed1071HostBoundaries;")()(packet.complete_host_input,U);
 const o=new Function(packet.complete_sources.order_review+";return reviewFixed1071ReplayOrderPatch;")()(packet.complete_order_input,U);
 const hr=JSON.stringify(h,null,2)+"\n",or=JSON.stringify(o,null,2)+"\n";
 yes(hr===packet.complete_expected_host_output,"whole143 host result");yes(or===packet.complete_expected_order_output,"whole39 order result");
 yes(h.checks===143&&o.checks===39&&o.complete_refusals.length===19,"fixed finite scope");
 return{schema:"heptatorch.main3908.fixed1071.independent-peer-replay.v1",status:"PASS_FINITE_SOURCE_AND_ROSTER_ONLY_CORRECTION",host_checks:h.checks,order_checks:o.checks,order_refusals:o.complete_refusals.length,complete_host_result:id(hr),complete_order_result:id(or),complete_corrected_replay:id(packet.complete_order_input.complete_stable_replay),complete_corrected_expected:id(packet.complete_order_input.complete_stable_expected),production12_host_sources_changed:false,original18443_84_18_replayed:false,actual_window_log_or_payload_decoded:false,ZIP_or_TAR_redecoded:false,refs_written:false};
}
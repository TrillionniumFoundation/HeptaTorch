function finalizeMaskedSourceV4LastUses(){
 const H=eval(load("scope-next-kernel-hash-source")),w=load("scope-ms161-v4-controller-work"),clone=x=>JSON.parse(JSON.stringify(x)),J=x=>JSON.stringify(x,null,2)+"\n";
 const before=w.controller;let c=before;const changes=[
  {label:"release_original1457_complete_input_map_after_its_last_control_use",before:"  del original_control_report\n",after:"  del original_control_report,previous_inputs\n",count:1},
  {label:"release_original1467_complete_input_map_after_its_last_control_use",before:"  del original1467_control_report\n",after:"  del original1467_control_report,previous1467_inputs\n",count:1},
  {label:"release_own_complete_input_map_after_its_last_control_use",before:"  del control_report\n",after:"  del control_report,inputs\n",count:1},
  {label:"release_old_ancestor_source_copies_after_all_public_inverse_checks",before:'  for label,ancestor in ancestor_sources.items():need(p.recover_component(candidate,label,read)==ancestor,"public entire ancestor source recovery "+label)\n',after:'  for label,ancestor in ancestor_sources.items():need(p.recover_component(candidate,label,read)==ancestor,"public entire ancestor source recovery "+label)\n  del ancestor_sources,ancestor,common1445_source,recovered,parent\n  BOUNDED.phase("all-public-ancestor-inverses-complete",release=True)\n',count:1}
 ];
 for(const e of changes){if(c.split(e.before).length!==2)throw Error(e.label);c=c.replace(e.before,e.after);}
 let rev=c;for(const e of changes.slice().reverse()){if(rev.split(e.after).length!==2)throw Error("last use inverse");rev=rev.replace(e.after,e.before);}if(rev!==before)throw Error("whole immediate");
 w.controller=c;w.controllerEdits=w.controllerEdits.concat(changes);const d=clone(w.controllerDerivation);d.edits=d.edits.concat(changes);d.bounded_evidence_revision_edits=d.bounded_evidence_revision_edits.concat(changes);d.derived=H.pin(c);d.derived_complete_text=c;w.controllerDerivation=d;w.controllerDerivationText=J(d);
 let f=d.original_complete_text;for(const e of d.edits){if(f.split(e.before).length!==2)throw Error("finalforward");f=f.replace(e.before,e.after);}if(f!==c)throw Error("final forward");
 rev=c;for(const e of d.edits.slice().reverse()){if(rev.split(e.after).length!==2)throw Error("finalreverse");rev=rev.replace(e.after,e.before);}if(rev!==d.original_complete_text)throw Error("finalreverseendpoint");
 const paths=Object.keys(w.inputTexts),controllerPath=paths.find(x=>x.endsWith(".py")),dPath=paths.find(x=>x.endsWith("-derivation.json")),intentPath=paths.find(x=>x.endsWith("-intent.json"));
 w.inputTexts[controllerPath]=c;w.inputTexts[dPath]=w.controllerDerivationText;
 w.intent.complete_input_files=w.intent.complete_input_files.map(row=>({...row,...H.pin(w.inputTexts[row.path])}));w.intentText=J(w.intent);w.inputTexts[intentPath]=w.intentText;
 store("scope-ms161-v4-controller-work",w);store("scope-ms161-v4-last-use-final-edits",changes);
 return{controller:H.pin(c),edits:d.edits.length,new_edits:w.controllerEdits.length,derivation:H.pin(w.controllerDerivationText),intent:H.pin(w.intentText)};
}
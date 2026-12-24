function buildCurrentOperatorUnionColdWorkflow(original,W,input,preflight,workflowPath){
 const blocks=[...original.matchAll(/^          sparse-checkout: \|\n((?:            [^\n]*\n)+)/gm)];
 if(blocks.length!==2)throw Error("two original complete checkout blocks");
 let text=original.replace(blocks[0][0],"@@CURRENT@@\n").replace(blocks[1][0],"@@RETAINED@@\n");
 const oldPaths=text.slice(text.indexOf("    paths:\n"),text.indexOf("  workflow_dispatch:"));
 const event=[workflowPath,W.core_program.path,W.core_input.path,W.programs.emit.path,W.programs.runner.path,
              W.programs.syntax_preflight.path,W.programs.cold.path,W.cold_input.path,input.path].sort();
 if(new Set(event).size!==9)throw Error("nine complete entry trigger paths");
 text=text.replace(oldPaths,"    paths:\n"+event.map(p=>"      - '"+p+"'\n").join(""));
 const replacements=[
 ["name: HIA complete operator union ARM SOURCE","name: HIA complete operator union SOURCE and two cold builds"],
 ["operator-union-source","operator-union-cold"],
 ["Complete union metadata1438 and final client14 SOURCE","Complete final Union SOURCE and two fresh cold53 builds"],
 ["runs-on: ubuntu-24.04-arm","runs-on: ubuntu-24.04"],
 ["timeout-minutes: 90","timeout-minutes: 110"],
 ["timeout-minutes: 80","timeout-minutes: 100"],
 [".operator-union-current",".operator-union-cold-current"],
 [".operator-union-retained",".operator-union-cold-retained"],
 ["continuation/current_operator_union_v1/source-workflow-v1/","continuation/current_operator_union_v1/cold-workflow-v1/"],
 ["run_source.py","run_two_cold.py"],
 ["CURRENT_OPERATOR_UNION_SCOPE","CURRENT_OPERATOR_UNION_COLD_SCOPE"],
 ["Recover original86 and supervise complete union run600 and read600","Recover original86, run600, read600, and supervise two cold53 builds"],
 ["lazy-classifier-joint-source-","complete-operator-union-two-cold-"],
 ["a2fa9440229b649c842e63d320b6d70dae130db31c907f2f80055e0d9eb53256",preflight.sha256],
 ["2f75508046ce1188cdd2cfa178152c71ae7616222d41860bc699380592e8811f",input.sha256]
 ];
 for(const [before,after]of replacements){if(!text.includes(before))throw Error("missing literal "+before);text=text.split(before).join(after);}
 const current=[...W.files.map(p=>p.path),input.path,workflowPath].sort();
 if(new Set(current).size!==current.length||current.length!==W.file_count+2)throw Error("exact current checkout");
 const sparse=paths=>"          sparse-checkout: |\n"+paths.map(p=>"            /"+p+"\n").join("");
 text=text.replace("@@CURRENT@@\n",sparse(current)).replace("@@RETAINED@@\n",sparse(W.retained_files.map(p=>p.path)));
 if(text.includes("@@"))throw Error("no template placeholder");
 return text;
}

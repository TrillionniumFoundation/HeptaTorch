function derivePermuteRetentionWorkspacePath(I,B,H) {
  const checks=[];
  function need(v,label){if(!v)throw Error(label);checks.push({label,passed:true});}
  function body(pin){const raw=B[pin.blob_sha];need(typeof raw==="string","whole input "+pin.path);const fact=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>fact[k]===pin[k]),"whole identity "+pin.path);return raw;}
  need(I.schema==="heptatorch.permute.projected.workspace-path-fix-input.v1","fixed input schema");
  const old=body(I.workflow_before),typed=body(I.typed_workflow),module=body(I.retention_module);
  need(I.workflow_before.blob_sha==="934c12d120253b2301857b372a3b55ae9a949518","actual published whole parent");
  need(I.typed_workflow.blob_sha==="461f566cbcb07cc65ee677dd38f9c00f2b643d2b","separate actual typed entry");
  need(I.retention_module.blob_sha==="f37a8e53ae22084bec3b1a86f8130d1ac418208f","unchanged actual retention module");
  need(old.split(I.before_literal).length===2 && !old.includes(I.after_literal),"exactly one original path line");
  need(old.includes('ref: 670904d2fa16aa29a18d986ae4f2b7d1a0842bf4'),"canonical workspace retains fixed old dtype checkout");
  const checkouts=old.split("      - name: ");
  const current=checkouts.find(x=>x.startsWith("Check out immutable same-commit public sources separately from active native inputs\n"));
  need(current && current.includes('ref: ${{ github.sha }}') && current.includes('path: .frontend') && current.includes('            /tests/\n'),"entire new tests tree in actual current .frontend checkout");
  const step=checkouts.find(x=>x.startsWith("Execute all fixed27 permute cases in two actual cold Owners and fixed Torch\n"));
  need(step && step.includes('cd "$GITHUB_WORKSPACE/.frontend"') && step.includes(I.before_literal),"capture executes after exact same-current-checkout diagnostic");
  need(old.includes(JSON.stringify(I.retention_module)),"full unchanged retention module identity literal");
  const at=old.indexOf(I.before_literal),after=old.slice(0,at)+I.after_literal+old.slice(at+I.before_literal.length);
  need(after.slice(0,at)===old.slice(0,at) && after.slice(at+I.after_literal.length)===old.slice(at+I.before_literal.length),"every outside byte unchanged");
  const inverse=after.slice(0,at)+I.before_literal+after.slice(at+I.after_literal.length);
  need(inverse===old,"whole workflow inverse");
  need((old.match(/^      - name:/gm)||[]).length===67 && (after.match(/^      - name:/gm)||[]).length===67,"all67 original steps retained");
  need(after.includes('cancel-in-progress: false') && after.includes('timeout-minutes: 360'),"original concurrency and job budget retained");
  need(!typed.includes("retain_projected_comparisons") && !typed.includes(I.before_literal),"typed entry does not contain failed path or old capture module");
  need(typed.includes('--repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256') && typed.includes('path: .frontend') && typed.includes('path: .native-active'),"typed actual source and collect explicitly bind current repository");
  need((typed.match(/^      - name:/gm)||[]).length===49,"typed49 whole workflow untouched");
  return {schema:"heptatorch.permute.projected.workspace-path-fix-result.v1",scope:"single actual capture path correction; numerical verdict and every comparison unchanged",input:I,checks,check_count:checks.length,
    complete_forward_inverse:{before:{pin:I.workflow_before,source:old},after:{pin:{path:I.workflow_before.path,...H.identity(after)},source:after},edits:[{offset:at,before:I.before_literal,after:I.after_literal}],complete_inverse:{...H.identity(inverse)},whole_inverse_equal:true},
    unchanged_retention_module:{pin:I.retention_module,whole_identity:H.identity(module)},unchanged_typed_workflow:{pin:I.typed_workflow,whole_identity:H.identity(typed),failed_path_present:false},
    qualification:{actual_CPython_executed:false,actual_native_executed:false,original_report_semantic_difference_preserved:true,all_numeric_guards_unchanged:true}};
}

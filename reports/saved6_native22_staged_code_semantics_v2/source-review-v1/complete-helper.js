function compareStagedOriginalCode(role,expected,actual,staging,admissionReads,nativeReads,stagedRepository){
 const roles={runner:"tests/rankn_expand_v1/run.py",protocol:"tests/differentiable_view_native_review/protocol.py",owner:"tests/differentiable_view_native_review/owner_client.py"};
 const fields=["co_argcount","co_posonlyargcount","co_kwonlyargcount","co_nlocals","co_stacksize","co_flags","co_code","co_consts","co_names","co_varnames","co_filename","co_name","co_qualname","co_firstlineno","co_lnotab","co_linetable","co_exceptiontable","co_freevars","co_cellvars"];
 const physicalFields=["st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"];
 const object=v=>v!==null&&typeof v==="object"&&!Array.isArray(v);
 need(Object.hasOwn(roles,role),"fixed original code role");
 const relative=roles[role],pin=C.original_stage_inputs[relative],r=staging.files[relative];
 need(object(pin)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>0&&/^[0-9a-f]{64}$/.test(pin.sha256),"whole fixed original code source");
 need(object(r),"complete original code staging record "+role);
 eq(Object.keys(r).sort(),["identity","original_path","current_path","original_physical","current_physical"].sort(),"complete original code staging fields "+role);
 eq(r.identity,pin,"complete original code source identity "+role);
 need(Custody.absolute(stagedRepository)&&Custody.absolute(r.original_path)&&Custody.absolute(r.current_path)&&r.original_path.endsWith("/"+relative)&&r.current_path===stagedRepository+"/"+relative&&r.original_path!==r.current_path,"exact recorded original and staged code paths "+role);
 function physical(p,label){
  need(object(p),"complete physical object "+label);
  eq(Object.keys(p).sort(),physicalFields.slice().sort(),"seven complete original physical fields "+label);
  for(const value of Object.values(p))need((typeof value==="bigint"&&value>=0n)||(Number.isSafeInteger(value)&&value>=0),"whole nonnegative physical integer "+label);
  need(safe(p.st_size,"original source size")===pin.bytes&&bigint(p.st_dev)>=0n&&bigint(p.st_ino)>0n&&bigint(p.st_nlink)>0n&&(safe(p.st_mode,"original source mode")&0xf000)===0x8000,"regular complete original source physical role "+label);
 }
 physical(r.original_physical,role+":original");physical(r.current_physical,role+":staged");
 need(!(same(r.original_physical.st_dev,r.current_physical.st_dev)&&same(r.original_physical.st_ino,r.current_physical.st_ino)),"original and staged code remain separate files "+role);
 eq(safe(r.original_physical.st_mode,"original mode")&0xfff,safe(r.current_physical.st_mode,"staged mode")&0xfff,"complete staged source mode retained "+role);
 need(object(admissionReads)&&object(nativeReads)&&Object.hasOwn(admissionReads,r.original_path)&&Object.hasOwn(nativeReads,r.current_path),"both actual recorded source reads "+role);
 const originalRead=admissionReads[r.original_path],currentRead=nativeReads[r.current_path];
 for(const row of [originalRead,currentRead]){need(object(row),"whole actual source read "+role);eq(Object.keys(row).sort(),["identity","physical"],"whole actual source read fields "+role);eq(row.identity,pin,"whole original source bytes at both reads "+role);}
 eq(originalRead.physical,r.original_physical,"entire source-admission physical row "+role);
 eq(currentRead.physical,r.current_physical,"entire native staged physical row "+role);
 need(object(expected)&&object(actual)&&Object.keys(expected).length>0,"complete original CodeType proof maps "+role);
 eq(Object.keys(expected).sort(),Object.keys(actual).sort(),"entire original top-level function census "+role);
 let terminalValues=0,unchangedTerminalValues=0;
 const codeRows=[],filenameRows=[];
 function walk(left,right,path){
  if(left===null||right===null||typeof left!=="object"||typeof right!=="object"){
   terminalValues++;eq(left,right,"entire unchanged original CodeType value "+role+" "+JSON.stringify(path));unchangedTerminalValues++;return;
  }
  need(Array.isArray(left)===Array.isArray(right),"same original code container "+role);
  const keys=Object.keys(left).sort();eq(keys,Object.keys(right).sort(),"all original code keys "+role+" "+JSON.stringify(path));
  if(Array.isArray(left)){need(left.length===right.length&&keys.length===left.length,"entire dense original code array "+role);for(let i=0;i<left.length;i++)walk(left[i],right[i],path.concat(i));return;}
  if(Object.hasOwn(left,"code")){
   eq(keys,["code"],"exact original CodeType wrapper "+role);
   need(object(left.code)&&object(right.code),"complete CodeType field maps "+role);
   eq(Object.keys(left.code).sort(),fields.slice().sort(),"all nineteen expected CodeType fields "+role);
   eq(Object.keys(right.code).sort(),fields.slice().sort(),"all nineteen actual CodeType fields "+role);
   const codePath=path.concat("code");codeRows.push({path:codePath,complete_nineteen_fields:fields.slice()});
   for(const field of fields.slice().sort()){
    if(field!=="co_filename"){walk(left.code[field],right.code[field],codePath.concat(field));continue;}
    const before=left.code.co_filename,after=right.code.co_filename;
    need(object(before)&&object(after),"typed original filename values "+role);
    eq(Object.keys(before).sort(),["type","value"],"whole expected typed filename "+role);
    eq(Object.keys(after).sort(),["type","value"],"whole actual typed filename "+role);
    eq(before,{type:"str",value:r.original_path},"exact original recorded compile filename "+role);
    eq(after,{type:"str",value:r.current_path},"exact staged recorded compile filename "+role);
    walk(before.type,after.type,codePath.concat("co_filename","type"));terminalValues++;
    filenameRows.push({path:codePath.concat("co_filename","value"),expected:before.value,actual:after.value,expected_UTF8_identity:identity(UTF8.encode(before.value)),actual_UTF8_identity:identity(UTF8.encode(after.value))});
   }
   return;
  }
  for(const key of keys)walk(left[key],right[key],path.concat(key));
 }
 for(const name of Object.keys(expected).sort()){
  need(object(expected[name])&&object(actual[name]),"whole original top-level function code "+role);
  eq(Object.keys(expected[name]),["code"],"one expected top-level CodeType "+role);
  eq(Object.keys(actual[name]),["code"],"one actual top-level CodeType "+role);
  walk(expected[name],actual[name],[name]);
 }
 need(codeRows.length>=Object.keys(expected).length&&filenameRows.length===codeRows.length&&terminalValues===unchangedTerminalValues+filenameRows.length,"all nested original code fields retained "+role);
 return{
  role,relative_source:relative,source_identity:pin,
  complete_staging_record:r,complete_actual_source_admission_read:originalRead,complete_actual_native_read:currentRead,
  complete_expected_canonical_code_identity:identity(UTF8.encode(canonical(expected))),
  complete_actual_canonical_code_identity:identity(UTF8.encode(canonical(actual))),
  original_whole_proofs_equal_without_staging:same(expected,actual),
  top_level_function_count:Object.keys(expected).length,complete_nested_CodeType_count:codeRows.length,
  complete_original_nineteen_CodeType_fields:fields,complete_CodeType_paths:codeRows,
  compared_terminal_values:terminalValues,unchanged_terminal_values:unchangedTerminalValues,
  exact_staged_filename_values:filenameRows.length,complete_exact_filename_comparisons:filenameRows,
  all_other_original_code_fields_equal:true,all_original_filename_fields_checked_against_custody:true,
  original_metadata_modified:false,global_filename_normalization_applied:false
 };
}

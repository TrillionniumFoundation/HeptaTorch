function deriveBoolColdWorkflow(parent,helperPin){
 const edits=[];let text=parent;
 function replace(before,after,count){
  if(text.split(before).length-1!==count)throw Error("exact workflow edit count: "+before);
  text=text.split(before).join(after);edits.push({before,after,count});
 }
 if(helperPin.bytes!==37505||helperPin.sha256!=="f2141b59e2d56e9fa91fb01b2fe83a0cd4b44ab42632bf9fa3cb8c9bb4ebc484")throw Error("frozen complete new helper");
 replace("name: Caller2044 Version and layout repair with two complete cold builds","name: Transpose2044 Bool copy normalization with two complete cold builds",1);
 replace("caller2044-version-layout","transpose2044-bool-copy",17);
 replace("tools/current_runtime/typed_autograd217_version_layout_v1","tools/current_runtime/transpose_copy168_bool2044_v1",6);
 replace("tools/ci/caller2044_cold_discovery_v1","tools/ci/transpose_bool2044_cold_discovery_v1",5);
 replace("c068b18d6ac8c921d5b596874ce5d4e85b27cee13084cb6b2655931f76e6ba26","7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a",5);
 replace("6412437","6413558",5);
 replace('"tools/ci/transpose_bool2044_cold_discovery_v1/build.py":[37470,"154142fc14eee190965698a85380c9caa8e388d970eab686685619778f17fc90"]','"tools/ci/transpose_bool2044_cold_discovery_v1/build.py":[37505,"f2141b59e2d56e9fa91fb01b2fe83a0cd4b44ab42632bf9fa3cb8c9bb4ebc484"]',1);
 replace('"tools/current_runtime/transpose_copy168_bool2044_v1/backward.hepta":[4670,"5abf5dc98deb64d3ee48b1fadea6264e243b99b162b3dd21c17a01a01549abf5"]','"tools/current_runtime/transpose_copy168_bool2044_v1/dense.hepta":[11810,"66eadfec4aaf0c5f67f9856689bf65d4cee8ce5703f785d13fa72f12b21fcf0b"]',1);
 replace("      - tools/current_runtime/transpose_copy168_bool2044_v1/**\n","      - tools/current_runtime/transpose_copy168_bool2044_v1/**\n      - tools/current_runtime/typed_autograd217_version_layout_v1/**\n",1);
 replace("            --include workspace/tools/current_runtime/transpose_copy168_bool2044_v1 \\\n","            --include workspace/tools/current_runtime/transpose_copy168_bool2044_v1 \\\n            --include workspace/tools/current_runtime/typed_autograd217_version_layout_v1 \\\n",1);
 replace("              assert report['unchanged_functions'] == 2043\n","              assert report['unchanged_functions'] == 2043\n              assert report['changed_function'] == 'rankn_transpose_copy_dense'\n",1);
 replace("              'source_bytes': 6413558, 'functions': 2044, 'unchanged_functions': 2043,\n","              'source_bytes': 6413558, 'functions': 2044, 'unchanged_functions': 2043,\n              'changed_function': 'rankn_transpose_copy_dense',\n",1);
 replace("Caller2044 Version/layout cold evidence:","Transpose2044 Bool copy cold evidence:",1);
 replace("a single changed HIA backward caller","a single changed HIA dense transpose copy function",1);
 let inverse=text;
 for(const edit of [...edits].reverse()){if(inverse.split(edit.after).length-1!==edit.count)throw Error("exact inverse count");inverse=inverse.split(edit.after).join(edit.before);}
 if(inverse!==parent)throw Error("complete workflow inverse");
 return{text,edits,whole_inverse:true};
}
function restorePythonPrettyFromCompleteCompactJSON(compact,strictParse) {
 if(typeof compact!=="string" || typeof strictParse!=="function")throw Error("complete compact source and strict parser required");
 const parsed=strictParse(compact);
 if(!parsed || !parsed.value || Array.isArray(parsed.value) || typeof parsed.value!=="object")throw Error("complete report object required");
 let output="",depth=0;
 const blank=c=>c===" "||c==="\n"||c==="\r"||c==="\t";
 const next=i=>{while(i<compact.length&&blank(compact[i]))i++;return i;};
 for(let i=0;i<compact.length;i++){
  const c=compact[i];
  if(blank(c))continue;
  if(c==='"'){
   const begin=i;
   for(i++;i<compact.length;i++){
    if(compact[i]==="\\"){i++;continue;}
    if(compact[i]==='"')break;
   }
   if(i>=compact.length)throw Error("unterminated exact string token");
   output+=compact.slice(begin,i+1);
  }else if(c==="{"||c==="["){
   output+=c;const j=next(i+1),close=c==="{"?"}":"]";
   if(compact[j]===close){output+=close;i=j;}
   else{depth++;output+="\n"+"  ".repeat(depth);}
  }else if(c==="}"||c==="]"){
   depth--;if(depth<0)throw Error("negative JSON nesting");
   output+="\n"+"  ".repeat(depth)+c;
  }else if(c===","){output+=",\n"+"  ".repeat(depth);}
  else if(c===":"){output+=": ";}
  else output+=c;
 }
 if(depth!==0)throw Error("incomplete JSON object");
 return {complete_original_pretty_raw:output+"\n",original_number_and_string_tokens_preserved:true,strict_parse_stats:parsed.stats};
}

return function completeBoolWindow1SourceDiffs(pairs,U){
 const report=[];let checks=0;
 const need=(v,m)=>{checks++;if(!v)throw Error(m);};
 const lines=s=>{const a=[];let at=0;while(at<s.length){const e=s.indexOf("\n",at);a.push(s.slice(at,e<0?s.length:e+1));at=e<0?s.length:e+1;}return a;};
 for(const [name,p]of Object.entries(pairs)){
  const a=lines(p.before),b=lines(p.after),n=a.length,m=b.length;need(n<65535&&m<65535,"bounded exact line dimensions");
  const dp=Array.from({length:n+1},()=>new Uint16Array(m+1));
  for(let i=n-1;i>=0;i--)for(let j=m-1;j>=0;j--)dp[i][j]=a[i]===b[j]?dp[i+1][j+1]+1:Math.max(dp[i+1][j],dp[i][j+1]);
  let i=0,j=0,ao=0,bo=0,run=null;const edits=[];
  const flush=()=>{if(run){edits.push(run);run=null;}};
  while(i<n||j<m){
   if(i<n&&j<m&&a[i]===b[j]){flush();ao+=a[i].length;bo+=b[j].length;i++;j++;continue;}
   if(!run)run={before_offset:ao,after_offset:bo,before:"",after:""};
   if(i<n&&(j===m||dp[i+1][j]>=dp[i][j+1])){run.before+=a[i];ao+=a[i].length;i++;}
   else{run.after+=b[j];bo+=b[j].length;j++;}
  }flush();
  let forward=p.before;for(let k=edits.length-1;k>=0;k--){const e=edits[k];need(forward.slice(e.before_offset,e.before_offset+e.before.length)===e.before,"whole forward original extent");forward=forward.slice(0,e.before_offset)+e.after+forward.slice(e.before_offset+e.before.length);}need(forward===p.after,"whole simultaneous forward");
  let inverse=p.after;for(let k=edits.length-1;k>=0;k--){const e=edits[k];need(inverse.slice(e.after_offset,e.after_offset+e.after.length)===e.after,"whole final-coordinate inverse extent");inverse=inverse.slice(0,e.after_offset)+e.before+inverse.slice(e.after_offset+e.after.length);}need(inverse===p.before,"whole simultaneous inverse");
  let sequential=p.before,delta=0;for(const e of edits){const at=e.before_offset+delta;need(at===e.after_offset&&sequential.slice(at,at+e.before.length)===e.before,"whole sequential preimage");sequential=sequential.slice(0,at)+e.after+sequential.slice(at+e.before.length);delta+=e.after.length-e.before.length;}need(sequential===p.after,"whole sequential forward");
  for(let k=edits.length-1;k>=0;k--){const e=edits[k];need(sequential.slice(e.after_offset,e.after_offset+e.after.length)===e.after,"whole sequential inverse preimage");sequential=sequential.slice(0,e.after_offset)+e.before+sequential.slice(e.after_offset+e.after.length);}need(sequential===p.before,"whole sequential inverse");
  report.push({name,coordinate_unit:"UTF16 code units",before_identity:U.identity(p.before),after_identity:U.identity(p.after),complete_before:p.before,complete_after:p.after,complete_edits:edits,whole_forward_equal:true,whole_coordinate_inverse_equal:true,whole_sequential_inverse_equal:true});
 }
 return {schema:"heptatorch.bool25-window1.complete-source-differences.v1",status:"PASS_COMPLETE_SOURCE_FORWARD_AND_TWO_INVERSES",checks,complete_files:report,Python_executed:false,actual_received:false,qualification:"HOLD"};
};
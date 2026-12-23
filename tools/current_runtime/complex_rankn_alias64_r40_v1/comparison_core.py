fields=("shape","strides","numel","dtype","element_size","storage_offset","storage_bytes","requires_grad","is_leaf","version","shared_storage","shared_version","data_hex")
am={x["case_id"]:x["observation"]for x in actual};results=[];differences=[];payload_bytes=0;packets=0;lifetimes=0
for case,row in zip(plan,native):
 c.need(row["semantic"]["status"]=="CAPTURED" and row["semantic"]["error"] is None,"captured semantic result")
 for check in row["native_checks"]:
  if "audit" in check:c.need(check["audit"] is True,"lifetime audit")
  if check["stage"]=="released_handle":c.need(check["status"]=="REJECTED" and type(check["native_status"]) is int and check["native_status"]!=0,"released handle refusal")
 c.need(all(x["status"]=="RELEASED"for x in row["cleanup"]),"complete cleanup");lifetimes+=1
 steps=row["semantic"]["steps"];c.need(len(steps)==1,"one observation")
 if case["kind"]=="packet":
  r=steps[0]["result"];c.need(r["status"]=="REJECTED" and type(r["native_status"]) is int and r["native_status"]!=0,"invalid packet refusal");packets+=1;continue
 c.need(steps[0]["kind"]=="positive","positive observation");a=steps[0]["observation"];b=am[case["id"]]
 c.need(set(a)==set(b)==set(fields),"all13 fields");mismatches=[]
 for field in fields:
  va=a[field];vb=b[field]
  if field=="data_hex":
   va=bytes.fromhex(va);vb=bytes.fromhex(vb);payload_bytes+=len(vb)
   if va!=vb:mismatches.append({"field":field,"native_bytes":len(va),"actual_torch_bytes":len(vb),"native_sha256":c.sha(va),"actual_torch_sha256":c.sha(vb)})
  elif type(va) is not type(vb) or va!=vb:mismatches.append({"field":field,"native":va,"actual_torch":vb})
 if mismatches:differences.append({"case_id":case["id"],"differences":mismatches})
 results.append({"case_id":case["id"],"passed":not mismatches,"fields_compared":len(fields),"payload_bytes":len(bytes.fromhex(b["data_hex"])),"payload_sha256":c.sha(bytes.fromhex(b["data_hex"]))})
c.need(len(results)==32 and packets==32 and lifetimes==64,"complete populations")

import argparse,hashlib,json,pathlib,struct,sys,torch
ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);a=ap.parse_args();O=pathlib.Path(a.output);O.mkdir(parents=True,exist_ok=False)
def f64(word):return struct.unpack("<d",int(word).to_bytes(8,"little"))[0]
def word(value,dt):return int.from_bytes(struct.pack("<f"if dt is torch.float32 else"<d",value),"little")
def make(bits,n,dt):return torch.frombuffer(bytearray(bits.to_bytes(4 if dt is torch.float32 else 8,"little")*n),dtype=dt).clone()
def obs(t):return bytes(t.contiguous().view(torch.uint8).tolist())
alphas={"Aq":0x7ff8fedcba987654,"As":0x7ff0fedcba987654,"one":0x3ff0000000000000,"finite":0x3fe8000000000000}
patterns=[("allq","Bq","Gq","Aq"),("G_A","finite","Gq","Aq"),("B_A","Bq","finite","Aq"),("B_G","Bq","Gq","one"),("G_only","finite","Gq","finite"),("B_only","Bq","finite","finite"),("A_only","finite","finite","Aq"),("all_s","Bs","Gs","As"),("Gs_Aq","finite","Gs","Aq"),("Gq_As","finite","Gq","As"),("Bs_Gq","Bs","Gq","finite"),("Bq_Gs","Bq","Gs","finite")]
rows=[]
for dt in(torch.float32,torch.float64):
 size=4 if dt is torch.float32 else 8;quiet=0x00400000 if size==4 else 0x0008000000000000
 vals={"Bq":word(f64(0x7ff8123456789abc),dt),"Gq":word(f64(0xfff8abcde1234567),dt),"finite":word(1.5,dt)}
 vals["Bs"]=vals["Bq"]&~quiet;vals["Gs"]=vals["Gq"]&~quiet
 for label,bk,gk,ak in patterns:
  alpha=f64(alphas[ak]);aa=word(alpha,dt);labels={vals["Bq"]:"B",vals["Gq"]:"G",aa|quiet:"A"}
  for n in range(1,41):
   for op in("add_","add"):
    b=make(vals[bk],n,dt);g=make(vals[gk],n,dt);out=b.add_(g,alpha=alpha)if op=="add_"else torch.add(b,g,alpha=alpha);raw=obs(out);bits=[int.from_bytes(raw[i:i+size],"little")for i in range(0,len(raw),size)]
    rows.append(dict(dtype=str(dt),pattern=label,length=n,op=op,base_bits=hex(vals[bk]),grad_bits=hex(vals[gk]),alpha64=hex(alphas[ak]),alpha_bits=hex(aa),sources="".join(labels.get(x,"?")for x in bits),output_hex=raw.hex(),input_alignment=[b.data_ptr()%64,g.data_ptr()%64],output_alignment=out.data_ptr()%64))
report=dict(status="COMPLETE_TORCH_NAN_OPERAND_ORDER_OBSERVATIONS",torch_version=torch.__version__,torch_git=torch.version.git_version,python=sys.version,capability=torch.backends.cpu.get_cpu_capability(),config=torch.__config__.show(),rows=rows)
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(O/"REPORT.json").write_bytes(raw)
summary=[{k:r[k]for k in("dtype","length","op","sources")}for r in rows if r["pattern"]=="allq"and r["length"]in(1,2,3,4,5,6,7,8,9,10,12,15,16,17,24,31,32,33,40)]
print(json.dumps(dict(status=report["status"],rows=len(rows),capability=report["capability"],report=dict(path=str(O/"REPORT.json"),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),summary=summary),sort_keys=True))

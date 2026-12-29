#!/usr/bin/env python3
"""Strict comparison of all 6714 fixed scalar-protocol observations.
Never normalizes NaNs, signs, exception strings, warnings, or count failures.
"""
import argparse,json,hashlib,pathlib
def read(p):
 b=pathlib.Path(p).read_bytes()
 return b,json.loads(b,parse_constant=lambda x:(_ for _ in()).throw(ValueError(x)))
def diff(a,b,path=""):
 if type(a)is not type(b):return[{"path":path,"reason":"type","expected":a,"actual":b}]
 if isinstance(a,dict):
  if set(a)!=set(b):return[{"path":path,"reason":"keys","expected":a,"actual":b}]
  return[d for k in a for d in diff(a[k],b[k],path+"/"+k)]
 if isinstance(a,list):
  if len(a)!=len(b):return[{"path":path,"reason":"length","expected":a,"actual":b}]
  return[d for i,(x,y)in enumerate(zip(a,b))for d in diff(x,y,path+"/"+str(i))]
 return[]if a==b else[{"path":path,"reason":"value","expected":a,"actual":b}]
p=argparse.ArgumentParser();p.add_argument("--expected",required=True);p.add_argument("--expected-sha256",required=True);p.add_argument("--actual",required=True);p.add_argument("--output",required=True);a=p.parse_args()
eb,e=read(a.expected);ab,x=read(a.actual)
if hashlib.sha256(eb).hexdigest()!=a.expected_sha256:raise ValueError("fixed expected identity")
if e["schema"]!="heptatorch.remaining-dtype-scalar-protocol-results.r46.v1"or len(e["observations"])!=6714:raise ValueError("complete fixed population")
d=diff(e,x);r={"status":"PASS"if not d else"FAIL","expected":{"bytes":len(eb),"sha256":hashlib.sha256(eb).hexdigest()},"actual":{"bytes":len(ab),"sha256":hashlib.sha256(ab).hexdigest()},"observation_count":6714,"differences":d,"projection_or_normalization":False}
pathlib.Path(a.output).write_text(json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+"\n");print(json.dumps({"status":r["status"],"differences":len(d),"observation_count":6714},sort_keys=True));raise SystemExit(bool(d))

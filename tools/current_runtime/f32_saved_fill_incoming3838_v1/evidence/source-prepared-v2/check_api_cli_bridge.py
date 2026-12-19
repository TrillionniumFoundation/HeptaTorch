#!/usr/bin/env python3
"""Complete actual J API/CLI report bridge; preserves every original field byte."""
from pathlib import Path
import argparse,hashlib,json
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
API=dict(bytes=1970621,sha256='386eab80f96df8db36fcfd1e4fc51557b8770ddd0a6856a24224157c6d7ddcda')
CLI=dict(bytes=1970697,sha256='4f681e2c9b31f9c1e5b84b181341480233e07acaa165661c9a7e69a992b95d2b')
def bridge(api,audit):
 need('audit'not in api and audit==dict(process_attempts=0,Torch_import_attempts=0),'exact original API and owned zero-audit contract');need(pin(encode(api))==API,'complete actual API payload');result=dict(api,audit=dict(audit));need(pin(encode(result))==CLI,'complete actual CLI payload');return result
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--original',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();raw=a.original.read_bytes();need(pin(raw)==CLI,'whole original standalone actual report');standalone=json.loads(raw);audit=standalone['audit'];api={k:v for k,v in standalone.items()if k!='audit'};need(encode(bridge(api,audit))==raw,'entire forward result equals original');need(pin(encode({k:v for k,v in bridge(api,audit).items()if k!='audit'}))==API,'entire inverse API equality');controls=[]
 for label,bad,scope in [('process-attempt',api,dict(process_attempts=1,Torch_import_attempts=0)),('Torch-attempt',api,dict(process_attempts=0,Torch_import_attempts=1)),('missing-audit-key',api,dict(process_attempts=0)),('API-has-audit',standalone,audit),('changed-source',{**api,'source':dict(api['source'],bytes=0)},audit),('added-field',{**api,'unexpected':True},audit)]:
  try:bridge(bad,scope)
  except ValueError:controls.append(label)
  else:raise ValueError('accepted altered whole report '+label)
 need(len(controls)==6 and a.original.read_bytes()==raw,'all six refusals and whole original reread');r=dict(status='PASS_FULL_ACTUAL_API_CLI_BRIDGE_AND_SIX_CONTROLS',actual_API=API,actual_CLI=CLI,changed_report_field_only='owned CLI audit field',negative_controls=controls,original_runtime_predicates_and_reports_unchanged=True,native_executed=False,Torch_executed=False)
 with a.output.open('x')as f:f.write(json.dumps(r,sort_keys=True,indent=2)+'\n')
 a.output.chmod(0o644);print(json.dumps(r,sort_keys=True))
if __name__=='__main__':main()

#!/usr/bin/env python3
"""Create completion and bridge contracts only after the real unique SOURCE succeeds."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def main():
 ap=argparse.ArgumentParser()
 for name in ("expected-project-sha256","expected-source-report-sha256","expected-source-terminal-sha256","expected-source-output-sha256"):ap.add_argument("--"+name,required=True)
 ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 raw=(HERE/"project.py").read_bytes()
 if hashlib.sha256(raw).hexdigest()!=a.expected_project_sha256:raise ValueError("whole fixed bridge producer")
 sp=importlib.util.spec_from_file_location("exact1247_bridge_seal",HERE/"project.py");p=importlib.util.module_from_spec(sp);sys.modules[sp.name]=p;exec(compile(raw,str(HERE/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__)
 p.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"fixed isolated unoptimized CPython3.12")
 p.parent_contract();p.verify_derivation()
 completion=p.module(HERE/"completion.py",p.COMPLETION,"exact1247_completion_for_seal")
 known={"report":a.expected_source_report_sha256,"terminal":a.expected_source_terminal_sha256,"output":a.expected_source_output_sha256}
 rows={}
 for role,path in completion.paths(p).items():
  content=p.read(path,known.get(role));rows[role]=dict(path=str(path),bytes=len(content),sha256=p.sha(content))
 manifest=dict(schema=completion.SCHEMA,source_job_id=p.SOURCE_JOB,source_sha256=p.SOURCE,project_sha256=p.PROJECT,source_contract_sha256=p.CONTRACT,functions=p.FUNCTIONS,documents=rows,native_executed=False,numerical_qualification_transferred=False)
 watched={p.PARENT_SOURCE:p.read(p.PARENT_SOURCE,p.PARENT_SOURCE_SHA)}
 observed=completion.verify_manifest(p,manifest,watched)
 p.need(not(HERE/"source-completion.json").exists() and not(HERE/"source-contract.json").exists(),"create-only completion and bridge declaration")
 with(HERE/"source-completion.json").open("xb")as f:f.write(p.encoded(manifest))
 contract=p.expected_contract()
 with(HERE/"source-contract.json").open("xb")as f:f.write(p.encoded(contract))
 p.need(p.contract()==contract,"entire actual bridge contract roundtrip")
 report=dict(status="PASS_FIXED9794_SOURCE_COMPLETION_AND_BRIDGE_DECLARATIONS_ONLY",source_sha256=p.SOURCE,functions=p.FUNCTIONS,parent_project_sha256=p.PROJECT,parent_contract_sha256=p.CONTRACT,bridge_project_sha256=a.expected_project_sha256,bridge_contract_sha256=p.sha(p.read(HERE/"source-contract.json")),completion_manifest_sha256=p.sha(p.read(HERE/"source-completion.json")),actual_source_job_id=p.SOURCE_JOB,actual_source_report_sha256=a.expected_source_report_sha256,actual_source_terminal_sha256=a.expected_source_terminal_sha256,actual_source_output_sha256=a.expected_source_output_sha256,actual_source_proof_sha256=rows["proof"]["sha256"],actual_source_input_files=observed["report"]["complete_source_files"],all_complete_completion_documents=len(rows),fresh_source_inverse_executed=False,compiler_executed=False,native_executed=False,numerical_qualification_transferred=False)
 a.output.parent.mkdir(parents=True,exist_ok=True)
 with a.output.open("xb")as f:f.write(p.encoded(report))
 print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()

#!/usr/bin/env python3
"""All21422 original inputs against an independent exact integer oracle."""
import hashlib,itertools,json,sys,time,traceback
from pathlib import Path
import importlib.util
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("cumprod3844_support",HERE/"support.py");S=importlib.util.module_from_spec(spec);spec.loader.exec_module(S)
def main(a):
    S.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"unchanged isolated observer settings")
    out=Path(a.output);out.mkdir(parents=True,exist_ok=False);active=None;totals=None;stage="admission";t=time.monotonic()
    try:
        binding=S.bind(a);S.save(out/"binding.json",binding)
        N,A,wire,observe,G=S.framework();recipes=S.load(HERE/"basis1437/cases.py","original_cumprod_inputs")
        oracle=S.load(HERE/"integer_oracle.py","independent_integer_oracle")
        oracle_gate=oracle.source_check(recipes);S.save(out/"oracle-source-check.json",oracle_gate)
        fixed=recipes.rows();totals=G.counters();processes=[];owners=[];last=-1
        with(out/"actual.jsonl").open("x")as stream:
            for geometry_index,group0 in itertools.groupby(fixed,key=lambda x:x["geometry"]["index"]):
                specs=list(group0);geometry=specs[0]["geometry"]
                words=oracle.logical(geometry);before=oracle.snapshot(geometry,words)
                rows=[oracle.row(spec,words,before)for spec in specs]
                name="geometry-%04d"%geometry_index;stage=name
                S.need(geometry_index==len(processes),"all1666 original groups in order")
                active=N.CapturedRun(wire,observe,Path(a.binary).resolve(),out/name)
                state=G.begin_geometry(active,rows[0],totals)
                for batch in G.batches(rows):
                    actual=G.execute_batch(state,active,batch,totals)
                    for row in actual:
                        S.need(row["index"]==last+1,"no original input skipped or reordered");last=row["index"]
                        row.update(process=name,oracle_kind="independent_exact_integer_modulo_2pow64",
                            historical_fixed_Torch_observation_used=False)
                        stream.write(json.dumps(row,sort_keys=True,allow_nan=False)+"\n")
                final=G.finish_geometry(state,active,totals);active.finish()
                record=S.process_record(active,name);record["final"]=final;processes.append(record)
                for item in active.owner_objects.values():owners.append(dict(item,path=name+"/"+item["file"]))
                active=None;stream.flush()
                if geometry_index%32==0 or geometry_index==1665:
                    print(json.dumps(dict(stage="integer194",geometries=geometry_index+1,cases=totals["cases"]),sort_keys=True),flush=True)
        S.need(totals["cases"]==21422 and totals["geometries"]==1666 and last==21421
            and totals["success"]==14758 and totals["rejected"]==6664
            and totals["output_releases"]==14758 and totals["input_releases"]==1666
            and totals["full_owner_refusals"]==6664,"complete original input denominator and all lifetimes")
        S.need(totals["by_error_type"]=={"IndexError":6664},"all signed-axis mathematical refusals")
        S.recheck(binding["inputs"])
        S.save(out/"processes.json",processes);S.save(out/"owners.json",owners)
        report=dict(status="PASS_ALL21422_ORIGINAL_INPUTS_WITH_INDEPENDENT_INTEGER_ORACLE",
            counts=totals,native=S.NATIVE,source=S.SOURCE,processes=len(processes),
            frames=sum(x["frames"]for x in processes),owner_observations=sum(x["owner_observations"]for x in processes),
            owner_objects=len(owners),original_input_sha256=recipes.digest(fixed),
            source_gate=binding["source_gate"],complete_admission=binding["admission"],
            original_session_timeout_seconds=120,original_matrix_outer_timeout_seconds=7200,
            historical_fixed_Torch_reference_sha256="6d0732291b4cd7baebbeafe78196bbcefc1d4c039251f396a9f039b4a4617087",
            historical_fixed_Torch_reference_missing=True,historical_Torch_qualification_transferred=False,
            independent_integer_oracle=True,Torch_executed=False,HIA_interpreter_used=False,native_executed=True,
            all_inputs_whole_bytes_and_identity_rechecked=True,whole_PyTorch_rewrite_complete=False,
            elapsed_seconds=time.monotonic()-t)
        S.save(out/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
    except BaseException:
        code=active.failure()if active else None
        S.save(out/"failure.json",dict(status="FAIL",stage=stage,counts=totals,child_exit=code,traceback=traceback.format_exc()))
        raise
if __name__=="__main__":main(S.arguments(__doc__).parse_args())

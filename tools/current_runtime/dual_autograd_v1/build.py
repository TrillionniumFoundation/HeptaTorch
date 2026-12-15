#!/usr/bin/env python3
"""Cold-build both fixed AD engines without changing application resource gates."""
import argparse, json, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0,str(HERE))
from compose import read,identity,need
TOOLS = {
    "compiler":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    "linker":"8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent","source2019","compiler","linker","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated cold builder with assertions enabled")
    for name,pin in TOOLS.items():
        read(getattr(args,name),pin)
    output = args.output.resolve()
    output.mkdir(parents=True,exist_ok=False)
    (output/"processes").mkdir()
    before = {str(path.resolve()):identity(read(path)) for path in
              (args.parent,args.source2019,args.compiler,args.linker,HERE/"build.py",HERE/"compose.py",HERE/"reconstruct.py")}
    processes = []

    def run(label,script,*arguments):
        command = [sys.executable,"-I","-S","-B",str(script),*map(str,arguments)]
        started = time.monotonic()
        result = subprocess.run(command,cwd=ROOT,capture_output=True,timeout=900)
        (output/"processes"/(label+".stdout")).write_bytes(result.stdout)
        (output/"processes"/(label+".stderr")).write_bytes(result.stderr)
        processes.append(dict(stage=label,argv=command,exit_code=result.returncode,seconds=time.monotonic()-started,
                              stdout=identity(result.stdout),stderr=identity(result.stderr)))
        (output/"processes.json").write_text(json.dumps(processes,indent=2,sort_keys=True)+"\n")
        if result.returncode:
            sys.stderr.buffer.write(result.stderr)
        need(result.returncode == 0,"actual stage failed: "+label)
        print(json.dumps(dict(stage=label,exit_code=0,stdout=result.stdout.decode()),sort_keys=True),flush=True)

    run("donor",HERE/"reconstruct.py","--source2019",args.source2019.resolve(),"--output",output/"donor")
    run("compose",HERE/"compose.py","--parent",args.parent.resolve(),"--source2019",args.source2019.resolve(),
        "--donor",output/"donor/ieee2071.hepta","--output",output/"composed")
    partition = ROOT/"tools/current_runtime/integrated_is_set_to1317_v1"
    run("partition",partition/"partition_portable.py","--runtime",output/"composed/aggregate.hepta",
        "--rng",partition/"rng03.hepta","--owners",partition/"owners.hepta","--name","dual-autograd-v1",
        "--prefix","hiadual","--output",output/"source")
    run("native",ROOT/"tools/current_runtime/linker_input32_v1/portable.py","--manifest",output/"source/manifest.json",
        "--source-root",output/"source","--compiler",args.compiler.resolve(),"--linker",args.linker.resolve(),
        "--output",output/"native")
    admission = json.loads(read(output/"composed/source-admission.json"))
    build = json.loads(read(output/"native/build.json"))
    elf = read(output/"native/heptatorch")
    need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["functions"] == admission["functions"]
         and build["source_sha256"] == admission["source_sha256"] and build["objects_reused"] is False
         and build["all_inputs_unchanged"] is True and build["native_sha256"] == identity(elf)["sha256"],
         "complete actual fresh native build")
    need(len(elf) <= 8<<20,"unchanged 8 MiB application executable admission limit")
    need(all(identity(read(path)) == pin for path,pin in before.items()),"whole inputs unchanged after actual build")
    result = dict(schema="heptatorch.dual-autograd.cold-build.v1",status="PASS_NATIVE_BUILD_ONLY",
        functions=build["functions"],units=build["units_planned"],prefix="hiadual",
        source_sha256=build["source_sha256"],native_sha256=build["native_sha256"],native_bytes=len(elf),
        application_maximum_bytes=8<<20,application_limit_unchanged=True,
        complete_parent_and_donor_inverses=True,source_admission=identity(read(output/"composed/source-admission.json")),
        donor_reconstruction=identity(read(output/"donor/report.json")),actual_build=identity(read(output/"native/build.json")),
        processes=processes,inputs=before,objects_reused=False,native_toolchain_rebuilt_by_this_command=False,
        native_application_built=True,native_application_executed=False,runtime_qualified=False,
        actual_Torch_executed=False,full_pytorch_rewrite_complete=False)
    (output/"candidate.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:result[k] for k in ("status","functions","units","source_sha256","native_sha256","native_bytes")},sort_keys=True))


if __name__ == "__main__":
    main()

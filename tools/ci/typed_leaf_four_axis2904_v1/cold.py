#!/usr/bin/env python3
"""Restore exact public2849 inputs, recompose through2895, and cold-build actual2904 once."""
import argparse, hashlib, importlib.util, io, json, lzma, os
from pathlib import Path
import sys, tarfile, traceback

SOURCE_PINS = {
  "tools/current_runtime/typed_leaf_layout2849_v1/compose.py": {
    "bytes": 15892,
    "sha256": "a88a0dc8d7b1fb53f4b6e76c6d8cbb2f4b99864a92283c2fa820cb9a4841f391"
  },
  "tools/current_runtime/typed_leaf_layout2849_v1/kernels.hepta": {
    "bytes": 42926,
    "sha256": "a0259be133ff149573e765f278bb512efe9658a2eb653541cb998d3fd4c7138a"
  },
  "tools/current_runtime/typed_leaf_layout2849_v1/basis-source-checker.py": {
    "bytes": 9493,
    "sha256": "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"
  },
  "tools/current_runtime/typed_leaf_version2873_v1/compose.py": {
    "bytes": 7671,
    "sha256": "4b04a898b67ef6a6a7aa7f349c9afcdc7f2a289d8558fdc57fa56ee8ee11d0f2"
  },
  "tools/current_runtime/typed_leaf_version2873_v1/kernels.hepta": {
    "bytes": 861,
    "sha256": "e8583b020cfc56d536b76b0fcce240f0478dddf38dd9ac8c2f43c13e2d42e678"
  },
  "tools/current_runtime/typed_leaf_version2873_v1/basis-source-checker.py": {
    "bytes": 9493,
    "sha256": "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"
  },
  "tools/current_runtime/typed_leaf_interleave2876_v1/compose.py": {
    "bytes": 9433,
    "sha256": "b339e33ce8e74e751c0020a6881626f924f86b330f13f2c0aaa5b4ab5c5214a3"
  },
  "tools/current_runtime/typed_leaf_interleave2876_v1/kernels.hepta": {
    "bytes": 27758,
    "sha256": "9e4307ce88364dd91b25716d9bdbf041e33fa952c8718791edcba4718f842b98"
  },
  "tools/current_runtime/typed_leaf_interleave2876_v1/basis-source-checker.py": {
    "bytes": 9493,
    "sha256": "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"
  },
  "tools/current_runtime/typed_leaf_three_axis2885_v1/compose.py": {
    "bytes": 11651,
    "sha256": "5a4d6f9592d2366a5b699206cad5a203a0be35ffaa782ee6d700e9de3a522a86"
  },
  "tools/current_runtime/typed_leaf_three_axis2885_v1/kernels.hepta": {
    "bytes": 44437,
    "sha256": "940bd3a6d39478f8383dc209c678ace385f7b863112fd6a8d6c22e4ac7dbd5d8"
  },
  "tools/current_runtime/typed_leaf_three_axis2885_v1/basis-source-checker.py": {
    "bytes": 9493,
    "sha256": "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"
  },
  "tools/current_runtime/typed_leaf_three_axis2885_v1/build.py": {
    "bytes": 8585,
    "sha256": "9ccf280014d3f1edebfc7d76b19e0b8b300cbed753b6d1333af0454551b48736"
  },
  "tools/current_runtime/typed_leaf_three_axis2885_v1/generate.py": {
    "bytes": 20524,
    "sha256": "cd5c58f69ee3c1cee1d2dbf6867e113a3ea7386b39981bf45c79953512f99fc9"
  },
  "tools/current_runtime/typed_leaf_three_axis2885_v1/basis-hia-emitter.py": {
    "bytes": 31731,
    "sha256": "0ba54b24711ac50a53566671246279a2cffd1480d1951bafe56c5c2c1275c2fd"
  },
  "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py": {
    "bytes": 6372,
    "sha256": "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de"
  },
  "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py": {
    "bytes": 18770,
    "sha256": "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"
  },
  "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta": {
    "bytes": 23515,
    "sha256": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
  },
  "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta": {
    "bytes": 19708,
    "sha256": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
  },
  "tools/current_runtime/linker_image16_v1/portable.py": {
    "bytes": 3844,
    "sha256": "2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d"
  },
  "tools/current_runtime/linker_image16_v1/native-lock.json": {
    "bytes": 1029,
    "sha256": "90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38"
  },
  "tools/current_runtime/linker_image16_v1/application_reader.py": {
    "bytes": 4953,
    "sha256": "f91c93b10c2456c5d48a1d82a5aaa09617f0da1e92c9a3a4a0bbfd80d4c6b6a2"
  },
  "tools/current_runtime/linker_input32_v1/portable.py": {
    "bytes": 18771,
    "sha256": "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a"
  },
  "tools/stack_budget/inspect_stack.py": {
    "bytes": 4962,
    "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
  },
  "tools/strict_private_reference_v1/dependencies.py": {
    "bytes": 8480,
    "sha256": "e30f36a815b25bf96c54fee4b5cde19fc9151aa129c2b2c47388433471ba1e6c"
  },
  "tools/ci/package_evidence_v1.py": {
    "bytes": 6541,
    "sha256": "38954bdfae3dbb87c195c8f2cb775bee12dea96022ec6fd74ec97fcd3e6c3598"
  },
  "compatibility/pytorch-oracle-lock.json": {
    "bytes": 5018,
    "sha256": "ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"
  },
  "compatibility/pytorch-reference-requirements.txt": {
    "bytes": 447,
    "sha256": "cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89"
  },
  "tests/typed_leaf_three_axis2885_v1/binding.py": {
    "bytes": 7760,
    "sha256": "a98e66c4c5651de50bdc4f03b8eee6ac68553300c0acc03382250d9f93ebf494"
  },
  "tests/typed_leaf_three_active4_v1/fixture/three-active4.py": {
    "bytes": 25481,
    "sha256": "a83cf87df44ede7b85a3e2e60cb4fabf0790137f54ca663df5d136ab7f897641"
  },
  "tests/typed_leaf_three_active4_v1/basis-interleaved32.py": {
    "bytes": 26446,
    "sha256": "cf7571bb7af5bebd3efc20859b1e4caeca2af0dcc7f215ea835f25330aae3d9c"
  },
  "tests/typed_leaf_three_active4_v1/source-admission.json": {
    "bytes": 5235,
    "sha256": "b18599e9e6e48a1d9ec5d2895096cbb90e3891a5af43f12d3f706ee8f374e38f"
  },
  "tests/native_extensions_v3/cold_pair.py": {
    "bytes": 9857,
    "sha256": "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"
  },
  "tools/current_runtime/typed_leaf_hole2894_v1/compose.py": {
    "bytes": 10486,
    "sha256": "f32240776d55dba0ec38d8b1fc2ed3bee19ce74b5677cf9189e27cf336dfc8ab"
  },
  "tools/current_runtime/typed_leaf_hole2894_v1/kernels.hepta": {
    "bytes": 9120,
    "sha256": "5088a203fa35831a4cf477cb546df3ccf5a48bc7ea8ee984798c17bf6cf6c405"
  },
  "tools/current_runtime/typed_leaf_hole2894_v1/basis-source-checker.py": {
    "bytes": 9493,
    "sha256": "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"
  },
  "tools/current_runtime/typed_leaf_hole2894_v1/build.py": {
    "bytes": 8561,
    "sha256": "00a6d76c48c26e0340a68fe7f7eb9ed632b360d0209e8dcb77d986ecc696c1dd"
  },
  "tests/typed_leaf_hole2894_v1/binding.py": {
    "bytes": 7722,
    "sha256": "b5274122935a0672edc0cca8d2b58ddf2d63efdd06382a13d26ae0bb0aaaa53a"
  }
}
SOURCE_PINS.update({
  "tools/current_runtime/typed_leaf_four_axis2895_v1/compose.py": {
    "bytes": 13122,
    "sha256": "674281d7b3e606afbba6ea4eb41c7af82e7e2c3cf4821c09f06d2906c3fe7f96"
  },
  "tools/current_runtime/typed_leaf_four_axis2895_v1/kernels.hepta": {
    "bytes": 65738,
    "sha256": "660d43722de5e2f3f699562df961b634eb638645c297af14d21cd70db8bc68d5"
  },
  "tools/current_runtime/typed_leaf_four_axis2895_v1/basis-source-checker.py": {
    "bytes": 9493,
    "sha256": "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"
  },
  "tools/current_runtime/typed_leaf_four_axis2895_v1/generate.py": {
    "bytes": 22637,
    "sha256": "1d19c94fb56999e44a423a05a864deeef5096680b635467a64dac94e9d7f8cb9"
  },
  "tools/current_runtime/typed_leaf_four_axis2895_v1/basis-hia-emitter.py": {
    "bytes": 31731,
    "sha256": "0ba54b24711ac50a53566671246279a2cffd1480d1951bafe56c5c2c1275c2fd"
  },
  "tools/current_runtime/typed_leaf_four_axis2895_v1/build.py": {
    "bytes": 8636,
    "sha256": "b3fc2d17aa82553a547d3a0c0d36726a6785444ebbb821f2f296d31962129729"
  },
  "tests/typed_leaf_four_axis2895_v1/binding.py": {
    "bytes": 8264,
    "sha256": "9b5039fc8307ed8f6d407cc3b23502c22355ef6ffe2ca8a49fac2abe94af23d2"
  }
})
CAPSULE = {"bytes":855820,"sha256":"1cc9148d69bab714fc0698a0c1f6bbf840072ff1950cecf79415c5e9043b7059"}
TAR = {"bytes":10496000,"sha256":"8a1f528622eee52bed4a9c948735cea91d209598c76a519d4094468b159b548e"}
MEMBERS = {
 "parent2849/aggregate.hepta":{"bytes":9302597,"sha256":"80205f134cbe38355687f0d3ab7ddcc86010e1f8b776247785faf6246409fb07","mode":384},
 "toolchain/stack-module-compiler":{"bytes":729088,"sha256":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f","mode":320},
 "toolchain/stack-linker-session":{"bytes":450560,"sha256":"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68","mode":320},
 "manifest.json":{"bytes":961,"sha256":"32528157be00b87eefc2a963c4d9587e6a3d5ffed3d378c265fb44370e5a84a1","mode":420}}
CHAIN = [
 ("typed_leaf_layout2849_v1",2873,9381699,"0b778db8ef648ec5c0335d8dd7e1ab46c37f0ca26c4f6b1c847a2ca32eab68f3"),
 ("typed_leaf_version2873_v1",2876,9389554,"66b5d07bdb2cb62f62792309db95ba9d0e7d2a0cef1437fa8347beb4b1c85c95"),
 ("typed_leaf_interleave2876_v1",2885,9417336,"68dbaa4ec0e2c7aefdf76dd6997feff61c288c7fafd2a1533da401a2f45ed071"),
 ("typed_leaf_three_axis2885_v1",2894,9461791,"757e56cd113ddeca31867b8d7380e5e518a00909915476e56298570fe72170e5"),
 ("typed_leaf_hole2894_v1",2895,9470918,"c4a4c4b8b57539508907ed06f6470fdb062c9f736bca6765bc9a621947bfc556")]
BUILDER = "tools/current_runtime/typed_leaf_four_axis2895_v1/build.py"
BINDING = "tests/typed_leaf_four_axis2895_v1/binding.py"
FINAL_SOURCE = {"bytes":9536677,"sha256":"07f82086b6c68b4617fb8a1bdb686331438f8306f71a4542a8bc66abe1e89da6"}
FINAL_NATIVE = {"bytes":10952704,"sha256":"ef8d53ccdbaeb18a9b05e6c181118db970ed6d69d15e6ab17e0c7f763c6e86c9"}

def need(ok, message):
    if not ok: raise AssertionError(message)
def identity(raw): return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def pin(path):
    path=Path(path);before=path.stat()
    with path.open("rb") as handle: result=dict(bytes=before.st_size,sha256=hashlib.file_digest(handle,"sha256").hexdigest())
    after=path.stat()
    need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_mode)==
         (after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_mode),"complete immutable read "+str(path))
    return result
def save(path,value):
    with Path(path).open("x") as handle: json.dump(value,handle,indent=2,sort_keys=True);handle.write("\n")
def load(repo,path,name):
    target=repo/path;need(pin(target)==SOURCE_PINS[path],"whole original source "+path)
    spec=importlib.util.spec_from_file_location(name,target);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(pin(target)==SOURCE_PINS[path],"whole imported source unchanged "+path);return module
def restore(capsule,out):
    need(pin(capsule)==CAPSULE,"whole public capsule")
    encoded=capsule.read_bytes();decoder=lzma.LZMADecompressor();raw=decoder.decompress(encoded)
    need(decoder.eof and not decoder.unused_data and identity(raw)==TAR,"whole original tar and XZ CRC/EOF")
    out.mkdir(parents=True,exist_ok=False);seen=[]
    with tarfile.open(fileobj=io.BytesIO(raw),mode="r:") as archive:
        for member in archive:
            need(member.isfile() and member.name in MEMBERS and member.name not in seen,"exact regular member without aliases")
            expected=MEMBERS[member.name];need(member.size==expected["bytes"] and member.mode==expected["mode"],"original size and mode")
            need(member.uid==member.gid==member.mtime==0 and member.uname==member.gname=="","fixed normalized archive metadata")
            data=archive.extractfile(member).read()
            need(identity(data)=={k:expected[k]for k in ("bytes","sha256")},"whole member bytes")
            target=out/member.name;target.parent.mkdir(parents=True,exist_ok=True)
            with target.open("xb")as handle:handle.write(data)
            target.chmod(member.mode)
            need(pin(target)==identity(data) and target.stat().st_mode&0o777==member.mode,"entire physical extraction readback")
            seen.append(member.name)
    need(set(seen)==set(MEMBERS),"all public members exactly once")
    manifest=json.loads((out/"manifest.json").read_bytes())
    need(manifest["files"]==[dict(path=name,**value)for name,value in MEMBERS.items()if name!="manifest.json"]
         and manifest["numeric_qualification"]is False and manifest["parent_functions"]==2849,"fixed source-only capsule manifest")
    return dict(capsule=CAPSULE,tar=TAR,members=MEMBERS,all_members_read=True,xz_CRC_EOF=True,
                all_physical_bytes_and_modes_read_back=True,numerical_qualification_transferred=False)
def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository","capsule","output"):parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"use -I -S -B")
    repo=args.repository.resolve(strict=True);capsule=args.capsule.resolve(strict=True);out=args.output.absolute()
    out.mkdir(parents=True,exist_ok=False);failure=None
    paths=[Path(__file__).resolve(),capsule,*[repo/name for name in SOURCE_PINS]]
    before={str(path):pin(path)for path in paths}
    need(all(before[str(repo/name)]==value for name,value in SOURCE_PINS.items()),"all45 complete original and current producers and consumers")
    save(out/"inputs-before.json",before)
    try:
        restore_report=restore(capsule,out/"restored");save(out/"restoration.json",restore_report)
        builder=load(repo,BUILDER,"hole2895_original_complete_process_capture")
        parent=out/"restored/parent2849/aggregate.hepta";chain=[]
        for folder,count,size,digest in CHAIN:
            relative="tools/current_runtime/"+folder+"/compose.py";target=out/"source-chain"/str(count)
            terminal=builder.run([sys.executable,"-I","-S","-B",str(repo/relative),"--parent",str(parent),"--output",str(target)],out/"processes"/str(count),1200)
            result=json.loads((target/"source-admission.json").read_bytes())
            need(result["functions"]==count and result["complete_parent_source_inverse"]is True
                 and result["source"]==dict(bytes=size,sha256=digest)
                 and pin(target/"aggregate.hepta")==result["source"],"whole frozen source stage "+str(count))
            composer=load(repo,relative,"hole2895_source_inverse_"+str(count))
            rebuilt,admission=composer.compose(parent)
            need(rebuilt==(target/"aggregate.hepta").read_bytes() and admission==result,"independent entire recomposition and all admission fields")
            chain.append(dict(functions=count,source=result["source"],parent=pin(parent),complete_admission=result,terminal=terminal))
            parent=target/"aggregate.hepta"
        save(out/"source-chain.json",chain)
        cold=out/"cold"
        terminal=builder.run([sys.executable,"-I","-S","-B",str(repo/BUILDER),"--parent",str(parent),
            "--compiler",str(out/"restored/toolchain/stack-module-compiler"),"--linker-image16",str(out/"restored/toolchain/stack-linker-session"),
            "--repo-root",str(repo),"--output",str(cold)],out/"processes/actual-cold2904",2400)
        need(pin(cold/"aggregate.hepta")==FINAL_SOURCE and pin(cold/"native/heptatorch")==FINAL_NATIVE,"whole frozen actual2904 identities")
        binding=load(repo,BINDING,"hole2895_original_full_artifact_reader")
        bound=binding.bind(cold/"build.json",cold/"native/heptatorch");save(out/"complete-build-binding.json",bound)
        top=json.loads((cold/"build.json").read_bytes())
        need(top["functions"]==2904 and top["units"]==55 and top["native_processes"]==56,"all actual planned native processes")
        report=dict(status="PASS_PUBLIC_SOURCE_CHAIN_AND_ONE_ACTUAL2904_COLD_BUILD",source=FINAL_SOURCE,native=FINAL_NATIVE,
            source_only_parent_chain=[2849,2873,2876,2885,2894,2895],actual_cold_builds=1,functions=2904,objects=55,native_processes=56,
            complete_final_binding=bound,complete_outer_process=terminal,whole_original_source_inverses=True,
            numeric_qualification_transferred=False,actual_HIA_application_executed=False,actual_Torch_executed=False,
            earlier_unknown816_replaced=False,full_pytorch_rewrite_complete=False)
        save(out/"report.json",report);print(json.dumps({k:report[k]for k in ("status","functions","objects","source","native")}),flush=True)
    except BaseException:
        failure=traceback.format_exc();save(out/"failure.json",dict(status="FAIL_PUBLIC_SOURCE_CHAIN_OR_ACTUAL2904_COLD_BUILD",traceback=failure));raise
    finally:
        after={str(path):pin(path)for path in paths};save(out/"inputs-after.json",after)
        need(after==before,"all entire source/toolchain inputs unchanged")
if __name__=="__main__":main()


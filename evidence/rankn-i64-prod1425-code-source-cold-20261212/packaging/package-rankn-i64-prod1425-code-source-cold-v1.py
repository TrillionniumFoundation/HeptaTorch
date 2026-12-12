#!/usr/bin/env python3
"""Complete prod154 production and small actual source/cold evidence; no gate rerun."""
from pathlib import Path
import hashlib,importlib.util,json,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
C=B/"continuation-inputs";T=B/"HeptaTorch/tools/current_runtime"
Q=T/"rankn_i64_prod_v1";S=B/"rankn-i64-prod-draft-v1/source-v1";D=B/"rankn-i64-prod-draft-v1/native-build-v1"
O=B/"publication-rankn-i64-prod1425-code-source-cold-increment-v1"
PREFIX="tools/current_runtime/rankn_i64_prod_v1"
E="evidence/rankn-i64-prod1425-code-source-cold-20261212"
LIB=C/"selected-code-result-packet-library-v1.py"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
raw=LIB.read_bytes();need(sha(raw)=="3f8cdda3971dff71adabbcff7814a3afc7b799188ab2578955792e879c6b8ba6","whole packet library")
sp=importlib.util.spec_from_file_location("selected_packet",LIB);p=importlib.util.module_from_spec(sp);sys.modules[sp.name]=p;exec(compile(raw,str(LIB),"exec"),p.__dict__)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original isolated observer mode")
contract_raw=Q.joinpath("source-contract.json").read_bytes();need(sha(contract_raw)=="4313bce6f34eb83bf908de433273c97c559c165ad682b506168509892bdb1974","actual production contract")
contract=json.loads(contract_raw)
need({x.relative_to(Q).as_posix()for x in Q.rglob("*")if x.is_file()}==set(contract["local_inputs"])|{"source-contract.json"},"complete22 production inventory")
pack=p.Packet(O,PREFIX,E,"Opcode154 complete1425 source and own fresh cold; numerical qualification pending")
for name in sorted(set(contract["local_inputs"])|{"source-contract.json"}):
 path=Q/name;pin=contract["local_inputs"].get(name,sha(contract_raw));b=path.read_bytes()
 need(sha(b)==pin,"complete production leaf "+name)
 pack.add(path,"production/"+name,dict(bytes=len(b),sha256=pin),PREFIX+"/"+name)
selected=[
 (C/"admit-rankn-i64-prod1425-source-v1.py","controllers/admit-rankn-i64-prod1425-source-v1.py","2b761b7d0bfd2ff37c342d11daedb05c61d3b991545cabd89de544afdf9bfe07"),
 (C/"admit-rankn-i64-prod1425-source-v1-derivation.json","controllers/admit-rankn-i64-prod1425-source-v1-derivation.json","41df1d375085ffbe8843d687444f2c8de174ec6eb95b4b45ed7bc260970bc5eb"),
 (C/"admit-rankn-i64-argextrema1419-source-v2.py","controllers/original-admit-rankn-i64-argextrema1419-source-v2.py","7e62c8dc1b58128ad288bbdd2eb7e6cf8f2831f6af431a475c92fa3f9287d05d"),
 (C/"rankn-i64-prod1425-hia-source-input-v1.json","controllers/rankn-i64-prod1425-hia-source-input-v1.json","b6bb1c865e8e354a67258601363c72a6a3d0d47c6e55cf8aeadbfad0e053bcc1"),
 (C/"launch-rankn-i64-prod1425-source-v1-intent.json","controllers/launch-rankn-i64-prod1425-source-v1-intent.json","b6597df850f619c9d98232b7f05635c094cc6017d7d2568e55bfe2eaf60bbad1"),
 (C/"rankn-i64-prod1425-source-v1-actual-authority.json","actual/source-authority.json","0104e7319cfe5ec6b52d48ed2e4b6e229173f6c5610d884874f31a3d58d598df"),
 (C/"launch-rankn-i64-prod1425-cold-v1-intent.json","controllers/launch-rankn-i64-prod1425-cold-v1-intent.json","ee4b00e9f4af7347c75ef9fd250c7cfd35cc4dfd7a816e933eda7a11a04d7119"),
 (C/"rankn-i64-prod1425-cold-v1-actual-authority.json","actual/cold-authority.json","b124f22584dae83f6ffc470686a95204268fb5f8ba3ba6b870d42288c8bccedb"),
 (C/"rankn-i64-argextrema1419-cold-v1-actual-authority.json","actual/original1419-cold-authority.json","b6fbf8e601e73c034d8162018ea1f69e7a9658b39328e84a881bb7b5e3f9c196"),
 (C/"rankn-i64-prod-reference-v1-actual-authority.json","actual/fixed-reference-authority.json","9ba2e3e5c545baf9ed9c00b67242f73148b9fb9f9cb9234cb151639e6fbbc60c"),
 (B/"rankn-i64-prod-reference-v1/report.json","reference/report.json","07cd29de3aa8f3aebe74d1aa0cc5978d45393b21ccd6aa3dd58591bc4dee1272"),
 (T/"rankn_i64_prod_reference_v1/reference-contract.json","reference/reference-contract.json","efcfd43c8ca5682f2bd403efe108cc48e7973a46ae46312b7b43ad2ce0b10021"),
 (B/"rankn-i64-prod-observation-census-recovery-v1/report.json","reference/whole-observation-census.json","68b384d70f418ec046623ac80ec1bf88b17122cc484e1459cd97244c0b4dd576"),
 (T/"tensor_rankn_unified1396_v2/build_portable.py","build-framework/build_portable.py","6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"),
 (T/"tensor_rankn_unified1396_v2/partition_portable.py","build-framework/partition_portable.py","ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de")]
for path,name,pin in selected:
 b=path.read_bytes();pack.add(path,name,dict(bytes=len(b),sha256=pin),E+"/"+name)
for name in ("report.json","source-proof.json","source-controls.json","input-inventory.json","source-controller.py","source-controller-origin.py","source-controller-derivation.json","reference-actual-authority.json","source-contract.json","partition.stdout","partition.stderr","partition-process.json","partition/manifest.json","partition/partition.json"):
 pack.add(S/name,"source/"+name,publication=E+"/source/"+name)
build_raw=(D/"build.json").read_bytes();need(sha(build_raw)=="e62718f7404fe172915d9968c353a91f2a6456c8af373f8c2440f84a95540f9a","actual whole cold build")
build=json.loads(build_raw)
need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["functions"]==1425 and build["units_planned"]==len(build["units"])==27 and len(build["processes"])==28 and not build["objects_reused"]and build["all_inputs_unchanged"],"complete successful fresh cold")
need(build["source_sha256"]==contract["source_sha256"]=="16ac9c87bd63ff7e464b0b56a10d455fa241e8cb5c49cc2ee012d935cf490661"and build["native_sha256"]=="adf92450f63eb816dcc9122870a5429190fb860e71aa4e9480e81d1532d5c4ce","exact candidate and image")
for name in ("build.json","manifest.json","link.stderr"):
 pack.add(D/name,"cold/"+name,publication=E+"/cold/"+name)
for row in build["units"]:
 name=row["name"]
 pack.add(D/(name+".stderr"),"cold/"+name+".stderr",publication=E+"/cold/"+name+".stderr")
 pack.external_file(D/(name+".hepta"),dict(bytes=(D/(name+".hepta")).stat().st_size,sha256=row["source_sha256"]),reason="complete compiled unit source; not embedded in this code/results increment")
 pack.external_file(D/(name+".o"),dict(bytes=row["object_bytes"],sha256=row["object_sha256"]),reason="actual fresh compiled object; binary bytes remain outside this increment")
pack.external_file(S/"aggregate.hepta",dict(bytes=4631794,sha256=contract["source_sha256"]),reason="complete aggregate reconstructible from exact published parent1419 and production composer")
pack.external_file(D/"runtime.hepta",dict(bytes=4631794,sha256=contract["source_sha256"]),reason="exact cold-build aggregate copy; no base64 source duplication")
pack.external_file(D/"heptatorch",dict(bytes=6000640,sha256=build["native_sha256"]),reason="actual native image is not included in this metadata increment")
link=next(x for x in build["processes"]if x["name"]=="link")
pack.external_file(D/"link.request.bin",dict(bytes=link["input_bytes"],sha256=link["input_sha256"]),reason="complete actual linker request; binary product remains external")
for name in("stack-module-compiler","stack-linker-session"):pack.external_file(D/"toolchain"/name,reason="fixed original actual native tool bytes remain external")
pack.external_file(B/"rankn-i64-prod-reference-v1/observations.jsonl",dict(bytes=128575472,sha256="9f019fa965b30395975e883a53c9831f8e7f5ec3faf0e80c41b93d528a168e80"),reason="all43100 frozen reference rows; root previously published reference source and this increment binds the whole physical result")
pack.add(LIB,"packaging/selected-code-result-packet-library-v1.py",dict(bytes=len(raw),sha256=sha(raw)),E+"/packaging/selected-code-result-packet-library-v1.py")
pack.add(Path(__file__),"packaging/package-rankn-i64-prod1425-code-source-cold-v1.py",publication=E+"/packaging/package-rankn-i64-prod1425-code-source-cold-v1.py")
readme="""# CPU I64 product: complete1425 source and own cold build

This increment contains every one of22 production files, the entire original-to-new HIA templates and composer, whole source-controller inverse, exact launch requests and raw authoritative H source/cold records, full source proof/input inventory/controls, complete build report and27 compiler stderr streams. The selected archive is restored with every original byte and POSIX mode checked.

Source dda6 passed1425 functions,18010 blocks,64946 instructions,27 original partitions,10 source variants/20 actual refusals. All1418 non-dispatch parent bodies are byte-identical; the parent dispatcher is retained as a complete renamed function. Fresh cold ddf7 compiled27 new objects and linked once using unchanged fixed tools/limits. Native image is6000640 bytes, SHA256 adf92450f63eb816dcc9122870a5429190fb860e71aa4e9480e81d1532d5c4ce.

Opcode154 is CPU no-gradient I64 product, using signed-axis/whole-input ABI and wrap multiplication. Empty selected extent returns multiplicative identity1. Every logical input load is checked; zero does not short-circuit. All new results have version0. Whole-input keepdim=True is an unsupported overload in this finite ABI, status7; fixed-reference IndexError maps to status2.

No native numerical qualification, OOM gate, independent pure numerical replay, or full-upstream compatibility is claimed here. The forthcoming43100-case qualifier is separate. No completed gate was rerun for packaging.

The complete aggregate,27 objects, native ELF, linker request/tool snapshots and128575472-byte reference observations remain external and are individually size/SHA256/mode indexed. They are not base64-embedded and this small increment is not a complete offline runtime-evidence archive. Full input identities are preserved in the actual source and build reports. The exact1419 parent production was published in cf7df50a2af0751c266b470aec3843fda662f542, and fixed product reference code in a0408a46; inherited qualification is not transferred.
"""
result=dict(status="SOURCE_AND_FRESH_COLD_ONLY",source_job="1a2699fca70-10ced-dda6",cold_job="1a269a2451d-10ced-ddf7",source_sha256=contract["source_sha256"],functions=1425,units=27,source_variants=10,source_refusals=20,native_sha256=build["native_sha256"],runtime_qualified=False,numerical_cases_run=0,reference_cases43100_fixed=True,complete_parent_inverse=True,full_upstream_contract_qualified=False)
pack.finish(readme,result)

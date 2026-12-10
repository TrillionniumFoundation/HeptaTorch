import hashlib,json,lzma,pathlib,stat
base=pathlib.Path("/home/qq/heptatorch-work/20261210-96be4b2d")
root=base/"HeptaTorch"
owned=root/"tools/current_runtime/integrated_activation1063"
run=base/"integrated-activation1063/attempt-v1"
evidence=owned/"evidence/source-only-v1"
evidence.mkdir(parents=True,exist_ok=False)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def exact(path,digest=None):
 st=path.lstat()
 assert stat.S_ISREG(st.st_mode) and st.st_nlink==1
 raw=path.read_bytes()
 assert digest is None or sha(raw)==digest
 after=path.lstat()
 assert (st.st_dev,st.st_ino,st.st_size,st.st_mode,st.st_mtime_ns,st.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mode,after.st_mtime_ns,after.st_ctime_ns)
 return raw,stat.S_IMODE(st.st_mode)
def save(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw)
 path.chmod(mode)
def dump(path,value):save(path,(json.dumps(value,sort_keys=True,indent=2)+"\n").encode())
docs=json.loads("{\"README\":\"# Integrated activation1063\\n\\nThis candidate adds the frozen native F32 Mish implementation to ownership/layout1056 and repairs the forward history ordering of three existing activations. Its source identity is `272307f55c8176591fa72ab28c6281107c499c5f9272d905faa454c319b30a14`.\\n\\nThe complete source seal has passed. Native compilation and the new candidate's numerical and lifetime qualifications are separate gates. The results table in [RESULTS.md](RESULTS.md) records the observed stage; standalone component results are not transferred to this candidate.\\n\\n## Native changes\\n\\nThe parent is the entire 1056 source `01c20e8721ed19e1d27f04533df1187d2834b3326a4572aaddaed8c92e3ac566`. All 1056 bodies are accounted for: 1,047 remain byte identical, nine change, and seven functions are added. The resulting count is 1,063; this count describes native helper functions, not PyTorch API coverage.\\n\\nThe four Mish source files are byte identical to the qualified Mish v2 files. They contain its unary and backward dispatchers and five native implementation functions. The original1056 dispatch bodies survive under `mish_previous_unary` and `mish_previous_apply_node`. Five exact membership splices extend saved input, direct gradient, owned contribution, incoming layout, and preserve routing with graph 74. The public command is 3, unary selector 65553.\\n\\nThe additional changes are in `native_f32_tanhshrink`, `native_f32_softsign`, and `native_f32_logsigmoid`. Each now calls the existing native `to_view_refresh` before reading input metadata or allocating output. A failed refresh returns through that function's original failure block, preserving its error. Every original block beginning with `block start` is retained byte for byte. The existing unary dtype admission remains in the preserved dispatch chain.\\n\\n## Why the refresh must precede allocation\\n\\nThe independently retained same-view v2 diagnostic exercised 24 cases: six each for Tanhshrink, Softsign, LogSigmoid, and the already fixed Mish control. All 18 cases for the first three failed when backward ran on the new target. All six Mish controls passed. The first native error was saved before terminal auditing, so the status 9 failure is distinct from the earlier observer hashing error.\\n\\nThe native `history_order` function reads descriptor offset 632 (word 79), falling back to offset 320 (word 40) when that override is zero. A refreshed public view can acquire a newer history order than its numeric node identifier. Allocating the child first allowed the later refresh to give the parent an order greater than or equal to that child. The old graph was redirected to a private history snapshot, but the new graph was invalid.\\n\\nThe new entry refreshes the view first, allowing subsequent output allocation to establish the required order. This does not alter SavedTensor policy: the tests preserve Torch's distinct behavior for Tanhshrink's saved hidden result and the saved inputs of the other activations. The old target and the new target remain independently checked.\\n\\n## Complete source and driver inverses\\n\\n`recover_parent` removes the Mish suffix, restores both previous dispatchers and all five membership splices, and removes exactly the three early refresh entries. It requires complete equality with the fixed 1056 parent. `verify_source(candidate_bytes, bind)` then follows the entire frozen source chain back to original800, checking every bound input again.\\n\\nThe parent metadata is pinned to project `2448f2191b8622f412724e2a32e2b77ba41e128b8332f729beb0a82497b78f37` and contract `7eecdb349c9787085b870d2b1b276f983ad24ac25a4872eb9e550c1251764b75`. The inherited build driver changes only three identity labels; all compilation checks, independent output comparisons, and existing deadlines remain intact.\\n\\nThe source controls retain 77 parent corruptions and add 34 candidate corruptions, including missing refresh, skipped actual refresh, and reversed error routing for each affected forward. Both production inverse readers must reject each corruption. Source checks do not execute a tensor program or establish numerical qualification.\\n\\n`qualify_mish.py` and `read_mish_record.py` are exact derivations of the frozen Mish producer and reader. Their complete byte inverses are verified. The adaptations bind the actual1063 project, source, function count, and report identities. The full `compare`, `observe`, `check_result`, and `execute` bodies, case source, lifecycle/resource predicates, and original comparison tolerances are unchanged.\\n\\n## Qualification sequence\\n\\nThe complete pipeline seals this source, runs all 111 source corruption controls, projects all 1,063 functions, and performs two independent cold builds with the original compiler, linker, and generic physical build admission. Both complete ELF bytes and every unit/object byte must agree, with distinct output file identities and no reused objects.\\n\\nThe Mish gate then executes all 2,632 input rows, 1,320 first backwards, 26 lifecycle cases, actual allocation failure and recovery, complete Owner rollback checks, and the original strict reference custody. The pure reader consumes all recorded requests, responses, physical Owners, numerical comparisons, lifecycle/resource predicates, and the complete evidence census. Its replay does not run Torch or the tensor executable.\\n\\nThe other component gates, original 33, mixed 1092, real resource recovery, and same-view 24 use independently bound adapters for this same candidate and its actual cold pair. Their individual completion remains explicit. None of these bounded gates establishes the full PyTorch contract.\\n\\nUse isolated, unoptimized CPython 3.12 with `-I -S -B` for the seal, source controls, builds, and pure reader. The actual Torch producer uses `-I -B` and the same strict oracle lock as every other process accessing its private reference pool.\\n\",\"RESULTS\":\"# Activation1063: retained stage results\\n\\nThis record is the source-only publication stage. It does not transfer the standalone Mish, Softsign, Tanhshrink, or LogSigmoid qualifications to the new image.\\n\\n| Item | Actual result |\\n|---|---|\\n| Complete actual source to original800 inverse | PASS; seal process exit0 |\\n| Bound source inputs |695 complete inputs |\\n| Native source | `272307f55c8176591fa72ab28c6281107c499c5f9272d905faa454c319b30a14` |\\n| Candidate source contract | `7e3b2e4588f2edda5ceb53451d5fb50a83226eaac00f77349075703e9d8cb286` |\\n| Project source | `a7493178b36970c88b364b29959b45c8d52471a0d656e963a71e868e7b2a6cbb` |\\n| Complete original800 source | `aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c` |\\n| Native function census |1063;1047 parent functions unchanged,9 changed,7 added |\\n| Full source corruption controls | Running;111 candidates and222 production refusals required |\\n| Two independent cold builds | Pending source controls |\\n| New1063 numerical, lifetime, mixed, resource, same-view and pure replay gates | Pending the actual cold pair |\\n\\nThe seal took154.5655458807014 seconds. Its complete stdout is394 bytes with SHA256 `a4801fe9425cb5280221a0eaaa22d55f60339976041803345f0c0a87e11abc67`; stderr is empty and both streams reached EOF. The full source proof is retained in its sealed output directory. The published compressed copy and its receipt require exact decompressed bytes.\\n\\nThe earlier Mish-only1063 proposal was unsealed and was never used for native execution. Its source preparation is preserved under `evidence/premeasurement-mish-only-v1`. The current candidate includes the three independently observed forward history repairs. The original24-case diagnostic, the first native errors before terminal auditing, and the complete selected Owner topology record are retained as evidence of those failures. Those selected records are not a complete raw execution archive.\\n\\nThe currently running durable chain is `1a25fd57b4e-10ced-3848` under `/home/qq/heptatorch-work/20261210-96be4b2d/integrated-activation1063/attempt-v1`. Every stage writes its actual arguments, exit status, duration, whole-log hashes, and EOF state. A later qualification publication must contain its own final report and physical readback; the running stages above are not presented as PASS.\\n\"}")
save(owned/"README.md",docs["README"].encode())
save(owned/"RESULTS.md",docs["RESULTS"].encode())
contract_raw,_=exact(owned/"source-contract.json","7e3b2e4588f2edda5ceb53451d5fb50a83226eaac00f77349075703e9d8cb286")
contract=json.loads(contract_raw)
source,source_mode=exact(run/"sealed-v1/aggregate.hepta",contract["source_sha256"])
process_raw,_=exact(run/"coordinator-logs/source-seal.process.json")
process=json.loads(process_raw)
assert process["exit_code"]==0 and process["stderr_bytes"]==0 and process["stdout_EOF"] and process["stderr_EOF"]
terminal_raw,_=exact(run/"coordinator-logs/source-seal.stdout","a4801fe9425cb5280221a0eaaa22d55f60339976041803345f0c0a87e11abc67")
terminal=json.loads(terminal_raw)
assert terminal["source_sha256"]==contract["source_sha256"] and terminal["source_input_files"]==695
for name in ("source-seal.process.json","source-seal.stdout","source-seal.stderr"):
 raw,mode=exact(run/"coordinator-logs"/name)
 save(evidence/name,raw,mode)
compression=[]
for original,target,digest in (
 (run/"sealed-v1/aggregate.source-proof.json","complete-source-proof.json.xz",None),
 (base/"same-view-mutation/v2-first-failure-history-order.json","complete-selected-owner-topology.json.xz","6942d1d5dead4437459e020f449c3dd237eb62f831ec9aefc664d882e449562b"),
):
 raw,mode=exact(original,digest)
 if target.startswith("complete-source"):
  proof=json.loads(raw)
  assert proof["whole_actual_to_original800_source_chain_verified"] and proof["functions"]==1063
  assert proof["source_sha256"]==contract["source_sha256"] and proof["original_functions_unchanged"]==1047
  assert proof["complete_original_forward_blocks_preserved_below_refresh"]
 packed=lzma.compress(raw,format=lzma.FORMAT_XZ,preset=6)
 assert lzma.decompress(packed)==raw and exact(original)[0]==raw
 save(evidence/target,packed)
 compression.append(dict(original_path=str(original),original_bytes=len(raw),original_sha256=sha(raw),
  original_mode=mode,compressed_file=target,compressed_bytes=len(packed),compressed_sha256=sha(packed),
  complete_decompressed_bytes_equal=True))
copies=[
 (base/"same-view-mutation/v2/report.json","before-fix-four-operator-diagnostic.json","be559c363fec415c8f3dc898a8fd5df558bbd1cf78d783b21fe02f3bab47c8ce"),
 (base/"same-view-mutation/v2-case-summary.json","before-fix-24-case-summary.json","26f74b462fe0a1bc4819c71d826f08a97ea63e887f2c99081cf10267d48b4483"),
 (base/"mish1063-source-design-v1/unsealed-construction.json","earlier-unsealed-mish-only-construction.json",None),
]
for op,digest in (("tanhshrink","013b47db66c3967f37f6c46325f61fc9126308395be6c4096bde4bce55f7f42d"),
 ("softsign","e0d45bf3845a8424e9ddbc08f36a7e172ee97c36df095e77604f944b153e3985"),
 ("logsigmoid","3fde06bcf4992ece06cdb61ec8cd53445c9f56cdadb9d495f989e92b29c75c6d")):
 copies.append((base/"same-view-mutation/v2"/op/"preterminal-result-00.json",op+"-first-native-error-before-terminal-audit.json",digest))
for original,target,digest in copies:
 raw,mode=exact(original,digest);save(evidence/target,raw,mode)
dump(evidence/"compression-receipts.json",dict(schema="heptatorch.integrated1063.source-publication-compression.v1",
 status="PASS_EXACT_COMPLETE_DECOMPRESSED_BYTES",records=compression,
 complete_raw_native_execution_archive_claimed=False))
dump(evidence/"status.json",dict(schema="heptatorch.integrated1063.source-only-publication.v1",
 status="PASS_COMPLETE_SOURCE_SEAL_AND_ORIGINAL800_INVERSE_ONLY",
 source_sha256=contract["source_sha256"],source_contract_sha256=sha(contract_raw),
 source_bytes=len(source),functions=1063,source_inputs=695,original_parent_functions_unchanged=1047,
 changed_functions=contract["changed_functions"],added_functions=contract["added_functions"],
 source_seal_process=process,complete_source_proof_sha256=compression[0]["original_sha256"],
 full_source_controls="RUNNING",two_cold_builds="PENDING_SOURCE_CONTROLS",
 native_numerical_qualification="PENDING_COLD_PAIR",native_runtime_executed=False,
 numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False))
rows=[]
for path in sorted(owned.rglob("*")):
 if not path.is_file() or path.name.startswith(".hepta-lock-"):continue
 assert "__pycache__" not in path.parts and not path.name.endswith(".pyc")
 raw,_=exact(path)
 rows.append(dict(path=path.relative_to(root).as_posix(),remote_path=str(path),bytes=len(raw),
  sha256=sha(raw),git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),
  encoding="base64" if path.suffix==".xz" else "utf-8"))
manifest=evidence/"submission-files.json"
dump(manifest,dict(schema="heptatorch.complete-github-submission-files.v1",files=rows,
 file_count=len(rows),source_status="PASS_SOURCE_ONLY",native_numerical_qualification_transferred=False))
raw,_=exact(manifest)
print(json.dumps(dict(manifest=str(manifest),bytes=len(raw),sha256=sha(raw),
 git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),
 source_files=len(rows),total_files=len(rows)+1,complete_source_proof=compression[0],
 selected_owner_topology=compression[1])),flush=True)

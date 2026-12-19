async function replaySaved6IndependentPeer(readFullBlob, identityRuntime) {
  const expected = {
  "manifest": {
    "schema": "heptatorch.saved6prefix.independent-peer.fixed-inputs.v1",
    "repository": "TrillionniumFoundation/HeptaTorch",
    "complete_inputs": {
      "draft": {
        "blob_sha": "1184b4202f071ef1c4a1a21f5fc2fbc9368024c1",
        "bytes": 218380,
        "sha256": "bd4ddb6febe3cc0f4f094762882eaffa5b84e70ff953c5b3b01161c698051270",
        "complete_remote_readback": true
      },
      "helpers": {
        "blob_sha": "ee50626d169f0933b313911a485abdb4bfc77faf",
        "bytes": 42797,
        "sha256": "058a6abb3f30adc148bb9e8127506a840be24b2697aa7859eef1cb6f4a917777",
        "complete_remote_readback": true
      },
      "Owner": {
        "blob_sha": "e13e41741953fbf0e00f2c330bebcf660b8c57ed",
        "bytes": 26483,
        "sha256": "09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19",
        "complete_remote_readback": true
      },
      "math-input": {
        "blob_sha": "be2d06cb7e33442099334448d8fd24ccbd06cc5a",
        "bytes": 1855677,
        "sha256": "6688b0b2513c487a2b4f2e99f3783c38527e3184d4a8dc84e7225bc8da1394a5",
        "complete_remote_readback": true
      },
      "math-report": {
        "blob_sha": "7bc5f6d942ce3788297aeaef677752ff31c4de91",
        "bytes": 280457,
        "sha256": "0505242c7b690057c2caee01a9a8674aff7833bc8e39b4d468eb341054258820",
        "complete_remote_readback": true
      },
      "typed-proof": {
        "blob_sha": "7786a49694a82509c37d4b4fd68a36faac072acc",
        "bytes": 98714,
        "sha256": "445b16a06d2626cb19be161d9ee96250013f78c788379931432d5b13c8448c07",
        "complete_remote_readback": true
      },
      "negative-contract": {
        "blob_sha": "992d0bdec3791e09d76798f3c2baa34e5ac4a46a",
        "bytes": 124985,
        "sha256": "dfc5216987104a7e85160607368856cf8a02a645004acd5a0a17aff4c14076a3",
        "complete_remote_readback": true
      },
      "dependency-supplement": {
        "blob_sha": "2c666bae2cc415075fc847209fd28123a02ee37e",
        "bytes": 148486,
        "sha256": "0344110e9ea7944d6f74d0a1f7e1be3e38d75f1d0175a6dbf89dd85cb5898a48",
        "complete_remote_readback": true
      },
      "audit-supplement": {
        "blob_sha": "1972c5facaeacfa7eef8d93ccebd487c412044d6",
        "bytes": 66215,
        "sha256": "f1fa2f8333337ee5395f1d327cd4f923f2a1b869a4d9cd9eccb4fae05cc3f259",
        "complete_remote_readback": true
      },
      "gc-extra": {
        "blob_sha": "bd44469bdac380d1d8be208a10b726886436c5ff",
        "bytes": 6579,
        "sha256": "482952a4430c72ea3deb22fa1e052300b53eb52f0cd66ca7377b21cfbb725ed9",
        "complete_remote_readback": true
      },
      "vjp-supplement": {
        "blob_sha": "55bd1787dc15dfb6fdcbffc150cc5a894a90d967",
        "bytes": 19968,
        "sha256": "ede8d59e544e106a1e9f9936216e62ccf49251c27e39ea4fff57115febe98597",
        "complete_remote_readback": true
      }
    },
    "scoped_parser": {
      "blob_sha": "41c4674946d5f7576a7286081368d402195ee2ee",
      "bytes": 31169,
      "sha256": "8dcfe6a65b38c264a4eeb652400b9114bdc2586ea053f3a27c26466c2644ae05"
    },
    "primitives": {
      "blob_sha": "adcc29eab572355adb66b1ac72d7f398a9a57c56",
      "bytes": 8296,
      "sha256": "e4102cbbb70a990ac9c29010553f6b72c66ba99802e8d2e6652fad78e2b9670f"
    },
    "identity_library": {
      "blob_sha": "b941e0e007540b1c2e7e4badf2867f0d30449de3",
      "bytes": 2494,
      "sha256": "df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"
    },
    "review_program": {
      "blob_sha": "3beb087aba686d1d153cbed8fc13b21000f2e04a",
      "bytes": 35625,
      "sha256": "a7809243266b87bf8c0433c3a5126a1ad147590665ccc78f05426c3b9c913d2b",
      "complete_remote_readback": true
    },
    "preexisting_author_math_reviewer": {
      "blob_sha": "9703f2413506216c71d02c44211203a0b1b49ec5",
      "bytes": 12364,
      "sha256": "1ef0ae6fb435f09cf99444250b056454074f842c766044dceb00f125b09127c2",
      "complete_remote_readback": true,
      "reexecuted_by_this_peer": false
    },
    "complete_input_bytes": 2888741,
    "scope": "Complete small source bodies and already received actual diagnostic only; no whole HIA assembly or candidate execution."
  },
  "report": {
    "blob_sha": "bd54fd2ee353d9a2806ad88f06b92c0b2cf2c82c",
    "bytes": 433738,
    "sha256": "1cca33928e759a8902994a6d30e9971794a09f96a42a47ba31a357223117a1b1",
    "complete_remote_readback": true
  }
};
  if (typeof readFullBlob !== "function" || typeof identityRuntime?.identity !== "function" || typeof identityRuntime?.digest !== "function") throw Error("complete blob reader and exact identity runtime required");
  const cache = new Map();
  async function receive(pin) {
    const old = cache.get(pin.blob_sha);
    if (old) return old;
    const raw = await readFullBlob(pin.blob_sha);
    const id = identityRuntime.identity(raw);
    if (typeof raw !== "string" || id.bytes !== pin.bytes || id.sha256 !== pin.sha256) throw Error("complete fixed peer input mismatch " + pin.blob_sha);
    cache.set(pin.blob_sha, raw);
    return raw;
  }
  const jobs = [...Object.entries(expected.manifest.complete_inputs),
    ["scoped-parser", expected.manifest.scoped_parser],
    ["primitives", expected.manifest.primitives],
    ["identity-library", expected.manifest.identity_library],
    ["review-program", expected.manifest.review_program],
    ["expected-report", expected.report]];
  const settled = await Promise.allSettled(jobs.map(async ([key,pin]) => [key,await receive(pin)]));
  const failures = settled.flatMap((r,i)=>r.status==="rejected"?[{key:jobs[i][0],error:String(r.reason)}]:[]);
  if (failures.length) throw Error("complete peer input receipt refused: " + JSON.stringify(failures));
  const received = Object.fromEntries(settled.map(r=>r.value));
  const U = new Function(received["identity-library"])();
  const input={complete_raw_inputs:Object.fromEntries(Object.keys(expected.manifest.complete_inputs).map(key=>[key,received[key]]))};
  const reviewer = new Function(received["review-program"] + "\nreturn reviewSaved6Independent;")();
  const report = reviewer(input,U,received["scoped-parser"],received.primitives);
  const raw = JSON.stringify(report,null,2)+"\n";
  if (raw !== received["expected-report"]) throw Error("complete independent peer result differs");
  return {status:"PASS_SOURCE_ONLY_COMPLETE_PEER_REPLAY",check_count:report.check_count,
    report_identity:U.identity(raw),received_unique_blobs:cache.size,complete_report:report,
    HIA_VM_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,
    memory_observation:false,ref_changed:false};
}

async function replayDtypePhase75HostPreparation(readBlob,U){
 const map={
  "schema": "heptatorch.public.dtype-child-phase75-host.preparation-replay-inputs.v1",
  "input": {
    "blob_sha": "c73fd2b9d9558a4ffeac1f44c3b556e564f24498",
    "bytes": 348245,
    "sha256": "74d882c3ec2b7002eac26a1294433917defccb74b70f5c06b76107866a3c8880"
  },
  "program": {
    "blob_sha": "ae81a3feb0acebd7adc2813aa3601fc1abfc3675",
    "bytes": 7599,
    "sha256": "66a7d1fa4db01255f4f8938c361b812fe62f34362fbc50269ab25f86bb98c96b"
  },
  "expected": {
    "blob_sha": "700c3e37f228d869e5e6ee178ce59b8015d84d0d",
    "bytes": 14162,
    "sha256": "e0f50fe5c08667e553108df0fa049a56895e8f3eda1c01dc3abadcce7f56e065"
  },
  "production": {
    "transport.js": {
      "blob_sha": "1805b1ea04a89e86d973e72eec64712e640bf7ad",
      "bytes": 13285,
      "sha256": "160bef706a9ead5b51dd4e52fa4a4217f085e61cf2986f2b6d9db497c808900a"
    },
    "evidence.js": {
      "blob_sha": "8fa6f908bdc18125e7fd399f2839dc0d4d787030",
      "bytes": 20014,
      "sha256": "4d031a858c90e81b779bd5e1f1b04d20e7f4ea389041980d198e079042d6f019"
    },
    "receive.js": {
      "blob_sha": "632696f1df39b051d295a3e557c60b10581f5a39",
      "bytes": 4414,
      "sha256": "0f465b2bb26c9e80bd46aafb0a284ff2605e833f8c3b11197f11df3a51c94cc0"
    },
    "actual-profile.json": {
      "blob_sha": "be045b61b43f504d94f0a54b2f3c0e189702542e",
      "bytes": 1173,
      "sha256": "b9b606644113b6ea3d986d03ab7a9ad8887734945f09d98609c892c552c16ac2"
    },
    "activate-profile.js": {
      "blob_sha": "12240c64618ae67be16f4623f587e1d47cb1c0d3",
      "bytes": 2139,
      "sha256": "38a37686791ea3fb99e8ba4a8d7eb8e42f8bf2c4a4c4b74a5c4ae54217471aa7"
    },
    "receive-inputs.json": {
      "blob_sha": "4d230de609a3b4cb2ba0ccc70061baa73616164c",
      "bytes": 2830,
      "sha256": "d89baf00b76cc5c1bd8557850f83ede1b244db644b1bbd363756bb217b4b95b7"
    },
    "README.md": {
      "blob_sha": "10088a120956433957a699961a05a206946ce650",
      "bytes": 3100,
      "sha256": "6af68e27182a4746a811ff44f03eafe13cd874494ff9bdfd173017cc83f453c5"
    }
  },
  "actual_entry_sources": {
    "identity": {
      "blob_sha": "b941e0e007540b1c2e7e4badf2867f0d30449de3",
      "bytes": 2494,
      "sha256": "df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"
    },
    "codec": {
      "blob_sha": "2f6d1bda2be3cd8f73f33cd0cf0f788f3cd7b1d2",
      "bytes": 5115,
      "sha256": "4bed8fdda28f8d8074e85250f163c7965f56c335330a6997bfa66169793827fe"
    },
    "strictJSON": {
      "blob_sha": "851945886d191bd33ef28657c50041462abdf29b",
      "bytes": 2852,
      "sha256": "92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"
    },
    "strictUTF8": {
      "blob_sha": "0818d7a67e16fccc0c25aef21639e698082bfe11",
      "bytes": 2921,
      "sha256": "8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb"
    },
    "old_transport": {
      "blob_sha": "8bfa268686ee974e00bf0cf45cc50357945d3b6b",
      "bytes": 54859,
      "sha256": "338aaaa42d552d2c99731463aec55b98e652c1c3d1f959a0dac9d6a4b427bb76"
    },
    "streamSHA": {
      "blob_sha": "bf26d78d1cd622f72e30dfa89fb0b16f66bf2046",
      "bytes": 2750,
      "sha256": "8885be89988acbe99a1cc0fd6d19b9bcf53e1c4eaa8e867e7756414a2d1a7934"
    },
    "transport": {
      "blob_sha": "1805b1ea04a89e86d973e72eec64712e640bf7ad",
      "bytes": 13285,
      "sha256": "160bef706a9ead5b51dd4e52fa4a4217f085e61cf2986f2b6d9db497c808900a"
    },
    "evidence": {
      "blob_sha": "8fa6f908bdc18125e7fd399f2839dc0d4d787030",
      "bytes": 20014,
      "sha256": "4d031a858c90e81b779bd5e1f1b04d20e7f4ea389041980d198e079042d6f019"
    },
    "actual_profile": {
      "blob_sha": "be045b61b43f504d94f0a54b2f3c0e189702542e",
      "bytes": 1173,
      "sha256": "b9b606644113b6ea3d986d03ab7a9ad8887734945f09d98609c892c552c16ac2"
    },
    "contract": {
      "blob_sha": "f6fc66a3a85f771f815482156752637bde570d2d",
      "bytes": 84212,
      "sha256": "6d6d94265801213a8d66f0475066863292343bea82bc8dd68eade8be03d8398f"
    },
    "source_lock": {
      "blob_sha": "b2669dcac79d214b20b677af6048bf34e0907535",
      "bytes": 3844,
      "sha256": "94140ea6f6ba0c9db821d5021f26715ff212308e9274ba4bf04622fcec3f7e04"
    },
    "original_run": {
      "blob_sha": "d9d1612432f47e01212a1c2089d7256ec6a390e1",
      "bytes": 13768,
      "sha256": "f42c4d4f9923edbdc4906a16540ef07789a003e7c91072e0b20ca955b21fa4d2"
    },
    "original_jobs": {
      "blob_sha": "56be98ecfcd7a71c29e345a3d245920b369b1c12",
      "bytes": 9084,
      "sha256": "b429437e35edfca63e2a95b775f911b458284667d5d31512719b70281ef5054d"
    },
    "original_artifacts": {
      "blob_sha": "c7b043f8ff6f04488ead40b4a64ca5e7590b44ab",
      "bytes": 790,
      "sha256": "635ed104f654627e0ba6849a8baba2b707a98c386f66b77a8ffa1f5ef8c0514b"
    }
  }
};
 const cache={},received=[];
 async function get(pin,label){if(!Object.hasOwn(cache,pin.blob_sha))cache[pin.blob_sha]=await readBlob(pin);const raw=cache[pin.blob_sha],id=U.identity(raw);if(id.bytes!==pin.bytes||id.sha256!==pin.sha256)throw Error("whole phase75 host input "+label);received.push({label,blob_sha:pin.blob_sha,...id});return raw;}
 const input=JSON.parse(await get(map.input,"complete-source-input")),program=await get(map.program,"complete-source-program"),expected=await get(map.expected,"entire-source-result");
 const result=await(new Function("return ("+program+");")())(input,U);if(JSON.stringify(result,null,2)+"\n"!==expected)throw Error("entire phase75 host replay not byte equal");
 const files={};for(const[name,pin]of Object.entries(map.production))files[name]=await get(pin,name);
 for(const[name,pin]of Object.entries(map.actual_entry_sources))await get(pin,"actual-source:"+name);
 for(const[name,derivation]of Object.entries(input.complete_derivations))if(files[name]!==derivation.complete_current)throw Error("entire current host file "+name);
 const profile=JSON.parse(files["actual-profile.json"]),packet=JSON.parse(files["receive-inputs.json"]);
 if(JSON.stringify(profile)!==JSON.stringify(input.complete_pending_profile)||packet.actual!==null||packet.schema!=="heptatorch.public.dtype-child-phase75-host.receive-inputs.v1")throw Error("pending profile/input mismatch");
 if(JSON.stringify(packet.sources)!==JSON.stringify(map.actual_entry_sources))throw Error("whole actual-source pin map");
 if(!files["activate-profile.js"].includes(JSON.stringify({bytes:map.production["actual-profile.json"].bytes,sha256:map.production["actual-profile.json"].sha256}))||!files["activate-profile.js"].includes("r.head_sha===publishedHead"))throw Error("source-owned activation boundary");
 if(typeof(new Function("return ("+files["activate-profile.js"]+");")())!=="function")throw Error("whole activation source");
 return {schema:"heptatorch.public.dtype-child-phase75-host.complete-preparation-replay.v1",status:"PASS_FRESH_COMPLETE_HOST_SOURCE_ONLY_ACTUAL_PHASE75_PENDING",source_checks:result.checks,entire_source_result:U.identity(expected),complete_received_inputs:received,whole_unique_blobs:Object.keys(cache).length,production_files:7,original_three_code_inverses:true,pending_actual_null:true,pending_profile_disabled:true,actual_received:false,Python_executed:false,native_executed:false,Torch_executed:false,ZIP_decoded:false,original77_failure_preserved:true,original77_scope_complete:false,refs_written:false};
}

return async function(IO,H){
const pins={
  "artifact_recovery_selection": {
    "path": "continuation/actual_collector_terminal_recovery_v1/actual-power-private-import-success-v1/artifact-recovery-selection.json",
    "blob_sha": "fc29d059737aca52bbc88d2ad78d37b9ff8a7051",
    "bytes": 412950,
    "sha256": "a258b75b2cda0b5316597e0ea52497296990fb25a4d1f78ff7b13db1bcfd686b"
  },
  "reader": {
    "path": "continuation/actual_collector_terminal_recovery_v1/actual-power-private-import-success-v1/read_visible_capture.js",
    "blob_sha": "b3f0bd7ebe95992c890b48bd8ed530b5e11d0c24",
    "bytes": 33136,
    "sha256": "387a15c568306f316a291b8a1197b1c42a976163c223cb321f29b8126d1a235d"
  },
  "inventory": {
    "path": "continuation/actual_collector_terminal_recovery_v1/actual-power-private-import-success-v1/complete-file-inventory.json",
    "blob_sha": "ac067748a4cb47b59eb2b1649615048d020f186f",
    "bytes": 403396,
    "sha256": "80b2767e480dc1a75bef1084e2d7c6e69b503d5fd059557bca560f0c68ee4e46"
  },
  "exact_integers": {
    "path": "continuation/actual_collector_terminal_recovery_v1/actual-power-private-import-success-v1/exact-integer-lexemes.json",
    "blob_sha": "b5a44d8b9e8d82a4bb8d2fd62cae245b2a73043d",
    "bytes": 138447,
    "sha256": "9a91088d3e4344898a804b1fc7ea1596cdf6c8827c64fffb9387e1d497e3638d"
  },
  "findings": {
    "path": "continuation/actual_collector_terminal_recovery_v1/actual-power-private-import-success-v1/findings.json",
    "blob_sha": "029b58a5ef019cbba1035c1d262b36a3dba252e0",
    "bytes": 121788,
    "sha256": "5a29ba79ae541c22645f84e3d1a822e36f6c9d02b3203dbfe34bed3c796df16f"
  }
};
const fixed={
  "sources": {
    "capture": {
      "path": "continuation/actual_collector_terminal_recovery_v1/activation-v1532/925abe07557abfe4e9829b0860a51eafcccce428/160129559641/capture.json",
      "blob_sha": "b99f3ff2e510e304bf7500e41c3f6daadd3db644",
      "bytes": 8010,
      "sha256": "6a0b45f286541bbf8a88a02931cc89b6ac63cb40dd1fd71c503d7c9daf87dd8a"
    },
    "manifest": {
      "path": "continuation/actual_collector_terminal_recovery_v1/activation-v1532/925abe07557abfe4e9829b0860a51eafcccce428/160129559641/complete-terminal.txt.complete-manifest.json",
      "blob_sha": "a4ac56ce44d0bfa1265f9b1adaf95cb0040ea878",
      "bytes": 3132,
      "sha256": "52c11091ccb6779ad3b8a1a72eef2fc3956c05f047f3faa3634bc5c4bc73753f"
    },
    "console_decoder": {
      "blob_sha": "530240b2e16903718fa0d9f3b27ac82278c58690",
      "bytes": 6160,
      "path": "continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/decode_complete_console.js",
      "sha256": "7494f9a8de06d4a5ad8a1c657ae858261901ba52acc7dda97c556e0f3da7f6a6"
    },
    "strict_json": {
      "blob_sha": "d71afe3c33ec76534d196951a98409513fd7d636",
      "bytes": 9309,
      "path": "continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js",
      "sha256": "be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"
    },
    "recovery_selection": {
      "path": "continuation/actual_collector_terminal_recovery_v1/actual-power-private-import-success-v1/artifact-recovery-selection.json",
      "blob_sha": "fc29d059737aca52bbc88d2ad78d37b9ff8a7051",
      "bytes": 412950,
      "sha256": "a258b75b2cda0b5316597e0ea52497296990fb25a4d1f78ff7b13db1bcfd686b"
    },
    "FI": {
      "path": "continuation/i64_tensor_power_v1/portable-private-import-functional-v1/functional-input.json",
      "blob_sha": "4d797f0897fc42d0492a9ed71e504908beb84063",
      "bytes": 69253,
      "sha256": "e78f3d75598ab20b537a748550c72a9c717f8dee67b4a13627df9ebf26788bd2"
    },
    "CW": {
      "path": "continuation/i64_tensor_power_v1/portable-private-import-workflow-v1/workflow-input.json",
      "blob_sha": "f342896a420e16daf2e56a642474a0a4e0e9b80a",
      "bytes": 85136,
      "sha256": "2faf5d22df2f160f46d582003f4930dab0669278aee5c42b8ea135312dc581a9"
    },
    "AW": {
      "path": "continuation/i64_tensor_power_v1/portable-private-import-actions-v1/workflow-input.json",
      "blob_sha": "f25171de922b1f9c2135f8a94c332aa3de2ab04e",
      "bytes": 169823,
      "sha256": "a3ebc8d61aa43a5db7a85faa6a7a0478e54320907a68175cee7f62b5418a2182"
    },
    "cases": {
      "blob_sha": "959cb89c7c4774fd51ac67920cd1076c317e1a65",
      "bytes": 30123,
      "path": "continuation/i64_tensor_power_v1/functional-v1/cases.json",
      "sha256": "a5aec47157d911263b9657080c84ef8f5e3b364acce28dc3bab2d437277f1381"
    },
    "S": {
      "blob_sha": "716e9539168a446bebe24eea08f4ec6932d06938",
      "bytes": 23528,
      "path": "continuation/i64_tensor_power_v1/portable-private-import-functional-v1/support.py",
      "sha256": "1d19299a48a4970c23110f315b2a564495ff7f05815d439af18e032fb23f8882"
    },
    "R": {
      "blob_sha": "b51672a18c278ef685ebea07442e3206b3eddb62",
      "bytes": 29494,
      "path": "continuation/i64_tensor_power_v1/portable-private-import-functional-v1/run_functional.py",
      "sha256": "60db4dad57089c8a6e3ecd4c1ab66dc90fc69c608f061b84532092ffa4fd3992"
    },
    "N": {
      "blob_sha": "fa61e2621448185812603949fa67a1d0b6587f7a",
      "bytes": 30760,
      "path": "continuation/i64_tensor_power_v1/portable-private-import-functional-v1/native_power.py",
      "sha256": "e48ced18fe732d88cba4840effb6a311224dbfc5b2872fdbdba673bb605054f4"
    },
    "F": {
      "blob_sha": "a878709be6fb692512f4dd76bcdd528099d659ec",
      "bytes": 15997,
      "path": "continuation/i64_tensor_power_v1/portable-private-import-functional-v1/reference_power.py",
      "sha256": "e95e09b9c0aa5270244d61e969762f2b2742752444317c7f59e7c40fe0541cf8"
    },
    "A": {
      "blob_sha": "e4481dd499688c47202750f185f195f7d98e5faa",
      "bytes": 46488,
      "path": "continuation/i64_tensor_power_v1/portable-private-import-actions-v1/workflow.py",
      "sha256": "567bba420e59feb388452cc7d26c7aeb4cb0633bc7c231abc941010299a36c8a"
    },
    "YAML": {
      "path": ".github/workflows/hia-i64-power-portable-root-seed-native.yml",
      "blob_sha": "c562fc74d99d5152e2692967f1e8c93dd46bf667",
      "bytes": 30640,
      "sha256": "f4ba1cc0f032e337a503ccfc57941a8633363c4c9c263626f7877ecc0df36d2b"
    }
  }
};
function encoded(x){return JSON.stringify(x,null,2)+"\n";}
function sameIdentity(raw,pin){const got=H.identity(raw);if(got.blob_sha!==pin.blob_sha||got.bytes!==pin.bytes||got.sha256!==pin.sha256)throw Error("sealed Power observation mismatch "+pin.path);}
const raw=await IO.read(pins.reader);sameIdentity(raw,pins.reader);
const result=await Function(raw)()(IO,H,fixed);
sameIdentity(encoded({schema:"heptatorch.actual-power-private-import-success.complete-file-inventory.v1",terminal:result.capture.terminal,roles:result.complete_file_inventory}),pins.inventory);
sameIdentity(encoded({schema:"heptatorch.actual-power-private-import-success.exact-integer-lexemes.v1",terminal:result.capture.terminal,parser:result.parser_pins.strict_json,raw_original_reports_preserved_in_terminal:true,...result.unsafe_integer_lexemes}),pins.exact_integers);
const compact=function compact(result,pins) {
 const {complete_file_inventory,unsafe_integer_lexemes,visible_owner_carriers,...out}=result;
 out.reader_program=pins.reader;
 out.complete_file_inventory={pin:pins.inventory,roles:complete_file_inventory.length,raw_bodies_recoverable_from_fixed_terminal:true,indexed_bodies_not_reconstructed:true};
 out.exact_integer_lexemes={pin:pins.exact_integers,body_roles:unsafe_integer_lexemes.bodies.length,header_roles:unsafe_integer_lexemes.headers.length,all_unsafe_integers_remain_exact_decimal_strings:true};
 out.visible_owner_carriers={source:pins.artifact_recovery_selection,field:"observed_owner_carriers.files",count:visible_owner_carriers.length,raw_or_encoded_bodies_read:false};
 return out;
};
const findings=compact(result,pins);sameIdentity(encoded(findings),pins.findings);
return findings;
};

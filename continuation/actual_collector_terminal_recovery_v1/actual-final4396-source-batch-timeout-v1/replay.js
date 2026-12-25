return async function replayActualFinal4396Failure(IO,H) {
 const pins={
  "program": {
    "path": "continuation/actual_collector_terminal_recovery_v1/actual-final4396-source-batch-timeout-v1/read_observed_failure.js",
    "blob_sha": "600875710d2e72e42089ef44504c268d477d7bbd",
    "bytes": 26547,
    "sha256": "de78c09d17085d1c5f88c7693a9fc20b7b9a98d0685ae844f91c9ed9fddcc116"
  },
  "finding": {
    "path": "continuation/actual_collector_terminal_recovery_v1/actual-final4396-source-batch-timeout-v1/findings.json",
    "blob_sha": "5d1359a9453864b09ace63406a19191ebddaafd1",
    "bytes": 71194,
    "sha256": "f85b73d524fabb7d3b64bb8e4b93e7cacfad86d308b057c499698e48b169f46b"
  },
  "inventory": {
    "path": "continuation/actual_collector_terminal_recovery_v1/actual-final4396-source-batch-timeout-v1/complete-file-inventory.json",
    "blob_sha": "1a9fb74720e50e575d3fe51412e8cd06efcdde19",
    "bytes": 218913,
    "sha256": "96aef4e8805113d48b5d8fe78168395bf6be8ebd38fab0e17134863284cac1a7"
  }
};
 function exact(raw,pin){const id=H.identity(raw);if(id.blob_sha!==pin.blob_sha||id.bytes!==pin.bytes||id.sha256!==pin.sha256)throw Error("complete actual-evidence replay input identity");}
 const program=await IO.read(pins.program), expected=await IO.read(pins.finding), files=await IO.read(pins.inventory);
 exact(program,pins.program);exact(expected,pins.finding);exact(files,pins.inventory);
 const observed=await Function(program)().run(IO,H);
 if(JSON.stringify(observed.finding,null,2)+"\n"!==expected)throw Error("whole actual failure finding changed");
 if(JSON.stringify(observed.inventory,null,2)+"\n"!==files)throw Error("whole534-role inventory changed");
 return observed.finding;
};

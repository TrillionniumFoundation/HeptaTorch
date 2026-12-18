"""Create exact Git blobs and a publication manifest; never update any ref."""
from pathlib import Path
import base64,hashlib,json,os,shutil,stat,subprocess,sys,time,zipfile
ORIGINAL=Path("/tmp/heptatorch-entry3485-resource37-desktop-c10d-v1")
OUT=Path("/tmp/heptatorch-entry3485-resource37-publication-c10d-v2")
TREE=ORIGINAL/"tree"
REPOSITORY=TREE/"repository"
REL="tools/current_runtime/f64_factory3485_entry_resource37_v1"
REPORT="reports/f64_factory3485_entry_resource37_v1/desktop-actual-v1"
ARCHIVE=dict(bytes=32239020,sha256="95903816f909c94383e71eb7f5615ce4d2d078cb9e9442efc73c5c85a104d645")
EVIDENCE=json.loads("{\"small_original_files\":{\"content\":[{\"type\":\"text\",\"text\":\"{\\\"atomic_snapshot\\\":false,\\\"encoding\\\":\\\"utf-8\\\",\\\"files\\\":[{\\\"eof\\\":true,\\\"path\\\":\\\"/tmp/heptatorch-entry3485-resource37-desktop-c10d-v1/tree/desktop-actual-v1/terminal.json\\\",\\\"sha256\\\":\\\"a9105ad11813c43702bb291e7619b6e2ed24403e11b1abaee7c38fd2f7e9e5d6\\\",\\\"size\\\":496,\\\"text\\\":\\\"{\\\\n  \\\\\\\"Torch_executed\\\\\\\": false,\\\\n  \\\\\\\"actual_cold_profile_supplied\\\\\\\": false,\\\\n  \\\\\\\"max_child_rss_kib\\\\\\\": 489692,\\\\n  \\\\\\\"native_executed\\\\\\\": false,\\\\n  \\\\\\\"returncode\\\\\\\": 0,\\\\n  \\\\\\\"seconds\\\\\\\": 124.03242118516937,\\\\n  \\\\\\\"source_only\\\\\\\": true,\\\\n  \\\\\\\"stderr\\\\\\\": {\\\\n    \\\\\\\"bytes\\\\\\\": 0,\\\\n    \\\\\\\"eof\\\\\\\": true,\\\\n    \\\\\\\"sha256\\\\\\\": \\\\\\\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\\\\\\\"\\\\n  },\\\\n  \\\\\\\"stdout\\\\\\\": {\\\\n    \\\\\\\"bytes\\\\\\\": 1245,\\\\n    \\\\\\\"eof\\\\\\\": true,\\\\n    \\\\\\\"sha256\\\\\\\": \\\\\\\"8e151717b52fd120062059ea4c5b3454b99e859cd4bff39dd526086cd2fa411b\\\\\\\"\\\\n  },\\\\n  \\\\\\\"timed_out\\\\\\\": false\\\\n}\\\\n\\\",\\\"version\\\":\\\"2050:43915127:496:1797607910616743998:1797607910616743998\\\"},{\\\"eof\\\":true,\\\"path\\\":\\\"/tmp/heptatorch-entry3485-resource37-desktop-c10d-v1/tree/desktop-actual-v1/proof/summary.json\\\",\\\"sha256\\\":\\\"008769f1052918f01e0fc939935839b0ca4abc415ca80abb5f011079db224b7b\\\",\\\"size\\\":1373,\\\"text\\\":\\\"{\\\\n  \\\\\\\"Torch_executed\\\\\\\": false,\\\\n  \\\\\\\"actual_cold_profile_supplied\\\\\\\": false,\\\\n  \\\\\\\"actual_source\\\\\\\": {\\\\n    \\\\\\\"bytes\\\\\\\": 11582524,\\\\n    \\\\\\\"sha256\\\\\\\": \\\\\\\"bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8\\\\\\\"\\\\n  },\\\\n  \\\\\\\"all3485_block_bodies_unchanged\\\\\\\": true,\\\\n  \\\\\\\"all_inputs_unchanged\\\\\\\": true,\\\\n  \\\\\\\"changed\\\\\\\": 10,\\\\n  \\\\\\\"complete_eight_header_inverse_and_original_static_gates_executed\\\\\\\": true,\\\\n  \\\\\\\"complete_parent_audit_executed\\\\\\\": true,\\\\n  \\\\\\\"complete_parent_command_domains\\\\\\\": 12,\\\\n  \\\\\\\"full_input_count\\\\\\\": 170,\\\\n  \\\\\\\"native_executed\\\\\\\": false,\\\\n  \\\\\\\"new_refusals\\\\\\\": 36,\\\\n  \\\\\\\"obligations\\\\\\\": 37,\\\\n  \\\\\\\"old_complete_inputs\\\\\\\": 149,\\\\n  \\\\\\\"original33_qualified\\\\\\\": false,\\\\n  \\\\\\\"original35_qualified\\\\\\\": false,\\\\n  \\\\\\\"original7_qualified\\\\\\\": false,\\\\n  \\\\\\\"original_refusals\\\\\\\": 32,\\\\n  \\\\\\\"parent_subject\\\\\\\": {\\\\n    \\\\\\\"bytes\\\\\\\": 11582508,\\\\n    \\\\\\\"sha256\\\\\\\": \\\\\\\"8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f\\\\\\\"\\\\n  },\\\\n  \\\\\\\"report\\\\\\\": {\\\\n    \\\\\\\"complete_json\\\\\\\": {\\\\n      \\\\\\\"bytes\\\\\\\": 526355556,\\\\n      \\\\\\\"sha256\\\\\\\": \\\\\\\"ab241c37525fe487bd122eb90f1487baf7011ffb114b102b57c520cf4e65de14\\\\\\\"\\\\n    },\\\\n    \\\\\\\"compressed\\\\\\\": {\\\\n      \\\\\\\"bytes\\\\\\\": 11874374,\\\\n      \\\\\\\"sha256\\\\\\\": \\\\\\\"8155c61f0a2c61f975fa5841716f14753384b26d049766315b312fb7bfe076aa\\\\\\\"\\\\n    },\\\\n    \\\\\\\"full_crc_and_eof\\\\\\\": true,\\\\n    \\\\\\\"path\\\\\\\": \\\\\\\"/tmp/heptatorch-entry3485-resource37-desktop-c10d-v1/tree/desktop-actual-v1/proof/report.json.gz\\\\\\\"\\\\n  },\\\\n  \\\\\\\"source_only\\\\\\\": true,\\\\n  \\\\\\\"status\\\\\\\": \\\\\\\"PASS_COMPLETE_ENTRY3485_RESOURCE37_SOURCE_ONLY\\\\\\\",\\\\n  \\\\\\\"unchanged\\\\\\\": 27\\\\n}\\\\n\\\",\\\"version\\\":\\\"2050:43915126:1373:1797607910272777834:1797607910272777834\\\"},{\\\"eof\\\":true,\\\"path\\\":\\\"/tmp/heptatorch-entry3485-resource37-desktop-c10d-v1/result.json\\\",\\\"sha256\\\":\\\"5b0860af4a53dcabe4d811ea4e02bc531c27b114026f1b72e613feaa46c0d402\\\",\\\"size\\\":2695,\\\"text\\\":\\\"{\\\\n  \\\\\\\"Torch_executed\\\\\\\": false,\\\\n  \\\\\\\"actual_cold_profile_supplied\\\\\\\": false,\\\\n  \\\\\\\"all196_original_inputs_unchanged\\\\\\\": true,\\\\n  \\\\\\\"complete_summary\\\\\\\": {\\\\n    \\\\\\\"Torch_executed\\\\\\\": false,\\\\n    \\\\\\\"actual_cold_profile_supplied\\\\\\\": false,\\\\n    \\\\\\\"actual_source\\\\\\\": {\\\\n      \\\\\\\"bytes\\\\\\\": 11582524,\\\\n      \\\\\\\"sha256\\\\\\\": \\\\\\\"bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8\\\\\\\"\\\\n    },\\\\n    \\\\\\\"all3485_block_bodies_unchanged\\\\\\\": true,\\\\n    \\\\\\\"all_inputs_unchanged\\\\\\\": true,\\\\n    \\\\\\\"changed\\\\\\\": 10,\\\\n    \\\\\\\"complete_eight_header_inverse_and_original_static_gates_executed\\\\\\\": true,\\\\n    \\\\\\\"complete_parent_audit_executed\\\\\\\": true,\\\\n    \\\\\\\"complete_parent_command_domains\\\\\\\": 12,\\\\n    \\\\\\\"full_input_count\\\\\\\": 170,\\\\n    \\\\\\\"native_executed\\\\\\\": false,\\\\n    \\\\\\\"new_refusals\\\\\\\": 36,\\\\n    \\\\\\\"obligations\\\\\\\": 37,\\\\n    \\\\\\\"old_complete_inputs\\\\\\\": 149,\\\\n    \\\\\\\"original33_qualified\\\\\\\": false,\\\\n    \\\\\\\"original35_qualified\\\\\\\": false,\\\\n    \\\\\\\"original7_qualified\\\\\\\": false,\\\\n    \\\\\\\"original_refusals\\\\\\\": 32,\\\\n    \\\\\\\"parent_subject\\\\\\\": {\\\\n      \\\\\\\"bytes\\\\\\\": 11582508,\\\\n      \\\\\\\"sha256\\\\\\\": \\\\\\\"8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f\\\\\\\"\\\\n    },\\\\n    \\\\\\\"report\\\\\\\": {\\\\n      \\\\\\\"complete_json\\\\\\\": {\\\\n        \\\\\\\"bytes\\\\\\\": 526355556,\\\\n        \\\\\\\"sha256\\\\\\\": \\\\\\\"ab241c37525fe487bd122eb90f1487baf7011ffb114b102b57c520cf4e65de14\\\\\\\"\\\\n      },\\\\n      \\\\\\\"compressed\\\\\\\": {\\\\n        \\\\\\\"bytes\\\\\\\": 11874374,\\\\n        \\\\\\\"sha256\\\\\\\": \\\\\\\"8155c61f0a2c61f975fa5841716f14753384b26d049766315b312fb7bfe076aa\\\\\\\"\\\\n      },\\\\n      \\\\\\\"full_crc_and_eof\\\\\\\": true,\\\\n      \\\\\\\"path\\\\\\\": \\\\\\\"/tmp/heptatorch-entry3485-resource37-desktop-c10d-v1/tree/desktop-actual-v1/proof/report.json.gz\\\\\\\"\\\\n    },\\\\n    \\\\\\\"source_only\\\\\\\": true,\\\\n    \\\\\\\"status\\\\\\\": \\\\\\\"PASS_COMPLETE_ENTRY3485_RESOURCE37_SOURCE_ONLY\\\\\\\",\\\\n    \\\\\\\"unchanged\\\\\\\": 27\\\\n  },\\\\n  \\\\\\\"interpreter_unchanged\\\\\\\": true,\\\\n  \\\\\\\"native_executed\\\\\\\": false,\\\\n  \\\\\\\"original_child_terminal\\\\\\\": {\\\\n    \\\\\\\"Torch_executed\\\\\\\": false,\\\\n    \\\\\\\"actual_cold_profile_supplied\\\\\\\": false,\\\\n    \\\\\\\"max_child_rss_kib\\\\\\\": 489692,\\\\n    \\\\\\\"native_executed\\\\\\\": false,\\\\n    \\\\\\\"returncode\\\\\\\": 0,\\\\n    \\\\\\\"seconds\\\\\\\": 124.03242118516937,\\\\n    \\\\\\\"source_only\\\\\\\": true,\\\\n    \\\\\\\"stderr\\\\\\\": {\\\\n      \\\\\\\"bytes\\\\\\\": 0,\\\\n      \\\\\\\"eof\\\\\\\": true,\\\\n      \\\\\\\"sha256\\\\\\\": \\\\\\\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\\\\\\\"\\\\n    },\\\\n    \\\\\\\"stdout\\\\\\\": {\\\\n      \\\\\\\"bytes\\\\\\\": 1245,\\\\n      \\\\\\\"eof\\\\\\\": true,\\\\n      \\\\\\\"sha256\\\\\\\": \\\\\\\"8e151717b52fd120062059ea4c5b3454b99e859cd4bff39dd526086cd2fa411b\\\\\\\"\\\\n    },\\\\n    \\\\\\\"timed_out\\\\\\\": false\\\\n  },\\\\n  \\\\\\\"outer_source_process\\\\\\\": {\\\\n    \\\\\\\"returncode\\\\\\\": 0,\\\\n    \\\\\\\"seconds\\\\\\\": 124.6732107331045,\\\\n    \\\\\\\"stderr\\\\\\\": {\\\\n      \\\\\\\"bytes\\\\\\\": 0,\\\\n      \\\\\\\"eof\\\\\\\": true,\\\\n      \\\\\\\"sha256\\\\\\\": \\\\\\\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\\\\\\\"\\\\n    },\\\\n    \\\\\\\"stdout\\\\\\\": {\\\\n      \\\\\\\"bytes\\\\\\\": 1687,\\\\n      \\\\\\\"eof\\\\\\\": true,\\\\n      \\\\\\\"sha256\\\\\\\": \\\\\\\"a392e06141742a5742120e0dd57ac181b196f881909211ff4de5a3af711acdeb\\\\\\\"\\\\n    },\\\\n    \\\\\\\"timed_out\\\\\\\": false\\\\n  },\\\\n  \\\\\\\"source_only\\\\\\\": true,\\\\n  \\\\\\\"status\\\\\\\": \\\\\\\"PASS_COMPLETE_DESKTOP_ENTRY3485_SOURCE\\\\\\\"\\\\n}\\\\n\\\",\\\"version\\\":\\\"2050:43915129:2695:1797607910918923393:1797607910918923393\\\"},{\\\"eof\\\":true,\\\"path\\\":\\\"/tmp/heptatorch-entry3485-resource37-desktop-c10d-v1/archive-receipt.json\\\",\\\"sha256\\\":\\\"7f3441df5b9ea1ece4cfc87904e8c4be0ae9e70b9cfbe582d6bd8c9e0a1fbcd7\\\",\\\"size\\\":492,\\\"text\\\":\\\"{\\\\n  \\\\\\\"bytes\\\\\\\": 32239020,\\\\n  \\\\\\\"files\\\\\\\": 274,\\\\n  \\\\\\\"full_bytes\\\\\\\": 65629170,\\\\n  \\\\\\\"manifest\\\\\\\": {\\\\n    \\\\\\\"bytes\\\\\\\": 98400,\\\\n    \\\\\\\"sha256\\\\\\\": \\\\\\\"34c392573b210de76facc405f22fd8cf95f1445db778477ea3f736142b6a1a81\\\\\\\"\\\\n  },\\\\n  \\\\\\\"negative_symlinks\\\\\\\": 2,\\\\n  \\\\\\\"original_inputs_unchanged\\\\\\\": true,\\\\n  \\\\\\\"path\\\\\\\": \\\\\\\"/tmp/heptatorch-entry3485-resource37-desktop-c10d-v1/complete-originals.zip\\\\\\\",\\\\n  \\\\\\\"regular_files\\\\\\\": 272,\\\\n  \\\\\\\"sha256\\\\\\\": \\\\\\\"95903816f909c94383e71eb7f5615ce4d2d078cb9e9442efc73c5c85a104d645\\\\\\\",\\\\n  \\\\\\\"whole_member_bytes_modes_crc_and_eof\\\\\\\": true\\\\n}\\\\n\\\",\\\"version\\\":\\\"2050:43915131:492:1797607915648787613:1797607915648787613\\\"}],\\\"snapshot_scope\\\":\\\"independent_file\\\",\\\"truncated\\\":false}\"}],\"structuredContent\":null,\"isError\":false},\"original_process_streams\":{\"content\":[{\"type\":\"text\",\"text\":\"{\\n  \\\"audit_recorded\\\": true,\\n  \\\"job_id\\\": \\\"1a289c476da-774e-5b34\\\",\\n  \\\"stderr\\\": {\\n    \\\"bytes_hex\\\": \\\"\\\",\\n    \\\"eof\\\": true,\\n    \\\"next_offset\\\": 0,\\n    \\\"offset\\\": 0,\\n    \\\"size\\\": 0,\\n    \\\"text\\\": \\\"\\\"\\n  },\\n  \\\"stdout\\\": {\\n    \\\"bytes_hex\\\": \\\"7b22546f7263685f6578656375746564223a2066616c73652c202261726368697665223a207b226279746573223a2033323233393032302c202266696c6573223a203237342c202266756c6c5f6279746573223a2036353632393137302c20226d616e6966657374223a207b226279746573223a2039383430302c2022736861323536223a202233346333393235373362323130646537366661636334303566323266643863663935663134343564623737383437376561336637333631343262366131613831227d2c20226e656761746976655f73796d6c696e6b73223a20322c20226f726967696e616c5f696e707574735f756e6368616e676564223a20747275652c202270617468223a20222f746d702f6865707461746f7263682d656e747279333438352d7265736f7572636533372d6465736b746f702d633130642d76312f636f6d706c6574652d6f726967696e616c732e7a6970222c2022726567756c61725f66696c6573223a203237322c2022736861323536223a202239353930333831366639303963393433383365373165623766353631356365346432643037386362396539343432656663373363356338356131303464363435222c202277686f6c655f6d656d6265725f62797465735f6d6f6465735f6372635f616e645f656f66223a20747275657d2c20226e61746976655f6578656375746564223a2066616c73652c2022726573756c74223a20222f746d702f6865707461746f7263682d656e747279333438352d7265736f7572636533372d6465736b746f702d633130642d76312f726573756c742e6a736f6e222c2022736f757263655f6f6e6c79223a20747275652c2022737461747573223a2022504153535f434f4d504c4554455f4445534b544f505f454e545259333438355f534f55524345227d0a\\\",\\n    \\\"eof\\\": true,\\n    \\\"next_offset\\\": 673,\\n    \\\"offset\\\": 0,\\n    \\\"size\\\": 673,\\n    \\\"text\\\": \\\"{\\\\\\\"Torch_executed\\\\\\\": false, \\\\\\\"archive\\\\\\\": {\\\\\\\"bytes\\\\\\\": 32239020, \\\\\\\"files\\\\\\\": 274, \\\\\\\"full_bytes\\\\\\\": 65629170, \\\\\\\"manifest\\\\\\\": {\\\\\\\"bytes\\\\\\\": 98400, \\\\\\\"sha256\\\\\\\": \\\\\\\"34c392573b210de76facc405f22fd8cf95f1445db778477ea3f736142b6a1a81\\\\\\\"}, \\\\\\\"negative_symlinks\\\\\\\": 2, \\\\\\\"original_inputs_unchanged\\\\\\\": true, \\\\\\\"path\\\\\\\": \\\\\\\"/tmp/heptatorch-entry3485-resource37-desktop-c10d-v1/complete-originals.zip\\\\\\\", \\\\\\\"regular_files\\\\\\\": 272, \\\\\\\"sha256\\\\\\\": \\\\\\\"95903816f909c94383e71eb7f5615ce4d2d078cb9e9442efc73c5c85a104d645\\\\\\\", \\\\\\\"whole_member_bytes_modes_crc_and_eof\\\\\\\": true}, \\\\\\\"native_executed\\\\\\\": false, \\\\\\\"result\\\\\\\": \\\\\\\"/tmp/heptatorch-entry3485-resource37-desktop-c10d-v1/result.json\\\\\\\", \\\\\\\"source_only\\\\\\\": true, \\\\\\\"status\\\\\\\": \\\\\\\"PASS_COMPLETE_DESKTOP_ENTRY3485_SOURCE\\\\\\\"}\\\\n\\\"\\n  }\\n}\"}],\"structuredContent\":null,\"isError\":false},\"job_id\":\"1a289c476da-774e-5b34\",\"observed_authoritative_status\":{\"state\":\"succeeded\",\"exit_code\":0,\"timed_out\":false,\"output_complete\":true,\"output_durable\":true,\"stdout_bytes\":673,\"stderr_bytes\":0},\"local_failures_preserved_in_input_checkpoint\":\"debeeb37de85549fe8781d6844ab4340e058253b\"}")
FAILED_FIRST=json.loads("{\"schema\":\"heptatorch.resource37.publication.prewrite-failure.v1\",\"failed_job\":\"1a289d0e34f-774e-5bc2\",\"source_git\":\"3bec07aec0a1bb1bb457f6758e170c57dc451b11\",\"request_git\":\"d336bafda0fcb75b77aa79e4405a0b6976cf934c\",\"terminal\":{\"at_unix_ms\":1797608543282,\"audit_recorded\":true,\"automatic_retry\":false,\"cancelled\":false,\"exit_code\":1,\"job_id\":\"1a289d0e34f-774e-5bc2\",\"launch_nonce\":\"b7ea19eff14f2c01979f34aece17bce7\",\"log_bytes\":{\"stderr\":{\"seen\":890,\"stored\":890},\"stdout\":{\"seen\":0,\"stored\":0}},\"log_errors\":{\"stderr\":null,\"stdout\":null},\"log_synced\":{\"stderr\":true,\"stdout\":true},\"log_truncated\":{\"stderr\":false,\"stdout\":false},\"output_complete\":true,\"output_durable\":true,\"state\":\"failed\",\"terminal_publication_confirmed\":true,\"terminal_publication_protocol\":1,\"timed_out\":false},\"streams\":{\"audit_recorded\":true,\"job_id\":\"1a289d0e34f-774e-5bc2\",\"stderr\":{\"bytes_hex\":\"54726163656261636b20286d6f737420726563656e742063616c6c206c617374293a0a202046696c6520222f746d702f6865707461746f7263682d656e747279333438352d7265736f7572636533372d7075626c69636174696f6e2d6c61756e63682d633130642d76312e7079222c206c696e65203135322c20696e203c6d6f64756c653e0a202020206966205f5f6e616d655f5f3d3d225f5f6d61696e5f5f223a6d61696e28290a202020202020202020202020202020202020202020202020202020205e5e5e5e5e5e0a202046696c6520222f746d702f6865707461746f7263682d656e747279333438352d7265736f7572636533372d7075626c69636174696f6e2d6c61756e63682d633130642d76312e7079222c206c696e65203133312c20696e206d61696e0a2020202071756f74613d61706928226e61747572616c2d72617465222c5b22726174655f6c696d6974225d295b227265736f7572636573225d5b22636f7265225d0a202020202020202020205e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e0a202046696c6520222f746d702f6865707461746f7263682d656e747279333438352d7265736f7572636533372d7075626c69636174696f6e2d6c61756e63682d633130642d76312e7079222c206c696e652034312c20696e206170690a202020206e65656428636f64653d3d3020616e64206e6f74206572722c226f7264696e6172792073616d652d63726564656e7469616c2041504920222b6c6162656c290a202046696c6520222f746d702f6865707461746f7263682d656e747279333438352d7265736f7572636533372d7075626c69636174696f6e2d6c61756e63682d633130642d76312e7079222c206c696e652031342c20696e206e6565640a202020206966206e6f7420763a72616973652056616c75654572726f7228227265736f757263653337206f726967696e616c207075626c69636174696f6e3a20222b6d290a202020202020202020202020205e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e0a56616c75654572726f723a207265736f757263653337206f726967696e616c207075626c69636174696f6e3a206f7264696e6172792073616d652d63726564656e7469616c20415049206e61747572616c2d726174650a\",\"eof\":true,\"next_offset\":890,\"offset\":0,\"size\":890,\"text\":\"Traceback (most recent call last):\\n  File \\\"/tmp/heptatorch-entry3485-resource37-publication-launch-c10d-v1.py\\\", line 152, in <module>\\n    if __name__==\\\"__main__\\\":main()\\n                            ^^^^^^\\n  File \\\"/tmp/heptatorch-entry3485-resource37-publication-launch-c10d-v1.py\\\", line 131, in main\\n    quota=api(\\\"natural-rate\\\",[\\\"rate_limit\\\"])[\\\"resources\\\"][\\\"core\\\"]\\n          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\\n  File \\\"/tmp/heptatorch-entry3485-resource37-publication-launch-c10d-v1.py\\\", line 41, in api\\n    need(code==0 and not err,\\\"ordinary same-credential API \\\"+label)\\n  File \\\"/tmp/heptatorch-entry3485-resource37-publication-launch-c10d-v1.py\\\", line 14, in need\\n    if not v:raise ValueError(\\\"resource37 original publication: \\\"+m)\\n             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\\nValueError: resource37 original publication: ordinary same-credential API natural-rate\\n\"},\"stdout\":{\"bytes_hex\":\"\",\"eof\":true,\"next_offset\":0,\"offset\":0,\"size\":0,\"text\":\"\"}},\"natural_rate_originals\":{\"atomic_snapshot\":false,\"encoding\":\"utf-8\",\"files\":[{\"eof\":true,\"path\":\"/tmp/heptatorch-entry3485-resource37-publication-c10d-v1/api/natural-rate/stdout\",\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"size\":0,\"text\":\"\",\"version\":\"2050:43936760:0:1797608516977907611:1797608516977907611\"},{\"eof\":true,\"path\":\"/tmp/heptatorch-entry3485-resource37-publication-c10d-v1/api/natural-rate/stderr\",\"sha256\":\"1dd9f0a6b81e48ade96d24b4035fb9f2e1dce07a39219de6e6b8329ca88335cd\",\"size\":73,\"text\":\"Get \\\"https://api.github.com/rate_limit\\\": net/http: TLS handshake timeout\\n\",\"version\":\"2050:43936761:73:1797608543001347065:1797608543001347065\"},{\"eof\":true,\"path\":\"/tmp/heptatorch-entry3485-resource37-publication-c10d-v1/api/natural-rate/terminal.json\",\"sha256\":\"e298a580446e9b41d35c9cd21f3e250fd4784bc262912987538a475ced3ed56e\",\"size\":321,\"text\":\"{\\n  \\\"returncode\\\": 1,\\n  \\\"seconds\\\": 26.04417793499306,\\n  \\\"stderr\\\": {\\n    \\\"bytes\\\": 73,\\n    \\\"eof\\\": true,\\n    \\\"sha256\\\": \\\"1dd9f0a6b81e48ade96d24b4035fb9f2e1dce07a39219de6e6b8329ca88335cd\\\"\\n  },\\n  \\\"stdout\\\": {\\n    \\\"bytes\\\": 0,\\n    \\\"eof\\\": true,\\n    \\\"sha256\\\": \\\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\\\"\\n  }\\n}\\n\",\"version\":\"2050:43936821:321:1797608543022810959:1797608543022810959\"}],\"snapshot_scope\":\"independent_file\",\"truncated\":false},\"failure_reason\":\"The first ordinary GET /rate_limit failed with a TLS handshake timeout before any POST or ref mutation.\",\"actual_source_proof_unchanged\":true,\"actual_source_proof_job\":\"1a289c476da-774e-5b34\"}")
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise ValueError("resource37 original publication: "+m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def js(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def write(p,b):
 need(not p.exists() and not p.is_symlink(),"fresh output")
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,"whole written bytes")
def read(p):
 s=p.lstat();need(p.resolve(strict=True)==p and stat.S_ISREG(s.st_mode) and s.st_nlink==1,"one full regular original")
 b=p.read_bytes();t=p.lstat()
 need(len(b)==s.st_size and all(getattr(s,k)==getattr(t,k) for k in FIELDS),"whole stable original")
 return b
def api(label,args,body=None):
 attempts=3 if body is None else 1
 transient=(b"TLS handshake timeout",b"i/o timeout",b"unexpected EOF",b"connection reset by peer")
 for attempt in range(attempts):
  d=OUT/"api"/label/("attempt-%02d"%attempt);d.mkdir(parents=True)
  cmd=[shutil.which("gh"),"api",*args]
  if body is not None:
   write(d/"request.json",js(body));cmd+=["--input",str(d/"request.json")]
  started=time.monotonic()
  with (d/"stdout").open("xb") as stdout,(d/"stderr").open("xb") as stderr:
   p=subprocess.Popen(cmd,stdout=stdout,stderr=stderr,cwd=OUT)
   try:code=p.wait(timeout=120);timed_out=False
   except subprocess.TimeoutExpired:p.kill();code=p.wait();timed_out=True
  raw=(d/"stdout").read_bytes();err=(d/"stderr").read_bytes()
  write(d/"terminal.json",js(dict(returncode=code,seconds=time.monotonic()-started,
   timed_out=timed_out,stdout=dict(**pin(raw),eof=True),stderr=dict(**pin(err),eof=True))))
  if code==0 and not err and not timed_out:return json.loads(raw)
  retry_read=(body is None and attempt+1<attempts and
    (timed_out or any(word in err for word in transient)) and
    b"403" not in err and b"429" not in err)
  if retry_read:time.sleep(2);continue
  need(False,"ordinary same-credential API "+label+"; complete original attempt preserved")
 raise AssertionError("bounded ordinary read attempts exhausted")
def create(label,b):
 expected=git(b)
 answer=api(label+"-create",["--method","POST","repos/TrillionniumFoundation/HeptaTorch/git/blobs"],
  dict(encoding="base64",content=base64.b64encode(b).decode()))
 need(answer["sha"]==expected,"entire created Git object")
 got=api(label+"-read",["repos/TrillionniumFoundation/HeptaTorch/git/blobs/"+expected])
 need(got["sha"]==expected and got["encoding"]=="base64","whole created object reread")
 actual=base64.b64decode("".join(got["content"].split()),validate=True)
 need(actual==b and pin(actual)==pin(b) and got["size"]==len(b),"all Git bytes read back exactly")
 return expected
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"ordinary isolated custody only")
 need(not OUT.exists(),"one exclusive publication preparation");OUT.mkdir()
 write(OUT/"producer.py",read(Path(__file__).absolute()))
 result=json.loads(read(ORIGINAL/"result.json"))
 need(result["status"]=="PASS_COMPLETE_DESKTOP_ENTRY3485_SOURCE"
  and result["original_child_terminal"]["returncode"]==0
  and result["complete_summary"]["full_input_count"]==170
  and result["complete_summary"]["obligations"]==37
  and result["complete_summary"]["original_refusals"]==32
  and result["complete_summary"]["new_refusals"]==36,"the observed complete source gate")
 raw=read(ORIGINAL/"complete-originals.zip");need(pin(raw)==ARCHIVE,"entire immutable original archive")
 with zipfile.ZipFile(ORIGINAL/"complete-originals.zip") as z:
  need(z.testzip() is None,"all original ZIP CRC and EOF")
  manifest=json.loads(z.read("complete-file-manifest.json"))
  need(len(manifest["files"])==274 and len(z.infolist())==275,"all274 originals")
  for row in manifest["files"]:
   i=z.getinfo("tree/"+row["path"]);b=z.read(i)
   need(pin(b)=={k:row[k] for k in ("bytes","sha256")}
    and stat.S_IMODE(i.external_attr>>16)==row["mode"],"all full original member bytes and modes")
   kind=stat.S_IFLNK if row["kind"]=="symlink" else stat.S_IFREG
   need(stat.S_IFMT(i.external_attr>>16)==kind,"negative links remain explicit ZIP members")
 lock=json.loads(read(REPOSITORY/REL/"inputs.json"))
 files=[];payload=[]
 for row in lock["files"]:
  b=read(REPOSITORY/row["path"])
  need(pin(b)=={k:row[k] for k in ("bytes","sha256")} and git(b)==row["git_sha"],"complete fixed input")
  if row["role"]=="unchanged_c755_input":
   files.append(dict(path=row["path"],mode="100644",git_blob_sha1=row["git_sha"],**pin(b),
    original_local_path=str(REPOSITORY/row["path"]),already_existing_fixed_git_object=True))
 need(len(files)==147,"every old fixed source preserved")
 def add(path,b,label):
  p=OUT/"files"/path;write(p,b);payload.append((label,path,p,b))
 for name in ("resource_headers.py","inputs.json"):
  add(REL+"/"+name,read(REPOSITORY/REL/name),"producer-"+name.replace(".","-"))
 previous_readme=read(REPOSITORY/REL/"README.md")
 appendix=("\n## New desktop terminal\n\nThe separate desktop attempt 1a289c476da-774e-5b34 actually succeeded. "
  "The exact source child exited 0 after124.03242118516937 seconds, with489692 KiB maximum child RSS, "
  "1245 stdout bytes, empty stderr and both EOF indicators. The original300-second/4GiB/one-CPU child limits remained active. "
  "All170 complete inputs and the original149-input subset were unchanged. The full37 join, complete audit, "
  "twelve parent command domains, eight-header whole inverse, all3485 original static gates, original32 refusals "
  "and new36 refusals actually passed.\n\n"
  "The complete JSON is526355556 bytes, SHA256 ab241c37525fe487bd122eb90f1487baf7011ffb114b102b57c520cf4e65de14. "
  "Its11874374-byte gzip has SHA256 8155c61f0a2c61f975fa5841716f14753384b26d049766315b312fb7bfe076aa. "
  "The32,239,020-byte complete ZIP has SHA256 95903816f909c94383e71eb7f5615ce4d2d078cb9e9442efc73c5c85a104d645 "
  "and preserves274 original entries, including two explicit negative-control symbolic links. "
  "All original member bytes, modes, CRCs and EOF were verified.\n\n"
  "Both terminated local attempts remain separate failed records. Neither is relabelled as this desktop success. "
  "The original runtime cold loader was not executed by the source-only facade; no original7/33/35, compiler, native or Torch qualification is asserted.\n").encode()
 add(REL+"/README.md",previous_readme+appendix,"readme")
 add(REPORT+"/readme-append-inverse.json",js(dict(previous=pin(previous_readme),current=pin(previous_readme+appendix),
  appended_utf8=appendix.decode(),whole_previous_readme_recoverable=True)),"readme-inverse")
 for local,target in [
  ("tree/full_entry_resource.py","executed-source/full_entry_resource.py"),
  ("tree/run_entry_resource.py","executed-source/original_local_supervisor.py"),
  ("tree/run_desktop_resource.py","executed-source/run_desktop_resource.py"),
  ("deployment.py","executed-source/deployment.py"),
  ("desktop-supervisor-inverse.json","desktop-supervisor-inverse.json"),
  ("tree/generated-source-inverse.json","generated-source-inverse.json"),
  ("tree/desktop-actual-v1/request.json","request.json"),
  ("tree/desktop-actual-v1/terminal.json","terminal.json"),
  ("tree/desktop-actual-v1/stdout","stdout"),
  ("tree/desktop-actual-v1/stderr","stderr"),
  ("tree/desktop-actual-v1/proof/summary.json","summary.json"),
  ("result.json","result.json"),
  ("archive-receipt.json","archive-receipt.json")]:
  add(REPORT+"/"+target,read(ORIGINAL/local),"record-"+str(len(payload)))
 add(REPORT+"/original-tool-observations.json",js(EVIDENCE),"tool-observations")
 add(REPORT+"/publication-v2/producer.py",read(Path(__file__).absolute()),"publication-producer-v2")
 add(REPORT+"/publication-v2/failed-first-producer.py",read(Path("/tmp/heptatorch-entry3485-resource37-publication-c10d-v1/producer.py")),"publication-producer-v1")
 add(REPORT+"/publication-v2/failed-first-originals.json",js(FAILED_FIRST),"publication-first-failure")
 need(all(pin(read(p))==pin(b) for _,_,p,b in payload),"all publication originals exact")
 parts=[];partsize=786432
 for index,start in enumerate(range(0,len(raw),partsize)):
  b=raw[start:start+partsize];name="archive/part-%03d.bin"%index
  add(REPORT+"/"+name,b,"archive-part-%03d"%index)
  parts.append(dict(name=name,offset=start,**pin(b),git_blob_sha1=git(b)))
 add(REPORT+"/archive/join.json",js(dict(schema="heptatorch.complete-entry-resource37-archive.v1",
  original_archive=ARCHIVE,original_files=274,regular_files=272,negative_control_symlinks=2,
  complete_original_file_bytes=65629170,parts=parts,
  whole_original_zip_bytes_preserved=True,source_only=True,native_executed=False,Torch_executed=False)),"archive-join")
 quota=api("natural-rate",["rate_limit"])["resources"]["core"]
 write(OUT/"natural-rate.json",js(quota))
 need(quota["remaining"]>=2*len(payload)+10,"sufficient natural quota before any blob mutation")
 for index,(label,path,p,b) in enumerate(payload):
  sha=create("%03d-"%index+label,b)
  row=dict(path=path,mode="100644",git_blob_sha1=sha,**pin(b),original_local_path=str(p),
           created_and_full_readback=True)
  files.append(row)
  write(OUT/("checkpoint-%03d.json"%index),js(row))
 need(pin(read(ORIGINAL/"complete-originals.zip"))==ARCHIVE,"complete source archive unchanged after transport")
 need(len(files)==len({row["path"] for row in files}),"exact distinct owned publication paths")
 chunks=[]
 for index,start in enumerate(range(0,len(files),24)):
  rows=files[start:start+24];b=js(rows);p=OUT/("manifest-%03d.json"%index);write(p,b)
  chunks.append(dict(path=str(p),**pin(b),rows=len(rows)))
 final=dict(status="PASS_EXACT_GIT_BLOBS_WITHOUT_REF_UPDATE",files=len(files),
  total_bytes=sum(row["bytes"] for row in files),original_archive=ARCHIVE,
  all_new_blobs_created_and_full_bytes_read_back=True,old147_objects_referenced_by_fixed_complete_identity=True,
  parts=chunks,branch_ref_mutated=False,native_executed=False,Torch_executed=False)
 write(OUT/"manifest-index.json",js(final))
 print(json.dumps(final,sort_keys=True),flush=True)
if __name__=="__main__":main()


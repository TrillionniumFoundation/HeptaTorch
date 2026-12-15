#!/usr/bin/env python3
"""Independent fixed-main2296 SOURCE and complete42-unit cold build.

The2275 parent is independently fixed;2271 whole bodies remain unchanged.
All132 artifacts and both full tool streams are bound; no resulting ELF execution.
"""
import argparse
import base64
import lzma
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import resource
import stat
import sys
import tarfile
import traceback
import types

HERE = Path(__file__).resolve().parent
PARENT = 'tools/ci/typed_saved_adleaf60001_main2296_cold_v1/fixed-parent2275.hepta'
PARENT_PIN = {'bytes': 7102982,
 'git_blob_sha1': 'a4cfb18bab6c58d3250a0430c484d7ee43feca59',
 'sha256': 'f31230b6b81658a790ec9a23d5edcf7d9794834565eba62ac04abd6766a0bbf0'}
CANDIDATE = 'tools/current_runtime/typed_saved_adleaf60001_main7fbd_v1/aggregate.hepta'
CANDIDATE_PIN = {'bytes': 7169339,
 'git_blob_sha1': '317302cb5440a1c40785e44c04822de3d4fba1f6',
 'sha256': '39cc470e7cbead686035b2f109b0c2ed9a8e246fb94c637ca1039f7ee3041acb'}
CHANGED = ['command', 'saved_release', 'so_audit_records', 'optimizer_audit']
SOURCE_CONTRACT = 'tools/ci/typed_saved_adleaf60001_main2296_cold_v1/source-contract.json'
SOURCE_INVERSE = 'tools/ci/typed_saved_adleaf60001_main2296_cold_v1/whole-inverse.json'
PARTITION_PREDICTION = 'tools/ci/typed_saved_adleaf60001_main2296_cold_v1/expected-partition.json'
SAVED_INVERSE = 'tools/current_runtime/typed_saved_adleaf60001_main7fbd_v1/whole-inverse.json'
SAVED_FORMAT = {'endpoint': 'weight_decay2275',
 'image_bytes': 16777216,
 'main': '7fbd4dc05fa0be49bd1658b52cfdf32a6bdabe88',
 'parameters': 16,
 'results': 3,
 'scope': 'F32 rank0..4 nonview requires-grad leaf, raw Saved original; fixed-main family-neutral routing',
 'stack_bytes': 8388608,
 'version': 1,
 'wire': 60001}
FIXED_MAIN = '7fbd4dc05fa0be49bd1658b52cfdf32a6bdabe88'
PRODUCT = 'tools/current_runtime/typed_saved_adleaf60001_main7fbd_v1'
COMPOSER = 'tools/current_runtime/typed_saved_adleaf60001_main7fbd_v1/compose.py'
INDEPENDENT_SAVED = 'tools/current_runtime/typed_saved_adleaf60001_v1/aggregate.hepta'
HEADER_REBINDING = {'saved_release': {'after': 'fn saved_release(s:mutbuf,handle:u64) -> (u64) effects(read,write,trap) '
                            'entry(start)',
                   'before': 'fn saved_release(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) '
                             'entry(b0)'}}
EXTERNALS = ['cg_putw',
 'rng_next',
 'rng_next64',
 'rng_restore',
 'rng_seed',
 'rng_unit32',
 'rng_unit64',
 'round_bf16',
 'round_f16']
FIXED = {'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-000.b64': {'bytes': 400000,
                                                                                            'git_blob_sha1': 'd7c4468c9f5de3b90050358e77a0078a231b25dd',
                                                                                            'sha256': 'a043881864969a0897c9d2e12cfbb8d6cb55c12776adf30b460dbce36755e836'},
 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-001.b64': {'bytes': 400000,
                                                                                            'git_blob_sha1': 'd85dfc5f2e7e61928190ef11d39bfb4473e8ed1e',
                                                                                            'sha256': 'ce15eadc0a59e04310ccd89369f5503e00a5a3e113a9dc32600bdd9f43cb951c'},
 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-002.b64': {'bytes': 400000,
                                                                                            'git_blob_sha1': '74226538bfe2a42a595b7ea3ff3459599dfb7e20',
                                                                                            'sha256': '1d5c162ec554426b379257369f816badb2ab3546d2d6e94ab36a192977749e40'},
 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-003.b64': {'bytes': 400000,
                                                                                            'git_blob_sha1': '8fe9b6b6d54dafd32c297b0f18540125eb8a8328',
                                                                                            'sha256': '4a5b18946d78f294b808fa9e3cf890b4a1eeaff6cbf28ad7f58da74839bf3dd6'},
 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-004.b64': {'bytes': 400000,
                                                                                            'git_blob_sha1': '1a8f31a18955761768a3af510d1d3613b3f4ae9d',
                                                                                            'sha256': 'ebd7f8d1c5ec5b2d73f55e5cf0f28f69519387120b747b9439d16b61f696775c'},
 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-005.b64': {'bytes': 400000,
                                                                                            'git_blob_sha1': '51e9b6a73e86ca05db17e4faeccf4e561109f5c7',
                                                                                            'sha256': '75569c31288f275600b2d74df01390b2c6ed3145a2c50f8f3ba4f524946735c9'},
 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-006.b64': {'bytes': 400000,
                                                                                            'git_blob_sha1': '9d41accb8c3db6d15de063eed0142eec5ce81d10',
                                                                                            'sha256': 'c9bbe9aeaece9ab1ff64e0ad6c5df24ccb6762f27fe43546f092327e4cf00b64'},
 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-007.b64': {'bytes': 400000,
                                                                                            'git_blob_sha1': '0f5f73fb830ff4aef7ae42e3a2ca9048364caae5',
                                                                                            'sha256': '5cfc0274a50312eb5a01bb6bfa799486f24de3300fc68d15d9ebfde6c7a51ebe'},
 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-008.b64': {'bytes': 400000,
                                                                                            'git_blob_sha1': 'a32803dd23dfb0ba02b9bf02d81099b537c7f68b',
                                                                                            'sha256': 'ab9318e46c293e2046587143c0cd5397f7c21e51785c036f0ddaad0042814bc2'},
 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-009.b64': {'bytes': 400000,
                                                                                            'git_blob_sha1': '04f08e1abbf23780a4c89c4620d3977056170298',
                                                                                            'sha256': 'f2d4fcc60d3d3525a288b437cd0f9279b3c54be0a53b37288ccc42611be4cb61'},
 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-010.b64': {'bytes': 400000,
                                                                                            'git_blob_sha1': '478baa385298af8d541b85239d4aba72ba5f8d72',
                                                                                            'sha256': '04ce49e2b0e8a967e0a7a1fc5fd34f6db089da31f636a1dd968afdb806d53c5f'},
 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-011.b64': {'bytes': 400000,
                                                                                            'git_blob_sha1': '9b5a2ecfbcfa09bf5aac1a28b11471643958fe24',
                                                                                            'sha256': 'c3c6ac3e864add4fb7d7e093fe19b627cfed094f6cbf05441cef1631acd67e39'},
 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-012.b64': {'bytes': 400000,
                                                                                            'git_blob_sha1': '9cf95a8d1531665fe29dd3368a4c0e711d9d39dd',
                                                                                            'sha256': '7400edb0f67790565c150f7b3f52cd8a44f6383456296001f2e482843dcdd01c'},
 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-013.b64': {'bytes': 400000,
                                                                                            'git_blob_sha1': '3de3c335b8a36625df224bf39f0f76697e4d81d1',
                                                                                            'sha256': '982ad9cb39c50804358fbd9709d3ce414a334d491ed813f8b1a5888c4b1299d7'},
 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-014.b64': {'bytes': 400000,
                                                                                            'git_blob_sha1': '04c5743589479be56161b94de02fdce8b5193d07',
                                                                                            'sha256': 'd5fb226fdf22855488e2d221be51ad95f8fe7d302cff7fa98741268203587273'},
 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-015.b64': {'bytes': 400000,
                                                                                            'git_blob_sha1': '248b45f713eaf911ffe03c0666bcc74ee6297a7f',
                                                                                            'sha256': '6e22c86d0732917a85be7e43677895977c96d2029b1f0fa5e251abcee7206c3f'},
 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-016.b64': {'bytes': 400000,
                                                                                            'git_blob_sha1': 'ef4384692ff48a60c6f1a994fc90e480485bca65',
                                                                                            'sha256': 'b1f6838cc8c38b8798cf146b7691f60b1fcc395aee5fdd3bfa9b80820d078f65'},
 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-017.b64': {'bytes': 368720,
                                                                                            'git_blob_sha1': '48e4cdee34520118292e5658268f61b4b7e19b80',
                                                                                            'sha256': 'aab26d94531c10657a5388d3611f20f33219411b770d27b6faac4341fc28cfd0'},
 'tests/current_runtime_process.py': {'bytes': 9586,
                                      'git_blob_sha1': 'd4341ebeaea9423433f92b1ea19807445a843724',
                                      'sha256': '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'},
 'tests/native_extensions_v3/cold_pair.py': {'bytes': 9857,
                                             'git_blob_sha1': '30f02306a24beff1b8a9219f9baa1801bb0d6924',
                                             'sha256': '4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58'},
 'tools/ci/typed_saved_adleaf60001_main2296_cold_v1/artifacts42.py': {'bytes': 4240,
                                                                      'git_blob_sha1': 'd8b058106abb63b95594d329942bdedeaa2634be',
                                                                      'sha256': 'e263763b241eaf0e2c0b5f3aef2c565449f839a8d605a9c1f682012d25da8a2f'},
 'tools/ci/typed_saved_adleaf60001_main2296_cold_v1/expected-partition.json': {'bytes': 19627,
                                                                               'git_blob_sha1': '30099c45dfc7969df10a3f5c23d9b7d4ded15415',
                                                                               'sha256': 'ec914185ac40b537a46b41bfdcb3d7c6edd000d504cb4beb22e50d5d15733981'},
 'tools/ci/typed_saved_adleaf60001_main2296_cold_v1/original-cold-member-manifest.json': {'bytes': 92640,
                                                                                          'git_blob_sha1': '15d658414e3c4a4d159c6c0fcf8b8bafdb57f01a',
                                                                                          'sha256': '5233b5f16386d1ec06e39197dda9f7b025fe5252db5148e5d0b53f021de472dd'},
 'tools/ci/typed_saved_adleaf60001_main2296_cold_v1/source-contract.json': {'bytes': 15329,
                                                                            'git_blob_sha1': '2f34b19c61ea901d82d21f07077505f008eaa6aa',
                                                                            'sha256': 'a74f6bbe3e13a03770c7fb54de3907fd0c3c0b7e1bb7689287d66e3226d52581'},
 'tools/ci/typed_saved_adleaf60001_main2296_cold_v1/whole-inverse.json': {'bytes': 791128,
                                                                          'git_blob_sha1': 'd7874cb33350d65e585b24383c8abdd41c16e75c',
                                                                          'sha256': '83dae11570dbd272bc5ea554683da63eb77a0a94c8deccb9107fa935632df226'},
 'tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py': {'bytes': 18770,
                                                                         'git_blob_sha1': '756e9c48354559a6409340f8c488c0372f64db6e',
                                                                         'sha256': '6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead'},
 'tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta': {'bytes': 19708,
                                                                    'git_blob_sha1': '7b6681a65640bdf984fa0870c093929270ca3b47',
                                                                    'sha256': 'eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e'},
 'tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py': {'bytes': 6372,
                                                                             'git_blob_sha1': '3c017e8d94bf7176293b85f3b6cede61ee9d26b7',
                                                                             'sha256': 'ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de'},
 'tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta': {'bytes': 23515,
                                                                   'git_blob_sha1': 'bd552c2a9b063d5b4f77b20571647cb2273adeb8',
                                                                   'sha256': '7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865'},
 'tools/current_runtime/linker_image16_v1/native-lock.json': {'bytes': 1029,
                                                              'git_blob_sha1': 'a5974ca69a5be6ad7e48571df7030a71f22c9d57',
                                                              'sha256': '90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38'},
 'tools/current_runtime/linker_image16_v1/portable.py': {'bytes': 3844,
                                                         'git_blob_sha1': '63ee738629af5c9b6006dcdb0f1db87173128165',
                                                         'sha256': '2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d'},
 'tools/current_runtime/linker_input32_v1/portable.py': {'bytes': 18771,
                                                         'git_blob_sha1': '8c11537ed7997530e15f955215b0c0eb1ea2922f',
                                                         'sha256': 'ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a'},
 'tools/current_runtime/typed_saved_adleaf60001_main7fbd_v1/README.md': {'bytes': 10532,
                                                                         'git_blob_sha1': '8423fbc7d849140823888ee3785c007d7243e5d0',
                                                                         'sha256': '85842bd88f6aaa987da553689f942f151a8be6e427cd796fa7c20a3ac6579eb1'},
 'tools/current_runtime/typed_saved_adleaf60001_main7fbd_v1/changes.hepta': {'bytes': 30208,
                                                                             'git_blob_sha1': 'f987bd8fa15a43d8ea574a19cc0c6364a0501388',
                                                                             'sha256': 'fef4e5bfa58a5ded24808727a7e2536cfd01923fefc23ba3098f4d5c57f1c5b3'},
 'tools/current_runtime/typed_saved_adleaf60001_main7fbd_v1/check-routing.py': {'bytes': 12327,
                                                                                'git_blob_sha1': '55c655e8c6e90d1daffe69297f7070e6f9e76cf6',
                                                                                'sha256': '3df50fbc11f4dfbec07c92ebe80bd428a0d3c63831e45de157cdf0112be5d176'},
 'tools/current_runtime/typed_saved_adleaf60001_main7fbd_v1/compose.py': {'bytes': 20097,
                                                                          'git_blob_sha1': '962494b43bcd4e74612add003860c162dd9184d7',
                                                                          'sha256': '60a93cdb0d56be7f364790dd8ddcb7fad2790c17a37866ffbd7ee049513ae621'},
 'tools/current_runtime/typed_saved_adleaf60001_main7fbd_v1/kernels.hepta': {'bytes': 66783,
                                                                             'git_blob_sha1': 'f97aca2c2f0f078616a61a76bd5128b51b413ca5',
                                                                             'sha256': 'ec7b436a838e4cf3ed3570853f0918b673f4226014e0c9535fadd1910d3fa6df'},
 'tools/current_runtime/typed_saved_adleaf60001_main7fbd_v1/qualification-plan.json': {'bytes': 3206,
                                                                                       'git_blob_sha1': 'd54891f80594dddf2e98ce2efc016344ce0871db',
                                                                                       'sha256': 'c80c27cebac054f53917feb729dd5e004130aecb684610f17c08216222798e31'},
 'tools/current_runtime/typed_saved_adleaf60001_main7fbd_v1/registry.json': {'bytes': 6361,
                                                                             'git_blob_sha1': '99c0a67f1c6cf5e948c2af0efdc9a28aac2153ee',
                                                                             'sha256': '1bd617b0019905ccde94c9562f1ac7d77e5722bdcfe60c7a792a32da67deabea'},
 'tools/current_runtime/typed_saved_adleaf60001_main7fbd_v1/source-report.json': {'bytes': 631407,
                                                                                  'git_blob_sha1': '05bcf9231fbd88fd637bc2d1d49bfca3a405e552',
                                                                                  'sha256': 'f4c47ad631461907187e89421bd45f6f4cc8167537709dc74e2de5de26bffa86'},
 'tools/current_runtime/typed_saved_adleaf60001_main7fbd_v1/typed-ssa-check.js': {'bytes': 3473,
                                                                                  'git_blob_sha1': '9be09f956e40942983114f398de8aa26a7913630',
                                                                                  'sha256': 'ae70e5a8ed95287ab8803c027647d7bf4cbc108d55ee05a9d4a999dbfed1de8b'},
 'tools/current_runtime/typed_saved_adleaf60001_main7fbd_v1/verify-types.cjs': {'bytes': 1260,
                                                                                'git_blob_sha1': '93fd031a5491e0b1a33b3eafaecdca7fe9191d73',
                                                                                'sha256': '72856d740ac2965ebc0ea981d1d946b4f3c005ddd3285196f5e158be51878dfb'},
 'tools/current_runtime/typed_saved_adleaf60001_main7fbd_v1/whole-inverse.json': {'bytes': 179021,
                                                                                  'git_blob_sha1': '390ad33fcb5d806d3ce7e869286ae3b5f5557aae',
                                                                                  'sha256': '3f96692d2c3f784410e92a841f3b31a85d0540defe4418b09334010c5fed94cf'},
 'tools/current_runtime/typed_saved_adleaf60001_v1/aggregate.hepta': {'bytes': 6749142,
                                                                      'git_blob_sha1': 'db859d68c290705431888422c8eaa18e17787748',
                                                                      'sha256': '7cbe60a7d6accecfd80b0fdd49b6c1ed0b73078a7403cf518cb3cc061f50fb25'},
 'tools/stack_budget/inspect_stack.py': {'bytes': 4962,
                                         'git_blob_sha1': '1212da145674c3dd3f2afcd319d02a38b5cf9bc6',
                                         'sha256': '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'}}
ARCHIVE_PIN = {'bytes': 5376540,
 'git_blob_sha1': '441f284b7e7d7bb6fe4bb080619f4916da9b4179',
 'sha256': 'c62b7cc4706ff370fa8586501a2fc62ddb866f9b11bcc4c3bbca8d529119f69f'}
ENCODED_PIN = {'bytes': 7168720,
 'git_blob_sha1': 'e17d5d20aa20babc71470581d4ff3fe1a5f602b5',
 'sha256': 'dc1b694a8546d6be5c7071250b664540bb1c5e7d73537b9ba5645632160860f4'}
ARCHIVE_PARTS = [{'bytes': 400000,
  'git_blob_sha1': 'd7c4468c9f5de3b90050358e77a0078a231b25dd',
  'offset': 0,
  'path': 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-000.b64',
  'sha256': 'a043881864969a0897c9d2e12cfbb8d6cb55c12776adf30b460dbce36755e836'},
 {'bytes': 400000,
  'git_blob_sha1': 'd85dfc5f2e7e61928190ef11d39bfb4473e8ed1e',
  'offset': 400000,
  'path': 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-001.b64',
  'sha256': 'ce15eadc0a59e04310ccd89369f5503e00a5a3e113a9dc32600bdd9f43cb951c'},
 {'bytes': 400000,
  'git_blob_sha1': '74226538bfe2a42a595b7ea3ff3459599dfb7e20',
  'offset': 800000,
  'path': 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-002.b64',
  'sha256': '1d5c162ec554426b379257369f816badb2ab3546d2d6e94ab36a192977749e40'},
 {'bytes': 400000,
  'git_blob_sha1': '8fe9b6b6d54dafd32c297b0f18540125eb8a8328',
  'offset': 1200000,
  'path': 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-003.b64',
  'sha256': '4a5b18946d78f294b808fa9e3cf890b4a1eeaff6cbf28ad7f58da74839bf3dd6'},
 {'bytes': 400000,
  'git_blob_sha1': '1a8f31a18955761768a3af510d1d3613b3f4ae9d',
  'offset': 1600000,
  'path': 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-004.b64',
  'sha256': 'ebd7f8d1c5ec5b2d73f55e5cf0f28f69519387120b747b9439d16b61f696775c'},
 {'bytes': 400000,
  'git_blob_sha1': '51e9b6a73e86ca05db17e4faeccf4e561109f5c7',
  'offset': 2000000,
  'path': 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-005.b64',
  'sha256': '75569c31288f275600b2d74df01390b2c6ed3145a2c50f8f3ba4f524946735c9'},
 {'bytes': 400000,
  'git_blob_sha1': '9d41accb8c3db6d15de063eed0142eec5ce81d10',
  'offset': 2400000,
  'path': 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-006.b64',
  'sha256': 'c9bbe9aeaece9ab1ff64e0ad6c5df24ccb6762f27fe43546f092327e4cf00b64'},
 {'bytes': 400000,
  'git_blob_sha1': '0f5f73fb830ff4aef7ae42e3a2ca9048364caae5',
  'offset': 2800000,
  'path': 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-007.b64',
  'sha256': '5cfc0274a50312eb5a01bb6bfa799486f24de3300fc68d15d9ebfde6c7a51ebe'},
 {'bytes': 400000,
  'git_blob_sha1': 'a32803dd23dfb0ba02b9bf02d81099b537c7f68b',
  'offset': 3200000,
  'path': 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-008.b64',
  'sha256': 'ab9318e46c293e2046587143c0cd5397f7c21e51785c036f0ddaad0042814bc2'},
 {'bytes': 400000,
  'git_blob_sha1': '04f08e1abbf23780a4c89c4620d3977056170298',
  'offset': 3600000,
  'path': 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-009.b64',
  'sha256': 'f2d4fcc60d3d3525a288b437cd0f9279b3c54be0a53b37288ccc42611be4cb61'},
 {'bytes': 400000,
  'git_blob_sha1': '478baa385298af8d541b85239d4aba72ba5f8d72',
  'offset': 4000000,
  'path': 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-010.b64',
  'sha256': '04ce49e2b0e8a967e0a7a1fc5fd34f6db089da31f636a1dd968afdb806d53c5f'},
 {'bytes': 400000,
  'git_blob_sha1': '9b5a2ecfbcfa09bf5aac1a28b11471643958fe24',
  'offset': 4400000,
  'path': 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-011.b64',
  'sha256': 'c3c6ac3e864add4fb7d7e093fe19b627cfed094f6cbf05441cef1631acd67e39'},
 {'bytes': 400000,
  'git_blob_sha1': '9cf95a8d1531665fe29dd3368a4c0e711d9d39dd',
  'offset': 4800000,
  'path': 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-012.b64',
  'sha256': '7400edb0f67790565c150f7b3f52cd8a44f6383456296001f2e482843dcdd01c'},
 {'bytes': 400000,
  'git_blob_sha1': '3de3c335b8a36625df224bf39f0f76697e4d81d1',
  'offset': 5200000,
  'path': 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-013.b64',
  'sha256': '982ad9cb39c50804358fbd9709d3ce414a334d491ed813f8b1a5888c4b1299d7'},
 {'bytes': 400000,
  'git_blob_sha1': '04c5743589479be56161b94de02fdce8b5193d07',
  'offset': 5600000,
  'path': 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-014.b64',
  'sha256': 'd5fb226fdf22855488e2d221be51ad95f8fe7d302cff7fa98741268203587273'},
 {'bytes': 400000,
  'git_blob_sha1': '248b45f713eaf911ffe03c0666bcc74ee6297a7f',
  'offset': 6000000,
  'path': 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-015.b64',
  'sha256': '6e22c86d0732917a85be7e43677895977c96d2029b1f0fa5e251abcee7206c3f'},
 {'bytes': 400000,
  'git_blob_sha1': 'ef4384692ff48a60c6f1a994fc90e480485bca65',
  'offset': 6400000,
  'path': 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-016.b64',
  'sha256': 'b1f6838cc8c38b8798cf146b7691f60b1fcc395aee5fdd3bfa9b80820d078f65'},
 {'bytes': 368720,
  'git_blob_sha1': '48e4cdee34520118292e5658268f61b4b7e19b80',
  'offset': 6800000,
  'path': 'evidence/typed-saved-adleaf60001-main7fbd-source-v1/cold/archive-parts/archive-017.b64',
  'sha256': 'aab26d94531c10657a5388d3611f20f33219411b770d27b6faac4341fc28cfd0'}]
MANIFEST_PIN = {'bytes': 92640,
 'git_blob_sha1': '15d658414e3c4a4d159c6c0fcf8b8bafdb57f01a',
 'sha256': '5233b5f16386d1ec06e39197dda9f7b025fe5252db5148e5d0b53f021de472dd'}
ARCHIVE_MEMBERS = 213
ARCHIVE_TOTAL_PAYLOAD_BYTES = 70763569
ARCHIVE_DECOMPRESSED_LIMIT = 134217728
ARCHIVE_DECODER_MEMORY = 67108864
TOOL_MEMBERS = {'own-cold-v1/native/toolchain/stack-linker-session': 'generator-session-linker-image16',
 'own-cold-v1/native/toolchain/stack-module-compiler': 'stack-module-compiler'}
TOOL_PINS = {'generator-session-linker-image16': {'bytes': 450560,
                                      'sha256': '63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'},
 'stack-module-compiler': {'bytes': 729088,
                           'sha256': 'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'}}
PROFILE = 'saved_adleaf60001_main2296_v1'
MANIFEST_NAME = 'saved-adleaf60001-main7fbd-weight2296'
PROCESS_LIMITS = {'address_space_bytes': 1610612736,
 'cpu_seconds_per_process': 900,
 'image_bytes': 16777216,
 'individual_file_bytes': 67108864,
 'minimum_available_bytes': 536870912}
BACKEND_LIMITS = {'blocks': 2560,
 'blocks_per_function': 256,
 'functions': 256,
 'image_bytes': 16777216,
 'instructions': 8192,
 'link_bytes': 33554432,
 'object_bytes': 1048576,
 'objects': 64,
 'parameters': 16,
 'results': 3,
 'source_bytes': 1048576,
 'stack_bytes': 8388608,
 'stack_path_bytes': 8384512,
 'stack_reserve_bytes': 4096}
FIXED_BASE = 'tools/current_runtime/integrated_is_set_to1317_v1'
ARTIFACT_READER = 'tools/ci/typed_saved_adleaf60001_main2296_cold_v1/artifacts42.py'

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())

def signature(s):
    return (s.st_dev, s.st_ino, s.st_size, s.st_mode,
            s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)

def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),
         ('ordinary entire file', str(path)))
    with path.open('rb') as stream:
        need(signature(os.fstat(stream.fileno())) == signature(before),
             ('same pathname and opened file', str(path)))
        raw = stream.read()
        need(signature(os.fstat(stream.fileno())) == signature(before),
             ('same full-read file descriptor', str(path)))
    need(signature(path.lstat()) == signature(before) and len(raw) == before.st_size,
         ('whole stable file', str(path)))
    value = pin(raw)
    if expected is not None:
        need(all(value[key] == expected[key] for key in ('bytes', 'sha256')),
             ('complete frozen length and SHA', str(path)))
        if 'git_blob_sha1' in expected:
            need(value['git_blob_sha1'] == expected['git_blob_sha1'],
                 ('complete frozen Git identity', str(path)))
    return raw, dict(path=str(path), **value, mode=stat.S_IMODE(before.st_mode),
                     physical=list(signature(before)))

def canonical_file(path):
    path = Path(os.path.abspath(path))
    need(path.resolve(strict=True) == path and not path.is_symlink(),
         ('canonical existing input path', str(path)))
    return path

def write_new(path, raw, mode=0o600):
    path = Path(path)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_CLOEXEC | os.O_NOFOLLOW, mode)
    with os.fdopen(fd, 'wb') as stream:
        os.fchmod(stream.fileno(), mode)
        stream.write(raw)
        stream.flush()
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and stat.S_IMODE(before.st_mode) == mode, 'fresh single-link output mode')
    actual, record = read(path)
    need(actual == raw and signature(path.lstat()) == signature(before),
         ('whole exclusive output readback', str(path)))
    return record

def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def dump_new(path, value):
    return write_new(path, json_bytes(value))

def load_pinned(path, expected, name):
    raw, _ = read(path, expected)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module

def verify_source(parser, parent, candidate):
    contract_raw, _ = read(HERE / 'source-contract.json', FIXED[SOURCE_CONTRACT])
    inverse_raw, _ = read(HERE / 'whole-inverse.json', FIXED[SOURCE_INVERSE])
    published_raw, _ = read(HERE.parents[2] / SAVED_INVERSE, FIXED[SAVED_INVERSE])
    contract = json.loads(contract_raw, object_pairs_hook=parser.unique_object)
    inverse = json.loads(inverse_raw, object_pairs_hook=parser.unique_object)
    published = json.loads(published_raw, object_pairs_hook=parser.unique_object)
    need(contract['schema'] == 'heptatorch.typed-saved-adleaf60001-main2296.source-contract.v1'
         and contract['parent'] == PARENT_PIN and contract['candidate'] == CANDIDATE_PIN
         and contract['parent_functions'] == 2275 and contract['functions'] == 2296
         and (contract['changes'],contract['added_functions'],contract['unchanged_functions']) == (4,21,2271)
         and contract['wire'] == 60001 and contract['fixed_main'] == FIXED_MAIN
         and contract['exact_header_rebindings'] == HEADER_REBINDING
         and all(x is None for x in contract['actual'].values()), 'own fixed-main source-only contract')
    need(pin(parent) == PARENT_PIN and pin(candidate) == CANDIDATE_PIN
         and len(parent) <= 8 << 20 and len(candidate) <= 8 << 20, 'whole independently pinned main endpoints')
    old, new = parser.parse_source(parent), parser.parse_source(candidate)
    before, after = old['definitions'], new['definitions']
    old_order, new_order = list(before), list(after)
    declared, added = contract['changed_function_names'], contract['added_function_names']
    need(len(declared) == len(set(declared)) == 4 and set(declared) <= set(before)
         and len(added) == len(set(added)) == 21 and set(added).isdisjoint(before),
         'all declared main replacements and new names')
    changed = [n for n in old_order if before[n] != after.get(n)]
    need(changed == [n for n in old_order if n in set(declared)] == CHANGED
         and new_order == old_order + added, 'exact current-main order and appended Saved namespace')
    need((old['functions'],old['blocks'],old['instructions']) == (2275,24384,98787)
         and (new['functions'],new['blocks'],new['instructions']) == (2296,24620,99869)
         and (contract['blocks'],contract['instructions']) == (24620,99869),
         'new complete original Python parser populations')
    header = parent[:parent.index(b'fn ')]
    need(header == candidate[:candidate.index(b'fn ')]
         and header+b''.join(before[n] for n in old_order) == parent
         and header+b''.join(after[n] for n in new_order) == candidate, 'complete aggregate coverage')
    need(inverse['schema'] == 'heptatorch.typed-saved-adleaf60001-main2296.complete-immediate-parent-inverse.v1'
         and inverse['parent'] == PARENT_PIN and inverse['candidate'] == CANDIDATE_PIN
         and inverse['header'].encode() == header and inverse['original_order'] == old_order
         and inverse['candidate_order'] == new_order
         and [r['name'] for r in inverse['replacements']] == changed
         and [r['name'] for r in inverse['additions']] == added, 'whole ordered source inverse')
    replacements, additions = [], []
    for row in inverse['replacements']:
        name = row['name']
        need(set(row) == {'name','before','after'} and row['before'].encode() == before[name]
             and row['after'].encode() == after[name], ('whole replacement',name))
        replacements.append(dict(name=name,before=pin(before[name]),after=pin(after[name])))
    for row in inverse['additions']:
        name = row['name']
        need(set(row) == {'name','body'} and row['body'].encode() == after[name], ('whole addition',name))
        additions.append(dict(name=name,**pin(after[name])))
    unchanged = [dict(name=n,**pin(before[n])) for n in old_order if n not in changed]
    need(len(unchanged) == 2271 and inverse['unchanged_full_functions'] == unchanged,
         'all2271 unchanged main bodies')
    for name in old_order:
        need(old['signatures'][name] == new['signatures'][name], ('every original typed ABI retained',name))
        old_header, new_header = before[name].split(b'\n',1)[0], after[name].split(b'\n',1)[0]
        if name in HEADER_REBINDING:
            need(name == 'saved_release' and old_header.decode() == HEADER_REBINDING[name]['before']
                 and new_header.decode() == HEADER_REBINDING[name]['after'], 'one exact declaration-name and entry rebind')
        else:
            need(old_header == new_header, ('all2274 other complete declaration lines',name))
        if name not in changed:
            need(before[name] == after[name], ('unchanged whole original main function',name))
    need({n:pin(after[n]) for n in changed+added} == contract['functions_full_identity'],
         'all25 full current implementation identities')
    for row in contract['protected']:
        name=row['name']
        need(name not in changed and before[name] == after[name]
             and row == dict(name=name,**pin(after[name])), ('protected family/GC/optimizer/gradient body',name))
    recovered = header+b''.join(next(r['before'].encode() for r in inverse['replacements'] if r['name']==n)
                                  if n in changed else after[n] for n in old_order)
    regenerated = header+b''.join(next(r['body'].encode() for r in inverse['additions'] if r['name']==n)
                                 if n in added else next(r['after'].encode() for r in inverse['replacements'] if r['name']==n)
                                 if n in changed else before[n] for n in new_order)
    need(recovered == parent and regenerated == candidate, 'complete two-way source inverse')
    need(published['parent'] == PARENT_PIN and published['candidate'] == CANDIDATE_PIN
         and published['fixed_main'] == FIXED_MAIN and published['endpoint'] == 'weight_decay2275'
         and set(published['appended_functions']) == set(added)
         and len(published['saved_compatibility_inverses']) == 5,
         'entire published fixed-main Saved integration')
    for row in published['replacements']:
        need(row['before_text'].encode() == before[row['name']]
             and row['after_text'].encode() == after[row['name']], 'published replacement endpoint')
    for name,row in published['appended_functions'].items():
        need(row['text'].encode() == after[name]
             and {k:row[k] for k in ('bytes','sha256','git_blob_sha1')} == pin(after[name]),
             'published full appended function')
    saved_raw, _ = read(HERE.parents[2] / INDEPENDENT_SAVED, FIXED[INDEPENDENT_SAVED])
    saved = parser.parse_source(saved_raw)['definitions']
    adapted = {r['name']:r for r in published['saved_compatibility_inverses']}
    need(len(adapted)==5 and set(adapted)<=set(added), 'five unique fixed-main delegate adaptations')
    for name in added:
        if name in adapted:
            row=adapted[name]
            need(row['before_text'].encode()==saved[name] and row['after_text'].encode()==after[name]
                 and row['before']==pin(saved[name]) and row['after']==pin(after[name]), 'whole compatibility inverse')
        else:
            need(after[name]==saved[name], 'sixteen exact independent Saved helper bodies')
    retained=[]
    for name,alias in [('command','saved_adleaf60001_previous_command'),
                       ('saved_release','saved_adleaf60001_previous_saved_release')]:
        need(after[alias].replace(('fn '+alias+'(').encode(),('fn '+name+'(').encode(),1)==before[name],
             'entire fixed-main dispatcher/release delegate')
        retained.append(dict(name=name,retained_as=alias,body=pin(after[alias])))
    composer=load_pinned(HERE.parents[2]/COMPOSER,FIXED[COMPOSER],'fixed_main2296_original_composer')
    registry_before=published['registry']['before_text'].encode()
    need(pin(registry_before)==published['registry']['before'], 'whole fixed-main allocation before image')
    generated=composer.compose(parent,saved_raw,registry_before,'weight_decay2275')
    mapping={'aggregate':'aggregate.hepta','kernels':'kernels.hepta','changes':'changes.hepta',
             'inverse':'whole-inverse.json','report':'source-report.json','registry':'registry.json'}
    for key,name in mapping.items():
        current,_=read(HERE.parents[2]/PRODUCT/name,
                       CANDIDATE_PIN if key=='aggregate' else FIXED[PRODUCT+'/'+name])
        need(generated[key]==current, ('whole original composer regenerated exact product',key))
    need(generated['aggregate']==candidate and generated['inverse']==published_raw,
         'actual full original main composer matches admitted source')
    original_report=json.loads(generated['report'],object_pairs_hook=parser.unique_object)
    need(original_report['whole_parent_function_pins']=={n:pin(before[n]) for n in old_order}
         and original_report['preserved_parent_functions']==2271
         and original_report['declared_opcode']==60001
         and original_report['previous_main_220_221_family_gate_byte_identical'] is True,
         'complete parent and original main family gate evidence')
    external_before=sorted({n.decode() for body in before.values() for n in parser.CALL.findall(body)}-set(before))
    external_after=sorted({n.decode() for body in after.values() for n in parser.CALL.findall(body)}-set(after))
    need(external_before==external_after==EXTERNALS, 'all nine inherited external definitions')
    need(contract['source_format']==SAVED_FORMAT and inverse['scope_inverse']==FIXED[SAVED_INVERSE]
         and contract['published_scope_inverse']==FIXED[SAVED_INVERSE], 'own fixed protocol and source binding')
    return new,dict(schema='heptatorch.typed-saved-adleaf60001-main2296.complete-source-policy.v1',
        parent=PARENT_PIN,candidate=CANDIDATE_PIN,source_contract=pin(contract_raw),whole_inverse=pin(inverse_raw),
        published_scope_inverse=pin(published_raw),parent_functions=2275,functions=2296,ordered_functions=new_order,
        changed_functions=changed,added_functions=added,replacements=replacements,additions=additions,
        unchanged_full_functions=unchanged,protected_full_functions=contract['protected'],
        all_original_signatures_preserved=2275,unchanged_original_declaration_lines=2274,exact_header_rebindings=HEADER_REBINDING,
        complete_parent_inverse=True,complete_candidate_forward=True,retained_original_functions=retained,
        complete_previous_command_preserved=True,source_format=SAVED_FORMAT,external_bindings=EXTERNALS,
        parsed_blocks=new['blocks'],parsed_instructions=new['instructions'],
        complete_original_main_composer_reexecuted=True,fixed_main=FIXED_MAIN,
        main_family_selection_unchanged=True,independent_saved_helpers_unchanged=16,
        whole_compatibility_inverses=5,parser_only=True,compiler_or_native_qualification=False)

def assemble_archive(repository, admit):
    """Bind all original carrier parts and reconstruct the exact original xz bytes."""
    encoded_parts, offset = [], 0
    for row in ARCHIVE_PARTS:
        need(row['offset'] == offset, 'original contiguous carrier offsets')
        raw = admit(repository / row['path'], FIXED[row['path']])
        encoded_parts.append(raw)
        offset += len(raw)
    encoded = b''.join(encoded_parts)
    need(pin(encoded) == ENCODED_PIN, 'whole original encoded archive')
    raw = base64.b64decode(encoded, validate=True)
    need(pin(raw) == ARCHIVE_PIN, 'whole original compressed archive')
    return raw


def recover_tools(archive_raw, output):
    """Read the complete fixed archive and materialize only two exact original tools."""
    need(pin(archive_raw) == ARCHIVE_PIN, 'whole original archive before any decompression')
    manifest_raw, _ = read(HERE / 'original-cold-member-manifest.json', MANIFEST_PIN)
    manifest = json.loads(manifest_raw)
    expected_members = manifest['members']
    need(manifest['files'] == ARCHIVE_MEMBERS
         and manifest['bytes'] == ARCHIVE_TOTAL_PAYLOAD_BYTES
         and len(expected_members) == ARCHIVE_MEMBERS
         and {k: manifest['archive'][k] for k in ARCHIVE_PIN} == ARCHIVE_PIN,
         'independently fixed complete original member manifest')
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=ARCHIVE_DECODER_MEMORY)
    tar_raw = decoder.decompress(archive_raw, max_length=ARCHIVE_DECOMPRESSED_LIMIT + 1)
    need(len(tar_raw) <= ARCHIVE_DECOMPRESSED_LIMIT and decoder.eof
         and not decoder.unused_data, 'hard total decompression cap before tar header parsing and one full xz stream')
    rows, names, selected, selected_rows, total = [], set(), {}, {}, 0
    with tarfile.open(fileobj=io.BytesIO(tar_raw), mode='r:') as archive:
        for member in archive:
            path = PurePosixPath(member.name)
            need(member.isfile() and not member.issym() and not member.islnk()
                 and not path.is_absolute() and '..' not in path.parts
                 and str(path) == member.name and member.name not in names
                 and member.name in expected_members and len(rows) < ARCHIVE_MEMBERS,
                 ('one fixed ordinary archive member', member.name))
            expected = expected_members[member.name]
            need(member.size == expected['bytes'] and member.mode == expected['mode']
                 and 0 <= member.size <= ARCHIVE_TOTAL_PAYLOAD_BYTES - total,
                 ('complete fixed size and mode before member read', member.name))
            names.add(member.name)
            selected_name = TOOL_MEMBERS.get(member.name)
            chunks = [] if selected_name is not None else None
            h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(member.size).encode()+b'\0')
            count=0
            stream=archive.extractfile(member)
            need(stream is not None, 'ordinary complete member stream')
            with stream:
                while True:
                    chunk=stream.read(1 << 20)
                    if not chunk:break
                    count+=len(chunk)
                    need(count<=member.size, 'fixed member byte boundary')
                    h.update(chunk);g.update(chunk)
                    if chunks is not None:chunks.append(chunk)
            row=dict(name=member.name,bytes=count,sha256=h.hexdigest(),
                     git_blob_sha1=g.hexdigest(),mode=member.mode)
            need(count==member.size and all(row[k]==expected[k]
                 for k in ('bytes','sha256','git_blob_sha1','mode')),
                 ('entire original member through EOF',member.name))
            rows.append(row);total+=count
            if selected_name is not None:
                need(selected_name not in selected, 'one exact selected tool path')
                selected[selected_name]=b''.join(chunks)
                need(all(pin(selected[selected_name])[k]==TOOL_PINS[selected_name][k]
                         for k in ('bytes','sha256')), 'complete selected compiler/linker')
                selected_rows[selected_name]=row
        tail=tar_raw[archive.offset:]
        need(not tail.strip(b'\0'), 'all original tar suffix padding is zero')
    need(names==set(expected_members) and len(rows)==ARCHIVE_MEMBERS
         and total==ARCHIVE_TOTAL_PAYLOAD_BYTES and set(selected)==set(TOOL_PINS),
         'entire original213-member inventory and both selected tools')
    tools_directory=output/'tools';tools_directory.mkdir(exist_ok=False)
    tool_records={}
    for name,raw in selected.items():
        tool_records[name]=write_new(tools_directory/name,raw,0o500)
    manifest_record=write_new(output/'original-archive-member-manifest.json',manifest_raw)
    census_record=dump_new(output/'archive-census.json',dict(archive=ARCHIVE_PIN,
        decompressed_bytes=len(tar_raw),member_count=len(rows),payload_bytes=total,members=rows))
    proof=dict(schema='heptatorch.main2296.pinned-tool-discovery.v1',
        archive=ARCHIVE_PIN,original_carrier_parts=ARCHIVE_PARTS,
        complete_members=len(rows),complete_payload_bytes=total,
        decompressed_bytes=len(tar_raw),decompression_limit=ARCHIVE_DECOMPRESSED_LIMIT,
        decoder_memory_limit=ARCHIVE_DECODER_MEMORY,
        matched_tool_members=selected_rows,selected_tool_records=tool_records,
        external_fixed_member_manifest=True,archive_manifest_output=manifest_record,
        historical_member_physical_metadata_is_not_current_output_metadata=True,
        member_census=census_record,every_member_completely_read=True,
        written_executables=sorted(tool_records),historical_heptatorch_extracted=False,
        historical_heptatorch_executed=False,toolchain_bootstrapped=False)
    proof_record=dump_new(output/'toolchain-discovery.json',proof)
    return tool_records,proof,proof_record


def bind_process(directory, result, command, timeout):
    raw, receipt = read(directory / 'runner.json')
    recorded = json.loads(raw)
    need(recorded == result and recorded['argv'] == [str(x) for x in command]
         and recorded['timeout_seconds'] == timeout, 'complete actual original process receipt')
    streams = {}
    for stream in ('stdout', 'stderr'):
        data, observed = read(directory / ('runner.' + stream))
        need(len(data) == recorded[stream + '_bytes']
             and hashlib.sha256(data).hexdigest() == recorded[stream + '_sha256'],
             ('whole original supervised stream', stream))
        streams[stream] = observed
    need(recorded['started'] is True and recorded['exit_code'] == 0
         and recorded['stdout_EOF'] is True and recorded['stderr_EOF'] is True
         and not recorded.get('timed_out') and not recorded.get('execution_error')
         and not recorded['forced_cleanup'] and not recorded['cleanup_errors']
         and not recorded['running_descendants_after_cleanup'], 'complete clean supervised stage')
    return dict(receipt=receipt, streams=streams, original=result)

def validate_new_build(repository, output, source_raw, summary, tools, artifacts):
    native = output / 'native'
    raw, report_record = read(native / 'build.json')
    report = json.loads(raw)
    need(report['schema'] == 'heptatorch.complete-runtime-build.v1'
         and report['status'] == 'PASS_NATIVE_BUILD_ONLY'
         and report['source_sha256'] == pin(source_raw)['sha256']
         and report['functions'] == report['complete_core_bodies_matched'] == 2296
         and report['blocks'] == summary['blocks'] and report['instructions'] == summary['instructions']
         and report['units_planned'] == len(report['units']) == 42
         and len(report['processes']) == 43 and report['profile'] == MANIFEST_NAME,
         'own complete new source, 42 units and 43 actual compiler/linker processes')
    need(report['limits'] == BACKEND_LIMITS and report['objects_reused'] is False
         and report['all_inputs_unchanged'] is True
         and report['historical_runtime_executed'] is False
         and report['result_executable_executed'] is False and report['torch_executed'] is False
         and report['runtime_qualified'] is False and report['full_pytorch_rewrite_complete'] is False,
         'unchanged original backend limits and build-only execution scope')
    need(report['compiler_sha256'] == TOOL_PINS['stack-module-compiler']['sha256']
         and report['linker_sha256'] == TOOL_PINS['generator-session-linker-image16']['sha256']
         and report['stack_inspector_sha256'] == FIXED['tools/stack_budget/inspect_stack.py']['sha256'],
         'fixed whole compiler, linker and machine-frame inspector')
    image16 = load_pinned(repository / 'tools/current_runtime/linker_image16_v1/portable.py',
        FIXED['tools/current_runtime/linker_image16_v1/portable.py'], 'main2296_complete_image16_builder_inverse')
    _, image16_proof, lock_raw = image16.derive()
    need(report['linker_image16_derivation'] == image16_proof
         and pin(lock_raw) == FIXED['tools/current_runtime/linker_image16_v1/native-lock.json'],
         'complete fixed main image16 wrapper inverse and original lock')
    stack = report['stack']
    need(stack['reserved_helper_and_startup_bytes'] == 4096
         and stack['required_stack_bytes'] == stack['maximum_path_bytes'] + 4096
         and stack['maximum_path_bytes'] <= BACKEND_LIMITS['stack_path_bytes']
         and stack['required_stack_bytes'] <= BACKEND_LIMITS['stack_bytes'], 'complete actual stack budget')
    for name, expected in tools.items():
        _, current = read(output / 'tools' / name)
        need(current == expected and current['mode'] == 0o500 and current['physical'][-1] == 1,
             ('entire independently staged tool unchanged', name))
    runtime, _ = read(native / 'runtime.hepta')
    need(runtime == source_raw, 'entire newly compiled source is the admitted candidate')
    manifest_raw, manifest_record = read(native / 'manifest.json')
    partition_manifest, _ = read(output / 'partition/manifest.json')
    need(manifest_raw == partition_manifest
         and pin(manifest_raw)['sha256'] == report['manifest_sha256'], 'whole partition manifest')
    manifest = json.loads(manifest_raw)
    unit_names = ['rng03'] + [PROFILE + '_' + format(i, '02d') for i in range(40)] + ['owners']
    need(manifest['schema'] == 'heptatorch.complete-runtime-source.v1' and manifest['name'] == MANIFEST_NAME
         and manifest['runtime'] == dict(path='runtime.hepta', sha256=pin(source_raw)['sha256'],
                                        functions=2296, blocks=summary['blocks'],
                                        instructions=summary['instructions'])
         and [row['name'] for row in manifest['units']] == unit_names
         and [row['path'] for row in manifest['units']] == ['units/' + n + '.hepta' for n in unit_names]
         and [row['name'] for row in report['units']] == unit_names,
         'entire exact source summary, unit population, order and paths')
    need('expected_native_sha256' not in manifest
         and all('expected_object_sha256' not in row for row in manifest['units']),
         'new cold artifacts are not checked against guessed or historical output digests')
    expected_inputs = {
        str(repository / 'tools/current_runtime/linker_input32_v1/portable.py'),
        str(repository / 'tools/current_runtime/linker_image16_v1/portable.py'),
        str(repository / 'tools/current_runtime/linker_image16_v1/native-lock.json'),
        str(output / 'partition/manifest.json'), str(output / 'partition/runtime.hepta'),
        str(repository / 'tools/stack_budget/inspect_stack.py'),
        *(str(output / 'partition/units' / (name + '.hepta')) for name in unit_names),
        *(str(output / 'tools' / name) for name in TOOL_PINS),
    }
    need(set(report['inputs']) == expected_inputs and len(expected_inputs) == 50,
         'independently specified complete 50-input build population')
    observed_inputs = {}
    for path in sorted(expected_inputs):
        body, observed = read(Path(path))
        need(dict(bytes=len(body), sha256=hashlib.sha256(body).hexdigest()) == report['inputs'][path],
             ('entire original build input still exact', path))
        observed_inputs[path] = observed
    # This complete-inverse 42-unit adaptation binds all raw objects, tool copies,
    # request bytes, executable and both tool streams without executing ELF.
    binding = artifacts.bind(native, 2296, PROFILE, repository)
    need(binding['functions'] == 2296 and binding['units'] == 42
         and len(binding['artifacts']) == 132
         and binding['source_sha256'] == pin(source_raw)['sha256'], 'all complete actual132 artifacts')
    executable, executable_record = read(native / 'heptatorch')
    actual_elf = dict(bytes=len(executable), sha256=hashlib.sha256(executable).hexdigest())
    need(0 < len(executable) <= PROCESS_LIMITS['image_bytes'] and executable.startswith(b'\x7fELF')
         and executable_record['mode'] == 0o500 and executable_record['physical'][-1] == 1
         and actual_elf == binding['artifacts']['heptatorch']
         and actual_elf == dict(bytes=report['native_bytes'], sha256=report['native_sha256']),
         'actual new ELF whole bytes, size bound and fresh ordinary executable')
    need(binding['native_sha256'] == actual_elf['sha256'], 'same newly observed ELF identity')
    for declared, compiled in zip(manifest['units'], report['units']):
        name = declared['name']
        partition_raw, _ = read(output / 'partition' / declared['path'])
        native_raw, _ = read(native / (name + '.hepta'))
        need(partition_raw == native_raw
             and pin(partition_raw)['sha256'] == declared['sha256'] == compiled['source_sha256']
             and dict(bytes=len(native_raw), sha256=pin(native_raw)['sha256'])
                 == binding['artifacts'][name + '.hepta'],
             ('entire declared partition body equals actual compiled body', name))
    for path, before in observed_inputs.items():
        _, after = read(Path(path))
        need(after == before, ('complete build input identity stable through verification', path))
    need(artifacts.bind(native, 2296, PROFILE, repository) == binding,
         'all132 complete artifact bytes and receipts unchanged during full verification')
    return dict(build_report=report_record, manifest=manifest_record,
        source=pin(source_raw), native=executable_record, objects=42, tool_processes=43,
        all132_artifacts=binding, complete_build_input_records=observed_inputs,
        backend_limits=report['limits'], stack=stack,
        unknown_native_digest_discovered_from_complete_actual_bytes=True,
        candidate_executed=False, qualification_transferred=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--source-sha256', required=True)
    parser.add_argument('--source-bytes', type=int, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--repository', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and sys.version_info[:2] == (3, 12),
         'isolated CPython3.12 with assertions and no site or bytecode')
    need(re.fullmatch(r'[0-9a-f]{64}', args.source_sha256) is not None
         and args.source_bytes > 0, 'explicit whole candidate length and SHA are required')
    repository = Path(os.path.abspath(args.repository))
    need(repository.is_dir() and repository.resolve(strict=True) == repository
         and repository == HERE.parents[2], 'canonical complete repository containing this exact helper')
    source_path = canonical_file(args.source)
    output = Path(os.path.abspath(args.output))
    need(not output.exists() and not output.is_symlink()
         and output.parent.resolve(strict=True) == output.parent
         and not output.is_relative_to(repository)
         and not source_path.is_relative_to(output), 'fresh independent canonical output parent')
    output.mkdir(exist_ok=False)
    report = dict(schema='heptatorch.typed-saved-adleaf60001-main2296.pinned-toolchain-cold.v1',
        status='RUNNING', phase='limits', repository=str(repository),
        requested_source=str(source_path), requested_source_sha256=args.source_sha256,
        requested_source_bytes=args.source_bytes, output=str(output),
        argv=list(sys.argv), orig_argv=list(sys.orig_argv), python=sys.version,
        interpreter=str(Path(sys.executable).resolve()), limits=PROCESS_LIMITS,
        stages=[], pinned_toolchain_discovery=True, toolchain_bootstrapped=False,
        historical_runtime_executed=False, result_executable_executed=False,
        Tensor_executed=False, Torch_executed=False, runtime_qualified=False,
        historical_numeric_qualification_transferred=False, automatic_retry=False)
    inputs, records, generated = {}, {}, {}

    def admit(path, expected=None):
        path = canonical_file(path)
        raw, current = read(path, expected)
        name = str(path)
        need(name not in inputs or (inputs[name] == raw and records[name] == current),
             ('same full input identity on every use', name))
        inputs[name], records[name] = raw, current
        return raw

    def recheck():
        for name, before in records.items():
            raw, after = read(Path(name))
            need(raw == inputs[name] and after == before, ('whole bound input unchanged', name))
        for name, before in generated.items():
            _, after = read(Path(name))
            need(after == before, ('whole new tool/source/evidence unchanged', name))

    try:
        resource.setrlimit(resource.RLIMIT_AS, (PROCESS_LIMITS['address_space_bytes'],) * 2)
        resource.setrlimit(resource.RLIMIT_CPU, (PROCESS_LIMITS['cpu_seconds_per_process'],) * 2)
        resource.setrlimit(resource.RLIMIT_FSIZE, (PROCESS_LIMITS['individual_file_bytes'],) * 2)
        fs = os.statvfs(output)
        report['initial_available_bytes'] = fs.f_bavail * fs.f_frsize
        need(report['initial_available_bytes'] >= PROCESS_LIMITS['minimum_available_bytes'],
             'original minimum512MiB available before any archive/tool staging')
        dump_new(output / 'invocation.json', {key: report[key] for key in
            ('argv', 'orig_argv', 'python', 'interpreter', 'repository', 'requested_source',
             'requested_source_sha256', 'requested_source_bytes', 'limits', 'initial_available_bytes')})
        report['phase'] = 'complete-source-policy'
        for relative, expected in FIXED.items():
            admit(repository / relative, expected)
        admit(Path(__file__).resolve())
        parent = admit(repository / PARENT, PARENT_PIN)
        candidate = admit(source_path, dict(bytes=args.source_bytes, sha256=args.source_sha256))
        archive_raw = assemble_archive(repository, admit)
        original_parser = load_pinned(repository / FIXED_BASE / 'build_portable.py',
            FIXED[FIXED_BASE + '/build_portable.py'], 'saved_adleaf60001_main2296_v1_exact_original_source_parser')
        parsed, policy = verify_source(original_parser, parent, candidate)
        support = original_parser.parse_source(inputs[str(repository / FIXED_BASE / 'rng03.hepta')], unit=True)
        need(sorted(support['exports']) == EXTERNALS
             and all(name in support['definitions'] for name in EXTERNALS),
             'the nine exact external definitions come from the unchanged full RNG support')
        policy['external_definition_pins'] = {
            name: pin(support['definitions'][name]) for name in EXTERNALS}
        source_policy = dump_new(output / 'source-policy.json', policy)
        generated[source_policy['path']] = source_policy
        source_copy = write_new(output / 'source.hepta', candidate)
        generated[source_copy['path']] = source_copy
        report.update(source_policy=source_policy, candidate_source=source_copy, original_parent=pin(parent),
                      changed_functions=policy['changed_functions'], added_functions=policy['added_functions'],
                      unchanged_functions=2271, external_bindings=EXTERNALS)
        report['phase'] = 'fixed-archive-tool-discovery'
        tools, archive_proof, archive_proof_record = recover_tools(archive_raw, output)
        for row in [*tools.values(), archive_proof['archive_manifest_output'],
                    archive_proof['member_census'], archive_proof_record]:
            generated[row['path']] = row
        report['toolchain_discovery'] = archive_proof_record
        report['tool_copies'] = tools
        recheck()
        process = load_pinned(repository / 'tests/current_runtime_process.py',
            FIXED['tests/current_runtime_process.py'], 'saved_adleaf60001_main2296_v1_original_process_supervisor')
        artifacts = load_pinned(repository / ARTIFACT_READER, FIXED[ARTIFACT_READER],
                                'saved_adleaf60001_main2296_v1_complete_original132_reader')

        def run(label, script, arguments, timeout):
            destination = output / 'processes' / label
            destination.mkdir(parents=True, exist_ok=False)
            command = [sys.executable, '-I', '-S', '-B', str(script), *map(str, arguments)]
            stage = dict(label=label, command=command, timeout_seconds=timeout,
                         original_receipt_path=str(destination / 'runner.json'))
            report['stages'].append(stage)
            try:
                result = process.execute(command, destination, timeout, cwd=repository)
            except BaseException as error:
                stage['call_error'] = dict(type=type(error).__name__, message=str(error),
                                          traceback=traceback.format_exc())
                receipt_path = destination / 'runner.json'
                if receipt_path.is_file() and not receipt_path.is_symlink():
                    raw, receipt_pin = read(receipt_path)
                    stage['original_partial_receipt'] = dict(pin=receipt_pin, text=raw.decode('utf-8'))
                raise
            stage['actual'] = bind_process(destination, result, command, timeout)
            recheck()

        report['phase'] = 'partition'
        run('partition', repository / FIXED_BASE / 'partition_portable.py', [
            '--runtime', output / 'source.hepta', '--rng', repository / FIXED_BASE / 'rng03.hepta',
            '--owners', repository / FIXED_BASE / 'owners.hepta',
            '--name', MANIFEST_NAME, '--prefix', PROFILE, '--output', output / 'partition'], 60)
        manifest_raw, _ = read(output / 'partition/manifest.json')
        manifest = json.loads(manifest_raw)
        prediction_raw = admit(repository / PARTITION_PREDICTION, FIXED[PARTITION_PREDICTION])
        prediction = json.loads(prediction_raw, object_pairs_hook=original_parser.unique_object)
        need(prediction['schema'] == 'heptatorch.typed-saved-adleaf60001-main2296.frozen-source-partition.v1'
             and prediction['source'] == CANDIDATE_PIN and manifest == prediction['manifest']
             and len(prediction['units']) == 42,
             'actual original Python partition equals every frozen newly derived2296 source unit')
        need(manifest['runtime'] == dict(path='runtime.hepta', sha256=args.source_sha256,
            functions=2296, blocks=parsed['blocks'], instructions=parsed['instructions'])
            and len(manifest['units']) == 42 and manifest['name'] == MANIFEST_NAME,
            'actual original partition must remain the frozen39-unit domain before compiling')
        precompile_units = ['rng03'] + [PROFILE + '_' + format(i, '02d') for i in range(40)] + ['owners']
        need(set(manifest) == {'schema', 'name', 'runtime', 'units'}
             and manifest['schema'] == 'heptatorch.complete-runtime-source.v1'
             and [unit['name'] for unit in manifest['units']] == precompile_units
             and [unit['path'] for unit in manifest['units']]
                 == ['units/' + name + '.hepta' for name in precompile_units]
             and all(set(unit) == {'name', 'path', 'sha256'} for unit in manifest['units']),
             'exact full42 generated paths; no old output pins or reused objects admitted')
        partition_report_raw = admit(output / 'partition/partition.json')
        partition_report = json.loads(partition_report_raw)
        partition_expected = {
            str(repository / FIXED_BASE / 'partition_portable.py'):
                FIXED[FIXED_BASE + '/partition_portable.py']['sha256'],
            str(repository / FIXED_BASE / 'build_portable.py'):
                FIXED[FIXED_BASE + '/build_portable.py']['sha256'],
            str(output / 'source.hepta'): args.source_sha256,
            str(repository / FIXED_BASE / 'rng03.hepta'):
                FIXED[FIXED_BASE + '/rng03.hepta']['sha256'],
            str(repository / FIXED_BASE / 'owners.hepta'):
                FIXED[FIXED_BASE + '/owners.hepta']['sha256'],
        }
        need(partition_report['schema'] == 'heptatorch.complete-runtime-partition.v1'
             and partition_report['status'] == 'SOURCE_CHECKED_NATIVE_NOT_RUN'
             and partition_report['compiler_executed'] is False
             and partition_report['runtime_executed'] is False
             and partition_report['original_unit_pins_reproduced'] is False
             and partition_report['inputs'] == partition_expected
             and partition_report['source_sha256'] == args.source_sha256
             and partition_report['functions'] == partition_report['complete_core_bodies_matched'] == 2296
             and partition_report['blocks'] == parsed['blocks']
             and partition_report['instructions'] == parsed['instructions']
             and partition_report['units_planned'] == 42
             and partition_report['manifest_sha256'] == pin(manifest_raw)['sha256'],
             'whole original partition report and its independent exact five-input union')
        need(admit(output / 'partition/manifest.json') == manifest_raw
             and admit(output / 'partition/runtime.hepta') == candidate,
             'whole partition manifest and runtime bound before compilation')
        declared_partition_sources = []
        for unit, expected in zip(manifest['units'], prediction['units']):
            raw = admit(output / 'partition' / unit['path'])
            need(unit['name'] == expected['name'] and pin(raw)['sha256'] == unit['sha256']
                 and pin(raw) == {key: expected[key] for key in ('bytes', 'sha256', 'git_blob_sha1')},
                 'every complete original-parser-generated unit matches the frozen new partition')
            declared_partition_sources.append(str(output / 'partition' / unit['path']))
        need(len(set(declared_partition_sources)) == 42,
             'all42 generated partition sources have distinct complete before records')
        report['partition_report'] = records[str(output / 'partition/partition.json')]
        report['partition_precompile_inventory'] = {
            name: records[name] for name in [str(output / 'partition/manifest.json'),
                str(output / 'partition/partition.json'), str(output / 'partition/runtime.hepta'),
                *declared_partition_sources]}
        recheck()
        report['phase'] = 'cold-compile-and-link'
        run('cold', repository / 'tools/current_runtime/linker_image16_v1/portable.py', [
            '--manifest', output / 'partition/manifest.json', '--source-root', output / 'partition',
            '--compiler', output / 'tools/stack-module-compiler',
            '--linker', output / 'tools/generator-session-linker-image16',
            '--output', output / 'native'], 1800)
        report['phase'] = 'full-original132-readback'
        build_binding = validate_new_build(repository, output, candidate, parsed, tools, artifacts)
        recheck()
        report.update(status='PASS_PINNED_TOOLCHAIN_COLD_DISCOVERY_ONLY', phase='complete',
            source_sha256=args.source_sha256, source_bytes=args.source_bytes,
            functions=2296, blocks=parsed['blocks'], instructions=parsed['instructions'],
            units=42, compile_link_processes=43, supervised_python_stages=2,
            actual_native=build_binding['native'], full_native_binding=build_binding,
            bound_input_inventory=records, generated_input_inventory=generated,
            all_complete_inputs_rechecked=True, all_original132_artifacts_bound=True,
            future_native_gates_require_new_exact_ELF_binding=True)
        dump_new(output / 'report.json', report)
        print(json.dumps(dict(status=report['status'], source_sha256=args.source_sha256,
            source_bytes=args.source_bytes, native_sha256=build_binding['native']['sha256'],
            native_bytes=build_binding['native']['bytes'], units=42, tool_processes=43,
            result_executable_executed=False, toolchain_bootstrapped=False), sort_keys=True))
        return 0
    except BaseException as error:
        report.update(status='FAIL_PINNED_TOOLCHAIN_COLD_DISCOVERY', error_type=type(error).__name__,
                      error=str(error), traceback=traceback.format_exc(),
                      bound_input_inventory=records, generated_input_inventory=generated,
                      all_partial_outputs_preserved=True, output_removed=False)
        dump_new(output / 'failure.json', report)
        print(json.dumps(dict(status=report['status'], phase=report['phase'],
                              error_type=type(error).__name__, error=str(error)),
                         sort_keys=True), file=sys.stderr)
        raise

if __name__ == '__main__':
    raise SystemExit(main())

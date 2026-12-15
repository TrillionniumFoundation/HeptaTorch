# Ninth owned-SGD native subtree exclusion

Exactly four ordered path-filter entries are added across three legacy workflows: two in native-extensions.yml, one in combined2044-native.yml and one in transpose2026-native.yml. Each adds !tests/successor2044_owned_sgd_v1/** immediately after the existing owned-SGD reference exclusion.

The original complete checker passed whole forward/reverse source reconstruction, full YAML comparison, unchanged complete job bodies and all 45 fixed source paths. ROOT previously executed that unchanged checker and reproduced its complete 78,014-byte result. ROOT now also binds all three original workflow bodies to current 209 and verifies that the new environment successor has the same complete 45 source paths and 54 dependency paths. No old workflow is a declared dependency of the native 99-input gate.

This changes no job, budget or Version condition. Workflow-file edits still match their original self paths and may run those legacy jobs on this publication. The exclusion only changes selection for the precisely named new native subtree.

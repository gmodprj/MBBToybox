# Prophesy of Pendor 3.9.5 submods: how they are built and whether they can be combined

Research date: 2026-11-20. Method notes: nexusmods.com and pop3.fandom.com block plain WebFetch (403/402). Nexus mod descriptions came from Nexus's public GraphQL API (`https://api.nexusmods.com/v2/graphql`, `legacyModsByDomain`). The cited Nexus page URLs are the canonical pages for the same text. Fandom wiki text came from the MediaWiki API (`https://pop3.fandom.com/api.php?action=parse&page=...&prop=wikitext`). I could not read the Nexus Posts and Bugs tabs, so community bug reports are mostly missing. Some local checks of the installed Workshop copy are labeled "local".

## 1. Is the PoP 3.9.x Module System (Python source) public? Dev policy, leaks or decompiles

### Takeaway
No. The PoP Module System source is not public, and the community says outright that the devs will not release it. Every 3.9.5 submod is therefore built by editing the compiled `.txt` module files directly, either by hand with ID formulas or with Morgh's Editor, TweakMB, or custom patchers. Known decompilers do not produce a source tree that compiles.

### Cited Findings
- The wiki Tweaking guide says the guide exists "because unfortunately, Pendor devs won't provide us with source files of module system and known decompilers don't decompile the module into compilable form so we have to make do with .txt files. You can still use decompiled pendor files for reference though." — [pop3 wiki: Tweaking guide](https://pop3.fandom.com/wiki/Tweaking_guide)
- TrueLoot and CutEveryone (Nov 2026) says: "The source code of Prophesy of Pendor is not public, so TrueLoot and CutEveryone is applied directly to the compiled module files by a custom patcher. Only two scripts and two menus of Prophesy of Pendor are touched; everything else is added on top." — [Nexus 6861](https://www.nexusmods.com/mbwarband/mods/6861)
- PoP 3.9.5's own changelog header reads "Prophesy of Pendor Copyright 2009-2020 James Landes (Saxondragon) all rights reserved". Local file: `workshop/content/48700/875202420/_README_POP/PoP 3.9.5 Changelog.txt` (Workshop item [875202420](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420)).
- The Nexus page for PoP (mod 3710) says the team gives no technical support on Nexus, only in its community forum. — [Nexus 3710](https://www.nexusmods.com/mbwarband/mods/3710)
- The wiki points to Module System *header* files (no source code) shared by Dalion for decoding opcodes in the txt files. — [Tweaking guide](https://pop3.fandom.com/wiki/Tweaking_guide)
- A GitHub search for "prophesy of pendor" (2026-11) found no Module System source or decompiled-source repo. Results were Pendor-Enhanced, Immersive-Pendor-Beta (docs only), translation packs, a macOS tweak manager, character planners, and a Chinese stat-point restore patch that edits `scripts.txt` "by the target mod's script numbering". — [GitHub search](https://github.com/search?q=prophesy+of+pendor&type=repositories); [silvercavalier repo](https://github.com/silvercavalier/mount-blade-prophesy-of-pendor--mod-)
- PoP Helper for macOS (2026) describes the ecosystem this way: "PoP tweaks are plain-text edits to the mod's module files (menus.txt, scripts.txt, simple_triggers.txt, troops.txt, …)". It is a successor to the Windows-only "PoP Helper" by Rumata, and it applies and reverts tweaks by patching the txt files. — [DenisPavlik/pop-helper-mac](https://github.com/DenisPavlik/pop-helper-mac)

### Inferences
- Any merge of PoP submods means merging compiled txt files: re-indexing scripts, menus, dialog states, troops, items and strings, and fixing every operand that refers to them. No submod author can rebuild from source.
- Policy on submods: I found no formal dev-team permission statement. In practice the community has openly redistributed edited PoP txt files on Nexus and GitHub for years, with credit to the PoP team. Immersive Pendor states "Those parts belong to their own authors, and their own permissions apply" ([GitHub README](https://github.com/aroktherevenger/Immersive-Pendor-Beta)).

### Gaps
- I found no official statement from Saxondragon or K0nr@d on submod permissions. The TaleWorlds PoP subforum and ModDB were not reachable or searchable in the time available.
- I found no confirmation that a leaked PoP 3.9 Module System exists or doesn't. The wiki only mentions "decompiled pendor files" usable "for reference".

## 2. PoP version: 3.9.5 vs 3.9.5.1 vs 3.9.5.6; what Workshop 875202420 ships

### Takeaway
"3.9.5", "3.9.5.1" and "v3.9.5.6.zip" all refer to the same final March 2020 release. Steam Workshop 875202420 (last updated 12 Mar 2020) ships that build. It is labeled "v3.9.5", and its `module.ini` has `module_version = 3950`.

### Cited Findings
- Wiki Tweaks page, Important Notes: "All of the following tweaks were made for or updated to v3.9.5.1 (same version as the v3.9.5.6.zip downloaded from ModDB)." — [pop3 wiki: Tweaks](https://pop3.fandom.com/wiki/Tweaks)
- Al-Aziz install note: "make sure that you have v3.9.5.1 installed (latest full release from 2020.03.13, automatically updated for Steam Workshop users)". — [Nexus 6315](https://www.nexusmods.com/mbwarband/mods/6315)
- Workshop page: titled v3.9.5, posted 1 Mar 2017, updated 12 Mar 2020, 1.555 GB. It warns "OLD VERSION SAVES DO NOT WORK WITH V3.9.5" and that Workshop updates overwrite mod files. — [Steam Workshop 875202420](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420)
- Nexus 3710 lists version "v3.9.5", last updated 2020-03-13. — [Nexus 3710](https://www.nexusmods.com/mbwarband/mods/3710)
- Local: the Workshop `module.ini` has `compatible_with_warband = 1.174`, `module_version = 3950`, and `compatible_savegame_module_version = 3900`. The 3.9.5 changelog says "3.9.5 is a full version, it is NOT compatible with 3.9.4 savegames and includes all previous hotfixes from 3.9.4."
- Local: the vanilla Workshop `conversation.txt` header count is 4152, and the file has 4154 lines (2 header lines + 4152 entries, consistent).

### Inferences
- Submods that say "3.9.5" (Immersive, Enhanced, Rearmed, Restored, TrueLoot) and those that say "3.9.5.1" (Al-Aziz, wiki tweaks) target the same base files. So the current Workshop copy is a valid clean base for all of them.

### Gaps
- I could not see the Workshop change notes (15 entries) to confirm the exact internal patch numbering.

## 3. Wiki "Tweaks" pages (Template:Tweaks_1..21)

### Takeaway
The Tweaks page is a community catalog of 292 hand-applied edits to the compiled txt files, targeting 3.9.5.1. It is split into 21 category templates (1 = Spawns and Parties … 21 = Miscellaneous). Each tweak gives exact numeric code blocks to find, replace or insert, plus counter updates, and refers to objects through ID-offset formulas. Most 3.9.5 submods are compilations of these tweaks and cite them by number (for example "Tweak 17i").

### Cited Findings
- The page transcludes `{{Tweaks_1}}`…`{{Tweaks_21}}` and says "Current number of tweaks: 292 (check TweakMB for more!)". — [Tweaks](https://pop3.fandom.com/wiki/Tweaks)
- Template:Tweaks_1 is "1. Spawns and Parties (23)", with entries 1a–1x, such as "1 i) To add automatic notification messages about the location of unique spawns…". Each entry has credits and step-by-step code. — [Template:Tweaks_1](https://pop3.fandom.com/wiki/Template:Tweaks_1)
- Rules for applying them: Notepad++ is mandatory, back up regularly, a tweaked save may not be compatible with the original mod, and watch for search-bar truncation and stray newlines. Tweaks that work with other mods are marked green or blue. — [Tweaks](https://pop3.fandom.com/wiki/Tweaks)
- ID formulas, from the Tweaking guide: global variable = 144115188075855871 + line number in variables.txt; script = 936748722493063168 + (line−3)/2; menu = 864691128455135232 + (line−3)/2; item = 288230376151711744 + index; troop = 360287970189639680 + index; string = 216172782113783808 + (line−3); quick string = 1585267068834414592 + (line−2); local variables start at 1224979098644774912; reg0 = 72057594037927936. Opcode modifiers: neg = 2147483648, this_or_next = 1073741824. — [Tweaking guide](https://pop3.fandom.com/wiki/Tweaking_guide)
- Conversation operands: "When updating a conversation tweak to a newer mod version, the offset of the last troop in troops.txt has to be applied to these operands as well, except for 4095 and 69631". Every script block starts with a count of the operations inside it, and `simple_triggers.txt` starts with a total trigger count. — [Tweaking guide](https://pop3.fandom.com/wiki/Tweaking_guide)
- Mapping from Python modules to txt files: `item_kinds1.txt`←module_items, `menus.txt`←module_game_menus, `conversation.txt` and `dialog_states.txt`←module_dialogs. — [Tweaking guide](https://pop3.fandom.com/wiki/Tweaking_guide)
- Editing tools listed: TweakMB (Alex Toews; partly works on 3.9.5.1), Morgh's Editor, Barracks Editor, OpenBRF, a savegame editor/converter, and WarBender. — [Template:Editing_Tools](https://pop3.fandom.com/wiki/Template:Editing_Tools)
- The "Tweak Compilations" section lists dani26795's compilation (Dropbox), Rebel's compilation (Dropbox), Pendor Enhanced (6594), Falkrun's Pendor ReVision (6596), and Snarvix's Unofficial Patch (6693). It describes them as "unofficial patches for Prophesy of Pendor v3.9.5.1 compiled together for an easy copy-paste application" and says they "are mutually exclusive!" — [Tweaks](https://pop3.fandom.com/wiki/Tweaks)
- Known issues in dani26795's compilation, with wiki fixes: an opcode error in simple_trigger #135 (re-apply tweak 13l point 8), book progress over 100% (tweak 18p values), and getting locked in the fief-improvement build menu (re-apply tweak 13w). — [Tweaks](https://pop3.fandom.com/wiki/Tweaks)

### Inferences
- Because each compilation is the same base plus a different subset of numbered tweaks, the wiki tweak number is the natural merge key. If two submods both include tweak X, their code for X should match after ID normalization. Code a submod wrote itself has no such reference.
- "Mutually exclusive" means the files overwrite each other wholesale. It does not mean the features clash. Combining them needs a txt-level merge.

### Gaps
- I did not dump all 21 templates. The full per-tweak target file lists can be pulled with the same API (`page=Template:Tweaks_N`).

## 4. Per-submod facts (build method, files, compatibility, saves, combining)

### Takeaway
Every submod is a set of overwrite-style compiled txt files (plus some assets) on top of clean 3.9.5. None publishes buildable source. Most compile wiki tweaks, plus their own code in Immersive, Restored, ReVision and TrueLoot. All require a new game. Each assumes it is the only txt-replacing mod, except the two designed stacks: Improved troop trees on top of Pendor Enhanced, and Immersive on top of Al-Aziz.

### Cited Findings
**Immersive Pendor (Nexus 6794)**
- Nexus lists v0.45b, uploader arosha88, created 2026-06-02, updated 2026-10-17. It requires PoP 3.9.5 and The Complete Arsenal of Al-Aziz, and describes itself as "Completely integrated with The Complete Arsenal of Al-Aziz". WSE2 is recommended but not required. — [Nexus 6794](https://www.nexusmods.com/mbwarband/mods/6794)
- The GitHub repo (aroktherevenger/Immersive-Pendor-Beta, created 2026-05-02, pushed 2026-11-19) contains only README, CHANGELOG, COMPANION_QUESTS and NEW_MECHANICS. It has **no source or build tooling**. — [GitHub](https://github.com/aroktherevenger/Immersive-Pendor-Beta)
- Install order: clean PoP 3.9.5 → Al-Aziz → Immersive, always last. The download "also replaces `item_kinds1.txt` and `Resource\ACOK_other.brf`, which is intended". "Don't re-install Al-Aziz after step 3. It would overwrite Immersive Pendor's items, dialog, menus and scripts." Start a new game because "indices changed". — [README](https://github.com/aroktherevenger/Immersive-Pendor-Beta/blob/main/README.md)
- In 0.43 the changelog said `item_kinds1.txt` was deliberately left out so Al-Aziz's copy stays. The later README says the download replaces it. The policy changed between versions. — [CHANGELOG](https://github.com/aroktherevenger/Immersive-Pendor-Beta/blob/main/CHANGELOG.md)
- It includes many wiki tweaks: the CHANGELOG has 55 "(Tweak NN)" references to 56 distinct tweak IDs, including 1a, 1i, 1w, 2g, 2q, 2t, 2u, 3c, 5b, 5k, 7b, 9b, 9c, 10t, 11a, 11c, 12d/g/i/k/p, 13b/f/l/q/v/x, 14f/g, 15c/d/g/n, 16a/c/l/n/p, 17a/b/i/x/y, 18c/d/e/f/k, 19b/c, and 21b/f/m. Its README credits the wiki tweak authors by name. — [CHANGELOG](https://github.com/aroktherevenger/Immersive-Pendor-Beta/blob/main/CHANGELOG.md)
- Its own content includes companion quests, 30–45 travel events, Freelancer, diplomacy, main story chapters 1–4, about 200 rebalanced troops, decapitation, and a FrozenPainter scene pack that replaces 22 scenes in 0.500. — [CHANGELOG](https://github.com/aroktherevenger/Immersive-Pendor-Beta/blob/main/CHANGELOG.md)
- Saves: **0.500 (in the GitHub changelog, Nov 2026, newer than Nexus 0.45b) breaks saves from 0.46 and earlier.** From 0.500 on, hotfixes and minor patches keep saves, and only 0.600 will break them. — [CHANGELOG](https://github.com/aroktherevenger/Immersive-Pendor-Beta/blob/main/CHANGELOG.md)
- Tooling note: "Morgh's Editor v1.50 can open and save Immersive Pendor's troops (fixed in 0.500)". The editor shows Error #6 on troops with quality-modified gear, so edit those in troops.txt directly. — [README](https://github.com/aroktherevenger/Immersive-Pendor-Beta/blob/main/README.md)
- **Permissions, added 2026-11-19:** "Do not include Immersive Pendor's files, code, scripts, troops, items, quests or other content, in whole or in part, in another mod or submod, and do not re-upload them anywhere, without my written permission first." — [README](https://github.com/aroktherevenger/Immersive-Pendor-Beta/blob/main/README.md)
- It credits Pendor Rearmed for inspiring the troop balancing, and in 0.500 says it took ideas from Improved troop trees (6654). It makes no compatibility statement about other submods. — [README](https://github.com/aroktherevenger/Immersive-Pendor-Beta/blob/main/README.md); [CHANGELOG](https://github.com/aroktherevenger/Immersive-Pendor-Beta/blob/main/CHANGELOG.md)

**Pendor Enhanced (Nexus 6594; GitHub SlyCrackz/Pendor-Enhanced)**
- Nexus lists v1.0 by SlyCrackz, 2024-03-18, never updated. On GitHub, all 72 commits are dated 2024-03-16 and there is one release, v1.0. No license. — [Nexus 6594](https://www.nexusmods.com/mbwarband/mods/6594); [GitHub](https://github.com/SlyCrackz/Pendor-Enhanced)
- Build: a wiki-tweak compilation. The README follows the wiki's 21 categories exactly, with tweaks credited to wiki authors. The repo holds the finished txt files (conversation, dialog_states, factions, game_variables, item_kinds1, menus, mission_templates, parties, party_templates, presentations, quick_strings, scripts, simple_triggers, strings, troops, variables, postfx, module.ini) plus Data, Resource, SceneObj, Textures, shaders (.pp/.fx/.fxo) and languages/en. Commit messages are one tweak per commit, for example "Get the location of all bandit lairs from Brother Randalf". **It has no source or build scripts.** The installer (Setup.exe) installs PoP 3.9.5 and then applies the files. — [GitHub](https://github.com/SlyCrackz/Pendor-Enhanced)
- It includes the Arsenal of Al-Aziz (category 18), Dynamic Reassignment, Arena Overhaul (Adorno), Polished Landscapes (Vetrogor), upscaled faces, HD skyboxes, shaders, and the relocation of Sange Safid and Tuldar. — [GitHub README](https://github.com/SlyCrackz/Pendor-Enhanced)
- The wiki describes it as "closer in style to Dani's collection but attempts to fix a few bugs and does not implement as many tweaks… Includes some minor graphical improvements." — [Tweaks](https://pop3.fandom.com/wiki/Tweaks)
- No save-compatibility or other-submod compatibility statement is published. — [GitHub](https://github.com/SlyCrackz/Pendor-Enhanced)

**Improved troop trees (Nexus 6654)**
- v1.0 by Danieleicho, 2024-11-08, updated 2025-03-15. It is "meant to be used as an add-on to the 'Pendor Enhanced' submod" and "started as a personal tweak compilation on top of the Pendor Enhanced submod". It borrows ideas from Pendor Rearmed and uses wiki tweaks 17q and 18s. Install: PoP → Pendor Enhanced (overwrite) → this mod (overwrite). "NOT COMPATIBLE WITH BASE PROPHESY OF PENDOR. NOT SAVE COMPATIBLE." — [Nexus 6654](https://www.nexusmods.com/mbwarband/mods/6654)

**Prophesy of Pendor Unofficial Patch (Nexus 6693)**
- v2.2 by Snarvix, 2025-05-14, updated 2025-09-21. It is a pure wiki-tweak compilation, about 35 tweaks listed by wiki number (for example 1i, 1j, 1k, 1t, 2d, 2j, 2q, 2t, 5b, 5h, 7b, 8d, 8j, 8k, 9d, 9g, 10a, 10c, 10w, 11c, 12k, 13c, 14f, 15p, 15r, 16l, 17n, 17x, 21a, 21b, 21h, 21m). Install: copy the "files" folder into PoP and overwrite. No compatibility or save statement. — [Nexus 6693](https://www.nexusmods.com/mbwarband/mods/6693)

**Pendor Restored (Nexus 6857)**
- v1 by KaizerfromCrete, 2026-11-06. It "requires a clean install of POP 3.9.5 that is not tweaked at all". It incorporates a long list of wiki tweaks by number (1d, 1e, 1i, 1j, 1k, 1t, 2a, 2b, 2e, 2g, 2p, 2q, 2t, 3f, 3g, 5d, 5j, 7g, 7h, 8h, 8l, 9b–9h, 10g, 10k, 10n, 10o, 10q, 10u, …) plus a large amount of its own dialogue and progression code. It notes it fixed a buy-peace-from-king bug "by taking the vassal code". Copy over and overwrite all, then start a new game ("older saves will not work properly"). — [Nexus 6857](https://www.nexusmods.com/mbwarband/mods/6857)

**Pendor Rearmed (Nexus 6367)**
- v2.5.1 by Ldsantana, 2020-07-12, updated 2025-08-25. "The changes to the original files contained in this submod were made using Morgh's Editor, TweakMB and the 'Pendor Tweaks' wiki page." It requires Al-Aziz (install order PoP → Al-Aziz → Rearmed). It is "not save game compatible", and each version also breaks saves from older versions. "For anyone just wanting the troop changes, you can download the mod and use the troops.txt file in other tweak compilations." It adds no new items or units and recommends WSE2. — [Nexus 6367](https://www.nexusmods.com/mbwarband/mods/6367)

**Falkrun's Pendor ReVision (Nexus 6596)**
- v3.1 by Falkrun, 2024-04-12, updated 2026-02-07. It "began as a custom assortment of tweaks" and became an overhaul: a rebalanced Al-Aziz, firearms, Noldor spouses, wife as companion, faction overhauls, and Vetrogor's Dynamic Reassignment built in. "For full details of all tweaks… check the mod wiki's Tweaks page". It ships optional alternative `item_kinds1.txt`, `menus.txt` and `conversation.txt` files (keep-fiefs option, "savegame compatible"). The Village Assign Fix must be applied after the game starts. The install guide says to merge `TexturesHD` into `Textures` and delete `TexturesHD` as "the proper way to fix the water-cows". — [Nexus 6596](https://www.nexusmods.com/mbwarband/mods/6596); [Tweaks](https://pop3.fandom.com/wiki/Tweaks)

**Legions submod (Nexus 6715)**
- "beta" by Arcaion, 2025-08-19. It reworks the Empire legions to a late-Roman style, using shields and helmets from 457 AD and animations from Viking Conquest. Install: copy the Workshop folder 875202420 into Modules, then copy the submod over it. No compatibility or save statement. Files replaced are not listed. — [Nexus 6715](https://www.nexusmods.com/mbwarband/mods/6715)

**TrueLoot and CutEveryone (Nexus 6861)**
- v1.1.0 by PaffyTR, 2026-11-08, updated 2026-11-17. It replaces 5 files: `scripts.txt`, `mission_templates.txt`, `menus.txt`, `variables.txt`, `quick_strings.txt`. Built with a custom patcher on the compiled files. "For vanilla Prophesy of Pendor 3.9.5 only. Not for Pendor Restored — use the Pendor Restored version". It is "Not compatible with other submods that replace scripts.txt, mission_templates.txt, menus.txt, variables.txt or quick_strings.txt. Whichever is copied last wins." Texture, sound, scene and font mods are fine. Start a new game. Loading old saves is untested. — [Nexus 6861](https://www.nexusmods.com/mbwarband/mods/6861)

**The Complete Arsenal of Al-Aziz (Nexus 6315), the shared dependency**
- v1.5 by Gorvexon / "The Aziz Hermits", 2019-10-23, updated 2021-03-28. It targets 3.9.5.1 and installs by overwriting. "In case you tweaked the files to be overwritten, then your revision is required… Or simply reapply the tweaks". A tweak-form version is on the wiki for manual merging. The only part that isn't save-compatible is Aeldarian and Ithilrandir's new plate. — [Nexus 6315](https://www.nexusmods.com/mbwarband/mods/6315); [Tweaks](https://pop3.fandom.com/wiki/Tweaks)

**Existing combined builds**
- Improved troop trees + Pendor Enhanced is an author-designed stack. — [Nexus 6654](https://www.nexusmods.com/mbwarband/mods/6654)
- Immersive, Rearmed and Enhanced each fold in Al-Aziz. — [Nexus 6794](https://www.nexusmods.com/mbwarband/mods/6794); [Nexus 6367](https://www.nexusmods.com/mbwarband/mods/6367); [GitHub Pendor-Enhanced](https://github.com/SlyCrackz/Pendor-Enhanced)
- TrueLoot has a separate variant for Pendor Restored. — [Nexus 6861](https://www.nexusmods.com/mbwarband/mods/6861)

### Inferences
- I found no public merged build of Immersive Pendor with Pendor Enhanced, the Unofficial Patch, Restored or ReVision. Authors produce merges only by hand-porting, for example the TrueLoot Restored variant or Improved troop trees built on Enhanced's files.
- Overlap is large. Enhanced, Unofficial Patch, Restored, Immersive and Rearmed all include tweaks such as 1i, 1k, 1t, 9d, 10w, 11c, 12k, 14f, 17n and 17x. Merging them is mostly about de-duplicating wiki tweaks, then porting each mod's own code with re-indexing.
- Redistribution: since 2026-11-19 Immersive Pendor forbids reuse in another mod without written permission. A private local merge for personal play is not redistribution, but a published merged build that includes Immersive content would need the author's permission.
- WSE: PoP's own 3.01–3.8.4 changelog says "WSE (Warband Script Extender) is NOT compatible with PoP" (local `_README_POP`). Immersive and Rearmed recommend WSE2. The old warning refers to WSE1 and is out of date relative to current community practice. This is uncertain.

### Gaps
- I could not read the Nexus Posts or Bugs tabs for any mod, so author statements about combining (beyond the descriptions) are missing.
- Pendor Restored: the exact list of replaced files was not found in the description excerpts I examined.
- Legions: the list of replaced files was not given.

## 5. Known issues (bo_tree collision, conversation.txt header, TexturesHD cows)

### Takeaway
The cows-in-water bug is an official known issue of PoP 3.9.4+, fixed by removing (or merging) the base game's `TexturesHD`. I found no online report of either the Pendor Enhanced `bo_tree` warning or the `conversation.txt` header-count problem. Both are only seen locally in this project's logs, and their causes are inferred.

### Cited Findings
- PoP 3.9.4 known issues, item 5: "'Cows in the water' - remove TexturesHD folder found in the main Warband folder." Local file: `_README_POP/PoP 3.9 - 3.9.4 Changelog.txt` in Workshop item [875202420](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420).
- ReVision's alternative fix: copy `TexturesHD` contents into `Textures`, overwriting, then delete `TexturesHD`. — [Nexus 6596](https://www.nexusmods.com/mbwarband/mods/6596)
- Local: the Warband `rgl_log.txt` contains `get_object failed for body: bo_tree_1_a`, `bo_tree_1_b` and `bo_tree_3_a`. Vanilla PoP's `scene_props.txt` refers to bodies like `bo_tree_a01` and `bo_tree_house_a`, and other `bo_tree*` bodies live in CommonRes BRFs (`tree_meshes.brf`, `xtree_meshes*.brf`, `tree_f.brf`). A web search (2026-11-20) for `"Pendor Enhanced" bo_tree get_object failed` returned nothing relevant.
- Local, from this project's own INSTALL_LOG: the Pendor Enhanced `conversation.txt` has 5 more lines than its header count (4303). The trailing 5 "remote fief improvement" dialogue lines never load, and one has a wrong dialog-state number. Vanilla's header (4152) matches its line count. Background: the Tweaking guide says headers and counters must be updated when entries are added ([Tweaking guide](https://pop3.fandom.com/wiki/Tweaking_guide)).
- A related wiki-documented bug in dani26795's compilation (tweak 13w): getting locked in the fief-improvement build menu. This is the same feature family ("build improvements without visiting", which Enhanced includes as tweak 13w). — [Tweaks](https://pop3.fandom.com/wiki/Tweaks)

### Inferences
- The `bo_tree_1_a/1_b/3_a` names do not match vanilla PoP's tree body naming. They likely come from a scenery or landscape asset (possibly the Polished Landscapes or SceneObj files that Enhanced ships) that refers to collision bodies missing from the loaded BRFs. This is unverified, and the warning seems to be harmless beyond missing tree collision.
- The Enhanced conversation.txt mismatch fits tweak 13w's dialogue being appended without the header being updated. The wiki's 13w fix (re-apply line 6 of point 3 and point 6) may be the fix. This is unverified.

### Gaps
- I found no public report of the `bo_tree` warning or the conversation header issue on Nexus, GitHub or the wiki.

# Warband Mod Build Methods, Editing Tools, and Submod/Tweak Merging Methodology

Scope note: research conducted 2026-11-20. TaleWorlds forum pages (forums.taleworlds.com) returned HTTP 403 to automated fetches, and Nexus Mods pages returned 403; pop3.fandom.com HTML returned 402 but its MediaWiki API worked. Claims sourced from TaleWorlds/Nexus are therefore based on search-result snippets or GitHub mirrors, and are flagged where that matters.

## 1. Official Module System (Python module_*.py -> build_module.bat -> txt)

### Takeaway
The Module System (MS) is TaleWorlds' Python source kit: modders edit only `module_*.py` files and run the build to emit the `.txt` files the engine loads. The latest MS base used by the community is 1.171 (the game is 1.174, but no 1.174-specific MS surfaced in searches); I could not confirm a currently live official TaleWorlds download URL, and the community now mostly distributes cleaned derivatives (Scrubbed MS, Lav's improved MS).

### Cited Findings
- The MS consists of ~120 files; to make a mod you modify only `module_*` files, while `header_*`, `ID_*` and `process_*` files hold operations, constants and compilation logic. The wiki page (written for 1.134) says Python 2.5/2.6 is required and "newer versions will not work" — [mbmodwiki: ModuleSystem](https://mbmodwiki.github.io/ModuleSystem)
- Typical workflow: copy Native, rename, set `export_dir` in `module_info.py` to the mod folder, run `build_module.bat` to confirm the build works, edit `module_*.py`, rebuild — [mbmodwiki: Custom Items into your mod using OpenBRF](https://mbmodwiki.github.io/Custom_Items_into_your_mod_using_Open_Brf)
- Each compiled txt maps to a `module_` py of the same name, with four exceptions: `item_kinds1.txt` <- `module_items.py`; `menus.txt` <- `module_game_menus`; `conversation.txt` and `dialog_states.txt` <- `module_dialogs` — [PoP wiki: Tweaking guide (via MediaWiki API)](https://pop3.fandom.com/wiki/Tweaking_guide)
- Community-maintained MS bases found: "Scrubbed Module System" — a very pared-down version of the official ModSys "updated to 1.171" with extra documentation, and a variant integrated with WSE2 1.0.6.5 (WSE2 SDK is a separate download) — [ModDB: Scrubbed Module System](https://www.moddb.com/games/mount-blade-warband/downloads/scrubbed-module-system); [ModDB: Scrubbed Module System WSE2](https://www.moddb.com/downloads/scrubbed-module-system-wse2); [Nexus listing (Barebones MS extension updated to 1.171 by SupaNinjaMan)](https://www.nexusmods.com/mbwarband/mods/6310) (Nexus page content only seen as search snippet)
- Lav's "improved Module System" (readability-focused rewrite; download on personal Dropbox) and a Lav 1.166 MS "essentially vanilla with fixes and tweaks" are referenced in search results — [TaleWorlds topic 361245](https://forums.taleworlds.com/index.php/topic,361245.0.html) (403; snippet only)
- Forum users commonly report the stock build tool needs Python 2.7 and that build fails writing `scripts.txt` when the export path is wrong — summarized from [Steam: Is there a way to combine mods?](https://steamcommunity.com/app/48700/discussions/0/1696043263490844410/) (search snippet)

### Inferences
- For Warband 1.174, the 1.171 MS (or a Scrubbed/Lav derivative) is the practical source base; 1.172–1.174 were engine-side patches and no MS change was found in sources (unverified).
- The MS is only useful if you have a mod's `module_*.py` sources. Prophesy of Pendor does not publish them (see section 2), so the MS cannot be used directly to rebuild PoP without decompilation.

### Gaps
- No live official TaleWorlds download URL for the 1.171 MS was found (a search for `mb_warband_module_system_1171.zip` returned nothing). Historically it was on taleworlds.com download pages; not verified.
- Exact Python version requirement of the stock 1.171 MS (2.6 vs 2.7) not confirmed from a primary source.

## 2. Alternative compilers and decompilers (W.R.E.C.K., txt -> module_*.py)

### Takeaway
W.R.E.C.K. is a drop-in replacement *compiler* (py -> txt), not a decompiler. A real decompiler exists: cuellius/decomp (C#, 2017–2020) and its forks, the newest being mateusbentes/decomp (2026, profiles for Warband 1.171 and WSE). However, the PoP community's own guide states known decompilers do not produce *compilable* PoP source, and a decomp issue confirms the missing `header_*` problem for PoP — so decompile-then-recompile of PoP is plausible but unproven.

### Cited Findings
- W.R.E.C.K. (Warband Refined & Enhanced Compiler Kit), by Lav: a replacement for the TaleWorlds MS compiler offering "drastically improved performance, enhanced error reporting and a number of advanced features"; v1.0.0 (Mar 01, 2015); original requires Python 2.6.x/2.7.x; adds dynamic reference syntax and registers up to reg127/s127/pos127 — [TaleWorlds W.R.E.C.K. thread](https://forums.taleworlds.com/index.php?threads/warband-refined-enhanced-compiler-kit-v1-0-0-mar-01-2015.325102/) (403; snippet); [Nexus mod 5981](https://www.nexusmods.com/mbwarband/mods/5981) (snippet)
- A Python 3 fork exists: Vetrogor/wreck (forked from Eleyvie/wreck), README: "This version is required Python 3. Older versions that work on Python 2 can be founded on the forum thread." Last push 2026-10-10 — [GitHub Vetrogor/wreck](https://github.com/Vetrogor/wreck) (metadata via GitHub API)
- cuellius/decomp: "Warband Module Decompiler - converts .txt files of module into .py files of modular system, ready for editing and compilation. In fact, this program allows you to get a module system of any mod, regardless of whether the author published it." Warns it is for personal use only and publishing works with others' code obtained through it is use without consent. Created 2017-09-06, last push 2020-03-26, 35 stars — [GitHub cuellius/decomp](https://github.com/cuellius/decomp)
- cuellius/decomp issue #2: "Without the correct header files it seems near impossible to recompile a mod like Prophesy of Pendor after decompiling it." Reply: "You have to get header files from module system of Native." — [decomp issue #2](https://github.com/cuellius/decomp/issues/2)
- mateusbentes/decomp (fork of cuellius, created 2026-07, last push 2026-10-02, 0 stars): .NET 10 CLI + Avalonia GUI; profiles VanillaClassic, VanillaWarband, Warband1171, VanillaWFS, WSE320, WSE450, Caribbean; also handles shaders (.vsh/.psh/.fxc/.glsl); emits Python 3 source and recommends Vetrogor/wreck for recompiling; no test suite or large-mod testing documented — [GitHub mateusbentes/decomp](https://github.com/mateusbentes/decomp)
- amorgun/decomp-cli: a 2021 CLI fork of cuellius/decomp, 19 commits, no documented version support or limitations — [GitHub amorgun/decomp-cli](https://github.com/amorgun/decomp-cli)
- PoP wiki: "Pendor devs won't provide us with source files of module system and known decompilers don't decompile the module into compilable form so we have to make do with .txt files. You can still use decompiled pendor files for reference though." — [PoP wiki: Tweaking guide](https://pop3.fandom.com/wiki/Tweaking_guide)
- Older/partial tools: a troops.txt -> module code script (author tested by decompiling Native, recompiling, diffing; caveat: weapon proficiencies pick up a random component) — [TaleWorlds topic 69313](https://forums.taleworlds.com/index.php/topic,69313.0.html) (snippet); "mb 1011 decompiler" for original M&B 1.011, with user comments saying it doesn't work — [ModDB mb 1011 decompiler](https://www.moddb.com/games/mount-blade/downloads/mb-1011-decompiler) (snippet)

### Inferences
- Lav is credited for W.R.E.C.K. and a commented `header_operations`; no "Lav decompiler" was found — the decompiler lineage is cuellius's. The task brief's "Lav's Warband Module System decompiler" appears to be a conflation.
- Decompiled output loses symbolic names for locals/quick strings and needs Native/WSE headers; for a WSE-dependent mod the matching WSE header profile matters (mateusbentes adds WSE profiles, untested on PoP).
- Decompile -> recompile is the only route to true source-level merging for PoP, but its fidelity on a mod of PoP's size must be validated by round-trip diff (decompile original PoP -> recompile -> byte/semantic diff against original txt) before relying on it.

### Gaps
- No source reports a successful compilable round trip of Prophesy of Pendor through any decompiler. The PoP wiki statement is undated.
- Whether mateusbentes/decomp's Warband1171 profile handles PoP's WSE operations was not verifiable.

## 3. Editor tools (Morgh's, TweakMB, OpenBRF, Notepad++, map editor)

### Takeaway
Morgh's Editor edits the structured data files (troops, items, factions, parties, party templates, etc.) of compiled modules and is the PoP community's recommended tool, but it cannot touch logic (scripts/dialogs/triggers). TweakMB is outdated for PoP. OpenBRF handles resources (BRF meshes/materials/textures/skeletons). Logic tweaks are done by hand in Notepad++ using numeric opcode/operand tables.

### Cited Findings
- Morgh's editor: supports Warband v1.113–v1.143 / WFAS v1.138–v1.143 (as listed); text editors cover `troops.txt` (all features, flags) and `item_kinds1.txt` (all features, flags), among others — [Nexus: Morgh's Editor (mountandblade/1798)](https://www.nexusmods.com/mountandblade/mods/1798) (403; snippet only)
- One Steam user with a specific mod found parties, party templates and factions editors worked but troops and items crashed — [Steam discussion](https://steamcommunity.com/app/48700/discussions/0/540741858803646518) (snippet)
- PoP 3.9.5 workshop discussion: TweakMB "doesn't work with this mod because it's outdated"; a poster identified as a developer said Morgh's editor can edit items and troops but not source, so some changes are impossible without source; Morgh's editor recommended for tweaks — [Steam PoP 3.9.5 workshop discussion](https://steamcommunity.com/workshop/filedetails/discussion/875202420/133258593397435848)
- PoP wiki uses "entry number in Morgh's Editor" as the canonical way to find item/troop/faction/party/party-template indices for operand encoding — [PoP wiki: Tweaking guide](https://pop3.fandom.com/wiki/Tweaking_guide)
- PoP wiki recommends Notepad++ and gives operand base constants, e.g. troops 360287970189639680 + index, items 288230376151711744 + index, scripts 936748722493063168 + index (index = (line-3)/2), quick strings 1585267068834414592 + index, strings 216172782113783808 + index, global vars 144115188075855871 + index; opcode modifiers neg = 2147483648, this_or_next = 1073741824 — [PoP wiki: Tweaking guide](https://pop3.fandom.com/wiki/Tweaking_guide)
- Code block format: first number is the operation count, then repeating [opcode, operand count, operands...]; single spaces separate numbers, double spaces separate code blocks — [PoP wiki: Tweaking guide](https://pop3.fandom.com/wiki/Tweaking_guide)
- OpenBRF: Marco Tarini's tool for M&B 1.011/Warband BRF files (latest original 0.0.82e, 19 Jun 2016); OpenBRF Redux (Swyter) is a maintained fork with 64-bit/Linux/dark mode/bugfixes, signed releases, last push 2026-07-16 — [GitHub Swyter/openbrf-redux](https://github.com/Swyter/openbrf-redux); [OpenBRF original thread](https://forums.taleworlds.com/index.php?threads/download-link-and-main-info-latest-ver-0-0-82e-19-jun-2016.72279/) (403)
- MnB SaveGame Editor/Converter can find-and-replace IDs in saves when an entry's ID changes but name stays; it cannot add entries — summarized from search results for [Steam discussion](https://steamcommunity.com/app/48700/discussions/0/540741858803646518) (snippet; tool page not fetched)

### Inferences
- Morgh's editor's official support ceiling (1.143) predates 1.174, yet the PoP wiki and Steam threads still use it with 3.9.5; file formats for troops/items apparently did not change, but crashes on some mods are reported. Back up files before saving.
- Whether Morgh's editor preserves indices when *adding* entries: appending at the end preserves existing IDs; inserting/deleting mid-list shifts every later index and breaks all numeric references in scripts/dialogs. Not confirmed from Morgh's documentation.

### Gaps
- Morgh's exact version (believed ~1.40 per a Steam user snippet) and its insert/delete behaviour wrt indices are unconfirmed (Nexus and TaleWorlds blocked).
- Thorgrim's Map Editor: no sources fetched; behaviour (edits `map.txt`, terrain/party positions) not verified here.
- The Editing Tools page on the PoP wiki does not exist (API returned missingtitle).

## 4. Methodology for merging submods that each replace scripts.txt / conversation.txt

### Takeaway
Community consensus is that merging mods is properly done at the Module System source level; merging compiled txt is regarded as very hard but not impossible — the PoP tweak culture itself works entirely on compiled txt. The pitfalls are all index-based references: any entry inserted mid-file shifts IDs that are hard-coded as large integers everywhere else.

### Cited Findings
- Steam/GameFAQs consensus: combining mods "isn't a simple file swap"; one reply calls it "sorta physically impossible"; others say you need source versions since scripts make it much harder; editing txt directly is "a lot of hard guess work"; a veteran says it can take quite a while, may not work correctly, some items had to be removed — [Steam: Is there a way to combine mods?](https://steamcommunity.com/app/48700/discussions/0/1696043263490844410/); [Steam: A mod in a mod](https://steamcommunity.com/app/48700/discussions/0/613941122534882402/); [GameFAQs: combining mods](https://gamefaqs.gamespot.com/boards/958942-mount-and-blade-warband/57641870) (all via search summary; older, ~2010–2015)
- Dialog pitfalls: new dialog states must be appended at the bottom of `dialog_states.txt`; `conversation.txt` lines reference states by index; conversation speaker operands are troop indices — "When updating a conversation tweak to a newer mod version, the offset of the last troop in troops.txt has to be applied to these operands as well, except for 4095 and 69631" — [PoP wiki: Tweaking guide](https://pop3.fandom.com/wiki/Tweaking_guide)
- Index-dependent operands that shift if entries are inserted: scripts, menus, strings, quick strings, quests, troops, items, factions, parties, party templates, sounds (offset by a counter in the file's 2nd line), particles, presentations, mission templates, scenes, meshes, tableau materials; scene props and animations "cannot be specified with one formula" — [PoP wiki: Tweaking guide](https://pop3.fandom.com/wiki/Tweaking_guide)
- File-level counters: `simple_triggers.txt` starts with the count of triggers; each script block starts with its operation count — [PoP wiki: Tweaking guide](https://pop3.fandom.com/wiki/Tweaking_guide)
- Practical advice in threads: ask authors for source, or use submod versions already adapted to work together — [Steam: Is there a way to combine mods?](https://steamcommunity.com/app/48700/discussions/0/1696043263490844410/) (snippet)

### Inferences
- Feasible compiled-txt merge strategy (derived from the encoding rules above): treat one mod as base; diff each submod against the *same* base version per entry (script by name `script_xxx`, dialog by `dlga_` id, trigger by position); append new entries only at file ends so base indices stay stable; when transplanting a block that references an appended entry, remap its operand (base constant + new index); update header counters (script count, trigger count, quick string count, operation counts). Conflicts arise only where both submods modified the same named entry — those need manual 3-way merge.
- Quick strings (`qstr_`) are referenced by index and are generated in build order, so two submods may assign the same index to different strings; transplanted code must have its quick-string operands remapped by text match.
- Triggers (`simple_triggers.txt`, `triggers.txt`) have no names, so they must be matched by position/content against the base; mission template triggers likewise.
- Savegames store indices, so any merge that shifts existing indices breaks saves; append-only merging keeps saves mostly compatible (unverified for PoP).
- A decompile -> merge at py level -> recompile route resolves IDs symbolically and is cleaner in principle, but given the PoP compilability warning it requires a validated round trip first.

### Gaps
- No documented public "tweak compilation" merge project for PoP was found with methodology details.
- No source quantifies how often txt-level merges succeed; no tool dedicated to automated compiled-txt merging was found in searches.

## 5. Integrating OSP (Open Source Pack) assets

### Takeaway
OSP integration is resource-plus-data: copy BRF(s) to `Resource/` and DDS to `Textures/`, register each BRF in `module.ini` with `load_mod_resource`, enable module texture scanning, then add item entries referencing the BRF mesh names — via `module_items.py` (source) or by appending to `item_kinds1.txt` with Morgh's editor (compiled-only mods).

### Cited Findings
- Steps: put .brf in the mod's Resource folder and .dds in Textures; add one `load_mod_resource = <brf name without extension>` line per BRF (after existing `load_resource` lines); set `scan_module_textures = 1`; then add item definitions; textures must accompany BRFs or nothing displays; some OSPs are modder resources requiring manual item wiring — [ModDB: modding tutorial vol2 items/OSPs](https://www.moddb.com/members/antonis9/blogs/modding-tutorial-vol2-items-osps-and-more); [Nexus mod 1783 posts](https://www.nexusmods.com/mbwarband/mods/1783/?tab=posts) (via search summary)
- mbmodwiki: set `scan_module_textures` to 1 in `module.ini`; add the `load_mod_resource` line after `load_resource = materials_face_gen`; texture names in OpenBRF must exactly match DDS filenames; the item's mesh name must match the BRF mesh name; add the item to `module_items` by copying an existing entry and changing ID, name, mesh, stats, then rebuild — [mbmodwiki: Custom Items into your mod using OpenBRF](https://mbmodwiki.github.io/Custom_Items_into_your_mod_using_Open_Brf)

### Inferences
- For a compiled-only mod like PoP, append new items at the end of `item_kinds1.txt` (Morgh's editor or by hand) so existing item indices referenced in scripts/troops/merchants stay valid; new items will not appear in shops/loot unless scripts or troop inventories are edited to reference them.
- Duplicate mesh/material/texture names across BRFs conflict (the later or earlier load wins); OpenBRF can be used to inspect and rename. Not covered by the cited sources.

### Gaps
- Load-order precedence when two BRFs define the same mesh name was not confirmed by any fetched source.

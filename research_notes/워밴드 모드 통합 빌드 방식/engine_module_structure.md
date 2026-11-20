# Mount & Blade: Warband 1.174 — Module/Engine Structure for Mod Merging

Source legend:
- `[local:...]` = primary evidence read directly from this machine's install (Steam Warband 1.174 at `E:\SteamLibrary\steamapps\common\MountBlade Warband`, PoP 3.9.5 workshop copy at `E:\SteamLibrary\steamapps\workshop\content\48700\875202420`). Paths are given in place of URLs because they are first-hand evidence.
- Web/GitHub URLs for everything else. TaleWorlds forum threads returned HTTP 403 to automated fetch in this session, so forum-only claims come from search snippets and are flagged.

---

## 1. Compiled module files, how they are produced, and how object references are encoded

### Takeaway
A Warband module is a set of plain-text "compiled" files (`scripts.txt`, `conversation.txt`, `troops.txt`, ...) emitted by the Python Module System. Every cross-reference inside them is a 64-bit integer: `(tag << 56) | index`, where `index` is the object's position in its list. Merging mods therefore means re-indexing: changing the order or count of entries in any list silently retargets every numeric reference that points into it.

### Cited Findings
**File inventory and headers (PoP 3.9.5, a real shipped module)** — [local: `...\48700\875202420\`]
- The module folder ships: `actions.txt, conversation.txt, dialog_states.txt, factions.txt, game_variables.txt, info_pages.txt, item_kinds1.txt, map.txt, map_icons.txt, menus.txt, meshes.txt, mission_templates.txt, module.ini, music.txt, particle_systems.txt, parties.txt, party_templates.txt, postfx.txt, presentations.txt, quests.txt, quick_strings.txt, scene_props.txt, scenes.txt, scripts.txt, simple_triggers.txt, skills.txt, skins.txt, sounds.txt, strings.txt, tableau_materials.txt, tag_uses.txt, triggers.txt, troops.txt, variable_uses.txt, variables.txt`, plus the folders `Data, Music, Resource, SceneObj, Sounds, Textures, languages`. [local]
- Each file starts with a format header and a record count. Observed headers and counts:
  - `scriptsfile version 1` / 754 scripts
  - `dialogsfile version 2` / 4152 dialog lines
  - `menusfile version 1` / 319 menus
  - `missionsfile version 1` / 56 mission templates
  - `troopsfile version 2` / 1203 troops
  - `itemsfile version 3` / 1573 items
  - `simple_triggers_file version 1` / 133 simple triggers
  - `triggersfile version 1` / 32 triggers
  - `quick_strings.txt` starts with a bare count (3139), then `qstr_<id> <text>` pairs.
  - `variables.txt` (1448 lines) and `dialog_states.txt` (1874 lines) are header-less lists of names, one per line.
  - `variable_uses.txt` has exactly as many lines as `variables.txt` (1448) and holds one use count per variable.
  [local]
- Records are keyed by name in the file (e.g. `game_start`, `trp_player`, `itm_no_item`, `menu_start_game_0`, `mst_town_default`, `dlga_start:member_talk`), but the engine and the bytecode address them by **position** (see the encoding below). [local]

**Operand encoding (Module System `header_common.py`)** — [vornne/pw_module_system header_common.py](https://github.com/vornne/pw_module_system/blob/HEAD/header_common.py) (fetched via the GitHub API; this file matches the TaleWorlds header)
- `op_num_value_bits = 24 + 32` (= 56). Each `opmask_X = tag_X << op_num_value_bits`.
- Tag numbers:
  - `tag_register` = 1
  - `tag_variable` = 2
  - `tag_string` = 3
  - `tag_item` = 4
  - `tag_troop` = 5
  - `tag_faction` = 6
  - `tag_quest` = 7
  - `tag_party_tpl` = 8
  - `tag_party` = 9
  - `tag_scene` = 10
  - `tag_mission_tpl` = 11
  - `tag_menu` = 12
  - `tag_script` = 13
  - `tag_particle_sys` = 14
  - `tag_scene_prop` = 15
  - `tag_sound` = 16
  - `tag_local_variable` = 17
  - `tag_map_icon` = 18
  - `tag_skill` = 19
  - `tag_mesh` = 20
  - `tag_presentation` = 21
  - `tag_quick_string` = 22
  - `tag_track` = 23
  - `tag_tableau` = 24
  - `tag_animation` = 25
- Registers are encoded as `opmask_register | reg_no` (e.g. `reg0 = opmask_register| 0`). [same source]
- The compiler's `process_operations.py` holds an identifier map built by enumerating each object list, `id_map[name] = opmask|i` (the index `i` is the list position). `get_id()` returns the value either with the opmask or with `& remove_opmask` (0xffffffff), so some parameters are written as plain indices with no tag. — [vornne/pw_module_system process_operations.py](https://github.com/vornne/pw_module_system/blob/HEAD/process_operations.py)
- Global variables use `opmask_variable` and local variables use `opmask_local_variable`. Quick strings are assigned sequential numbers in an `OrderedDict`, are returned as `opmask_quick_string|result`, and the compiler **re-reads the previous `quick_strings.txt`** to keep earlier numbering before appending new ones. It then writes `"%d\r\n" % len(self.quick_strings)` followed by the entries. — [process_operations.py](https://github.com/vornne/pw_module_system/blob/HEAD/process_operations.py)
- Worked decodes from PoP's compiled files (arithmetic: 1<<56 = 72057594037927936):
  - `scripts.txt` `game_start` contains operand `432345564227567630` = `6<<56 | 14`, i.e. faction #14.
  - `conversation.txt` line 1 contains `144115188075855892` = `2<<56 | 20`, i.e. global variable #20 (the 21st name in `variables.txt`).
  [local + arithmetic]
- W.R.E.C.K. (Lav's replacement compiler) is "designed as replacement for the module system compiler provided by Taleworlds". It is much faster, has better error reporting, and supports registers up to reg127 / s127 / pos127. It warns that packs which run Python code over module data may break. — [Nexus W.R.E.C.K.](https://www.nexusmods.com/mbwarband/mods/5981); [TaleWorlds W.R.E.C.K. thread (search snippet only)](https://forums.taleworlds.com/index.php/topic,325102.0.html)

### Inferences
- Because indices are positional, inserting, removing or reordering one troop, item, party, script, quick string or global variable shifts the index of every later entry. Every `(tag<<56)|i` operand in *every* file then points at a different object. Dialog conditions, menus, triggers and save games all reference by number, so a text-level merge of two compiled modules needs a full **name → new index remap** of all tagged operands (this is what the repo's own `tools/wbmerge/merge.py` does with `TAG_SHIFT`/`IDX_MASK`).
- Untagged parameters (written with `& 0xffffffff`) cannot be detected by tag. A remapper has to know each operation's parameter types, for example from the opcode signature tables in `header_operations.py`. Otherwise those parameters are silently left wrong. (Inference; it follows from the `remove_opmask` path in `process_operations.py`.)
- `variables.txt` order defines global-variable indices. Save games store globals by index, so appending new globals at the end keeps old saves loadable, while inserting them in the middle corrupts them. (Inference; widely repeated community guidance, not verified against a primary source in this session.)
- `quick_strings.txt` is position-indexed and the vanilla compiler preserves old order, so merged mods should **append** quick strings rather than re-sort them.

### Gaps
- No primary TaleWorlds document on the exact per-file record grammar (fields per troop, item, etc.) was fetched. The OpenBRF / Module System source or Lav's documentation would be the place to check. The "save games break on index shift" claim is community knowledge, not verified here.
- `tag_uses.txt` content looked blank-padded in PoP; its exact role (use counts per tag for the compiler's unused-ID warnings) is unverified.

---

## 2. module.ini: resource loading, engine flags, and name collisions

### Takeaway
`module.ini` sets engine/gameplay constants and the ordered list of BRF resource packs. `load_resource` reads from the game's `CommonRes`, while `load_mod_resource` reads from `Modules/<mod>/Resource`. Resource names are a single global namespace. Duplicate names across BRFs are an error condition that tools flag. Which copy wins at runtime is not documented in any source found.

### Cited Findings
- Native's module.ini comment says, verbatim: "You can also use load_mod_resource instead of load_resource to make sure you are reading files from module directory." — [local: `Modules\Native\module.ini` line 111]
- OpenBRF's module.ini parser treats `load_resource` as `COMMON_RES` and `load_mod_resource` **or `load_module_resource`** as `MODULE_RES`, adding each BRF in file order. — [openbrf-redux iniData.cpp](https://github.com/Swyter/openbrf-redux/blob/HEAD/iniData.cpp)
- OpenBRF's "scan module" runs `checkDuplicated()` over the texture, shader, material, mesh, body, skeleton and animation sections of every loaded BRF. It reports "Duplicate: %1 was already defined in file %2" and also "Missing: %1 uses unknown %2". Name lookups are **case-insensitive** (`QString::compare(..., Qt::CaseInsensitive)`). — [openbrf-redux iniData.cpp](https://github.com/Swyter/openbrf-redux/blob/HEAD/iniData.cpp)
- `scan_module_textures`: Native's comment reads "Change this to 1 if you want to load textures from Modules/<Module_Dir>/Textures/". Native sets `scan_module_textures = 1` and `scan_module_sounds = 0`. — [local: Native module.ini]
- `missile_damage_speed_power`: Native's comment reads "setting speed_power to 2.0 makes damage scale with the square of missile's speed. you can set it to 1.0 to make it scale linearly as it was before." Native uses 1.9 (`melee_damage_speed_power = 2.0`). — [local: Native module.ini]
- PoP 3.9.5 module.ini (an example of a big mod's choices):
  - `use_case_insensitive_mesh_searches = 1` (Native = 0)
  - `missile_damage_speed_power = 1.2`
  - `scan_module_sounds = 1`
  - `can_crouch = 0`, `use_advanced_formation = 0`, `disable_high_hdr = 0`
  - `reduce_texture_loader_memory_usage` appears **twice**: `= 1` (commented "#from VC ... this should improve loading time by making it multithread"), then `= 0` later.
  - Uses `load_resource = shaders` but `load_mod_resource` for its own texture/material packs (`wb_textures`, `tld_textures`, `cwe_textures`, `pop_textures`, `floris_textures`, `wb_materials`, `pop_materials`, ...). It mixes common and module resources.
  [local: PoP module.ini lines 1–18, 105–199]
- The rgl_log shows the engine echoing each ini key as it parses ("Processing Ini File { Module_name = ... Setting Map Min X = ..."). — [local: `rgl_log.txt`]
- Crouching and new order/formation options were added to module.ini in patch **1.151** ("new parameters were added to module.ini for modders, including new order system usage and crouching"). Patch 1.158 reportedly added more options. — [TaleWorlds News: Warband 1.151](https://www.taleworlds.com/en/News/90) (search snippet); [Softpedia 1.174 changelog compilation](https://games.softpedia.com/progChangelog/Mount-and-Blade-Warband-Patch-Changelog-62962.html) (secondary)
- Modders report that moving a `load_mod_resource` line to the bottom of the list cleared a `get_object failed` error, which suggests load order matters. — [search-result summary of a TaleWorlds modding thread](https://forums.taleworlds.com/index.php/topic,361245.0.html) (uncertain, snippet only)

### Inferences
- Since OpenBRF (written to mirror engine behaviour) treats names as one global case-insensitive namespace and flags duplicates as errors, a merged module should **deduplicate names across all loaded BRFs** rather than rely on override order. This is especially true with `use_case_insensitive_mesh_searches = 1`, where `Mesh_A` and `mesh_a` collide.
- When the same BRF base name exists in both `CommonRes` and `Module/Resource`, which one loads depends on the keyword (`load_resource` vs `load_mod_resource`). Switching keywords is a legitimate way to force the module copy.
- Duplicate keys in module.ini (as in PoP's `reduce_texture_loader_memory_usage`) are probably last-wins, given sequential parsing echoed in rgl_log. This is unverified.

### Gaps
- **No source found** that states definitively whether the engine keeps the first-loaded or the last-loaded resource when names duplicate. Community folklore says "first loaded wins", but this is unverified. A controlled test (two BRFs with the same mesh name, swap order, observe) is the reliable way to settle it.
- No full official module.ini flag reference was fetched. Exact semantics of `use_case_insensitive_mesh_searches` and `reduce_texture_loader_memory_usage` beyond the inline comments are unsourced.

---

## 3. BRF format, materials → shaders/textures, and module shader overrides

### Takeaway
BRF files hold named texture, shader, material, mesh, skeleton, body (collision) and animation records. A material names one shader plus texture slots. Modules can ship their own compiled shader set (`mb_2a.fxo` / `mb_2b.fxo` / `postFX.fx`, or `mb.fx` source) in the module folder, as Napoleonic Wars and Viking Conquest do. A mismatched shader set is a known crash source under WSE2.

### Cited Findings
- OpenBRF source has one class per BRF section: `brfTexture`, `brfShader`, `brfMaterial`, `brfMesh`, `brfSkeleton`, `brfBody`, `brfAnimation` (plus `brfHitBox`). — [openbrf-redux repo file list](https://github.com/Swyter/openbrf-redux)
- `BrfMaterial` fields are `name[255]`, `shader[255]`, `diffuseA[255]`, `diffuseB[255]`, `bump[255]`, `enviro[255]`, `spec[255]`, `float specular`, plus flags. A material references the shader **by name** and textures **by name**. — [openbrf-redux brfMaterial.h](https://github.com/Swyter/openbrf-redux/blob/HEAD/brfMaterial.h)
- OpenBRF scan reports "Missing: X uses unknown <kind> Y" when a material references a non-existent shader or texture. — [openbrf-redux iniData.cpp](https://github.com/Swyter/openbrf-redux/blob/HEAD/iniData.cpp)
- OpenBRF Redux is "a de-rusted, maintained version of Marco Tarini OpenBRF tool for modding Mount&Blade 1.011 and Warband", with 64-bit and Linux builds. — [SignPath: OpenBRF Redux](https://signpath.org/projects/openbrfredux)
- Shader files in the game root: `mb_2a.fxo`, `mb_2b.fxo`, `earlyz.fxo`, `postFX.fx`, `fx_configuration.h`, plus `GLShaders`/`GLShadersOptimized` folders. — [local: game root listing]
- Per-module shader overrides observed:
  - `Modules\Napoleonic Wars\` ships `mb_2a.fxo`, `mb_2b.fxo`, `postFX.fx`, `GLShaders`, `GLShadersOptimized`.
  - `Modules\Viking Conquest\` ships `mb.fx`, `mbsrc.fx`, `low_wind_version.fx`, `fx_configuration.h`, `fxc.exe`, `postFX.fx`, `GLShaders*`.
  - Native ships none.
  - PoP 3.9.5 ships no fxo.
  [local]
- A third-party Warband shader mod installs by replacing `mb.fxo` ("backup your mb.fxo ... then copy the new one") — [Nexus shader mod](https://www.nexusmods.com/mountandblade/mods/976) (note: this is an older M&B/early-Warband file naming; 1.17x uses `mb_2a/2b.fxo`)
- WSE2 "provides you with a new shader format". Its root needs WSE2's own `mb_2a.fxo`, `mb_2b.fxo`, `postFX.fx`. If a module "changed its shaders ... you have to delete the shaders or demand the module's WSE2 shaders otherwise it will crash!" Users report "Failed to load shaders (88760B59)". — [Steam guide: All-in-One WSE2](https://steamcommunity.com/sharedfiles/filedetails/?id=2682584826)

### Inferences
- When merging mods that bring custom shaders (e.g. a VC-derived or NW-derived pack), every material's `shader` name must exist as a **technique in the active fxo set**. The active set is either the module's own fxo or the game root's if the module ships none.
- Because shaders are matched by name, a merged module that adopts one mod's fxo set can break materials from another mod that rely on techniques only present in its own fxo.
- What the engine does on a missing technique (fallback vs error vs crash) is **not documented** in any source found. The WSE2 guide's crash warning suggests at least a format mismatch is fatal.

### Gaps
- No primary source on runtime behaviour for a material whose shader technique is absent (fallback to a default technique? rgl_log warning? crash?). Needs a controlled test.
- No source confirming the exact load precedence (module folder fxo vs game root) beyond the empirical fact that DLC modules ship their own.

---

## 4. Engine memory limits, LAA, and WSE2

### Takeaway
The Steam 1.174 `mb_warband.exe` is a 32-bit (PE32, i386) executable that **already has the Large Address Aware flag set**, so on 64-bit Windows it can use up to ~4 GB of virtual address space. Applying a "4GB patch" to it does nothing. WSE2 is an engine replacement (`mb_warband_wse2.exe`) with its own shader format and bug fixes. No source found says it is 64-bit. PoP compatibility under WSE2 is reported as "works but can be buggy", and older PoP statements say it is incompatible.

### Cited Findings
- `mb_warband.exe`: `PE32 executable ... Intel i386`. COFF Characteristics = `0x0123`, which includes `IMAGE_FILE_LARGE_ADDRESS_AWARE` (0x0020) = **True**. — [local: PE header read of Steam 1.174 exe]
- The rgl_log on this machine reports "Version: 1.174", "OS: ... 64-bit", "RAM: Available physical RAM: 4095MB/4096MB" (the 32-bit process caps the reported figure at 4 GB) and "Texture Memory: 4095 (Available Texture Memory: 4064)". — [local: `rgl_log.txt`]
- The LAA patcher "makes 32 bit apps large-address aware, so they can access up to 4 GBs of ram". A third-party LAA-edited M&B exe claims to increase stability, not performance. — [search summary: GamePressure LAA M&B exe](https://www.gamepressure.com/download/mount-blade-enhanced-edition-and-laa-edited-exe-v17122016-mod/zc104dc) (secondary)
- WSE2 is an "engine modification for Warband that adds dozens of new operations, enhances performance". The latest listed version is 1.1.2.0, installed by extracting into the Warband folder and running `wse2_launcher.exe`. — [TaleWorlds WSE2 thread](https://forums.taleworlds.com/index.php/topic,384882.0.html) (search snippet only; direct fetch 403). Also [ModDB scrubbed module system WSE2](https://www.moddb.com/downloads/scrubbed-module-system-wse2).
- Running a module under WSE2 (older guide, WSE2 1.0.6.3):
  - Copy the module into the WSE2 folder's `Modules`, then launch `mb_warband_wse2.exe --module <name> -no-intro`.
  - WSE2 ships `lua51.dll`, its own fxo, and needs the x86 VC++ 2013 runtime.
  - The guide claims WSE2 "fixed bugs in the default game engine".
  - The guide warns of possible bans when used in Native multiplayer (FOV).
  — [Steam guide: All-in-One WSE2](https://steamcommunity.com/sharedfiles/filedetails/?id=2682584826)
- PoP and WSE/WSE2 compatibility (sources conflict):
  - The PoP v3.8 readme says WSE is not compatible with PoP. — [Scribd PoP v3.8 readme](https://www.scribd.com/document/375524345/Readme123-txt) (secondary, search snippet)
  - The PoP community FAQ says PoP can run in WSE2 but "WSE2 can be bugged so use saves in different slots". It attributes huge-battle crashes to memory (~50 KB per agent; 10k agents ≈ 500 MB) and notes a Warband memory leak that slows sessions over time. — [PoP fandom FAQ](https://pop3.fandom.com/wiki/FAQ) (search snippet; direct fetch returned 402)
  - In a 2024 Steam guide, one player says WSE2 avoided crashes at large battle sizes, while another says it still crashes. — [Steam: PoP Performance and Stability Guide 2024](https://steamcommunity.com/sharedfiles/filedetails/?id=3307284383) (search snippet)
- A WSE2 user reported a startup crash with a log "full of duplicate meshes, unable to find meshes" on a Star Wars Conquest save. — [Steam workshop discussion](https://steamcommunity.com/workshop/filedetails/discussion/742671195/3830914078551261843) (search snippet)

### Inferences
- Since the stock 1.174 exe is already LAA, the practical ceiling for a big merged module is ~4 GB of virtual address space shared by textures, meshes and game state. Merging several texture-heavy mods raises the out-of-memory crash risk. Mitigations are compressed DDS textures, `load textures on demand`, and dropping unused BRFs from module.ini.
- WSE2 can load an unmodified module, but it replaces the shader set. Any module-local fxo must be removed or replaced with a WSE2-format build. PoP 3.9.5 ships no fxo, so it is in the "should load" category, but stability is anecdotal.

### Gaps
- **No source confirms whether WSE2 is 64-bit** or whether its exe is LAA. The WSE2 forum thread was not fetchable (403). Checking the `mb_warband_wse2.exe` PE header after download would settle it.
- No benchmark data on WSE2 performance gains was found.
- The "4096MB RAM" figure in rgl_log is inferred to be a 32-bit API clamp, not verified.

---

## 5. rgl_log.txt contents and common warnings

### Takeaway
`rgl_log.txt` in the game root is overwritten each launch ("Starting new log file."). It records system and GPU info, the module.ini parse, each loaded resource, and `rgl_post_warning_line` warnings for unresolved names. `get_object failed for <kind>: <name>` means something referenced a resource name that no loaded BRF defines. `UNABLE TO MAP SOUND/SCRIPT CODE` means the engine hard-codes a lookup by name that the module's compiled data does not provide.

### Cited Findings
- From this machine's log (running Immersive_Pendor_0.1):
  - It opens with "Starting new log file. Version: 1.174", then OS, CPU, GPU, texture memory, then "Processing Ini File { Module_name = Immersive_Pendor_0.1 ..." with every ini setting echoed.
  - It then lists loaded resources ("Loading Resource shaders") and graphics settings (`use_pixel_shaders : 1`, `shader_quality : 2`).
  [local: `rgl_log.txt`, 14.6 KB, written 2026-11-20]
- Warnings observed in the same log:
  - `rgl_post_warning_line: get_object failed for body: bo_tree_11_a` (and bo_tree_*, bo_rock_g)
  - `get_object failed for texture: flying_bullet`
  - `WARNING: UNABLE TO MAP SOUND CODE: snd_release_crossbow_medium / snd_release_crossbow_far / snd_player_hit_by_bullet`
  [local]
- Community explanation: the RGL "get_object failed" error means the engine could not find an asset the mod references. Typical causes are a wrong game version for the mod, missing required files, or load order (moving a `load_mod_resource` line fixed it). Logs can have many `rgl_post_warning_line` entries, so the first is usually the most useful. — search summaries of [Floris 2.52 ModDB](https://www.moddb.com/mods/floris-mod-pack/downloads/floris-mod-pack-252), [NordInvasion: get_object failed for texture](https://forum.nordinvasion.com/showthread.php?tid=589), [TaleWorlds: get_object failed for earthenvmap](https://forums.taleworlds.com/index.php?threads%2Frgl-error-get_object-failed-for-earthenvmap.37680%2F=), [TaleWorlds skybox error](https://forums.taleworlds.com/index.php?topic=143149.0) (snippets only)
- The engine looks up certain sounds, scripts and objects by hard-coded name (e.g. `snd_release_crossbow_medium` exists in 1.17x Native `sounds.txt`). — [local: warning names vs. PoP's older sound list]. *Uncertain:* "UNABLE TO MAP SCRIPT CODE" is the script analogue, raised when a hard-coded engine callback script (e.g. `game_*` callbacks) is missing from `scripts.txt`. No primary source was found for this.

### Inferences
- `get_object failed for body: bo_*` is a missing collision body: a scene prop (`scene_props.txt`) or scene references a `bo_` body that no loaded BRF contains. This typically appears after a merge drops or renames a BRF, or reorders `load_mod_resource` lines. Fix by adding the BRF that defines it, or by removing the reference.
- `UNABLE TO MAP SOUND CODE` for names introduced in later patches (crossbow and bullet sounds) indicates PoP's `sounds.txt` predates those engine-expected IDs. It is cosmetic (no sound), but adding the entries at the **end** of `sounds.txt` resolves it without shifting indices.
- The log is a plain file rewritten per session. Whether it is buffered until exit or flushed per line is unverified. Its last-modified time matching the last session (13:34) is consistent with either, so after a hard crash the tail may be incomplete.

### Gaps
- **When rgl_log is flushed** (per write vs on exit) has no source. A test: tail the file while the game is running.
- No authoritative definition of "UNABLE TO MAP SCRIPT CODE". The only basis is the analogy to the observed SOUND variant.
- The exact list of engine-hard-coded script, sound, mesh and troop names that a module must provide (and in what order) was not found as a primary list. Native's `module_*.py` comments (e.g. "do not change the order" notes) would be the place to check.

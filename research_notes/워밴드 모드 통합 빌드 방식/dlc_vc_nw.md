# Viking Conquest (VC) and Napoleonic Wars (NW) DLCs: modder's view (source availability, asset rules, porting precedents)

> Research date: 2026-11-20. Note on access: forums.taleworlds.com, taleworlds.com, moddb.com and web.archive.org all refused automated fetches (HTTP 403 / blocked) during this research. Claims attributed to those sites come from search-engine snippets of the pages, not from reading the full page. Treat exact wording as approximate and re-check in a browser before relying on it.
> "Local install" findings come from direct inspection of the files under `E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules\` (Steam Warband 1.174 with both DLCs installed) and are cited by file path.

## 1. Were the VC and NW module systems (Python source) released? Versions, hosting, license

### Takeaway
Yes, both. Brytenwalda/TaleWorlds released the VC Reforged Module System (with a separate "Binary Files" pack for modders), and Flying Squirrel/TaleWorlds released the NW source with patch 1.006 (Sept 2012; later 1.104 packages exist). Both come with reuse restrictions: VC allows its source code (and shader source) in non-VC mods with credit but forbids its binary assets; NW forbids backporting any NW content unless the mod checks for an NW CD key.

### Cited Findings
**Viking Conquest**
- Brytenwalda Studios (developer-tagged account) posted on 4 Apr 2016, alongside the Reforged 2.023 patch: "Along with the mod, we are releasing the source code for modders to use, along with addition assets." The post gives no license text; it sends readers to the "Viking Conquest Downloads Page" via a TaleWorlds news item (taleworlds.com/en/Games/VikingConquest/News/147). — [Steam discussion, VC RE 2.023 patch and module source](https://steamcommunity.com/app/48700/discussions/0/365163686051506992/)
- The official VC downloads page (linked from Steam's "official site") reportedly offers two downloads, "Viking Conquest Module System" and "Viking Conquest Binary Files". Its license reportedly (a) requires credit to Viking Conquest when its source is used in non-VC mods, (b) allows only VC Mod Source to be used in non-VC mods, and (c) forbids using VC binary files ("textures, models, animations, sounds, music, and scenes"). Search snippet only. — [Steam appofficialsite / TaleWorlds VC page](https://store.steampowered.com/appofficialsite/321300); [TaleWorlds VC page](https://www.taleworlds.com/fr/Games/VikingConquest)
- A TaleWorlds forum thread titled "Module Source Dowload, license and rules." restates the same terms. One snippet words the allowance as "Viking Conquest Mod/Shader Source", meaning the shader source is covered too. Search snippet only. — [TaleWorlds forum t349080](https://forums.taleworlds.com/index.php?threads/module-source-dowload-license-and-rules.349080/) (also [topic=349080.0](https://forums.taleworlds.com/index.php?topic=349080.0))
- The community "Warband Modder's Download Repository" lists a "Viking Conquest Module System 2.044" and "Viking Conquest Binary Resources (for modders)" at 371 MB. Search snippet only. — [TaleWorlds forum, Warband Modder's Download Repository](https://forums.taleworlds.com/index.php?topic=326973.0)
- A later forum thread shows modders asking when the 2.044 module files would come out. — [TaleWorlds forum, VC Reforged Edition 2.044](https://forums.taleworlds.com/index.php?topic=379996.0)
- Community VC mods publish their own source built on the official module system (e.g., VC Balance Mod 8.0 source, noted as compatible with the "VC Tweaks Tool 1.2" version of the source). — [IndieDB, VC Balance Mod 8.0 source code](https://www.indiedb.com/downloads/vc-balance-mod-8-source-code); [ModDB, VC Balance Mod 9.0 source code](https://www.moddb.com/mods/vc-balance-mod/downloads/viking-conquest-balance-mod-90-source-code)
- Local install: the VC module folder ships the shader source file `mbsrc.fx` (header: "SHADERS FOR VIKING CONQUEST / LA_GRANDMASTER", 119 techniques), a compiled `mb.fx` (~1.5 MB binary), and `fxc.exe`, `fx_configuration.h` and `low_wind_version.fx`. So the shader source sits in every player's install. `module.ini` shows `module_version = 2072`. — local: `Modules\Viking Conquest\mbsrc.fx`, `mb.fx`, `module.ini`

**Napoleonic Wars**
- NW source code was released together with patch 1.006 (11 Sept 2012), "full source code for modders". — [ModDB news, NW Source Code and Patch 1.006](https://www.moddb.com/games/mountblade-warband-napoleonic-wars/news/napoleonic-wars-version-source-code-and-patch-1006-released)
- The NW source code download listing on ModDB/IndieDB reportedly says that backporting NW expansion content (models, textures, scripts, shaders, sounds) to Mount & Blade, Warband or With Fire & Sword is not allowed unless the mod's installer checks for a Napoleonic Wars CD key. Search snippet only. — [ModDB, Napoleonic Wars Source Code](https://www.moddb.com/games/mountblade-warband-napoleonic-wars/downloads/napoleonic-wars-source-code); [IndieDB mirror](https://www.indiedb.com/games/mountblade-warband-napoleonic-wars/downloads/napoleonic-wars-source-code)
- A later NW 1.104 source package is reportedly listed in the modder repository. — [Warband Modder's Download Repository](https://forums.taleworlds.com/index.php?topic=326973.0) (snippet)
- NW was developed by Flying Squirrel Entertainment "under the close supervision and support of Taleworlds", published by TaleWorlds, and released in April 2012 (Steam: 19 Apr 2012). — [Steam store, NW](https://store.steampowered.com/app/48705/Mount__Blade_Warband__Napoleonic_Wars/); [TaleWorlds news 86](https://www.taleworlds.com/en/News/86); [IndieDB, NW released](https://www.indiedb.com/games/mountblade-warband-napoleonic-wars/news/mountblade-warband-napoleonic-wars-released)

### Inferences
- In practice, VC is the more mod-friendly DLC for a non-VC (e.g., PoP) module: you may lift VC module-system code (scripts, triggers, presentations) and VC shader source with credit, but no meshes, textures or scenes.
- NW's license is "all or nothing with a key check". Code is technically available, but any reuse (even of scripts or shaders) is tied to an NW serial check.

### Gaps
- I could not read the full text of the official VC downloads page or forum thread 349080 (403). Exact wording, whether "personal use" is addressed, and the current hosting URLs are unverified.
- I found no explicit license text from Flying Squirrel itself, only the ModDB/IndieDB listing wording.
- I did not confirm whether the VC module system was updated past 2.044 to match the installed 2.072 build.

## 2. TaleWorlds' policy on DLC assets in mods (personal vs redistribution, forum rules)

### Takeaway
The standing TaleWorlds forum guidance (a thread titled "VC, NW, WFaS and the question 'Can I take some stuff from there for my mod?'") says DLC assets may not be used in Warband mods. The exceptions are VC source/shader code with credit, and NW content only behind an NW CD-key check. Using assets obtained in breach of the rules is treated as theft and can get a forum ban. No source found addresses private, never-distributed personal use.

### Cited Findings (legal/policy)
- The forum thread "VC, NW, WFaS and the question 'Can I take some stuff from there for my mod?'" reportedly says that assets you might like from one of the DLCs ("specific buildings, armouries, map icons, code improvements, bug fixes etc") may not be used in Warband mods. It restates that only VC Mod/Shader Source may go into non-VC mods (with credit), that VC binary files are off-limits, and that NW content needs an NW CD-key check in the installer. It suggests asking the devs for permission for specific assets. Search snippets only; the thread is roughly 2015–2021 vintage. — [TaleWorlds forum t434279](https://forums.taleworlds.com/index.php?threads/vc-nw-wfas-and-the-question-can-i-take-some-stuff-from-there-for-my-mod.434279/)
- TaleWorlds' updated modding guidelines (the "NO Monetization" update) reportedly say that using assets obtained in breach of the rules "will be considered theft" and can result in a permanent forum ban. Snippet only. — [TaleWorlds forum, Updated Modding Guidelines](https://forums.taleworlds.com/index.php/topic,374313.0.html)
- Third-party VC mods repeat the restriction. Tempest's ModDB page says VC binary resources are not permitted for anything other than Viking Conquest and its modules. — [ModDB, Tempest](https://www.moddb.com/mods/tempest)
- VC-based Native-launcher mods still require the DLC and add their own no-reuse terms. Dark Age 867AD says it is "based on the assets of the Viking Conquest dlc" and that its assets cannot be used in other mods without permission. — [Nexus, Dark Age 867AD](https://www.nexusmods.com/mbwarband/mods/6074); [ModDB, Dark Age 867AD](https://www.moddb.com/mods/dark-age-for-viking-conquest)
- An unofficial "TaleWorlds Product SerialKey Verifier" exists. Its page says such a checker "is required at every mod which uses NW as base, accord to the modding rules for that DLC". — [ModDB, TaleWorlds Product SerialKey Verifier](https://www.moddb.com/downloads/taleworlds-product-serialkey-verifier); [same tool on the Jiangqiao 1931 mod page](https://www.moddb.com/mods/resistance-at-nenjiang-bridge/downloads/taleworlds-product-serialkey-verifier)
- TaleWorlds' NW product page says NW cannot be played without a serial key and calls it a multiplayer expansion. — [TaleWorlds, Napoleonic Wars](https://www.taleworlds.com/en/games/napoleonicwars)

### Inferences
- These rules govern distribution and forum hosting. They are framed as forum/mod-community rules plus a download license, not as a statement about what an owner does privately on their own PC. For a never-distributed personal PoP build where the user owns both DLCs, the practical risk is low. Strictly read, though, the VC license forbids using VC binaries "in non-VC mods" without a personal-use carve-out. This is an inference, not legal advice.
- If the personal build is ever shared (Workshop, ModDB, GitHub), the safe options are (a) VC/NW-derived code and shader source with credit only, no meshes or textures; or (b) an installer/patcher that copies assets from the user's own DLC install at install time (the "requires DLC ownership" pattern). For NW, (b) would additionally need a CD-key check per the NW terms.
- The user's repo keeps its build tools in git (`tools/wbmerge/vc_import.py`, `vc_plan.py`, `dlc_scan.py`). Keeping DLC-derived binaries out of git (alongside `download/` and `backup/`) matches the above.

### Gaps
- I found no official TaleWorlds statement explicitly allowing or forbidding private, non-distributed use of DLC assets in another module.
- I could not verify the exact current wording or date of thread 434279 or the Modding Guidelines thread (403).
- The Warband EULA text was not retrieved.

## 3. Known mods/packs that port VC armor/weapons or NW firearms/uniforms into other mods

### Takeaway
I found no openly distributed, sanctioned "VC armour for Native" or "NW muskets for Native" asset pack. Precedents fall into three groups: (1) mods built on the VC module itself that therefore require the DLC (Blood Eagle, Dark Age 867AD, Tempest, the Vikings TV submod); (2) NW-based mods that bundle a serial-key verifier (Napoleon: Conquest Europe, Jiangqiao 1931); (3) mods with Brytenwalda (pre-DLC, freely licensed mod) heritage, such as A World of Ice and Fire, whose DLC requirement is disputed.

### Cited Findings
- Blood Eagle: "you need the Viking Conquest DLC in order to play it". — [Nexus, Blood Eagle](https://www.nexusmods.com/mbwarband/mods/6139); [gamepressure, Blood Eagle 4.2.5](https://www.gamepressure.com/download/mount-blade-warband-viking-conquest-blood-eagle-v425-mod/z1fde2)
- Dark Age 867AD is based on VC DLC assets, the author says it changed some shaders, and it requires the DLC. — [Nexus, Dark Age 867AD](https://www.nexusmods.com/mbwarband/mods/6074)
- Vikings TV show submod: the page has a "how to use without the VC DLC" section, but commenters say you need the DLC. These conflict. — [ModDB, Vikings TV show submod](https://www.moddb.com/mods/vikings-tv-show-submod-of-vc)
- A World of Ice and Fire: one Steam thread says it does not need the VC DLC, while another reply says its base code comes from Brytenwalda, not VC. These conflict and are old posts. — [Steam, AWOIAF need Viking Conquest?](https://steamcommunity.com/app/48700/discussions/0/1647665620940604450/); [Steam, VC mods are there any?](https://steamcommunity.com/app/48700/discussions/0/619573787482727900/?ctp=2)
- Armor Mod for VC v4.1 is a graphical armour overhaul installed on top of vanilla VC or the VC Balance Mod. It is a VC submod, not a port to Native. — [gamepressure, Armor Mod for VC 4.1](https://www.gamepressure.com/download/mount-blade-warband-viking-conquest-armor-mod-for-viking-conques/z0128a4)
- Ravens Gather (a VC overhaul) and the VC Balance Mod document per-author asset permissions (one credit notes permission "granted via both email and personal message at Taleworlds forums"). This shows the community norm of explicit permission. — [Nexus VC, Ravens Gather](https://www.nexusmods.com/mountandbladevikingconquest/mods/20); [ModDB, VC Balance Mod 10.0](https://www.moddb.com/mods/vc-balance-mod/downloads/viking-conquest-balance-mod-100)
- Napoleon: Conquest Europe (a Warband mod) ships the unofficial TaleWorlds SerialKey Verifier and publishes its source on GitHub. — [ModDB, Napoleon Conquest Europe verifier](https://www.moddb.com/mods/napoleon-conquest-europe/downloads/taleworlds-product-serialkey-verifier)
- Mount and Musket: Battalion mod mirrors the NW source code download, an example of an NW-derived mod. — [ModDB, Mount and Musket mirror](https://www.moddb.com/mods/mount-and-musket-battalion-mod/downloads/napoleonic-wars-source-code)
- NW uniform/graphics mods operate inside NW itself: Napoleonic Real War is a graphics/uniform overhaul for NW, and Napoleonic Wars Remastered notes some uniform parts (e.g., the British horse guard helmet) don't show in game. — [ModDB, Napoleonic Real War](https://www.moddb.com/mods/napoleonic-real-war); [Nexus, NW Remastered Full](https://www.nexusmods.com/mbwarband/mods/6517)
- Precedent for moving colorspec-textured content between modules: a TaleWorlds thread about moving textures from Iron Europe to Between Empires. — [TaleWorlds forum t447241](https://forums.taleworlds.com/index.php?threads/need-help-with-correcting-textures-transferred-from-iron-europe-to-between-empires.447241/)

### Inferences
- Mods that require owning the DLC do so because they are built on the DLC module, not because they copy its assets into Native. There is no visible precedent for a public PoP or Native mod shipping VC/NW meshes, which fits the license wording.
- For musket-era items in a non-NW mod, the community route is OSP (open source pack) firearms or With Fire & Sword-style OSPs rather than NW assets. Not researched in depth here.

### Gaps
- I found no specific "VC armour pack for Native/PoP" or "NW firearms OSP from NW assets" release. If one exists on the TaleWorlds forums, it could not be fetched.
- How AWOIAF obtained its VC-looking assets (Brytenwalda OSP or VC) is unresolved.

## 4. Technical specifics: shaders, module.ini differences, porting items without the shaders

### Takeaway
VC and NW both replace the engine's shader set at module level. VC ships its own `mb.fx` (compiled) plus `mbsrc.fx` source by La_Grandmaster, with seasonal, envmap-metal, fresnel and water techniques, and loads `La_Grandmasters_Shaders.brf` plus `shaders.brf`. NW ships `mb_2a.fxo`/`mb_2b.fxo` with "colorspec" techniques and loads `shaders.brf` plus `mm_shaders.brf`. Materials in VC/NW `.brf` files reference these shader names. If you port them into a module whose `mb.fx`/shader brfs lack those techniques, you get errors or fallback rendering (missing shader, wrong specular), unless you remap materials to Native shaders or bring the shader file along. Combat-related `module.ini` values also differ from Native/PoP, so ported item stats will not behave identically.

### Cited Findings (technical)
**VC `module.ini` (local install)** — local: `Modules\Viking Conquest\module.ini`
- `use_case_insensitive_mesh_searches = 1`
- `use_strict_pathfinding_for_ships = 1 #keeps ships at sea for sea-to-sea routes`
- `armor_soak_factor_against_cut = 0.8`, `_pierce = 0.65`, `_blunt = 0.65`
- `armor_reduction_factor_against_cut = 0.95`, `_pierce = 0.65`, `_blunt = 0.75`
- `missile_damage_speed_power = 6`
- `load_mod_resource = La_Grandmasters_Shaders` and `load_mod_resource = shaders #MODED`
- `operation_set_version = 1170`, `module_version = 2072`, `can_use_scene_props_in_single_player = 0`

**NW `module.ini` (local install)** — local: `Modules\Napoleonic Wars\module.ini`
- `armor_soak_factor_against_cut = 0.8`, `_pierce = 0.65`, `_blunt = 0.5`
- `armor_reduction_factor_against_cut = 1.0`, `_pierce = 0.5`, `_blunt = 0.75`
- `missile_damage_speed_power = 1.9;`
- `load_mod_resource = shaders`, `load_mod_resource = mm_shaders`
- `has_single_player = 0` (multiplayer-only module)

**Shader files (local install)**
- VC: `Resource\La_Grandmasters_Shaders.brf`, `Resource\shaders.brf`; module-root `mb.fx` (1,540,188 bytes, compiled effect binary despite the .fx extension), `mbsrc.fx` (325,358 bytes, HLSL source, 119 techniques), `fxc.exe`, `fx_configuration.h`, `low_wind_version.fx`, `postFX.fx`, plus `GLShaders`/`GLShadersOptimized` folders. — local: `Modules\Viking Conquest\`
- VC custom techniques found in `mbsrc.fx` include seasonal variants (`diffuse_no_shadow_season`, `diffuse_no_shadow_season_bump`, `simple_shading_season`, `dot3_season[_SHDW|_SHDWNVIDIA]`, `diffuse_icon_seasonal*`, `flora_season_PRESHADED`, `flora_season_grass_PRESHADED`), `envmap_metal*`, and many water techniques (`map_water_new*`, `map_water_river_new*`, `parallax_water*`, `outer_terrain_water*`, `watermap_mud*`). A `vSeason` shader constant is present, and "fresnel" appears 195 times in `mbsrc.fx`. — local: `Modules\Viking Conquest\mbsrc.fx`
- NW: `Resource\shaders.brf`, `Resource\mm_shaders.brf`, compiled `mb_2a.fxo`/`mb_2b.fxo` (no `mb.fx` source shipped), plus GLShaders folders. Colorspec techniques in `mb_2a.fxo` include `standart_skin_bump_specmap_colorspec[_high]`, `standart_noskin_bump_specmap_colorspec[_high]`, `standart_*_nobump_specmap_colorspec`, `envmap_specular_diffuse_*colorspec` and `*instanced*_colorspec`. "fresnel" does not appear. — local: `Modules\Napoleonic Wars\`
- A TaleWorlds forum thread states that colorspec shaders belong to NW/WFaS, that "there is no shader in native that reads the color from specmaps", and that ported content works if you add the shader file and `mb.fx` to your mod, or else you swap those materials to Native shaders. One poster reported no visible difference after switching to coloured specmaps. — [TaleWorlds forum t447241, Iron Europe to Between Empires textures](https://forums.taleworlds.com/index.php?threads/need-help-with-correcting-textures-transferred-from-iron-europe-to-between-empires.447241/) (snippet)
- Missing VC shader brf produces a hard error ("unable to open file: …/La_Grandmasters_Shaders.brf" reported by a player). — [Steam, VC discussion](https://steamcommunity.com/app/48700/discussions/0/611703999969221416/) (snippet; the exact URL-to-quote mapping is uncertain among the returned Steam threads)
- Shader-setting issues in VC can make iron armour glow bright white (player report, old). — [Steam, VC discussion](https://steamcommunity.com/app/48700/discussions/0/611703999969221416/) (snippet)
- A WSE2 setup guide reports "failed to load shaders" when mixing module shader folders; copying NW's GLShaders did not fix it. — [Steam guide, All-in-One WSE2](https://steamcommunity.com/sharedfiles/filedetails/?id=2682584826) (snippet)

### Inferences
- **Porting VC items into PoP (which uses its own/Native-style `mb.fx`):** VC item materials are likely to reference shaders such as `envmap_metal`, seasonal variants or other La_Grandmaster techniques. The Warband engine resolves material shader names against the module's shader brfs/`mb.fx`. If the technique is absent, expect "shader not found"-type errors or fallback rendering, so remap those materials to PoP/Native equivalents (e.g., `specular_shader_skin_bump_high`) in OpenBRF, or merge the needed techniques into PoP's shader source. Since the VC license allows reuse of VC shader source in non-VC mods with credit, merging techniques from `mbsrc.fx` into a PoP shader build is the license-clean part of the job.
- **Item stats:** VC's `missile_damage_speed_power = 6` (versus NW's 1.9; Native's default not verified here) and its different armour soak/reduction factors mean VC item damage and armour numbers are tuned for VC's combat model. Copying `item_kinds` stats 1:1 into PoP will over- or under-perform. Rebalance against PoP's `module.ini`. (Native default values were not verified in this research.)
- **NW items:** NW is `has_single_player = 0` and its firearms rely on NW multiplayer scripting (reload/volley mechanics in mission templates/scripts) plus colorspec materials. Single-player porting needs both a shader remap (colorspec to Native specmap shaders, or adding NW's shader file) and gun-behaviour code. The NW license additionally requires a CD-key check if you distribute.
- `use_strict_pathfinding_for_ships` matters only with VC's ship parties. Adding it to PoP's `module.ini` without VC's naval code has no effect (inference).

### Gaps
- I did not confirm the exact engine behaviour (error versus silent fallback) when a material's shader is missing. Community reports are anecdotal.
- I did not enumerate which VC armour materials actually use custom shaders. That needs an OpenBRF material scan of VC's `Resource\*.brf` (the user's `tools/wbmerge/brf.py` could do it).
- Native's default `module.ini` combat values were not read in this pass.

## 5. Porting VC features (sailing/naval battles, religion, reputation) into other mods

### Takeaway
I found no public project that ported VC's sailing and naval-battle system into Native or another non-VC mod. Naval-capable mods descend from Brytenwalda code (the pre-DLC mod by the same team) or are built on VC itself. The difficulty is structural: VC's naval layer spans map/party logic (ship parties, sea pathfinding flag), dedicated scenes and props, ship meshes, shaders (water techniques), and extensive scripts, triggers and presentations. Only the code portion is license-reusable outside VC.

### Cited Findings
- No port of VC naval battles to Native turned up. Steam users note VC has unique features "such as actual naval battles", while Brytenwalda "always had naval battles". A World of Ice and Fire reportedly uses naval battles and dog companions, but whether from VC or Brytenwalda code is disputed. — [Steam, VC mods are there any?](https://steamcommunity.com/app/48700/discussions/0/619573787482727900/?ctp=2); [Steam, More mods like VC](https://steamcommunity.com/app/48700/discussions/0/483367798515375210/)
- VC naval mechanics (fleet splitting near shore via "Camp", sea-battle controls) are documented in a player guide, which is useful as a behavioural spec. — [Steam guide, White Knight's VC Ship Guide](https://steamcommunity.com/sharedfiles/filedetails/?id=838952711)
- VC's sailing advantage is tunable within VC (VC Balance Mod increases the Norse sailing advantage). — [Fandom, List of mods](https://mountandblade.fandom.com/wiki/List_of_mods)
- Local install: VC's `module.ini` has `use_strict_pathfinding_for_ships = 1` (an engine flag used only by VC's ship parties), and the VC module ships many dedicated water shader techniques (see section 4). — local: `Modules\Viking Conquest\module.ini`, `mbsrc.fx`
- VC License: only source (Mod/Shader Source) may be reused in non-VC mods, so ship meshes, sails, scenes and sounds cannot be legitimately redistributed in a PoP-based mod. — [TaleWorlds forum t349080](https://forums.taleworlds.com/index.php?threads/module-source-dowload-license-and-rules.349080/) (snippet); [Steam appofficialsite](https://store.steampowered.com/appofficialsite/321300) (snippet)

### Inferences
- Religion and reputation (Christian/pagan religion and honour/"reputation" systems in VC) are pure module-system code (troop/party slots, scripts, dialogues, presentations). They are the most portable VC features technically and license-wise. They still need a careful merge with PoP's own faction, slot and troop indices, which conflicts heavily with PoP's large module system. This is an inference; I found no port precedent.
- Naval combat is the hardest: it needs new map logic (ship parties, coastal/sea terrain handling with the strict pathfinding flag), boarding/sea-battle scenes and mission templates, ship scene props and meshes (not licensed for reuse), and water shaders. PoP's world map is not designed for sea lanes. Realistically, a personal build would need to either reference the user's own VC install for ship assets (personal use only) or recreate them from OSP.
- Several of these features also depend on VC's tweaked `module.ini` and engine flags (see section 4), so code alone won't reproduce VC behaviour.

### Gaps
- I found no forum thread documenting an attempted VC naval port, its failure modes, or effort estimates (forums were unreachable for full reads).
- I did not verify which exact VC scripts implement religion and reputation, or their size. That needs a grep of the VC module system source (not in the local install; only the compiled `.txt` files are present).

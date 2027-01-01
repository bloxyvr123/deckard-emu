# Game compatibility

Games tested on the headset itself, not streamed from a PC. Results are from
[Stearlight OS](https://github.com/amichyrpi/stearlight), mostly on Quest 2, unless a note says otherwise.
A game that is missing here has not been tested.

**5** verified · **3** playable · **5** unsupported

## <img src="https://cdn.steamstatic.com/steamcommunity/public/images/steamworks_docs/english/verified_50.png" alt="" height="24"> Verified

Plays well.

| | Game | Notes |
| :--- | :--- | :--- |
| <img src="https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/504230/library_600x900.jpg" alt="Celeste cover" width="62"> | [Celeste](https://store.steampowered.com/app/504230/) | Runs at a stable 60 FPS. |
| <img src="https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/698780/library_600x900.jpg" alt="Doki Doki Literature Club! cover" width="62"> | [Doki Doki Literature Club!](https://store.steampowered.com/app/698780/) | Story, laser controls and music work on Quest 2 with the Linux build through FEX and software rendering. |
| <img src="https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/2386250/library_600x900.jpg" alt="It gets so lonely here cover" width="62"> | [It gets so lonely here](https://store.steampowered.com/app/2386250/) | Story, Quest controller input and music tested on Quest 2 with native ARM64 Ren'Py and Adreno GPU rendering. |
| <img src="https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/2530470/library_600x900.jpg" alt="Garden of Witches cover" width="62"> | [Garden of Witches](https://store.steampowered.com/app/2530470/) | Local gameplay, picture, Quest gamepad controls and music confirmed on Quest 2. Startup is slow. |
| <img src="https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/2370570/library_600x900.jpg" alt="Standable: Full Body Estimation cover" width="62"> | [Standable: Full Body Estimation](https://store.steampowered.com/app/2370570/) | Tracker startup, settings, single dock icon and closing settings while trackers remain active confirmed on Quest 2. [Setup and limitations](docs/standable.md). |

## <img src="https://cdn.steamstatic.com/steamcommunity/public/images/steamworks_docs/english/playable_50_1.png" alt="" height="24"> Playable

Works, with slowdowns or other problems.

| | Game | Notes |
| :--- | :--- | :--- |
| <img src="https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/667970/library_600x900.jpg" alt="VTOL VR cover" width="62"> | [VTOL VR](https://store.steampowered.com/app/667970/) | Launches at 10 to 15 FPS. |
| <img src="https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/4122860/8f691d5b98ceec7c22bc2c15fe926f93f41df5b4/library_capsule.jpg" alt="Z.A.T.O. // I Love the World and Everything In It cover" width="62"> | [Z.A.T.O. // I Love the World and Everything In It](https://store.steampowered.com/app/4122860/) | Story, Quest controller input and music work with native ARM64 Ren'Py and Adreno GPU rendering. Menus and transitions remain slow. |
| <img src="https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/1701130/library_600x900.jpg" alt="GRAB cover" width="62"> | [GRAB](https://store.steampowered.com/app/1701130/) | Launches and supports gameplay; performance and feature coverage may vary. |

## <img src="https://cdn.steamstatic.com/steamcommunity/public/images/steamworks_docs/english/unsupported_50.png" alt="" height="24"> Unsupported

Does not start, or cannot be played.

| | Game | Notes |
| :--- | :--- | :--- |
| <img src="https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/438100/library_600x900.jpg" alt="VRChat cover" width="62"> | [VRChat](https://store.steampowered.com/app/438100/) | Game will not launch due to anti-cheat / Lepton compatibility issues. |
| <img src="https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/620980/library_600x900.jpg" alt="Beat Saber cover" width="62"> | [Beat Saber](https://store.steampowered.com/app/620980/) | Standalone play is unsupported on Stearlight OS. |
| <img src="https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/753640/library_600x900.jpg" alt="Outer Wilds cover" width="62"> | [Outer Wilds](https://store.steampowered.com/app/753640/) | Standalone play is unsupported on Quest 2: rendering can freeze, and loading a save exhausts memory with the full SteamVR interface. |
| <img src="https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/1598780/library_600x900.jpg" alt="Silly Polly Beast cover" width="62"> | [Silly Polly Beast](https://store.steampowered.com/app/1598780/) | Standalone launch is unreliable on Quest 2: startup hangs or closes during scene loading. |
| <img src="https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/584400/library_600x900.jpg" alt="Sonic Mania cover" width="62"> | [Sonic Mania](https://store.steampowered.com/app/584400/) | Installation gets stuck on the SteamOS loading screen and does not complete. May require additional FEX/Proton configuration. [Issue #30](https://github.com/amichyrpi/stearlight/issues/30). |

## Add a game

See [Contributing](CONTRIBUTING.md#add-a-game-to-the-list). This page is generated from
`games.json`, so edit that file instead.

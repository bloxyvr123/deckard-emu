# Contributing

Bug reports, game results and fixes are all welcome.

## Report a game

1. Check the [game list](STANDALONE_COMPATIBILITY.md) first.
2. Launch the game, then collect its logs:

   ```sh
   python post_process/quest/quest-tool.py logs APPID
   ```

3. Open an issue with what the tool printed, your headset model, whether the headset
   is rooted, and what you saw. A video helps.

Review log files before sharing them. They can include account names and network details.

## Add a game to the list

Only add results you have seen on a headset. Edit [games.json](games.json):

| Status | Meaning |
| --- | --- |
| `verified` | Plays well from start to finish of a normal session |
| `playable` | Works, with slowdowns or other problems |
| `unsupported` | Does not start, or cannot be played |
| `unknown` | Partly tested |

Say which headset you used in `notes`, then refresh the list:

```sh
python generate_compatibility.py
```

## Change the code

- Keep each pull request to one fix or feature.
- Prefer fixes that help many games over fixes for one.
- Do not modify files of online games. They may check them, and players could be banned.
- Do not add anything that bypasses anti-cheat or copy protection.
- Add a test, and say whether you tried the change on a headset.
- If AI wrote part of the change, say so.

Run the checks before opening a pull request. They need Linux, JDK 17 and the packages
listed in the [build workflow](.github/workflows/build.yml):

```sh
git submodule update --init
bash build_files/quest/check.sh
```

Fixes that are not specific to this version may be worth sending to
[Stearlight OS](https://github.com/amichyrpi/stearlight) too. It has its own contribution rules.

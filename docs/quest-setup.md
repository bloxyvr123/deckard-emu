# Setup and help

- [Play a game on the headset](#play-a-game-on-the-headset)
- [Fix a game that will not start](#fix-a-game-that-will-not-start)
- [Change a game's settings](#change-a-games-settings)
- [Sign in to Steam](#sign-in-to-steam)
- [Stream from a PC](#stream-from-a-pc)
- [Use Touch controllers as a gamepad](#use-touch-controllers-as-a-gamepad)
- [Make text easier to read](#make-text-easier-to-read)
- [Report a Chromium failure](#report-a-chromium-failure)

One APK supports Quest 2, Quest 3 and Quest 3S. Most testing has been on Quest 2.
Turn off the headset's battery saver for smoother VR.

The commands below need Python 3, Android platform-tools and the Quest connected by
USB. Run them from this repository's folder.

## Play a game on the headset

Install the game in Steam and launch it. Linux games need no extra steps. For a
Windows game, or one that also has an Android version:

1. Open the game's **Properties > Compatibility**.
2. Force a **Proton ARM64** version and let the download finish.
3. Quit Stearlight completely, open it again, and launch the game.

The first launch can take several minutes.

## Fix a game that will not start

Find the app ID, launch the game, then collect its logs:

```sh
python post_process/quest/quest-tool.py games
python post_process/quest/quest-tool.py logs APPID
```

The second command explains known problems and saves the logs in
`stearlight-logs-APPID`. Do this before restarting Stearlight, which clears them. If it
finds nothing, record more detail, launch again, and collect the logs once more:

```sh
python post_process/quest/quest-tool.py set APPID debug=1
```

Turn this off afterwards with `debug=`, because it slows loading. Review the logs
before sharing them: they can include account names.

## Change a game's settings

```sh
python post_process/quest/quest-tool.py set APPID size=1280x720 fps=72
```

| Setting | Values | Effect |
| --- | --- | --- |
| `size` | `960x540` to `1920x1080` | Window resolution. Larger is sharper but slower |
| `fps` | `15` to `120` | Window frame rate limit |
| `mode` | `auto`, `vr`, `flat` | Use if a Windows game opens the wrong way |
| `profile` | `0`, `1` | `0` turns off the built-in game adjustments |
| `debug` | `0`, `1` | `1` records Windows and OpenXR errors |

Leave a value empty, such as `fps=`, to clear it. Use `default` instead of an app ID to
change every game. Settings apply the next time the game starts; Steam launch options
take precedence.

## Sign in to Steam

Choose **More Options…** on the sign-in panel for a QR code or password.
To approve sign-in from your phone instead, open the Steam mobile app, go to
**Steam Guard**, select the gear icon, then **Log in to Steam Frame**. Approve only if
the picture matches the one in your headset.

If sign-in keeps returning to the login screen, include `steamui_login.txt` and
`bootstrap_log.txt` from `files/rootfs/opt/steam/logs` in your report.

## Stream from a PC

On the PC, open **Steam → Settings → Remote Play** and enable Remote Play.
Keep Steam running, sign in to the same Steam account on both devices, and
start with the PC and Quest on the same local network. Install the game on the
PC, then select that PC as the launch source in the headset.

For VR streaming, install SteamVR on the PC and launch the game in VR mode.
A direct USB cable also needs the USB networking setup described in the
[runtime documentation](../packages/quest-runtime/README.md); connecting an
ADB cable alone does not establish a streaming network.

Valve provides [Remote Play setup and troubleshooting](https://help.steampowered.com/en/faqs/view/0689-74B8-92AC-10F2)
and [network troubleshooting](https://help.steampowered.com/en/faqs/view/3E3D-BE6B-787D-A5D2).

If Steam says all apps are filtered out, clear the library search and review
the active library filters. Check that the selected source is the PC for
streamed games. Please report the exact message and take a screenshot that
includes the filters and source selector. This message alone does not identify
a decoder or network failure, and clearing filters does not make every game
compatible with local Quest execution.

## Use Touch controllers as a gamepad

For a physical Bluetooth gamepad, pair and connect it in **Horizon Settings →
Bluetooth**, then return to Stearlight. Steam's VR-controller **Pair** dialog
does not pair Android gamepads. The connected physical controller is forwarded
to Steam and supported local SDL2 games automatically; the Touch-specific
gamepad button is not needed. One physical gamepad is supported at a time.

Launch a game and select **gamepad input** on its window. Both Touch controllers
must be awake. Gamepad mode and laser interaction are separate input modes.

| Touch input | Gamepad input |
| --- | --- |
| Right A / B | A / B |
| Left X / Y | X / Y |
| Left / right stick | Left / right stick |
| Left / right trigger | LT / RT |
| Left / right grip | LB / RB |
| Left grip + left stick click | View |
| Right grip + right stick click | Menu |

Streamed games use Steam Input's configuration. The local fallback supports
SDL2 games, including Celeste; it does not cover SDL3 or every input API.
See the [runtime documentation](../packages/quest-runtime/README.md) for details.

## Make text easier to read

Use Steam's move and resize controls to bring the window closer or make it
larger. Chromium also supports **Ctrl + +** to zoom a page when a keyboard is
available. The app requests 1832 × 1920 per eye on Quest 2 and Quest 3S,
2064 × 2208 on Quest 3, and 72 Hz. For a local 2D game, also try a larger
[`size` setting](#change-a-games-settings).

## Report a Chromium failure

State whether only Chromium closes, the desktop closes, or the entire Quest
app exits. Include the APK release, Quest model, Horizon OS version, page or
action that triggers it, and whether other desktop apps were open.

To capture a launch error, close Chromium and open Konsole in KDE, then run:

```sh
/opt/quest/chromium-launcher.sh https://example.org > "$HOME/chromium-launch.log" 2>&1
```

Reproduce the problem, then inspect `chromium-launch.log` in your home folder.
For a whole-app exit, a developer can also capture Android's crash log with
`adb logcat -b crash -d` after reconnecting the Quest. Review logs before
sharing them: they can include browsing addresses and device information.
Keep the browser profile in place; deleting it removes useful reproduction
state and may remove saved browser data.

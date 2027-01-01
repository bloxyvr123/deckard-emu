<h1 align="center">Deckard Emu</h1>

<p align="center"><strong>Run the Steam Frame's software on a Meta Quest.</strong></p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="STANDALONE_COMPATIBILITY.md">Game list</a> ·
  <a href="docs/quest-setup.md">Setup and help</a> ·
  <a href="CONTRIBUTING.md">Contribute</a>
</p>

<p align="center">
  <img src="assets/celeste-passthrough-2026-10-13.png" alt="Celeste in a window over Quest passthrough" width="760"><br>
  <sub>Celeste running on a Quest. Screenshot from Stearlight OS.</sub>
</p>

Deckard Emu is a modified version of [Stearlight OS](https://github.com/amichyrpi/stearlight)
by Amory Hen, with a focus on getting more games running. "Deckard" was Valve's
codename for the Steam Frame. Despite the name, this is not a hardware emulator: it runs
Valve's ARM64 SteamVR, Steam and desktop inside a Quest app. The app is still
called **Stearlight OS** on the headset.

> [!WARNING]
> This is experimental, unofficial software, and you sign in with your real Steam
> account. The changes listed below have passed automated tests but have **not been
> confirmed on a headset yet**.

## What it does

- Runs Linux and Windows games from your Steam library on the headset, flat or VR
- Streams flat and VR games from a PC
- Shows games in movable windows, with passthrough
- Supports Touch controllers, hand tracking and Bluetooth gamepads
- Includes the Steam Frame's desktop mode
- Works without root; rooted headsets can use a faster mode

It supports Quest 2, Quest 3 and Quest 3S.

## What this version changes

| Change | Why |
| --- | --- |
| Every flat Windows game opens in a window | Only two did before; the rest ran invisibly |
| Shared setup for Windows VR games | Only VTOL VR had one |
| Proton is ready as soon as Steam installs it | It needed a restart before |
| Per-game window size, frame rate and mode | No typing launch options in VR |
| A PC tool that explains failed launches | A failed launch often just looks stuck |

## Install

You need a Quest in [developer mode](https://developers.meta.com/horizon/documentation/native/android/mobile-device-setup/),
a USB cable, and a PC with Python 3 and
[Android platform-tools](https://developer.android.com/tools/releases/platform-tools) (`adb`).

1. Download `stearlight-quest.apk` from the newest
   [release](https://github.com/bloxyvr123/deckard-emu/releases) and install it:

   ```sh
   adb install -r stearlight-quest.apk
   ```

   > [!WARNING]
   > If `adb` reports `INSTALL_FAILED_UPDATE_INCOMPATIBLE`, an app with a different
   > signature is installed, such as the original Stearlight OS. You need to
   > uninstall it first, which **deletes its Steam sign-in and installed games**:
   > `adb uninstall net.stearlight.quest`

2. Open **Stearlight OS** on the headset, accept every permission, and sign in to
   Steam. The first start is slow because it unpacks an operating system.

To keep an existing Stearlight install instead, download this repository and add only
this version's game launchers, then restart Stearlight. Repeat this after updating it:

```sh
python post_process/quest/quest-tool.py update
```

The PC tool needs this repository too, so download it if you want help with games that
will not start.

## Will my game run?

| Type of game | What to expect |
| --- | --- |
| Small 2D Linux or Windows games | The best place to start |
| Windows VR games | Experimental. VTOL VR runs at 10 to 15 FPS |
| Large games | May run out of memory, especially on Quest 2 |
| Games with strict anti-cheat, such as VRChat | No. Stream them from a PC |
| Android-only games | No |

See the [game list](STANDALONE_COMPATIBILITY.md) for tested titles. If a game has both
Android and Windows versions, such as Gorilla Tag, choose a **Proton ARM64** version
in **Properties > Compatibility**. Gorilla Tag is not confirmed working yet.

## A game won't start

With the Quest connected, find the game's app ID and check its last launch:

```sh
python post_process/quest/quest-tool.py games
python post_process/quest/quest-tool.py logs APPID
```

The tool says what went wrong when it recognizes the problem. The
[setup guide](docs/quest-setup.md) covers settings, streaming, controllers and more.

## Build it yourself

The **Quest APK** GitHub workflow builds the full app for pull requests and for pushes
to `main`. To publish one, run the **Release a build** workflow with the number from
that run's web address and a new version. See the
[build guide](packages/quest-runtime/README.md#building-the-apk) for local builds and signing.

| Folder | Contents |
| --- | --- |
| `packages/quest-runtime/app` | The Android app: tracking, display, audio, device access |
| `packages/quest-runtime/linux` | The Linux side: SteamVR driver, graphics, game launchers |
| `build_files/quest` | Builds the Linux system and the APK contents |
| `post_process/quest` | Packaging and PC tools |
| `packages/windows-runtime` | Archived PC virtual machine, no longer maintained |

The [runtime notes](packages/quest-runtime/README.md) explain how it all works.

## Credits and license

Almost all of this project is the work of
[Amory Hen and the Stearlight contributors](https://github.com/amichyrpi/stearlight/graphs/contributors),
who also thank [matmon3](https://github.com/matmon3) and [jiink](https://github.com/jiink)
for Quest 3 support. To support the original project, visit
[Stearlight OS](https://github.com/amichyrpi/stearlight).

The code is under [FSL-1.1-ALv2](LICENSE.md): you can use, change and share it, but not
in a competing commercial product. Each version becomes Apache 2.0 two years after
release. Steam, SteamVR, Steam Frame and related assets belong to Valve. This project is not affiliated with
Valve, Meta or Stearlight.

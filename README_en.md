<div align="center">

<img src="Compressor.ico" width="80" alt="icon"/>

# Video Compressor by BigFloppa9

**Batch video compressor with hardware acceleration**

[![Release](https://img.shields.io/github/v/release/BigFloppa9/video-compressor?style=flat-square&color=8000ff)](../../releases/latest)
[![Platform](https://img.shields.io/badge/platform-Windows-blue?style=flat-square)](../../releases/latest)
[![Python](https://img.shields.io/badge/python-3.10+-brightgreen?style=flat-square)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-orange?style=flat-square)](LICENSE)

**🌍 Language:** [Русский](README.md) · **English**

[**⬇ Download latest release**](../../releases/latest) · [Report a bug](../../issues) · [Request a feature](../../issues)

</div>

---

## Screenshot

<div align="center">
<img src="Screenshot.png" width="500" alt="App screenshot"/>
</div>

---

## What is this

A GUI application for **batch video compression** using hardware GPU encoders. It takes all videos from the Input folder, compresses them with the selected preset and saves results to Output. No command lines — just pick folders, pick a preset, press the button.

---

## Features

- 🎬 **Batch processing** — all videos in a folder in one run
- ⚡ **Hardware encoding** — NVIDIA NVENC, Intel QSV, AMD AMF
- 🎛️ **13 presets** — HEVC and AV1, from light to heavy compression
- 📦 **MKV / MOV / MP4** output — auto-switches to MKV when AV1 is selected (MOV never supports AV1, MP4 works with a compatibility warning)
- 🌙 **Dark and light theme**
- 🌍 **Russian and English** UI (auto-detected)
- 📊 **Real-time progress** — fps, speed, elapsed and remaining time (updates every second)
- 📁 **Flexible folders** — any paths, protection from system directories; Input/Output are only created when you press Compress, if they don't already exist
- 💾 **Result summary** — size before/after, total time

---

## Output formats

| Format | AV1 | Notes |
|--------|-----|-------|
| **MKV** | ✅ | Universal container, recommended default for AV1 |
| **MOV** | ❌ | Apple/QuickTime, convenient for editing (DaVinci Resolve, Premiere, Final Cut) |
| **MP4** | ⚠️ | Works, but not every player/device supports it — default for non-AV1 codecs |

> Selecting an AV1 preset auto-switches the format to MKV; switching back to HEVC restores your previous choice.

---

## Supported codecs

| Group | Codec | Requirements |
|-------|-------|--------------|
| **HEVC · NVIDIA** | H.265 via NVENC | NVIDIA GTX 900 or newer |
| **AV1 · NVIDIA RTX 40/50** | AV1 via NVENC | NVIDIA RTX 4000/5000 series |
| **HEVC · Intel QSV** | H.265 via Quick Sync | Intel Core 6th gen+ |
| **HEVC · AMD AMF** | H.265 via AMF | AMD Radeon RX 400+ (discrete only) |

---

## Quick start

### Ready-to-use build (recommended)

1. Download the latest release from **[Releases](../../releases/latest)**
2. Run `VideoCompressor.exe`

> **ffmpeg is already bundled** — nothing else to install.

### Building the .exe from source

Built with a single command via `build.bat` (PyInstaller under the hood):

```bash
build.bat
```

The script installs PyInstaller automatically if it's missing, builds `VideoCompressor.exe` (`--onefile --windowed`, with the icon and `ffmpeg.exe` bundled in), and cleans up `build/`, `dist/`, and the `.spec` file afterward.

**Before running it**, make sure `Compressor.ico` and `ffmpeg.exe` sit next to `compres_gui.py` — the script picks them up from the same folder. The finished `VideoCompressor.exe` lands in the project root.

### Running from source

**Requirements:** Python 3.10+, Windows

```bash
git clone https://github.com/BigFloppa9/video-compressor.git
cd video-compressor
pip install PyQt6
python compres_gui.py
```

> `run.bat` checks for Python and PyQt6, installs missing dependencies automatically.

---

## Project structure

```
video-compressor/
├── compres_gui.py      # Main application code
├── run.bat             # Launcher for running from source
├── build.bat           # Builds the .exe (PyInstaller)
├── Compressor.ico      # App icon
├── ffmpeg.exe          # ffmpeg next to exe (not in repo, included in release)
├── Input/              # Input video folder (created when you press Compress, if missing)
└── Output/             # Output folder (created when you press Compress, if missing)
```

---

## Presets

<details>
<summary><b>HEVC · NVIDIA</b> (GTX 900+)</summary>

| Preset | CQ | Description |
|--------|----|-------------|
| Light ⭐ | 26 | Near-original quality, universal compatibility |
| Balanced | 32 | Smaller file, slightly lower quality |
| Heavy | 38 | Maximum space saving |

</details>

<details>
<summary><b>AV1 · NVIDIA RTX 40/50</b></summary>

| Preset | CQ | Description |
|--------|----|-------------|
| Light ⭐ | 42 | Better than HEVC at same quality |
| SDR Balanced | 34 | Better quality, larger file |
| HDR Balanced | 28 | HDR source only |
| Anime | 30 | Optimized for anime and cartoons |
| Film 4K→1440p | 32 | Downscale 4K to 1440p via Lanczos |
| Heavy | 52 | Extreme compression |

</details>

<details>
<summary><b>HEVC · Intel QSV</b> (Core 6th gen+)</summary>

| Preset | QP | Description |
|--------|----|-------------|
| Light ⭐ | 26 | For systems without discrete NVIDIA/AMD |
| Balanced | 32 | Smaller file |

</details>

<details>
<summary><b>HEVC · AMD AMF</b> (Radeon RX 400+)</summary>

| Preset | QP | Description |
|--------|----|-------------|
| Light ⭐ | 26 | Hardware encoding on AMD GPU |
| Balanced | 32 | Smaller file |

> ⚠️ AMD integrated graphics (APU) is NOT supported — discrete GPU only.

</details>

---

## License

MIT — do whatever you want, keep the author credit.

---

<div align="center">
  <sub>Made with 💜 by BigFloppa9</sub>
</div>

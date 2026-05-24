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

## What is this

A GUI application for **batch video compression** using hardware GPU encoders. It takes all videos from the Input folder, compresses them with the selected preset and saves results to Output. No command lines — just pick folders, pick a preset, press the button.

---

## Features

- 🎬 **Batch processing** — all videos in a folder in one run
- ⚡ **Hardware encoding** — NVIDIA NVENC, Intel QSV, AMD AMF
- 🎛️ **13 presets** — HEVC and AV1, from light to heavy compression
- 🌙 **Dark and light theme**
- 🌍 **Russian and English** UI (auto-detected)
- 📊 **Real-time progress** — fps, speed, elapsed time per file
- 📁 **Flexible folders** — any paths, protection from system directories
- 💾 **Result summary** — size before/after, total time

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
├── Compressor.ico      # App icon
├── ffmpeg.exe          # ffmpeg next to exe (not in repo, included in release)
├── Input/              # Input video folder (created on first run)
└── Output/             # Output folder (created on first run)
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

## Building from source into .exe

Uses [auto-py-to-exe](https://github.com/brentvollebregt/auto-py-to-exe):

```bash
pip install auto-py-to-exe
auto-py-to-exe
```

Settings:
- **Script:** `compres_gui.py`
- **One File** — single executable
- **Window Based** — no console window
- **Icon:** `Compressor.ico`
- **Additional files:** `Compressor.ico` → `.` and `ffmpeg.exe` → `.`

---

## License

MIT — do whatever you want, keep the author credit.

---

<div align="center">
  <sub>Made with 💜 by BigFloppa9</sub>
</div>

<div align="center">

<img src="Compressor.ico" width="80" alt="icon"/>

# Video Compressor by BigFloppa9

**Пакетный компрессор видео с аппаратным ускорением**

[![Release](https://img.shields.io/github/v/release/BigFloppa9/video-compressor?style=flat-square&color=8000ff)](../../releases/latest)
[![Platform](https://img.shields.io/badge/platform-Windows-blue?style=flat-square)](../../releases/latest)
[![Python](https://img.shields.io/badge/python-3.10+-brightgreen?style=flat-square)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-orange?style=flat-square)](LICENSE)

**🌍 Язык / Language:** **Русский** · [English](README_en.md)

[**⬇ Скачать последнюю версию**](../../releases/latest) · [Сообщить об ошибке](../../issues) · [Предложить функцию](../../issues)

</div>

---

## Скриншот

<div align="center">
<img src="Screenshot.png" width="500" alt="Скриншот программы"/>
</div>

---

## Что это

GUI-приложение для **пакетного сжатия видео** через аппаратные энкодеры GPU. Берёт все видео из папки Input, сжимает их выбранным пресетом и сохраняет в Output. Никаких командных строк — просто выбрал папки, выбрал пресет, нажал кнопку.

---

## Возможности

- 🎬 **Пакетная обработка** — все видео из папки за один запуск
- ⚡ **Аппаратное кодирование** — NVIDIA NVENC, Intel QSV, AMD AMF
- 🎛️ **13 пресетов** — HEVC и AV1, от лёгкого до сильного сжатия
- 📦 **MKV / MOV / MP4** на выбор — с автопереключением на MKV при выборе AV1 (MOV не поддерживает AV1 совсем, MP4 — с предупреждением о совместимости)
- 🌙 **Тёмная и светлая тема**
- 🌍 **Русский и английский** язык (определяется автоматически)
- 📊 **Прогресс в реальном времени** — fps, скорость, прошедшее и оставшееся время (обновляется каждую секунду)
- 📁 **Гибкие папки** — любые пути, защита от системных директорий; Input/Output создаются только при нажатии «Сжать», если их ещё нет
- 💾 **Итоговая статистика** — размер до/после, время работы

---

## Форматы вывода

| Формат | AV1 | Заметки |
|--------|-----|---------|
| **MKV** | ✅ | Универсальный контейнер, рекомендуется по умолчанию для AV1 |
| **MOV** | ❌ | Apple/QuickTime, удобен для монтажа (DaVinci Resolve, Premiere, Final Cut) |
| **MP4** | ⚠️ | Работает, но поддерживают не все плееры/устройства — по умолчанию для остальных кодеков |

> При выборе AV1-пресета формат автоматически переключается на MKV; при возврате на HEVC — восстанавливается предыдущий выбор.

---

## Поддерживаемые кодеки

| Группа | Кодек | Требования |
|--------|-------|------------|
| **HEVC · NVIDIA** | H.265 via NVENC | NVIDIA GTX 900 или новее |
| **AV1 · NVIDIA RTX 40/50** | AV1 via NVENC | NVIDIA RTX 4000/5000 серии |
| **HEVC · Intel QSV** | H.265 via Quick Sync | Intel Core 6го поколения+ |
| **HEVC · AMD AMF** | H.265 via AMF | AMD Radeon RX 400+ (дискретная) |

---

## Быстрый старт

### Готовая сборка (рекомендуется)

1. Скачай последний релиз на странице **[Releases](../../releases/latest)**
2. Запусти `VideoCompressor.exe`

> **ffmpeg уже включён** в сборку — ничего дополнительно устанавливать не нужно.

### Сборка в .exe из исходников

Собирается одной командой через `build.bat` (PyInstaller под капотом):

```bash
build.bat
```

Скрипт сам поставит PyInstaller, если его ещё нет, соберёт `VideoCompressor.exe` (`--onefile --windowed`, с иконкой и вшитым `ffmpeg.exe`) и подчистит за собой `build/`, `dist/` и `.spec`-файл.

**Перед запуском** убедись, что рядом с `compres_gui.py` лежат `Compressor.ico` и `ffmpeg.exe` — скрипт берёт их из той же папки. Готовый `VideoCompressor.exe` появится там же, в корне проекта.

### Запуск из исходников

**Требования:** Python 3.10+, Windows

```bash
git clone https://github.com/BigFloppa9/video-compressor.git
cd video-compressor
pip install PyQt6
python compres_gui.py
```

> `run.bat` проверяет наличие Python и PyQt6, при необходимости устанавливает зависимости автоматически.

---

## Структура проекта

```
video-compressor/
├── compres_gui.py      # Основной код
├── run.bat             # Запуск из исходников
├── build.bat           # Сборка в .exe (PyInstaller)
├── Compressor.ico      # Иконка
├── ffmpeg.exe          # ffmpeg рядом с exe (не в репозитории, есть в релизе)
├── Input/              # Папка входящих видео (создаётся при нажатии «Сжать», если её нет)
└── Output/             # Папка результатов (создаётся при нажатии «Сжать», если её нет)
```

---

## Пресеты

<details>
<summary><b>HEVC · NVIDIA</b> (GTX 900+)</summary>

| Пресет | CQ | Описание |
|--------|----|----------|
| Light — лёгкий ⭐ | 26 | Близко к оригиналу, универсальная совместимость |
| Balanced — сбалансированный | 32 | Меньше размер, качество чуть ниже |
| Heavy — сильное сжатие | 38 | Максимальная экономия места |

</details>

<details>
<summary><b>AV1 · NVIDIA RTX 40/50</b></summary>

| Пресет | CQ | Описание |
|--------|----|----------|
| Light — лёгкий ⭐ | 42 | Лучше HEVC по соотношению размер/качество |
| SDR Balanced | 34 | Выше качество, крупнее файл |
| HDR Balanced | 28 | Только для HDR-исходников |
| Anime | 30 | Оптимизирован для аниме и мультиков |
| Film 4K→1440p | 32 | Даунскейл с 4K до 1440p (Lanczos) |
| Heavy | 52 | Экстремальное сжатие |

</details>

<details>
<summary><b>HEVC · Intel QSV</b> (Core 6th gen+)</summary>

| Пресет | QP | Описание |
|--------|----|----------|
| Light — лёгкий ⭐ | 26 | Для систем без дискретной NVIDIA/AMD |
| Balanced | 32 | Меньше размер |

</details>

<details>
<summary><b>HEVC · AMD AMF</b> (Radeon RX 400+)</summary>

| Пресет | QP | Описание |
|--------|----|----------|
| Light — лёгкий ⭐ | 26 | Аппаратное кодирование на AMD GPU |
| Balanced | 32 | Меньше размер |

> ⚠️ Встроенная графика AMD (APU) не поддерживается — только дискретная карта.

</details>

---

## Лицензия

MIT — делай что хочешь, оставь упоминание автора.

---

<div align="center">
  <sub>Сделано с 💜 by BigFloppa9</sub>
</div>

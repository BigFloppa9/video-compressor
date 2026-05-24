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

## Что это

GUI-приложение для **пакетного сжатия видео** через аппаратные энкодеры GPU. Берёт все видео из папки Input, сжимает их выбранным пресетом и сохраняет в Output. Никаких командных строк — просто выбрал папки, выбрал пресет, нажал кнопку.

---

## Возможности

- 🎬 **Пакетная обработка** — все видео из папки за один запуск
- ⚡ **Аппаратное кодирование** — NVIDIA NVENC, Intel QSV, AMD AMF
- 🎛️ **13 пресетов** — HEVC и AV1, от лёгкого до сильного сжатия
- 🌙 **Тёмная и светлая тема**
- 🌍 **Русский и английский** язык (определяется автоматически)
- 📊 **Прогресс в реальном времени** — fps, скорость, время на файл
- 📁 **Гибкие папки** — любые пути, защита от системных директорий
- 💾 **Итоговая статистика** — размер до/после, время работы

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
├── Compressor.ico      # Иконка
├── ffmpeg.exe          # ffmpeg рядом с exe (не в репозитории, есть в релизе)
├── Input/              # Папка входящих видео (создаётся при первом запуске)
└── Output/             # Папка результатов (создаётся при первом запуске)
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

## Сборка из исходников в .exe

Используется [auto-py-to-exe](https://github.com/brentvollebregt/auto-py-to-exe):

```bash
pip install auto-py-to-exe
auto-py-to-exe
```

Настройки:
- **Script:** `compres_gui.py`
- **One File** — один исполняемый файл
- **Window Based** — без консоли
- **Icon:** `Compressor.ico`
- **Additional files:** `Compressor.ico` → `.` и файл `ffmpeg.exe` → `.`

---

## Лицензия

MIT — делай что хочешь, оставь упоминание автора.

---

<div align="center">
  <sub>Сделано с 🖤 by BigFloppa9</sub>
</div>

import sys
import subprocess
import shutil
import json
import winreg
from pathlib import Path
from datetime import datetime
from typing import Optional

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QComboBox, QFrame, QDialog,
    QScrollArea, QCheckBox, QMessageBox, QFileDialog, QProgressBar,
    QSizePolicy, QTextEdit, QButtonGroup
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QSize, QByteArray
from PyQt6.QtGui import QFont, QIcon, QPainter
from PyQt6.QtSvgWidgets import QSvgWidget
from PyQt6.QtSvg import QSvgRenderer

PRESETS = {
    "hevc": {
        "group": "HEVC · NVIDIA",
        "name_ru": "Balanced — сбалансированный",
        "name_en": "Balanced",
        "desc_ru": "H.265 (HEVC) через NVENC. CQ 26 — близко к оригиналу.\nСовместим почти везде: телевизоры, телефоны, плееры.\nАудио копируется без изменений.\n\n⚡ Требует: NVIDIA GTX 900 или новее\nИспользуй: универсальный вариант на каждый день.",
        "desc_en": "H.265 (HEVC) via NVENC. CQ 26 — near-original quality.\nCompatible almost everywhere: TVs, phones, players.\nAudio copied without changes.\n\n⚡ Requires: NVIDIA GTX 900 or newer\nUse: universal everyday option.",
        "suffix": "_hevc",
        "args": ["-c:v","hevc_nvenc","-preset","p6","-tune","hq","-rc","vbr","-cq","26","-spatial_aq","1","-temporal_aq","1","-rc-lookahead","32","-b_ref_mode","middle","-pix_fmt","yuv420p","-c:a","copy"],
        "no_mp4": False,
    },
    "light": {
        "group": "HEVC · NVIDIA",
        "name_ru": "Light — лёгкий",
        "name_en": "Light",
        "desc_ru": "H.265 (HEVC) через NVENC. CQ 32 — файл меньше, качество чуть ниже.\nСубтитры сохраняются.\n\n⚡ Требует: NVIDIA GTX 900 или новее\nИспользуй: когда важен размер, качество не критично.",
        "desc_en": "H.265 (HEVC) via NVENC. CQ 32 — smaller file, slightly lower quality.\nSubtitles preserved.\n\n⚡ Requires: NVIDIA GTX 900 or newer\nUse: when file size matters more than quality.",
        "suffix": "_hevc_light",
        "args": ["-c:v","hevc_nvenc","-preset","p7","-tune","hq","-rc","vbr","-cq","32","-qmin","30","-qmax","36","-spatial_aq","1","-temporal_aq","1","-rc-lookahead","32","-pix_fmt","yuv420p","-c:a","copy","-c:s","mov_text"],
        "no_mp4": False,
    },
    "hevc_heavy": {
        "group": "HEVC · NVIDIA",
        "name_ru": "Heavy — сильное сжатие",
        "name_en": "Heavy",
        "desc_ru": "H.265 (HEVC) через NVENC. CQ 38 — сильное сжатие, заметная потеря качества.\nМаксимальный lookahead и адаптивное квантование.\nАудио копируется без изменений.\n\n⚡ Требует: NVIDIA GTX 900 или новее\nИспользуй: архивация, когда размер важнее качества.",
        "desc_en": "H.265 (HEVC) via NVENC. CQ 38 — heavy compression, noticeable quality loss.\nMax lookahead and adaptive quantization.\nAudio copied without changes.\n\n⚡ Requires: NVIDIA GTX 900 or newer\nUse: archiving, when size is critical.",
        "suffix": "_hevc_heavy",
        "args": ["-c:v","hevc_nvenc","-preset","p7","-tune","hq","-rc","vbr","-cq","38","-qmin","34","-qmax","42","-spatial_aq","1","-aq-strength","8","-temporal_aq","1","-rc-lookahead","48","-b_ref_mode","each","-pix_fmt","yuv420p","-c:a","copy"],
        "no_mp4": False,
    },
    "av1": {
        "group": "AV1 · NVIDIA RTX 40/50",
        "name_ru": "Stable — стабильный",
        "name_en": "Stable",
        "desc_ru": "AV1 через NVENC. CQ 42.\nЛучше сжимает чем HEVC при том же качестве.\n2-pass кодирование. Аудио: Opus 128k.\n\n⚡ Требует: NVIDIA RTX 40/50 серии\n⚠ MP4 не поддерживает AV1 — только MKV\nИспользуй: архивация, когда размер важнее совместимости.",
        "desc_en": "AV1 via NVENC. CQ 42.\nBetter compression than HEVC at same quality.\n2-pass encoding. Audio: Opus 128k.\n\n⚡ Requires: NVIDIA RTX 40/50 series\n⚠ MP4 does not support AV1 — MKV only\nUse: archiving, when size matters more than compatibility.",
        "suffix": "_av1",
        "args": ["-c:v","av1_nvenc","-preset","p7","-tune","uhq","-rc","vbr","-cq","42","-multipass","fullres","-rc-lookahead","32","-spatial_aq","1","-temporal_aq","1","-bf","5","-b_ref_mode","middle","-pix_fmt","yuv420p","-c:a","libopus","-b:a","128k"],
        "no_mp4": True,
    },
    "sdr": {
        "group": "AV1 · NVIDIA RTX 40/50",
        "name_ru": "SDR Balanced — стандартный цвет",
        "name_en": "SDR Balanced",
        "desc_ru": "AV1 через NVENC, стандартный цвет (SDR). CQ 34.\nЧуть лучше качество чем Stable, файл крупнее.\nАудио: Opus 128k.\n\n⚡ Требует: NVIDIA RTX 40/50 серии\n⚠ Только MKV\nИспользуй: обычное SDR-видео, лучший баланс качество/размер.",
        "desc_en": "AV1 via NVENC, standard color (SDR). CQ 34.\nSlightly better quality than Stable, larger file.\nAudio: Opus 128k.\n\n⚡ Requires: NVIDIA RTX 40/50 series\n⚠ MKV only\nUse: regular SDR video, best quality/size balance.",
        "suffix": "_av1_sdr",
        "args": ["-c:v","av1_nvenc","-preset","p7","-tune","uhq","-rc","vbr","-cq","34","-b:v","0","-multipass","fullres","-c:a","libopus","-b:a","128k"],
        "no_mp4": True,
    },
    "hdr": {
        "group": "AV1 · NVIDIA RTX 40/50",
        "name_ru": "HDR Balanced — расширенный диапазон",
        "name_en": "HDR Balanced",
        "desc_ru": "AV1 через NVENC, HDR (High Dynamic Range). CQ 28.\n10-бит (p010le). Цвет: BT.2020 + HDR10.\nАудио: Opus 128k.\n\n⚡ Требует: NVIDIA RTX 40/50 серии\n⚠ Только MKV\nИспользуй: ТОЛЬКО если исходник HDR. На SDR-экране будет выглядеть странно.",
        "desc_en": "AV1 via NVENC, HDR (High Dynamic Range). CQ 28.\n10-bit (p010le). Color: BT.2020 + HDR10.\nAudio: Opus 128k.\n\n⚡ Requires: NVIDIA RTX 40/50 series\n⚠ MKV only\nUse: ONLY if source is HDR. Will look wrong on SDR screens.",
        "suffix": "_av1_hdr",
        "args": ["-c:v","av1_nvenc","-preset","p7","-tune","uhq","-rc","vbr","-cq","28","-b:v","0","-multipass","fullres","-pix_fmt","p010le","-color_primaries","bt2020","-color_trc","smpte2084","-colorspace","bt2020nc","-c:a","libopus","-b:a","128k"],
        "no_mp4": True,
    },
    "anime": {
        "group": "AV1 · NVIDIA RTX 40/50",
        "name_ru": "Anime — аниме и мультики",
        "name_en": "Anime",
        "desc_ru": "AV1 через NVENC, заточен под аниме. CQ 30.\nШумодав hqdn3d убирает зерно перед кодированием.\n10-бит (p010le) — лучше для градиентов.\n\n⚡ Требует: NVIDIA RTX 40/50 серии\n⚠ Только MKV\nИспользуй: аниме, мультики, контент с плавными градиентами.",
        "desc_en": "AV1 via NVENC, optimized for anime. CQ 30.\nhqdn3d denoiser removes grain before encoding.\n10-bit (p010le) — better for gradients.\n\n⚡ Requires: NVIDIA RTX 40/50 series\n⚠ MKV only\nUse: anime, cartoons, content with smooth gradients.",
        "suffix": "_av1_anime",
        "args": ["-map","0","-vf","hqdn3d=1.8:1.8:10:10,format=p010le","-c:v","av1_nvenc","-preset","p7","-tune","uhq","-rc","vbr","-cq","30","-qmin","26","-qmax","36","-multipass","fullres","-spatial_aq","1","-aq-strength","8","-temporal_aq","1","-rc-lookahead","64","-bf","4","-b_ref_mode","each","-pix_fmt","p010le","-c:a","copy","-sn"],
        "no_mp4": True,
    },
    "film": {
        "group": "AV1 · NVIDIA RTX 40/50",
        "name_ru": "Film 4K→1440p — даунскейл",
        "name_en": "Film 4K→1440p",
        "desc_ru": "AV1 через NVENC, даунскейл с 4K до 1440p (2560×1440).\nАлгоритм Lanczos — лучший для уменьшения. 10-бит.\nCQ 32, 2-pass, lookahead 64 кадра.\n\n⚡ Требует: NVIDIA RTX 40/50 серии\n⚠ Только MKV\nИспользуй: 4K → 1440p максимального качества.\nНЕ нужен если исходник уже 1080p/1440p.",
        "desc_en": "AV1 via NVENC, downscale from 4K to 1440p (2560×1440).\nLanczos algorithm — best for downscaling. 10-bit.\nCQ 32, 2-pass, 64-frame lookahead.\n\n⚡ Requires: NVIDIA RTX 40/50 series\n⚠ MKV only\nUse: 4K → 1440p best quality downscale.\nNot needed if source is already 1080p/1440p.",
        "suffix": "_2k_hq",
        "args": ["-map","0","-vf","scale=2560:1440:flags=lanczos,format=p010le","-c:v","av1_nvenc","-preset","p7","-tune","uhq","-rc","vbr","-cq","32","-qmin","28","-qmax","38","-multipass","fullres","-spatial_aq","1","-aq-strength","4","-temporal_aq","1","-rc-lookahead","64","-b_ref_mode","each","-bf","4","-pix_fmt","p010le","-c:a","copy","-sn"],
        "no_mp4": True,
    },
    "av1_heavy": {
        "group": "AV1 · NVIDIA RTX 40/50",
        "name_ru": "Heavy — сильное сжатие",
        "name_en": "Heavy",
        "desc_ru": "AV1 через NVENC. CQ 52 — очень сильное сжатие.\nФайл минимальный, качество заметно хуже.\nАудио: Opus 96k.\n\n⚡ Требует: NVIDIA RTX 40/50 серии\n⚠ Только MKV\nИспользуй: максимальная экономия места, качество не критично.",
        "desc_en": "AV1 via NVENC. CQ 52 — very heavy compression.\nMinimum file size, noticeably lower quality.\nAudio: Opus 96k.\n\n⚡ Requires: NVIDIA RTX 40/50 series\n⚠ MKV only\nUse: maximum space saving, quality not critical.",
        "suffix": "_av1_heavy",
        "args": ["-c:v","av1_nvenc","-preset","p7","-tune","uhq","-rc","vbr","-cq","52","-multipass","fullres","-rc-lookahead","32","-spatial_aq","1","-temporal_aq","1","-pix_fmt","yuv420p","-c:a","libopus","-b:a","96k"],
        "no_mp4": True,
    },
    "hevc_qsv": {
        "group": "HEVC · Intel QSV",
        "name_ru": "Balanced — сбалансированный",
        "name_en": "Balanced",
        "desc_ru": "H.265 (HEVC) через Intel Quick Sync Video.\nCQ 26, качество близко к оригиналу.\nАудио копируется без изменений.\n\n⚡ Требует: Intel Core 6го поколения или новее (встроенная графика)\nИспользуй: если нет NVIDIA, есть Intel iGPU.",
        "desc_en": "H.265 (HEVC) via Intel Quick Sync Video.\nCQ 26, near-original quality.\nAudio copied without changes.\n\n⚡ Requires: Intel Core 6th gen or newer (integrated graphics)\nUse: if no NVIDIA GPU, but Intel iGPU is available.",
        "suffix": "_hevc_qsv",
        "args": ["-c:v","hevc_qsv","-preset","slower","-global_quality","26","-look_ahead","1","-pix_fmt","nv12","-c:a","copy"],
        "no_mp4": False,
    },
    "hevc_qsv_light": {
        "group": "HEVC · Intel QSV",
        "name_ru": "Light — лёгкий",
        "name_en": "Light",
        "desc_ru": "H.265 (HEVC) через Intel Quick Sync Video.\nCQ 32 — файл меньше, качество чуть ниже.\nАудио копируется без изменений.\n\n⚡ Требует: Intel Core 6го поколения или новее\nИспользуй: меньший размер при приемлемом качестве.",
        "desc_en": "H.265 (HEVC) via Intel Quick Sync Video.\nCQ 32 — smaller file, slightly lower quality.\nAudio copied without changes.\n\n⚡ Requires: Intel Core 6th gen or newer\nUse: smaller size at acceptable quality.",
        "suffix": "_hevc_qsv_light",
        "args": ["-c:v","hevc_qsv","-preset","fast","-global_quality","32","-look_ahead","1","-pix_fmt","nv12","-c:a","copy"],
        "no_mp4": False,
    },
    "hevc_amf": {
        "group": "HEVC · AMD AMF",
        "name_ru": "Balanced — сбалансированный",
        "name_en": "Balanced",
        "desc_ru": "H.265 (HEVC) через AMD AMF (аппаратное кодирование AMD).\nQP 26, режим quality. Адаптивное квантование.\nАудио копируется без изменений.\n\n⚡ Требует: AMD Radeon RX 400 или новее (+ драйвер Adrenalin)\nИспользуй: если есть видеокарта AMD.",
        "desc_en": "H.265 (HEVC) via AMD AMF hardware encoding.\nQP 26, quality preset. Adaptive quantization.\nAudio copied without changes.\n\n⚡ Requires: AMD Radeon RX 400 or newer (+ Adrenalin driver)\nUse: if you have an AMD GPU.",
        "suffix": "_hevc_amf",
        "args": ["-c:v","hevc_amf","-quality","quality","-rc","cqp","-qp_i","24","-qp_p","26","-qp_b","28","-vbaq","true","-preanalysis","true","-pix_fmt","yuv420p","-c:a","copy"],
        "no_mp4": False,
    },
    "hevc_amf_light": {
        "group": "HEVC · AMD AMF",
        "name_ru": "Light — лёгкий",
        "name_en": "Light",
        "desc_ru": "H.265 (HEVC) через AMD AMF.\nQP 32 — файл меньше, качество чуть ниже.\nАудио копируется без изменений.\n\n⚡ Требует: AMD Radeon RX 400 или новее\nИспользуй: меньший размер при приемлемом качестве.",
        "desc_en": "H.265 (HEVC) via AMD AMF.\nQP 32 — smaller file, slightly lower quality.\nAudio copied without changes.\n\n⚡ Requires: AMD Radeon RX 400 or newer\nUse: smaller size at acceptable quality.",
        "suffix": "_hevc_amf_light",
        "args": ["-c:v","hevc_amf","-quality","balanced","-rc","cqp","-qp_i","30","-qp_p","32","-qp_b","34","-vbaq","true","-pix_fmt","yuv420p","-c:a","copy"],
        "no_mp4": False,
    },
}

VIDEO_EXTS = {".mp4", ".mkv", ".mov", ".avi", ".webm", ".flv", ".ts", ".mts", ".m2ts"}
SKIP_SUFFIXES = (
    "_hevc","_hevc_light","_hevc_heavy","_hevc_qsv","_hevc_qsv_light",
    "_hevc_amf","_hevc_amf_light","_av1","_av1_sdr","_av1_hdr","_av1_anime",
    "_av1_heavy","_2k_hq","_encoded",
)

DARK = {
    "bg": "#0a0a0a",
    "surface": "#111111",
    "border": "#8000ff",
    "accent": "#8000ff",
    "accent_dim": "#4a0099",
    "text": "#8000ff",
    "text_dim": "#4a0099",
    "text_bright": "#cc66ff",
    "btn_bg": "#0a0a0a",
    "disabled": "#2a2a2a",
    "disabled_text": "#444444",
    "success": "#00cc44",
    "warning": "#ffaa00",
    "error": "#ff3333",
}

LIGHT = {
    "bg": "#f0eaf8",
    "surface": "#e8dff5",
    "border": "#29244299",
    "accent": "#292442",
    "accent_dim": "#4a3d7a",
    "text": "#292442",
    "text_dim": "#5a4f7a",
    "text_bright": "#1a1530",
    "btn_bg": "#e0d5f0",
    "disabled": "#c8bede",
    "disabled_text": "#8a7aaa",
    "success": "#006622",
    "warning": "#885500",
    "error": "#cc0000",
}

SVG_FOLDER = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="COLOR" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5"><path d="M7.375 16.047h9.25m4.625-6.164v7.698a3.083 3.083 0 0 1-3.083 3.083H5.833a3.083 3.083 0 0 1-3.083-3.083V6.419a3.083 3.083 0 0 1 3.083-3.083h3.084a3.083 3.083 0 0 1 2.57 1.377l.873 1.326a1.748 1.748 0 0 0 1.449.77h4.358a3.084 3.084 0 0 1 3.083 3.074"/><path d="m11.517 4.723l6.927-1.11a1.531 1.531 0 0 1 1.778 1.521v2.457"/></svg>'
SVG_RELOAD = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="COLOR" stroke-linecap="round" stroke-width="1.5"><path stroke-miterlimit="10" d="M18.024 7.043A8.374 8.374 0 0 0 3.74 12.955"/><path stroke-linejoin="round" d="m17.35 2.75l.832 3.372a1.123 1.123 0 0 1-.854 1.382l-3.372.843"/><path stroke-miterlimit="10" d="M5.976 16.957a8.374 8.374 0 0 0 14.285-5.912"/><path stroke-linejoin="round" d="m6.65 21.25l-.832-3.372a1.124 1.124 0 0 1 .855-1.382l3.371-.843"/></svg>'
SVG_MOON = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="COLOR" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5"><path d="M21.182 14.86A9.474 9.474 0 1 1 9.139 2.819a1.053 1.053 0 0 1 1.38 1.295a7.705 7.705 0 0 0-.085 4.642a6.999 6.999 0 0 0 4.81 4.811c1.52.45 3.14.42 4.643-.084a1.053 1.053 0 0 1 1.295 1.379"/></svg>'
SVG_SUN = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="COLOR" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5"><circle cx="12" cy="12" r="5.885"/><line x1="12" y1="1.5" x2="12" y2="3.5"/><line x1="12" y1="20.5" x2="12" y2="22.5"/><line x1="4.1" y1="4.1" x2="5.5" y2="5.5"/><line x1="18.5" y1="18.5" x2="19.9" y2="19.9"/><line x1="1.5" y1="12" x2="3.5" y2="12"/><line x1="20.5" y1="12" x2="22.5" y2="12"/><line x1="4.1" y1="19.9" x2="5.5" y2="18.5"/><line x1="18.5" y1="5.5" x2="19.9" y2="4.1"/></svg>'
SVG_INFO = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="COLOR" stroke-linecap="round" stroke-linejoin="round"><path stroke-width="1.5" d="M12 21.5a9.5 9.5 0 1 0 0-19a9.5 9.5 0 0 0 0 19m.005-4.222v-6.333"/><path stroke-width="2" d="M11.956 7.443h.01"/></svg>'
SVG_CARET = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="COLOR"><path d="M19.696 8.72a1.22 1.22 0 0 1-.3.64l-6.09 6.76a1.85 1.85 0 0 1-.58.46a1.7 1.7 0 0 1-1.42.03a1.75 1.75 0 0 1-.62-.42l-6.1-6.83a1.28 1.28 0 0 1-.31-.64a1.31 1.31 0 0 1 .56-1.26a1.36 1.36 0 0 1 .68-.21h13a1.293 1.293 0 0 1 1.15.76c.081.228.092.476.03.71"/></svg>'


def _make_svg_icon(svg_bytes: bytes, color: str, size: int = 18) -> QIcon:
    colored = svg_bytes.replace(b"COLOR", color.encode())
    renderer = QSvgRenderer(QByteArray(colored))
    from PyQt6.QtGui import QPixmap
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    return QIcon(pixmap)


def has_ru_keyboard():
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Keyboard Layout\Preload")
        i = 0
        while True:
            try:
                _, val, _ = winreg.EnumValue(key, i)
                if isinstance(val, str) and val.lower().endswith("0419"):
                    return True
                i += 1
            except OSError:
                break
    except Exception:
        pass
    return False

def find_ffmpeg():
    d = Path(sys.executable).parent if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent
    for candidate in [d / "ffmpeg.exe", d / "ffmpeg" / "ffmpeg.exe"]:
        if candidate.exists():
            return str(candidate)
    return shutil.which("ffmpeg")


class EncodeWorker(QThread):
    progress = pyqtSignal(int, int)
    file_done = pyqtSignal(str, float, float, str)
    finished = pyqtSignal(int, int, int)
    ffmpeg_line = pyqtSignal(str)

    def __init__(self, files, output_dir, ffmpeg_path, preset_key, ext, keep_name, delete_orig):
        super().__init__()
        self.files = files
        self.output_dir = output_dir
        self.ffmpeg_path = ffmpeg_path
        self.preset_key = preset_key
        self.ext = ext
        self.keep_name = keep_name
        self.delete_orig = delete_orig
        self._stop = False
        self._proc = None

    def stop(self):
        self._stop = True
        if self._proc:
            self._proc.terminate()

    def run(self):
        preset = PRESETS[self.preset_key]
        total = len(self.files)
        success = skipped = failed = 0

        for i, f in enumerate(self.files):
            if self._stop:
                break
            self.progress.emit(i, total)
            name = f.stem.lower()
            if any(name.endswith(s) for s in SKIP_SUFFIXES):
                skipped += 1
                self.file_done.emit(f.name, 0, 0, "skipped")
                continue
            out_name = f.stem if self.keep_name else (f.stem + preset["suffix"])
            out_file = self.output_dir / (out_name + self.ext)
            if out_file.exists():
                skipped += 1
                self.file_done.emit(f.name, 0, 0, "exists")
                continue
            cmd = [self.ffmpeg_path, "-hide_banner", "-y", "-i", str(f), *preset["args"], str(out_file)]
            try:
                self._proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.PIPE,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0,
                )
                for line in self._proc.stderr:
                    line = line.strip()
                    if line.startswith("frame="):
                        self.ffmpeg_line.emit(line)
                self._proc.wait()
                if self._proc.returncode != 0:
                    raise subprocess.CalledProcessError(self._proc.returncode, cmd)
                self._proc = None
                old_mb = f.stat().st_size / 1024 / 1024
                new_mb = out_file.stat().st_size / 1024 / 1024
                if self.delete_orig:
                    f.unlink(missing_ok=True)
                success += 1
                self.file_done.emit(f.name, old_mb, new_mb, "ok")
            except Exception:
                self._proc = None
                if out_file.exists() and out_file.stat().st_size < 500_000:
                    out_file.unlink(missing_ok=True)
                failed += 1
                self.file_done.emit(f.name, 0, 0, "error")

        self.ffmpeg_line.emit("")
        self.progress.emit(total, total)
        self.finished.emit(success, skipped, failed)


class StyledBtn(QPushButton):
    def __init__(self, text, theme, parent=None):
        super().__init__(text, parent)
        self.theme = theme
        self._apply()

    def _apply(self):
        t = self.theme
        self.setStyleSheet(f"""
            QPushButton {{
                background: {t['btn_bg']};
                color: {t['text']};
                border: 1px solid {t['border']};
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 13px;
                letter-spacing: 1px;
            }}
            QPushButton:hover {{
                background: {t['accent_dim']};
                color: {t['bg']};
            }}
            QPushButton:pressed {{
                background: {t['accent']};
                color: {t['bg']};
            }}
            QPushButton:disabled {{
                background: {t['disabled']};
                color: {t['disabled_text']};
                border-color: {t['disabled']};
            }}
        """)


def _thin_scrollbar_style(t):
    return f"""
        QScrollBar:vertical {{
            background: transparent;
            width: 6px;
            margin: 0px;
        }}
        QScrollBar::handle:vertical {{
            background: {t['border']};
            border-radius: 3px;
            min-height: 20px;
        }}
        QScrollBar::handle:vertical:hover {{
            background: {t['accent']};
        }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
            background: transparent;
        }}
        QScrollBar:horizontal {{ height: 0px; }}
    """


class HelpDialog(QDialog):
    def __init__(self, lang, theme, parent=None):
        super().__init__(parent)
        self.lang = lang
        self.theme = theme
        t = theme

        self.setWindowTitle("FAQ" if lang == "en" else "FAQ / Часто задаваемые вопросы")
        self.setFixedSize(560, 480)
        self.setStyleSheet(f"background: {t['bg']}; color: {t['text']}; border: none;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(8)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet(f"""
            QScrollArea {{ border: 1px solid {t['border']}; background: {t['surface']}; }}
            {_thin_scrollbar_style(t)}
        """)

        inner = QWidget()
        inner_layout = QVBoxLayout(inner)
        inner_layout.setContentsMargins(12, 12, 12, 12)
        inner_layout.setSpacing(6)

        faqs = self._get_faqs()
        for i, (q, a) in enumerate(faqs):
            self._add_faq(inner_layout, i, q, a, t)

        inner_layout.addStretch()
        scroll.setWidget(inner)
        layout.addWidget(scroll)

        ok_btn = StyledBtn("OK", theme)
        ok_btn.clicked.connect(self.accept)
        ok_btn.setFixedWidth(120)
        layout.addWidget(ok_btn, alignment=Qt.AlignmentFlag.AlignCenter)

    def _add_faq(self, layout, idx, question, answer, t):
        frame = QFrame()
        frame.setStyleSheet(f"border: 1px solid {t['border']}; border-radius: 4px; background: {t['bg']};")
        fl = QVBoxLayout(frame)
        fl.setContentsMargins(0, 0, 0, 0)
        fl.setSpacing(0)

        icon_color = t["text"]
        caret_down = _make_svg_icon(SVG_CARET, icon_color, 14)
        caret_up_svg = SVG_CARET.replace(b'scale(1)', b'scale(1)')
        from PyQt6.QtGui import QTransform, QPixmap
        pix_down = caret_down.pixmap(14, 14)
        pix_up = pix_down.transformed(QTransform().rotate(180))
        icon_up = QIcon(pix_up)

        q_btn = QPushButton(f"  {question}")
        q_btn.setIcon(caret_down)
        q_btn.setIconSize(QSize(14, 14))
        q_btn.setStyleSheet(f"""
            QPushButton {{
                background: {t['bg']};
                color: {t['text']};
                border: none;
                text-align: left;
                padding: 12px 8px;
                font-size: 13px;
            }}
            QPushButton:hover {{ background: {t['accent_dim']}; color: {t['bg']}; }}
        """)

        ans_label = QLabel(answer)
        ans_label.setWordWrap(True)
        ans_label.setStyleSheet(f"color: {t['text_bright']}; border: none; background: {t['surface']}; padding: 12px; font-size: 12px;")
        ans_label.hide()

        def toggle():
            if ans_label.isHidden():
                ans_label.show()
                q_btn.setIcon(icon_up)
            else:
                ans_label.hide()
                q_btn.setIcon(caret_down)

        q_btn.clicked.connect(toggle)
        fl.addWidget(q_btn)
        fl.addWidget(ans_label)
        layout.addWidget(frame)

    def _get_faqs(self):
        if self.lang == "ru":
            return [
                ("Что это за программа?",
                 "Video Compressor — программа для пакетного сжатия видео.\n\nОна берёт все видео из папки Input, сжимает их выбранным пресетом и сохраняет в папку Output. Оригиналы по умолчанию не трогаются.\n\nПрограмма использует аппаратное кодирование:\n• HEVC/AV1 · NVIDIA — через NVENC (GTX 900+ / RTX 40/50)\n• HEVC · Intel QSV — через Quick Sync (Intel Core 6+)\n• HEVC · AMD AMF — через AMF (Radeon RX 400+, только дискретная карта)"),
                ("Что такое Input / Output?",
                 "Input — папка откуда программа берёт видео для обработки.\nOutput — папка куда сохраняются готовые сжатые файлы.\n\nПапки могут называться как угодно и находиться где угодно — хоть D:\\ целиком.\nОригиналы в Input не трогаются (если не включено удаление)."),
                ("Что такое кодек?",
                 "Кодек — алгоритм сжатия видео. В программе три группы:\n\nHEVC (H.265) · NVIDIA — GTX 900 или новее. Совместим везде.\nHEVC (H.265) · Intel QSV — Intel Core 6го поколения+. Для тех у кого нет дискретной NVIDIA/AMD.\nHEVC (H.265) · AMD AMF — Radeon RX 400+. Только дискретная карта, не встройка.\nAV1 · NVIDIA RTX 40/50 — лучше сжимает, но нужна RTX 40 или 50 серия.\n\nЧем ниже CQ/QP — тем лучше качество и больше файл."),
                ("В чём разница MKV и MP4?",
                 "MKV — универсальный контейнер, поддерживает AV1, субтитры, несколько аудиодорожек. Рекомендуется.\n\nMP4 — совместимее для соцсетей, телефонов, YouTube. Не поддерживает AV1."),
                ("Что делает «Имя файла»?",
                 "Оригинальное: video.mkv → video.mkv\nПодходит для замены файлов в проекте DaVinci Resolve.\n\n+ суффикс: video.mkv → video_hevc.mkv\nПодходит чтобы оригинал и сжатый лежали рядом."),
                ("Что делает «Удалить оригиналы»?",
                 "Если включено — после успешного кодирования оригинальный файл удаляется из Input.\n\nПо умолчанию выключено. Перед запуском будет запрошено подтверждение."),
            ]
        else:
            return [
                ("What is this program?",
                 "Video Compressor — a batch video compression tool.\n\nIt takes all videos from the Input folder, compresses them with the selected preset, and saves results to the Output folder. Originals are untouched by default.\n\nThe program uses hardware encoding:\n• HEVC/AV1 · NVIDIA — via NVENC (GTX 900+ / RTX 40/50)\n• HEVC · Intel QSV — via Quick Sync (Intel Core 6th gen+)\n• HEVC · AMD AMF — via AMF (Radeon RX 400+, discrete GPU only)"),
                ("What is Input / Output?",
                 "Input — the folder where the program takes videos to process.\nOutput — the folder where compressed results are saved.\n\nFolders can be named anything and located anywhere — even D:\\ itself.\nOriginals in Input are untouched (unless deletion is enabled)."),
                ("What is a codec?",
                 "A codec is a video compression algorithm. This program has three groups:\n\nHEVC (H.265) · NVIDIA — GTX 900 or newer. Compatible everywhere.\nHEVC (H.265) · Intel QSV — Intel Core 6th gen+. For users without NVIDIA/AMD discrete GPU.\nHEVC (H.265) · AMD AMF — Radeon RX 400+. Discrete GPU only, not integrated.\nAV1 · NVIDIA RTX 40/50 — better compression, requires RTX 40 or 50 series.\n\nLower CQ/QP = better quality and larger file."),
                ("What is the difference between MKV and MP4?",
                 "MKV — universal container, supports AV1, subtitles, multiple audio tracks. Recommended.\n\nMP4 — more compatible for social media, phones, YouTube. Does not support AV1."),
                ("What does «File name» do?",
                 "Original name: video.mkv → video.mkv\nUseful for replacing files in a DaVinci Resolve project.\n\nWith suffix: video.mkv → video_hevc.mkv\nUseful when keeping both original and compressed side by side."),
                ("What does «Delete originals» do?",
                 "If enabled — after successful encoding, the original file is deleted from Input.\n\nDisabled by default. Confirmation will be asked before starting."),
            ]


class ResultDialog(QDialog):
    def __init__(self, results, lang, theme, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Done" if lang == "en" else "Готово")
        self.setFixedSize(420, 360)
        t = theme
        self.setStyleSheet(f"background: {t['bg']}; color: {t['text']};")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)

        title = QLabel("Results" if lang == "en" else "Результаты")
        title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {t['text_bright']}; letter-spacing: 2px;")
        layout.addWidget(title)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"color: {t['border']};")
        layout.addWidget(sep)

        mb_in = results.get("total_mb_in", 0.0)
        mb_out = results.get("total_mb_out", 0.0)
        def fmt_size(mb):
            if mb >= 1024:
                return f"{mb/1024:.2f} ГБ" if lang == "ru" else f"{mb/1024:.2f} GB"
            return f"{mb:.1f} МБ" if lang == "ru" else f"{mb:.1f} MB"
        ratio_str = ""
        if mb_in > 0:
            ratio = (1 - mb_out / mb_in) * 100
            ratio_str = f"  ({ratio:+.1f}%)" if ratio < 0 else f"  (-{ratio:.1f}%)"
        size_str = f"{fmt_size(mb_in)} → {fmt_size(mb_out)}{ratio_str}" if mb_in > 0 else "—"

        rows = [
            ("✓ " + ("Success" if lang == "en" else "Успешно"), str(results["success"]), t["success"]),
            ("↷ " + ("Skipped" if lang == "en" else "Пропущено"), str(results["skipped"]), t["text_dim"]),
            ("✗ " + ("Errors" if lang == "en" else "Ошибки"), str(results["failed"]), t["error"]),
            ("Σ " + ("Total" if lang == "en" else "Всего"), str(results["total"]), t["text_bright"]),
            ("⏱ " + ("Time" if lang == "en" else "Время"), results.get("total_time", "—"), t["text_dim"]),
            ("💾 " + ("Size" if lang == "en" else "Размер"), size_str, t["text_dim"]),
        ]

        for label, val, color in rows:
            row = QHBoxLayout()
            lbl = QLabel(label)
            lbl.setFont(QFont("Segoe UI", 12))
            lbl.setStyleSheet(f"color: {color};")
            val_lbl = QLabel(val)
            val_lbl.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
            val_lbl.setStyleSheet(f"color: {color};")
            row.addWidget(lbl)
            row.addStretch()
            row.addWidget(val_lbl)
            layout.addLayout(row)

        if results["details"]:
            details_area = QTextEdit()
            details_area.setReadOnly(True)
            details_area.setMaximumHeight(120)
            details_area.setStyleSheet(f"background: {t['surface']}; color: {t['text_dim']}; border: 1px solid {t['border']}; font-size: 11px;")
            for d in results["details"]:
                details_area.append(d)
            layout.addWidget(details_area)

        layout.addStretch()
        ok_btn = StyledBtn("OK", theme)
        ok_btn.clicked.connect(self.accept)
        ok_btn.setFixedWidth(120)
        layout.addWidget(ok_btn, alignment=Qt.AlignmentFlag.AlignCenter)


def _get_blocked_folders():
    blocked = set()
    roots = ["SYSTEMROOT", "WINDIR", "SystemDrive", "ProgramFiles", "ProgramFiles(x86)", "ProgramW6432"]
    for env in roots:
        val = __import__("os").environ.get(env)
        if val:
            blocked.add(Path(val).resolve())
    extras = ["C:\\Windows", "C:\\Program Files", "C:\\Program Files (x86)",
              "C:\\ProgramData", "C:\\System Volume Information"]
    for e in extras:
        blocked.add(Path(e).resolve())
    temp = __import__("os").environ.get("TEMP") or __import__("os").environ.get("TMP")
    if temp:
        blocked.add(Path(temp).resolve())
    return blocked

def _get_warn_folders():
    warn = set()
    import os
    home = Path.home()
    warn.add(home)
    for env in ["USERPROFILE"]:
        val = os.environ.get(env)
        if val:
            warn.add(Path(val).resolve())
    for sub in ["Downloads", "Desktop", "Documents", "Videos", "Music", "Pictures",
                "Загрузки", "Рабочий стол", "Документы", "Видео", "Музыка", "Изображения"]:
        warn.add((home / sub).resolve())
    return warn

def _is_blocked(path: Path) -> bool:
    rp = path.resolve()
    for b in _get_blocked_folders():
        try:
            rp.relative_to(b)
            return True
        except ValueError:
            pass
    return False

def _is_warn(path: Path) -> bool:
    rp = path.resolve()
    for w in _get_warn_folders():
        if rp == w:
            return True
    return False


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.dark_mode = True
        self.theme = DARK
        self.lang = "ru" if has_ru_keyboard() else "en"
        self.worker = None
        self.results = {}
        self.skip_delete_confirm = False

        self.setWindowTitle("Video Compressor by BigFloppa9")
        self.setFixedSize(500, 620)

        ico_path = Path(sys.executable).parent / "Compressor.ico" if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent / "Compressor.ico"
        if ico_path.exists():
            self.setWindowIcon(QIcon(str(ico_path)))

        self._build_ui()
        self._apply_theme()
        self._update_lang()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(20, 12, 20, 12)
        root.setSpacing(8)

        top_bar = QHBoxLayout()
        top_bar.setSpacing(6)

        self.lang_btn = QPushButton()
        self.lang_btn.setFixedSize(42, 30)
        self.lang_btn.clicked.connect(self._toggle_lang)
        top_bar.addWidget(self.lang_btn)

        top_bar.addStretch()

        self.theme_btn = QPushButton()
        self.theme_btn.setFixedSize(30, 30)
        self.theme_btn.clicked.connect(self._toggle_theme)
        top_bar.addWidget(self.theme_btn)

        self.help_btn = QPushButton()
        self.help_btn.setFixedSize(30, 30)
        self.help_btn.clicked.connect(self._show_help)
        top_bar.addWidget(self.help_btn)

        root.addLayout(top_bar)

        sep0 = QFrame()
        sep0.setFrameShape(QFrame.Shape.HLine)
        self.sep0 = sep0
        root.addWidget(sep0)

        grid = QVBoxLayout()
        grid.setSpacing(0)
        grid.setContentsMargins(0, 0, 0, 8)

        self.input_lbl = QLabel()
        self.input_lbl.setFixedHeight(18)
        self.input_edit = QLineEdit()
        self.input_edit.setFixedHeight(30)
        self.input_browse = QPushButton()
        self.input_browse.setFixedSize(30, 30)
        self.input_browse.clicked.connect(self._browse_input)
        self.input_reset = QPushButton()
        self.input_reset.setFixedSize(30, 30)
        self.input_reset.clicked.connect(self._reset_input)
        row_input = QHBoxLayout()
        row_input.setSpacing(4)
        row_input.setContentsMargins(0, 0, 0, 0)
        row_input.addWidget(self.input_edit)
        row_input.addWidget(self.input_browse)
        row_input.addWidget(self.input_reset)
        grid.addWidget(self.input_lbl)
        grid.addLayout(row_input)

        grid.addSpacing(10)

        self.output_lbl = QLabel()
        self.output_lbl.setFixedHeight(18)
        self.output_edit = QLineEdit()
        self.output_edit.setFixedHeight(30)
        self.output_browse = QPushButton()
        self.output_browse.setFixedSize(30, 30)
        self.output_browse.clicked.connect(self._browse_output)
        self.output_reset = QPushButton()
        self.output_reset.setFixedSize(30, 30)
        self.output_reset.clicked.connect(self._reset_output)
        row_output = QHBoxLayout()
        row_output.setSpacing(4)
        row_output.setContentsMargins(0, 0, 0, 0)
        row_output.addWidget(self.output_edit)
        row_output.addWidget(self.output_browse)
        row_output.addWidget(self.output_reset)
        grid.addWidget(self.output_lbl)
        grid.addLayout(row_output)

        root.addLayout(grid)

        sep1 = QFrame()
        sep1.setFrameShape(QFrame.Shape.HLine)
        self.sep1 = sep1
        root.addWidget(sep1)

        self.codec_lbl = QLabel()
        self.codec_combo = QComboBox()
        self.codec_combo.setFixedHeight(32)

        groups = {}
        for key, p in PRESETS.items():
            g = p["group"]
            if g not in groups:
                groups[g] = []
            groups[g].append(key)

        self._combo_keys = []
        for g, keys in groups.items():
            self.codec_combo.addItem(f"─── {g} ───")
            idx = self.codec_combo.count() - 1
            item = self.codec_combo.model().item(idx)
            item.setEnabled(False)
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            for k in keys:
                self.codec_combo.addItem("")
                self._combo_keys.append(k)

        self.codec_combo.currentIndexChanged.connect(self._on_codec_change)

        self.codec_desc = QLabel()
        self.codec_desc.setWordWrap(True)
        self.codec_desc.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.codec_desc.setContentsMargins(6, 4, 6, 4)

        self.codec_desc_scroll = QScrollArea()
        self.codec_desc_scroll.setWidget(self.codec_desc)
        self.codec_desc_scroll.setWidgetResizable(True)
        self.codec_desc_scroll.setFixedHeight(82)
        self.codec_desc_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.codec_desc_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        root.addWidget(self.codec_lbl)
        root.addWidget(self.codec_combo)
        root.addWidget(self.codec_desc_scroll)

        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.HLine)
        self.sep2 = sep2
        root.addWidget(sep2)

        self.ext_lbl = QLabel()
        ext_row = QHBoxLayout()
        ext_row.setSpacing(6)
        self.btn_mkv = QPushButton("MKV")
        self.btn_mkv.setFixedHeight(30)
        self.btn_mkv.setFixedWidth(72)
        self.btn_mkv.setCheckable(True)
        self.btn_mkv.setChecked(True)
        self.btn_mkv.clicked.connect(lambda: self._set_ext("mkv"))
        self.btn_mp4 = QPushButton("MP4")
        self.btn_mp4.setFixedHeight(30)
        self.btn_mp4.setFixedWidth(72)
        self.btn_mp4.setCheckable(True)
        self.btn_mp4.clicked.connect(lambda: self._set_ext("mp4"))
        ext_row.addWidget(self.btn_mkv)
        ext_row.addWidget(self.btn_mp4)
        ext_row.addStretch()
        self._ext = "mkv"
        root.addWidget(self.ext_lbl)
        root.addLayout(ext_row)

        self.name_lbl = QLabel()
        name_row = QHBoxLayout()
        name_row.setSpacing(6)
        self.btn_name_orig = QPushButton()
        self.btn_name_orig.setFixedHeight(30)
        self.btn_name_orig.setCheckable(True)
        self.btn_name_orig.clicked.connect(lambda: self._set_name(True))
        self.btn_name_suffix = QPushButton()
        self.btn_name_suffix.setFixedHeight(30)
        self.btn_name_suffix.setCheckable(True)
        self.btn_name_suffix.setChecked(True)
        self.btn_name_suffix.clicked.connect(lambda: self._set_name(False))
        name_row.addWidget(self.btn_name_orig, 1)
        name_row.addWidget(self.btn_name_suffix, 1)
        name_row.addStretch(1)
        self._keep_name = False
        root.addWidget(self.name_lbl)
        root.addLayout(name_row)

        self.del_lbl = QLabel()
        del_row = QHBoxLayout()
        del_row.setSpacing(6)
        self.btn_del_no = QPushButton()
        self.btn_del_no.setFixedHeight(30)
        self.btn_del_no.setFixedWidth(72)
        self.btn_del_no.setCheckable(True)
        self.btn_del_no.setChecked(True)
        self.btn_del_no.clicked.connect(lambda: self._set_delete(False))
        self.btn_del_yes = QPushButton()
        self.btn_del_yes.setFixedHeight(30)
        self.btn_del_yes.setFixedWidth(72)
        self.btn_del_yes.setCheckable(True)
        self.btn_del_yes.clicked.connect(lambda: self._set_delete(True))
        del_row.addWidget(self.btn_del_no)
        del_row.addWidget(self.btn_del_yes)
        del_row.addStretch()
        self._delete_orig = False
        root.addWidget(self.del_lbl)
        root.addLayout(del_row)

        sep3 = QFrame()
        sep3.setFrameShape(QFrame.Shape.HLine)
        self.sep3 = sep3
        root.addWidget(sep3)

        self.prog_count = QLabel("0 / 0")
        self.prog_count.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        self.ffmpeg_lbl = QLabel("")
        self.ffmpeg_lbl.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        prog_info_row = QHBoxLayout()
        prog_info_row.setContentsMargins(0, 0, 0, 0)
        prog_info_row.setSpacing(4)
        prog_info_row.addWidget(self.ffmpeg_lbl, 1)
        prog_info_row.addWidget(self.prog_count, 0)

        self.prog_main = QProgressBar()
        self.prog_main.setFixedHeight(6)
        self.prog_main.setTextVisible(False)
        self.prog_main.setValue(0)

        root.addLayout(prog_info_row)
        root.addWidget(self.prog_main)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)
        self.compress_btn = QPushButton()
        self.compress_btn.setFixedHeight(44)
        self.compress_btn.clicked.connect(self._start_compress)

        self.exit_btn = QPushButton()
        self.exit_btn.setFixedHeight(36)
        self.exit_btn.clicked.connect(self.close)

        btn_row.addWidget(self.compress_btn, 3)
        btn_row.addWidget(self.exit_btn, 1)
        root.addLayout(btn_row)

        self._reset_input()
        self._reset_output()
        self._update_codec_combo_labels()
        self._on_codec_change(self.codec_combo.currentIndex())

    def _get_script_dir(self):
        if getattr(sys, 'frozen', False):
            return Path(sys.executable).parent
        return Path(__file__).resolve().parent

    def _default_input(self):
        return str(self._get_script_dir() / "Input")

    def _default_output(self):
        return str(self._get_script_dir() / "Output")

    def _reset_input(self):
        self.input_edit.setText(self._default_input())
        self._check_delete_warn()

    def _reset_output(self):
        self.output_edit.setText(self._default_output())
        self._check_delete_warn()

    def _browse_input(self):
        d = QFileDialog.getExistingDirectory(self, "Select Input folder", self.input_edit.text())
        if not d:
            return
        p = Path(d)
        if _is_blocked(p):
            msg = ("This is a protected system folder and cannot be used.\nPlease choose a different folder." if self.lang == "en"
                   else "Это защищённая системная папка — её нельзя использовать.\nВыбери другую папку.")
            dlg = QMessageBox(self)
            dlg.setWindowTitle("!")
            dlg.setText(msg)
            dlg.setStyleSheet(f"background: {self.theme['bg']}; color: {self.theme['text']};")
            dlg.exec()
            return
        if _is_warn(p):
            msg = ("This looks like an important system folder (Desktop, Downloads, etc.).\nAre you sure you want to use it as Input?" if self.lang == "en"
                   else "Это важная системная папка (Рабочий стол, Загрузки и т.п.).\nТы уверен, что хочешь использовать её как Input?")
            dlg = QMessageBox(self)
            dlg.setWindowTitle("!")
            dlg.setText(msg)
            dlg.setStyleSheet(f"background: {self.theme['bg']}; color: {self.theme['text']};")
            dlg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if dlg.exec() != QMessageBox.StandardButton.Yes:
                return
        if p.exists():
            all_items = list(p.iterdir())
            non_video = [x for x in all_items if x.is_file() and x.suffix.lower() not in VIDEO_EXTS]
            has_subdirs = [x for x in all_items if x.is_dir()]
            if non_video or has_subdirs:
                msg = (f"'{p.name}' contains non-video files or subfolders.\nCreate a subfolder 'Input' inside it?" if self.lang == "en"
                       else f"'{p.name}' содержит файлы не-видео или подпапки.\nСоздать подпапку 'Input' внутри?")
                dlg = QMessageBox(self)
                dlg.setWindowTitle("?")
                dlg.setText(msg)
                dlg.setStyleSheet(f"background: {self.theme['bg']}; color: {self.theme['text']};")
                dlg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                if dlg.exec() == QMessageBox.StandardButton.Yes:
                    sub = p / "Input"
                    sub.mkdir(exist_ok=True)
                    self.input_edit.setText(str(sub))
                    self._check_delete_warn()
                    return
        self.input_edit.setText(d)
        self._check_delete_warn()

    def _browse_output(self):
        chosen = QFileDialog.getExistingDirectory(self, "Select Output folder", self.output_edit.text())
        if not chosen:
            return
        p = Path(chosen)
        if _is_blocked(p):
            msg = ("This is a protected system folder and cannot be used.\nPlease choose a different folder." if self.lang == "en"
                   else "Это защищённая системная папка — её нельзя использовать.\nВыбери другую папку.")
            dlg = QMessageBox(self)
            dlg.setWindowTitle("!")
            dlg.setText(msg)
            dlg.setStyleSheet(f"background: {self.theme['bg']}; color: {self.theme['text']};")
            dlg.exec()
            return
        if _is_warn(p):
            msg = ("This looks like an important system folder (Desktop, Downloads, etc.).\nAre you sure you want to use it as Output?" if self.lang == "en"
                   else "Это важная системная папка (Рабочий стол, Загрузки и т.п.).\nТы уверен, что хочешь использовать её как Output?")
            dlg = QMessageBox(self)
            dlg.setWindowTitle("!")
            dlg.setText(msg)
            dlg.setStyleSheet(f"background: {self.theme['bg']}; color: {self.theme['text']};")
            dlg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if dlg.exec() != QMessageBox.StandardButton.Yes:
                return
        if p.exists():
            files_in = list(p.iterdir())
            if files_in:
                msg = (f"'{p.name}' already contains {len(files_in)} item(s).\nCreate a subfolder 'Output' inside it instead?" if self.lang == "en"
                       else f"'{p.name}' уже содержит {len(files_in)} элемент(ов).\nСоздать подпапку 'Output' внутри?")
                dlg = QMessageBox(self)
                dlg.setWindowTitle("?")
                dlg.setText(msg)
                dlg.setStyleSheet(f"background: {self.theme['bg']}; color: {self.theme['text']};")
                dlg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                if dlg.exec() == QMessageBox.StandardButton.Yes:
                    sub = p / "Output"
                    sub.mkdir(exist_ok=True)
                    self.output_edit.setText(str(sub))
                    self._check_delete_warn()
                    return
        self.output_edit.setText(chosen)
        self._check_delete_warn()

    def _get_current_preset_key(self):
        idx = self.codec_combo.currentIndex()
        enabled_idx = 0
        for i in range(self.codec_combo.count()):
            if not self.codec_combo.model().item(i).isEnabled():
                continue
            if i == idx:
                if enabled_idx < len(self._combo_keys):
                    return self._combo_keys[enabled_idx]
            enabled_idx += 1
        return list(PRESETS.keys())[0]

    def _on_codec_change(self, idx):
        item = self.codec_combo.model().item(idx)
        if item and not item.isEnabled():
            self.codec_combo.setCurrentIndex(idx + 1)
            return
        key = self._get_current_preset_key()
        preset = PRESETS.get(key, list(PRESETS.values())[0])
        desc = preset["desc_ru"] if self.lang == "ru" else preset["desc_en"]
        self.codec_desc.setText(desc)
        self._update_codec_combo_labels()
        no_mp4 = preset.get("no_mp4", False)
        self.btn_mp4.setEnabled(not no_mp4)
        if no_mp4:
            self._set_ext("mkv")
            tip = "AV1 не поддерживает MP4 — выберите другой кодек" if self.lang == "ru" else "AV1 does not support MP4 — choose a different codec"
            self.btn_mp4.setToolTip(tip)
        else:
            self.btn_mp4.setToolTip("")

    def _set_ext(self, ext):
        self._ext = ext
        self.btn_mkv.setChecked(ext == "mkv")
        self.btn_mp4.setChecked(ext == "mp4")
        self._check_delete_warn()

    def _set_name(self, keep):
        self._keep_name = keep
        self.btn_name_orig.setChecked(keep)
        self.btn_name_suffix.setChecked(not keep)
        self._check_delete_warn()

    def _set_delete(self, val):
        self._delete_orig = val
        self.btn_del_yes.setChecked(val)
        self.btn_del_no.setChecked(not val)

    def _check_delete_warn(self):
        if not hasattr(self, "del_lbl"):
            return
        in_path = Path(self.input_edit.text()).resolve()
        out_path = Path(self.output_edit.text()).resolve()
        same_dir = in_path == out_path
        same_name = self._keep_name
        if same_dir and same_name:
            tip = ("⚠ Input = Output and no suffix — files will be overwritten!" if self.lang == "en"
                   else "⚠ Input = Output и без суффикса — файлы будут перезаписаны!")
            self.btn_del_yes.setToolTip(tip)
            self.btn_del_no.setToolTip(tip)
            self.del_lbl.setToolTip(tip)
        else:
            self.btn_del_yes.setToolTip("")
            self.btn_del_no.setToolTip("")
            self.del_lbl.setToolTip("")

    def _toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self.theme = DARK if self.dark_mode else LIGHT
        self._apply_theme()

    def _toggle_lang(self):
        self.lang = "en" if self.lang == "ru" else "ru"
        self._update_lang()
        self._on_codec_change(self.codec_combo.currentIndex())

    def _show_help(self):
        dlg = HelpDialog(self.lang, self.theme, self)
        dlg.exec()

    def _update_codec_combo_labels(self):
        key_iter = iter(self._combo_keys)
        current_idx = self.codec_combo.currentIndex()
        current_key = self._get_current_preset_key()
        for i in range(self.codec_combo.count()):
            item = self.codec_combo.model().item(i)
            if not item.isEnabled():
                continue
            key = next(key_iter, None)
            if not key:
                continue
            p = PRESETS[key]
            name = p["name_ru"] if self.lang == "ru" else p["name_en"]
            if i == current_idx:
                group = p["group"]
                self.codec_combo.setItemText(i, f"{group}  |  {name}")
            else:
                self.codec_combo.setItemText(i, name)

    def _update_lang(self):
        ru = self.lang == "ru"
        self.lang_btn.setText("EN" if ru else "RU")
        self.input_lbl.setText("Папка с видео (Input)" if ru else "Input folder")
        self.output_lbl.setText("Папка вывода (Output)" if ru else "Output folder")
        self.codec_lbl.setText("Кодек" if ru else "Codec")
        self.ext_lbl.setText("Формат" if ru else "Format")
        self.name_lbl.setText("Имя файла" if ru else "File name")
        self.del_lbl.setText("Удалить оригиналы" if ru else "Delete originals")
        self.btn_name_orig.setText("Оригинальное" if ru else "Original name")
        self.btn_name_suffix.setText("+ суффикс" if ru else "+ suffix")
        self.btn_del_no.setText("Нет" if ru else "No")
        self.btn_del_yes.setText("Да" if ru else "Yes")
        self.compress_btn.setText("СЖАТЬ" if ru else "COMPRESS")
        self.exit_btn.setText("Выход" if ru else "Exit")
        self._update_codec_combo_labels()
        self._on_codec_change(self.codec_combo.currentIndex())

    def _apply_theme(self):
        t = self.theme
        icon_color = t["text"]

        self.theme_btn.setIcon(_make_svg_icon(SVG_MOON if self.dark_mode else SVG_SUN, icon_color, 16))
        self.theme_btn.setIconSize(QSize(16, 16))
        self.help_btn.setIcon(_make_svg_icon(SVG_INFO, icon_color, 16))
        self.help_btn.setIconSize(QSize(16, 16))

        for btn, svg in [(self.input_browse, SVG_FOLDER), (self.output_browse, SVG_FOLDER),
                         (self.input_reset, SVG_RELOAD), (self.output_reset, SVG_RELOAD)]:
            btn.setIcon(_make_svg_icon(svg, icon_color, 14))
            btn.setIconSize(QSize(14, 14))

        import tempfile, os
        caret_colored = SVG_CARET.replace(b"COLOR", icon_color.encode())
        tmp_svg = Path(tempfile.gettempdir()) / "vc_caret.svg"
        tmp_svg.write_bytes(caret_colored)
        caret_path = str(tmp_svg).replace("\\", "/")

        self.setStyleSheet(f"""
            QMainWindow, QWidget {{
                background: {t['bg']};
                color: {t['text']};
                font-family: 'Segoe UI';
                font-size: 13px;
            }}
            QLineEdit {{
                background: {t['surface']};
                color: {t['text']};
                border: 1px solid {t['border']};
                border-radius: 4px;
                padding: 4px 8px;
            }}
            QComboBox {{
                background: {t['surface']};
                color: {t['text']};
                border: 1px solid {t['border']};
                border-radius: 4px;
                padding: 4px 8px;
                padding-right: 26px;
            }}
            QComboBox::drop-down {{
                subcontrol-origin: padding;
                subcontrol-position: center right;
                width: 22px;
                border: none;
                background: transparent;
            }}
            QComboBox::down-arrow {{
                image: url("{caret_path}");
                width: 14px;
                height: 14px;
            }}
            QComboBox QAbstractItemView {{
                background: {t['surface']};
                color: {t['text']};
                selection-background-color: {t['accent_dim']};
                border: 1px solid {t['border']};
            }}
            QFrame[frameShape="4"] {{
                color: {t['border']};
                background: {t['border']};
                max-height: 1px;
            }}
            QProgressBar {{
                background: {t['surface']};
                border: 1px solid {t['border']};
                border-radius: 3px;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {t['accent_dim']}, stop:1 {t['accent']});
                border-radius: 2px;
            }}
            QLabel {{ color: {t['text']}; }}
        """)

        top_btn_style = f"""
            QPushButton {{
                background: {t['btn_bg']};
                color: {t['text']};
                border: 1px solid {t['border']};
                border-radius: 4px;
                font-size: 12px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: {t['accent_dim']};
                color: {t['bg']};
            }}
        """
        self.lang_btn.setStyleSheet(top_btn_style)
        self.help_btn.setStyleSheet(top_btn_style)
        self.theme_btn.setStyleSheet(top_btn_style)

        icon_btn_style = f"""
            QPushButton {{
                background: {t['surface']};
                color: {t['text']};
                border: 1px solid {t['border']};
                border-radius: 4px;
            }}
            QPushButton:hover {{ background: {t['accent_dim']}; color: {t['bg']}; }}
        """
        for btn in [self.input_browse, self.input_reset, self.output_browse, self.output_reset]:
            btn.setStyleSheet(icon_btn_style)

        toggle_style = f"""
            QPushButton {{
                background: {t['surface']};
                color: {t['text_dim']};
                border: 1px solid {t['border']};
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 12px;
            }}
            QPushButton:checked {{
                background: {t['accent']};
                color: {t['bg']};
                border-color: {t['accent']};
                font-weight: bold;
            }}
            QPushButton:hover:!checked {{
                background: {t['accent_dim']};
                color: {t['bg']};
            }}
            QPushButton:disabled {{
                background: {t['disabled']};
                color: {t['disabled_text']};
                border-color: {t['disabled']};
            }}
        """
        for btn in [self.btn_mkv, self.btn_mp4, self.btn_name_orig, self.btn_name_suffix, self.btn_del_no, self.btn_del_yes]:
            btn.setStyleSheet(toggle_style)

        self.compress_btn.setStyleSheet(f"""
            QPushButton {{
                background: {t['accent']};
                color: {t['bg']};
                border: none;
                border-radius: 4px;
                font-size: 14px;
                font-weight: bold;
                letter-spacing: 2px;
            }}
            QPushButton:hover {{ background: {t['text_bright']}; }}
            QPushButton:disabled {{ background: {t['disabled']}; color: {t['disabled_text']}; }}
        """)

        self.exit_btn.setStyleSheet(f"""
            QPushButton {{
                background: {t['btn_bg']};
                color: {t['text']};
                border: 1px solid {t['border']};
                border-radius: 4px;
                font-size: 12px;
            }}
            QPushButton:hover {{ background: {t['error']}; color: white; border-color: {t['error']}; }}
        """)

        self.codec_desc.setStyleSheet(f"color: {t['text_dim']}; font-size: 11px; background: {t['surface']};")
        self.codec_desc_scroll.setStyleSheet(f"""
            QScrollArea {{ border: 1px solid {t['border']}; background: {t['surface']}; }}
            {_thin_scrollbar_style(t)}
        """)
        self.prog_count.setStyleSheet(f"color: {t['text_dim']}; font-size: 11px;")
        self.ffmpeg_lbl.setStyleSheet(f"color: {t['accent']}; font-size: 10px; font-family: 'Consolas', monospace;")

    def _start_compress(self):
        ffmpeg = find_ffmpeg()
        if not ffmpeg:
            self._show_error(
                "ffmpeg not found. Place ffmpeg.exe next to the program or in the 'ffmpeg' subfolder." if self.lang == "en"
                else "ffmpeg не найден. Положи ffmpeg.exe рядом с программой или в папку 'ffmpeg'."
            )
            return

        in_dir = Path(self.input_edit.text().strip())
        out_dir = Path(self.output_edit.text().strip())

        if not in_dir.is_absolute():
            self._show_error(
                f"Invalid Input path:\n{in_dir}" if self.lang == "en"
                else f"Некорректный путь Input:\n{in_dir}"
            )
            return

        if not in_dir.exists():
            msg = (f"Input folder does not exist:\n{in_dir}\n\nCreate it?" if self.lang == "en"
                   else f"Папка Input не существует:\n{in_dir}\n\nСоздать её?")
            dlg = QMessageBox(self)
            dlg.setWindowTitle("?")
            dlg.setText(msg)
            dlg.setStyleSheet(f"background: {self.theme['bg']}; color: {self.theme['text']};")
            dlg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if dlg.exec() == QMessageBox.StandardButton.Yes:
                in_dir.mkdir(parents=True, exist_ok=True)
            else:
                return

        video_files = sorted([p for p in in_dir.iterdir() if p.is_file() and p.suffix.lower() in VIDEO_EXTS])
        if not video_files:
            self._show_error(
                "No video files found in Input folder." if self.lang == "en"
                else "В папке Input не найдено видео-файлов."
            )
            return

        out_dir.mkdir(parents=True, exist_ok=True)
        preset_key = self._get_current_preset_key()

        if self._delete_orig and not self.skip_delete_confirm:
            msg = f"Delete original files from:\n{in_dir}\n\nAre you sure?" if self.lang == "en" else f"Удалить оригинальные файлы из:\n{in_dir}\n\nВы уверены?"
            dlg = QMessageBox(self)
            dlg.setWindowTitle("!")
            dlg.setText(msg)
            dlg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            cb = QCheckBox("Don't ask again this session" if self.lang == "en" else "Не спрашивать до закрытия программы")
            dlg.setCheckBox(cb)
            if dlg.exec() != QMessageBox.StandardButton.Yes:
                return
            if cb.isChecked():
                self.skip_delete_confirm = True

        self.results = {"success": 0, "skipped": 0, "failed": 0, "total": len(video_files), "details": [], "total_mb_in": 0.0, "total_mb_out": 0.0}
        self._session_start_time = __import__("time").time()
        self._file_start_time = __import__("time").time()
        self._last_fps = ""
        self._last_speed = ""
        self.prog_main.setMaximum(len(video_files))
        self.prog_main.setValue(0)
        self.prog_count.setText(f"0 / {len(video_files)}")
        self.compress_btn.setEnabled(False)

        self.worker = EncodeWorker(video_files, out_dir, ffmpeg, preset_key, f".{self._ext}", self._keep_name, self._delete_orig)
        self.worker.progress.connect(self._on_progress)
        self.worker.file_done.connect(self._on_file_done)
        self.worker.finished.connect(self._on_finished)
        self.worker.ffmpeg_line.connect(self._on_ffmpeg_line)
        self.worker.start()

    def _on_ffmpeg_line(self, line):
        if not line:
            self.ffmpeg_lbl.setText("")
            self._last_fps = ""
            self._last_speed = ""
            return
        parts = {}
        for chunk in line.split():
            if "=" in chunk:
                k, _, v = chunk.partition("=")
                parts[k.strip()] = v.strip()
        fps = parts.get("fps", "")
        speed = parts.get("speed", "")
        if fps and fps not in ("0", "N/A"):
            self._last_fps = fps
        if speed and speed not in ("0x", "N/A", "0.0x"):
            self._last_speed = speed
        elapsed = int(__import__("time").time() - self._file_start_time)
        m, s = divmod(elapsed, 60)
        elapsed_str = f"{m:02d}:{s:02d}"
        ru = self.lang == "ru"
        elapsed_label = "прошло" if ru else "elapsed"
        fps_str = (self._last_fps or "—").rjust(5)
        speed_str = (self._last_speed or "—").rjust(7)
        self.ffmpeg_lbl.setText(f"{elapsed_label} {elapsed_str}    fps {fps_str}    speed {speed_str}")

    def _on_progress(self, done, total):
        self._file_start_time = __import__("time").time()
        self.prog_main.setValue(done)
        self.prog_count.setText(f"{done} / {total}")

    def _on_file_done(self, name, old_mb, new_mb, status):
        if status == "ok":
            self.results["success"] += 1
            self.results["total_mb_in"] += old_mb
            self.results["total_mb_out"] += new_mb
            ratio = (1 - new_mb / old_mb) * 100 if old_mb > 0 else 0
            self.results["details"].append(f"✓ {name}  {old_mb:.1f} → {new_mb:.1f} MB  ({ratio:.1f}%)")
        elif status in ("skipped", "exists"):
            self.results["skipped"] += 1
            self.results["details"].append(f"↷ {name}  (skipped)")
        else:
            self.results["failed"] += 1
            self.results["details"].append(f"✗ {name}  ERROR")

    def _on_finished(self, success, skipped, failed):
        import time
        elapsed = int(time.time() - self._session_start_time)
        h, rem = divmod(elapsed, 3600)
        m, s = divmod(rem, 60)
        if h > 0:
            total_time = f"{h}ч {m:02d}м {s:02d}с" if self.lang == "ru" else f"{h}h {m:02d}m {s:02d}s"
        else:
            total_time = f"{m}м {s:02d}с" if self.lang == "ru" else f"{m}m {s:02d}s"
        self.results["success"] = success
        self.results["skipped"] = skipped
        self.results["failed"] = failed
        self.results["total_time"] = total_time
        self.compress_btn.setEnabled(True)
        self.ffmpeg_lbl.setText("")
        dlg = ResultDialog(self.results, self.lang, self.theme, self)
        dlg.exec()

    def _show_error(self, msg):
        dlg = QMessageBox(self)
        dlg.setWindowTitle("Error" if self.lang == "en" else "Ошибка")
        dlg.setText(msg)
        dlg.setStyleSheet(f"background: {self.theme['bg']}; color: {self.theme['text']};")
        dlg.exec()


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    w = MainWindow()
    w.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()

# Dağıtılan bileşenler

| Bileşen | Sürüm ve kaynak |
|---|---|
| Python | Linux derlemesinde CPython 3.12.14, Windows'ta python.org CPython 3.12.10 embeddable x64. CPython lisansı bu dizinde. |
| Qt / PySide6 / Shiboken | Qt for Python 6.12.0. Yeniden dağıtılabilir dinamik kitaplıklar uygulama dizinindedir. Qt ve PySide kaynakları https://download.qt.io/official_releases/qt/ ve https://download.qt.io/official_releases/QtForPython/ adreslerinde bulunur. |
| Qt Multimedia / FFmpeg | Qt 6.12 masaüstü wheel paketinin FFmpeg arka ucu. FFmpeg kaynakları https://ffmpeg.org/download.html adresindedir. |
| llama.cpp | ggml-org/llama.cpp b6500. CPU ve Vulkan arka uçları. Linux ve Windows arşivlerinin SHA-256 değerleri tools/prepare_engines.py içindedir. |
| Whisper | ggml-org/whisper.cpp v1.8.2. Linux CPU yürütülebiliri bu sürümün kaynağından derlendi. Windows x64 yürütülebiliri aynı sürümün resmi paketinden alındı. |
| Piper | rhasspy/piper 2023.11.14-2. libpiper_phonemize, eSpeak NG ve ONNX Runtime içerir. Kaynaklar https://github.com/rhasspy/piper, https://github.com/rhasspy/piper-phonemize, https://github.com/espeak-ng/espeak-ng ve https://github.com/microsoft/onnxruntime adreslerindedir. |
| Ders kayıtları | Kullanıcının yüklediği Preview 6 içerik veritabanı ve Alpha Audio arşivi. |

İsteğe bağlı Qwen GGUF, Whisper tiny.en ve Lessac ses modeli, model merkezinden ayrı indirilir. Tam sürüm revizyonları, dosya adresleri ve SHA-256 değerleri linguatr/downloads.py içindedir. Sağlayıcıların model kartları Hugging Face üzerindeki Qwen/Qwen2.5-1.5B-Instruct-GGUF, Qwen/Qwen2.5-3B-Instruct-GGUF, ggerganov/whisper.cpp ve rhasspy/piper-voices depolarındadır.

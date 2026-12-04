# models/

Aqui van los modelos. **No se suben a GitHub** (pesan cientos de MB).
Para descargarlos: `bash scripts/download_models.sh`

| Carpeta | Contenido | Lo usa |
|---|---|---|
| `vosk/` | Modelos de STT: `vosk-model-small-en-us-0.15` (frase) y `vosk-model-small-es-0.42` (nombre del invitado) | `stt_engine.py` / `stt_node` |
| `piper/` | Voces del TTS (`en_US-amy-medium`, `en_US-ryan-medium`) | `tts_engine.py` / `tts_node` |
| `bert/` | BERT de ordenes (`checkpoint-339` del repo de Juan Rivera) | `bert_extractor.py` / `bert_node` |
| `llm/` | Sin uso: el LLM (Phi-4 Mini) corre en Ollama, en el computador | — |

#!/usr/bin/env bash
# Descarga los modelos en models/ (no se suben a GitHub).
# Uso: bash scripts/download_models.sh
set -e
cd "$(dirname "$0")/.."
mkdir -p models/vosk models/piper models/llm models/bert

# ---------- STT: Vosk (ingles para la frase, espanol para el nombre) ----------
for VOSK in vosk-model-small-en-us-0.15 vosk-model-small-es-0.42; do
    if [ ! -d "models/vosk/$VOSK" ]; then
        echo "Descargando $VOSK..."
        wget -q --show-progress -O /tmp/$VOSK.zip "https://alphacephei.com/vosk/models/$VOSK.zip"
        unzip -q /tmp/$VOSK.zip -d models/vosk/
        rm /tmp/$VOSK.zip
    else
        echo "$VOSK ya esta descargado."
    fi
done

PIPER_URL=https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US
for VOZ in amy ryan; do
    for EXT in onnx onnx.json; do
        ARCHIVO=models/piper/en_US-$VOZ-medium.$EXT
        if [ ! -s "$ARCHIVO" ]; then
            echo "Descargando Piper: en_US-$VOZ-medium.$EXT"
            wget -q --show-progress -O "$ARCHIVO" "$PIPER_URL/$VOZ/medium/en_US-$VOZ-medium.$EXT"
        fi
    done
done
echo "Voces de Piper listas en models/piper"

# ---------- LLM (Juliana y Sara) ----------
# TODO: descargar el modelo elegido en models/llm/

# ---------- BERT (ordenes: objeto y lugar) ----------
BERT_URL=https://media.githubusercontent.com/media/JuanRivera182003/LLM-/main/bert_token_classification_model/checkpoint-339
for f in config.json model.safetensors tokenizer.json tokenizer_config.json special_tokens_map.json vocab.txt; do
    if [ ! -s "models/bert/$f" ]; then
        echo "Descargando BERT: $f"
        wget -q --show-progress -O "models/bert/$f" "$BERT_URL/$f"
    fi
done
echo "BERT listo en models/bert"

echo "Listo."

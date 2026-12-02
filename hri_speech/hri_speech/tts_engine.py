from io import BytesIO
from pathlib import Path
import os
import re
import wave

import numpy as np
import sounddevice as sd
from piper import PiperVoice

VOZ = "en_US-amy-medium"
voces = {}


def ruta_voz(nombre):
    opciones = [
        Path(os.environ.get("HRI_MODELS_DIR", "")) / "piper" / f"{nombre}.onnx",
        Path(__file__).resolve().parents[2] / "models" / "piper" / f"{nombre}.onnx",
    ]
    for ruta in opciones:
        if ruta.is_file():
            return ruta
    raise FileNotFoundError(f"No esta la voz {nombre}.onnx en models/piper (bash scripts/download_models.sh)")


def cargar(nombre):
    if nombre not in voces:
        voces[nombre] = PiperVoice.load(str(ruta_voz(nombre)))
    return voces[nombre]


dicc_pronun = {"cocacola": "coh cah colah",
"coca-cola": "coh cah colah",
"MILO": "may loh",
"UNAB": "uhnab",
"chile": "shih leh",
"andes": "ahn des",
"robot": "roh boht",
"MARTA": "marh tah",
"martha": "marh tah",
"pepsi": "pet ci",
"fanta": "fan tah",
"alejandra": "ah leh hahn drah",
"nicolás": "nee coh lahs",
"nicolas": "nee coh lahs",
"diego": "dee eh goh",
"rubik": "roo bick",
"redbull": "red bull",
"tv_stand": "tee vee stand",
"tv": "tee vee",
"bedside_table": "bedside table",
"coat_rack": "coat rack",
"coffee_table": "coffee table",
"cooking_table": "cooking table",
"dining_table": "dining table",
"dinner_table": "dinner table",
"kitchen_trash_bin": "kitchen trash bin",
"laundry_table": "laundry table",
"laundry_trash_bin": "laundry trash bin",
"living_room": "living room",
"washing_machine": "washing machine"
}


def correct_pronun(text):
    for palabra, pronun in dicc_pronun.items():
        text = re.sub(r"\b" + re.escape(palabra) + r"(?=s?\b)", pronun, text, flags=re.IGNORECASE)
    return text


def hablar(texto, voz=VOZ):
    modelo = cargar(voz)
    with BytesIO() as buffer:
        with wave.open(buffer, "wb") as archivo_wav:
            modelo.synthesize_wav(correct_pronun(texto), archivo_wav)
        buffer.seek(0)
        with wave.open(buffer, "rb") as archivo_wav:
            frecuencia = archivo_wav.getframerate()
            audio = archivo_wav.readframes(archivo_wav.getnframes())
    sd.play(np.frombuffer(audio, dtype=np.int16), frecuencia)
    sd.wait()


def hablar_con_piper(texto):
    hablar(texto)


def main():
    text_to_synth = (
        "On a quiet morning, the curious robot walked through the garden, greeting every bird and flower while practicing each word slowly, clearly, and with a cheerful voice."
    )
    hablar(text_to_synth)


if __name__ == "__main__":
    main()

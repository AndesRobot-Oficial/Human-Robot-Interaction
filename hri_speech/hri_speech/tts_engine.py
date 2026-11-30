from pathlib import Path
import wave
import sounddevice as sd
from piper import PiperVoice

import wave
import numpy as np
import sounddevice as sd
from piper import PiperVoice

modelo = "voces/en_US-ryan-medium.onnx"
voz = PiperVoice.load(modelo)

def hablar_con_piper(texto):
    texto_pronunciacion = correct_pronun(texto)

    with wave.open("respuesta.wav", "wb") as archivo_wav:
        voz.synthesize_wav(texto_pronunciacion, archivo_wav)

    with wave.open("respuesta.wav", "rb") as archivo_wav:
        audio = archivo_wav.readframes(archivo_wav.getnframes())
        muestras = np.frombuffer(audio, dtype=np.int16)
        frecuencia = archivo_wav.getframerate()

    sd.play(muestras, frecuencia)
    sd.wait()
# Busca el modelo dentro de Human-Robot-Interaction/voces
carpeta_proyecto = Path(__file__).resolve().parents[2]
modelo = carpeta_proyecto / "voces" / "en_US-lessac-medium.onnx"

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

voz = PiperVoice.load(str(modelo))


def correct_pronun(text):
    for palabra, pronunciacion in dicc_pronun.items():
        text = text.replace(palabra, pronunciacion)
    return text

def main():
    text_to_synth = (
        "On a quiet morning, the curious robot walked through the garden, greeting every bird and flower while practicing each word slowly, clearly, and with a cheerful voice."
    )

    texto_pronunciacion = correct_pronun(text_to_synth)

    # Guarda el audio en un archivo WAV
    archivo_audio = "prueba.wav"
    with wave.open(archivo_audio, "wb") as wav_file:
        voz.synthesize_wav(texto_pronunciacion, wav_file)

    # Lee el archivo y lo reproduce
    with wave.open(archivo_audio, "rb") as wav_file:
        audio = wav_file.readframes(wav_file.getnframes())
        import numpy as np
        sonido = np.frombuffer(audio, dtype=np.int16)
        sd.play(sonido, wav_file.getframerate())
        sd.wait()

if __name__ == "__main__":
    main() 
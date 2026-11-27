from espeak_ng import espeak_AUDIO_OUTPUT
import espeak_ng
import re
#import time

"""
Simple 'hello world' example.
"""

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

VOZ = "mb-us1"
iniciado = False


def correct_pronun(text):
    for palabra, pronun in dicc_pronun.items():
        text = re.sub(r"\b" + re.escape(palabra) + r"(?=s?\b)", pronun, text, flags=re.IGNORECASE)
    return text


def hablar(texto, voz=VOZ):
    global iniciado
    if not iniciado:
        espeak_ng.initialize(output=espeak_AUDIO_OUTPUT.AUDIO_OUTPUT_SYNCH_PLAYBACK)
        iniciado = True
    espeak_ng.set_voice_by_properties(name=voz)
    espeak_ng.synth(correct_pronun(texto))


def main():
    text_to_synth = "MARTA and MILO are two robots that can bring drinks such as Pepsi, Coca-Cola, or Fanta. They belong to Andes Robot; furthermore, MILO is from Chile, and MARTA is from Colombia."
    print("texto en lenguaje original: ", text_to_synth)
    text_to_synth = correct_pronun(text_to_synth)
    print("texto con cambio de pronunciacion: ", text_to_synth)

    espeak_ng.initialize(output=espeak_AUDIO_OUTPUT.AUDIO_OUTPUT_SYNCH_PLAYBACK)
    espeak_ng.set_voice_by_properties(name="2")
    espeak_ng.synth(text_to_synth)


if __name__ == "__main__":
    main()

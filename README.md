# Human-Robot-Interaction

Paquetes de ROS 2 Humble de Interacción Humano-Robot (HRI) de AndesRobot para RoboCup@Home 2027.
HRI tiene tres partes: **Voz** (STT, TTS y timbre), **Intérprete** (LLM para nombre y bebida, BERT para órdenes)
y **Orquestador** (lleva el flujo del reto y da las órdenes al resto del robot).

## 1. Contenido

| Carpeta | Qué tiene |
|---|---|
| `hri_speech` | `stt_engine.py` (Vosk), `tts_engine.py` (Piper), `timbre_engine.py` y sus nodos `stt_node`, `tts_node`, `timbre_node` |
| `hri_llm` | Extractores de nombre y bebida con Phi-4 Mini (Ollama) y `llm_node` |
| `hri_bert` | Extractor de objeto y lugar con BERT y `bert_node` |
| `hri_orchestrator` | `task_orchestrator_node` (el flujo), `conectores.py` (tópicos y acciones hacia el resto del robot), `simulador_equipos` y la configuración |
| `hri_bringup` | `hri.launch.py`, arranca todo |
| `scripts/` | `download_models.sh` (modelos), `install_apt.sh` y `install_deps.sh` (dependencias sin Docker) |
| `models/` | Modelos descargados (no se suben a GitHub) |
| `docs/` | Arquitectura, interfaces, Docker y dependencias |
| `Dockerfile`, `docker-compose.yml`, `docker/` | Contenedor de desarrollo |

## 2. Herramientas y librerías

| Parte | Herramientas y librerías |
|---|---|
| Base | Ubuntu 22.04, ROS 2 Humble (`rclpy`), Docker y Docker Compose |
| STT | Vosk (`vosk-model-small-en-us-0.15` para la frase, `vosk-model-small-es-0.42` para el nombre del invitado), `sounddevice` |
| TTS | Piper (`piper-tts` 1.3.0, voces `en_US-amy-medium` y `en_US-ryan-medium`), `sounddevice`, `numpy` |
| Timbre | `sounddevice`, `numpy` |
| LLM | Ollama con `phi4-mini:3.8b`, `ollama`, `pydantic` |
| BERT | `transformers` 4.46.3, `torch` 2.5.1 (CPU), modelo `checkpoint-339` |
| Orquestador | `rclpy`, `nav2_msgs`, PyYAML |

Las librerías de Python están en `requirements.txt` y los paquetes del sistema en `apt-packages.txt`.
Cómo agregar una nueva: [`docs/dependencias.md`](docs/dependencias.md).

## 3. Instalar (una vez)

Necesita Ubuntu 22.04 o 24.04 con Docker ([`docs/docker.md`](docs/docker.md)), micrófono y parlante.

```bash
git clone git@github.com:AndesRobot-Oficial/Human-Robot-Interaction.git
cd Human-Robot-Interaction
bash scripts/download_models.sh
curl -fsSL https://ollama.com/install.sh | sh
ollama pull phi4-mini:3.8b
docker compose up -d --build
```

`download_models.sh` baja los dos modelos de Vosk (`models/vosk/`), las voces de Piper (`models/piper/`) y BERT (`models/bert/`).
Ollama corre en el computador, fuera de Docker; el contenedor lo ve porque usa la red del computador
(`network_mode: host`).

El contenedor usa `ROS_DOMAIN_ID=12` y `ROS_LOCALHOST_ONLY=0`. Para cambiarlo:
`ROS_DOMAIN_ID=42 docker compose up -d`.

Compilar (dentro del contenedor, `docker compose exec hri bash`):

```bash
cd ~/hri_ws && colcon build --symlink-install && source install/setup.bash
```

Si `colcon build` falla con `can't copy ... doesn't exist`, quedaron restos de una compilación vieja:
`rm -rf ~/hri_ws/build/* ~/hri_ws/install/*` y compilar de nuevo.

## 4. Probar cada parte sola (sin ROS)

Dentro del contenedor, en `~/hri_ws/src/andesrobot_hri`:

| Parte | Comando | Qué hacer |
|---|---|---|
| STT libre | `python3 -c "import sys; sys.path.insert(0,'hri_speech'); from hri_speech.stt_engine import escuchar; print(escuchar('libre'))"` | Decir "My name is John and I like coffee" |
| STT orden | lo mismo con `escuchar('orden')` | Decir "Bring me the bowl from the kitchen" |
| STT invitado | lo mismo con `escuchar('invitado')` | Decir "My name is Alejandra and I like coffee". Devuelve también `nombre_es` |
| TTS | `python3 hri_speech/hri_speech/tts_engine.py` | Escuchar la frase de prueba |
| LLM | `python3 hri_llm/hri_llm/name_extractor.py --text "Hi, my name is John and I like coffee"` | No hay que hablar |
| BERT | `python3 hri_bert/hri_bert/bert_extractor.py "bring me the bowl from the kitchen"` | No hay que hablar |
| Timbre | `python3 hri_speech/hri_speech/timbre_engine.py` (o `... calibrar`) | Poner un sonido de timbre |

## 5. Probar todo en ROS 2

```bash
ros2 launch hri_bringup hri.launch.py simular:=true
```

`simular:=true` arranca `simulador_equipos`, que responde en lugar del resto del robot. En otra terminal:

```bash
ros2 topic pub --once /orquestador/iniciar std_msgs/msg/Bool "{data: true}"
```

Después: poner el timbre, decir el nombre y la bebida, y cuando pregunte qué traer, decir por ejemplo
"Bring me the bowl from the kitchen". El robot hace el flujo con los dos invitados, los presenta y recibe la bolsa.
`ros2 topic echo /orquestador/estado` muestra en qué paso va.

Argumentos del launch: `simular` (false), `iniciar` (false: arranca solo, sin el `pub`),
`esperar_timbre` (true: false salta el timbre). Sin `simular`, el orquestador usa las interfaces reales descritas en
[`docs/contratos_externos.md`](docs/contratos_externos.md).
Con `simular:=true`, `simular_navegacion`, `simular_vision` y `simular_garra` (true) eligen qué equipos simula;
por ejemplo, con la navegación real del robot: `simular:=true simular_navegacion:=false`.
`lugares` (vacío = `casa_lugares.yaml`) es la ruta del archivo de lugares del mapa. Para usar los de Navegación,
arrancar el contenedor con `MAPAS_DIR=~/AndesRobot/Navegation/maps docker compose up -d` y lanzar con
`lugares:=/home/hri/maps/<sitio>_lugares.yaml`. Al arrancar, el orquestador avisa qué lugares del reto faltan en ese archivo.

Para probar un nodo suelto se puede publicar a mano, por ejemplo
`ros2 topic pub --once /hri/say std_msgs/msg/String "{data: 'Hello'}"`.

## 6. Configuración (sin tocar código)

| Archivo | Para qué |
|---|---|
| `hri_orchestrator/config/frases.yaml` | Todo lo que dice el robot. `{nombre}`, `{objeto}`, etc. se reemplazan solos |
| `hri_orchestrator/config/nombres.yaml` | `lugares_reto`: lugares del flujo → lugar del mapa (`puerta: indoor`). `lugares`: lo que dice la persona → lugar del mapa (`fridge: refrigerator`). `objetos`: lo que dice la persona → clase de objeto (`red bull: redbull_can`). `ubicacion_objetos`: dónde buscar cada objeto si la orden no dice el lugar (`bag: coat_rack`) |
| `hri_orchestrator/config/topicos.yaml` | Nombres y tipos de los tópicos y acciones que usa el orquestador |
| `hri_orchestrator/config/casa_lugares.yaml` | Lugares de la casa: nombre → pose (`x`, `y`, `yaw`) en el mapa |
| `hri_speech/config/voz.yaml` | Límite y pausa del STT, `nombres_es` (nombres de los invitados separados por coma, para nombres que no estén en `NOMBRES_COMUNES` de `stt_engine.py` o para que el STT solo escuche esos; vacío = usa la lista común), voz del TTS (`en_US-amy-medium` Martha, `en_US-ryan-medium` Milo) y valores del timbre |

## 7. Documentación

| Archivo | Qué explica |
|---|---|
| [`docs/arquitectura.md`](docs/arquitectura.md) | Nodos, tópicos internos, conectores y flujo del reto |
| [`docs/contratos_externos.md`](docs/contratos_externos.md) | Lo que el orquestador envía y espera por cada tópico y acción |
| [`docs/docker.md`](docs/docker.md) | Instalar Docker y uso diario del contenedor |
| [`docs/dependencias.md`](docs/dependencias.md) | Dónde agregar librerías y modelos |

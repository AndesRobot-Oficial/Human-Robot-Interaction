# Contrato de HRI con los otros equipos

El orquestador de HRI (`task_orchestrator_node`) es el único que da órdenes. Manda cada pedido por un tópico
o una acción y espera la respuesta del otro equipo. Todo lo de este documento está en
`hri_orchestrator/config/topicos.yaml`: si un equipo usa otro nombre de tópico, se cambia ahí sin tocar código.

- Todos los equipos deben usar el mismo `ROS_DOMAIN_ID` (12 en Martha).
- Si un equipo no responde a tiempo, HRI deja un aviso en el log y sigue con el paso siguiente.
- Los textos que se comparan (ID de invitado, clase de objeto) deben ser **exactamente** los que manda HRI.
- `hri_orchestrator/hri_orchestrator/simulador_equipos.py` responde como lo haría cada equipo: sirve de ejemplo
  de qué publicar y cuándo.

## Navegación

| Sentido | Interfaz | Tipo | Contenido | Espera de HRI |
|---|---|---|---|---|
| HRI → Navegación | `/nav/navigate_to_pose` | Acción `nav2_msgs/action/NavigateToPose` | `pose` en el frame `map`: `x`, `y` y la orientación calculada del `yaw` del lugar | Servidor: 5 s. Aceptación: 10 s. Resultado: `tiempo_max_s` de `topicos.yaml` (120 s); si se vence, cancela la meta |

HRI considera que llegó solo si el resultado es `SUCCEEDED`. Si no llega, envía la meta otra vez
(`reintentos_nav` del orquestador, 1 por defecto) y, si vuelve a fallar, lo dice en voz alta y sigue con el reto.

Las poses salen de `hri_orchestrator/config/casa_lugares.yaml`, copia de `maps/casa_lugares.yaml` del repo
`Navegation`. Con el robot real se usa el `maps/<sitio>_lugares.yaml` de `Navegation` con el argumento `lugares` del launch. HRI usa estos nombres de lugar, así que el archivo de lugares del robot real debe tenerlos:

| Lugar | Para qué |
|---|---|
| `indoor` | Puerta: recibir al invitado |
| `sofa` | Llevar al invitado y tomar su pedido |
| `living_room` | Sala: entregar el objeto |
| `cabinet`, `refrigerator`, `coffee_table`, `shelf`, `coat_rack` | Lugar por defecto de cada objeto (`ubicacion_objetos` en `nombres.yaml`) |
| Los de `lugares` en `nombres.yaml` | Cuando el invitado dice dónde buscar ("from the fridge") |

## Visión

| Sentido | Interfaz | Tipo | Contenido | Espera de HRI |
|---|---|---|---|---|
| HRI → Visión | `/vision/registrar_persona` | `std_msgs/String` | ID del invitado: `invitado_1` o `invitado_2`. Se manda al llegar a la puerta | — |
| Visión → HRI | `/vision/persona_registrada` | `std_msgs/String` | El **mismo ID** cuando la cara quedó registrada | 30 s, mientras HRI conversa |
| HRI → Visión | `/vision/buscar_objeto` | `std_msgs/String` | Clase a buscar (`cup`, `redbull_can`, `bowl`…). Se manda al llegar al lugar del objeto | — |
| Visión → HRI | `/detected_object` | `std_msgs/String` | **Exactamente la clase pedida** cuando la encuentra | 30 s |
| Visión → HRI | `/object_position` | `geometry_msgs/Point` | Posición del objeto. HRI la recibe pero todavía no la usa | — |
| Visión → HRI | `/vision/persona_al_frente` | `std_msgs/String` | ID del invitado que el robot tiene enfrente (el mismo de `registrar_persona`) | 30 s, al volver a la sala |
| Visión → HRI | `/vision/personas_sofa` | `std_msgs/String` (JSON) | Lado del sofá de cada invitado: `{"invitado_1": "izquierda", "invitado_2": "derecha"}` | 30 s, antes de presentarlos |

Las clases que puede pedir HRI son las de `objetos` en `hri_orchestrator/config/nombres.yaml`.

## Garra

| Sentido | Interfaz | Tipo | Contenido | Espera de HRI |
|---|---|---|---|---|
| HRI → Garra | `/garra/agarrar` | `std_msgs/String` | Clase del objeto que Visión acaba de encontrar | — |
| Garra → HRI | `/garra/tiene_objeto` | `std_msgs/Bool` | `true` cuando tiene el objeto | 60 s |
| HRI → Garra | `/garra/entregar` | `std_msgs/Bool` | `true`: entregar el objeto a la persona que está enfrente; la garra le da 3 s para tomarlo | — |
| Garra → HRI | `/garra/entregado` | `std_msgs/Bool` | `true` cuando lo soltó | 30 s |
| HRI → Garra | `/garra/proceder` | `std_msgs/Bool` | `true`: tomar la bolsa que el anfitrión pone en la garra | La respuesta llega por `/garra/tiene_objeto` (`true`), 60 s |

## Estructura y Electrónica

HRI todavía no usa ninguna interfaz de `/base/`. El reto empieza con:

| Sentido | Interfaz | Tipo | Contenido |
|---|---|---|---|
| Cualquiera → HRI | `/orquestador/iniciar` | `std_msgs/Bool` | `true` para empezar. Lo puede publicar el botón de inicio o una terminal |

## Lo que publica HRI

| Interfaz | Tipo | Contenido |
|---|---|---|
| `/orquestador/estado` | `std_msgs/String` | El paso en que va el reto, en texto (`yendo a sofa (sofa)`, `agarrando cup`…) |

## Orden en que HRI usa cada interfaz

Por cada invitado:

1. Timbre (interno de HRI) → `navigate_to_pose` a `indoor`.
2. `registrar_persona` mientras pregunta el nombre y la bebida → `persona_registrada`.
3. `navigate_to_pose` a `sofa` → pregunta qué traer.
4. `navigate_to_pose` al lugar del objeto → `buscar_objeto` → `detected_object` → `agarrar` → `tiene_objeto`.
5. `navigate_to_pose` a `living_room` → `persona_al_frente` → `entregar` → `entregado`.

Al final: `personas_sofa` → presentaciones → `buscar_objeto` con `bag` → `proceder` → `tiene_objeto`.

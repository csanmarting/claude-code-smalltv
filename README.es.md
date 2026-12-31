# Claude Code en un GeekMagic SmallTV PRO

[English](README.md)

Una pantallita de escritorio que muestra lo que está haciendo Claude Code: modelo, nivel de esfuerzo, contexto usado, tokens totales y costo estimado. Se actualiza sola cuando cambias de modelo o de sesión.

<img src="docs/smalltv.jpg" width="360" alt="SmallTV PRO amarillo que muestra MYTHOS 5.2, ULTRACODE y 23 por ciento del contexto usado"> <img src="docs/screen.gif" width="240" alt="La pantalla animada de Ultracode">

- Funciona con el firmware de fábrica. No hay que abrir el equipo ni grabarle nada.
- Todo queda en tu red local. Solo lee los archivos de sesión que Claude Code ya guarda en tu computador.
- Ultracode y max llevan un anillo animado. Los demás niveles cambian de color.

Probado en Windows 11 con Python 3.12 y un SmallTV PRO con firmware V3.3.76EN. macOS y Linux todavía no están probados.

## Qué muestra la pantalla

De arriba a abajo, en la foto:

| En pantalla | Qué significa |
| --- | --- |
| `MYTHOS 5.2` | El modelo de Claude que dio la última respuesta. |
| `ULTRACODE` | El nivel de esfuerzo. Low va en rojo, medium en amarillo, high en naranjo, xhigh en cian, y Ultracode y max en morado o arcoíris con el anillo en movimiento. |
| `234k/1.0M` | Los tokens que hay ahora en el contexto, sobre el tamaño de la ventana. |
| `23%` y la barra | Qué tan lleno está el contexto. Verde bajo 60 %, naranjo hasta 85 % y rojo desde ahí. |
| `20.1M tok` | Todos los tokens de la sesión, contando lo que se lee del caché. |
| `US$ 15` | Costo estimado de la sesión a precio de lista de la API. |

Revisa la sesión cada 15 segundos y manda una imagen nueva solo cuando algo cambió. La subida demora varios segundos. Un cambio de modelo aparece después de la siguiente respuesta de Claude.

## Qué necesitas

- Un GeekMagic **SmallTV PRO** ([sitio oficial](https://geekmagic.cc/products/smalltv-pro/) o [la publicación donde compré el mío](https://www.aliexpress.com/item/1005010250156249.html)). Los otros modelos de GeekMagic no están probados.
- Una red WiFi de 2,4 GHz a la que también llegue tu computador. El equipo no soporta 5 GHz.
- Python 3.10 o superior, y Claude Code.

## 1. Conecta el equipo a tu WiFi

La primera vez el equipo no conoce tu WiFi, así que crea uno propio. Te conectas a ese con el celular solo para decirle qué red tiene que usar.

1. Enchúfalo por USB. El cable solo le da corriente.
2. En el celular, abre los ajustes de WiFi y conéctate a la red que se llama `SmallTV PRO`. No tiene clave. Si el celular avisa que no hay internet, quédate conectado.
3. En el navegador del celular, escribe `192.168.4.1` en la barra de direcciones. Esa es siempre la dirección del equipo mientras estás en su propio WiFi.
4. En **Network**, elige el WiFi de tu casa, escribe su clave y toca **SAVE**.
5. El equipo se reinicia y `SmallTV PRO` desaparece. Vuelve a conectar el celular al WiFi de tu casa.

Si la página no carga, apaga los datos móviles un momento: el celular manda la consulta por la red móvil porque este WiFi no tiene internet.

<img src="docs/wifi-1.png" width="300" alt="Página Network del equipo, con la lista de redes WiFi"> <img src="docs/wifi-2.png" width="300" alt="Red elegida y campo de la clave listo">

Si recuerda una red anterior y `SmallTV PRO` no aparece, córtale la corriente dos veces mientras se llena la barra de inicio y déjalo partir a la tercera. Si todavía puedes abrir su página, **System > Factory Reset** también la trae de vuelta. Las imágenes que subiste se conservan.

### ¿Qué dirección tiene ahora?

`192.168.4.1` solo sirve en el WiFi propio del equipo. En el WiFi de tu casa, tu router le da otra dirección, por ejemplo `192.168.1.50`. El equipo la muestra en su pantalla mientras parte. Anótala.

No tienes que buscarla: Claude encuentra el equipo solo. Si no lo logra, dile la dirección que viste.

## 2. Deja que Claude haga el resto

Abre Claude Code en tu computador y pega esto:

```
Configura mi GeekMagic SmallTV PRO con https://github.com/csanmarting/claude-code-smalltv
Ya está conectado a mi WiFi. Clona el repo, sigue su CLAUDE.md y haz todo:
busca el equipo, configúralo, agrega el hook y déjalo partiendo con mi computador.
```

Claude encuentra el equipo, manda la imagen, la deja en pantalla y la mantiene al día. En el camino te pide permiso, como siempre. El paso del WiFi es el único que haces tú, porque lleva tu clave.

Eso es todo. El resto de esta página es para hacerlo a mano o cambiar algo.

## Hacerlo a mano

### Instala y prueba

```
git clone https://github.com/csanmarting/claude-code-smalltv
cd claude-code-smalltv
python -m pip install -r requirements.txt
python smalltv_claude.py --preview
```

`--preview` escribe `preview.gif` sin tocar el equipo. Si se ve bien, configura el equipo:

```
python smalltv_claude.py --setup
```

Esto manda la imagen, deja el equipo partiendo en su aplicación de imágenes y lo reinicia. No tienes que elegir nada en el equipo.

Si no encuentra el equipo, agrega su dirección: `python smalltv_claude.py --setup --ip 192.168.1.50`.

Para encontrar el equipo le pregunta a cada dirección de tu red local. Para saltarte esa búsqueda, copia `config.example.json` como `config.json` y pon la dirección del equipo en `ip`. Hazlo así en la red de una oficina.

### Si ves otra cosa en la pantalla

`--setup` ya hace esto. Si el equipo muestra Bitcoin, el clima u otra imagen, revísalo a mano. Abre la dirección del equipo en el navegador:

1. En **System**, bajo **Auto Start APP**, elige `5.Picture`.
2. En **Picture**, activa **Enable image auto display**, pon **GIF loop count** en `999` y guarda.
3. En la misma página, borra las otras imágenes y deja solo `claude.gif`, o el equipo las irá rotando.

<img src="docs/picture.png" width="360" alt="Página Picture con la muestra automática activada y GIF loop count en 999">

### Déjalo corriendo

```
python smalltv_claude.py
```

En Windows, para que parta con tu sesión y sin ventana, crea en la carpeta `shell:startup` un acceso directo que ejecute `pythonw.exe` con la ruta completa de `smalltv_claude.py`.

### Sigue la sesión en la que escribes (recomendado)

Sin este paso muestra la última sesión que escribió algo. Si usas varias a la vez, agrega este hook a `~/.claude/settings.json` con tu propia ruta. Si ya tienes una sección `hooks`, intégralo ahí.

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          { "type": "command", "command": "python \"C:/ruta/a/claude-code-smalltv/hook.py\"", "timeout": 5 }
        ]
      }
    ]
  }
}
```

## Si algo falla

Dile a Claude qué ves en la pantalla y pídele que lo arregle. Esto es lo que va a revisar:

| Qué ves | Qué hacer |
| --- | --- |
| `SmallTV PRO` no aparece en el WiFi del celular | Córtale la corriente dos veces mientras se llena la barra de inicio y déjalo partir a la tercera. |
| `192.168.4.1` no carga | Apaga los datos móviles y revisa que el celular siga en `SmallTV PRO`. |
| Tu WiFi no sale en la lista del equipo | Solo ve redes de 2,4 GHz. Activa esa banda en tu router y toca **RESCAN**. |
| El equipo vuelve a su propio WiFi después de **SAVE** | Lo más probable es que la clave quedó mal escrita. Repite el paso 1. |
| `SmallTV not found` | El computador tiene que estar en la misma red que el equipo. Apaga la VPN, no uses la red de invitados, o usa `--ip`. |
| Muestra Bitcoin, el clima o el reloj | Corre otra vez `python smalltv_claude.py --setup`. |
| La imagen quedó pegada | Revisa que `smalltv_claude.py` esté corriendo y lee las últimas líneas de `smalltv.log`, en la misma carpeta. |
| Funcionaba y se detuvo al reiniciar el router | Cambió la dirección. Borra `ip` en `config.json` o escribe la nueva. |
| Muestra otra sesión | Agrega el hook de la sección anterior. |
| El costo dice `US$ ?` | El modelo no está en `prices.json`. Agrégalo con su precio oficial de la API. |

## Quitarlo

1. Detén `smalltv_claude.py` y borra su acceso directo de la carpeta de inicio.
2. Saca el bloque de `hook.py` de `~/.claude/settings.json`.
3. En la página del equipo, elige otra aplicación en **System** y borra `claude.gif` en **Picture**.
4. Borra la carpeta del proyecto. El equipo sigue como antes, porque nunca se cambió su firmware.

## Ajustes

`config.json` es opcional y git lo ignora.

| Clave | Valor inicial | Qué hace |
| --- | --- | --- |
| `ip` | vacío | Dirección del equipo. Vacío significa buscarlo en la red local. |
| `image_name` | `claude.gif` | Nombre del archivo en el equipo. |
| `interval_seconds` | `15` | Cada cuántos segundos lee la sesión. |
| `context_window` | `1000000` | Claude Code no registra el tamaño de la ventana. Usa `200000` si es la tuya. |

## Conviene saber

- **El costo es una estimación** a precio de lista de la API, leído el 2026-12-31 y guardado en `prices.json`. Con una suscripción no es lo que pagas. Un modelo que no está en la tabla muestra `US$ ?`.
- **Los subagentes** guardan sus propios archivos y no se cuentan.
- **Desgaste de la memoria:** cada subida escribe en la memoria del equipo, así que solo sube cuando la imagen cambia.
- Los archivos de sesión no son un formato documentado. Una actualización de Claude Code puede romper la lectura.

Sin relación con GeekMagic ni Anthropic. Licencia MIT.

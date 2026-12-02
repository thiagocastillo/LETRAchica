# Casos Policiales: cómo usarlo

## Probar la app en la compu
```bash
python3 -m http.server 8000
```
Abrí http://localhost:8000

## Probarla en el celular
Con la compu y el celular en la misma wifi, abrí `http://<IP-de-la-compu>:8000` en el celular
(la IP la ves con `hostname -I`). Después se puede "Agregar a pantalla de inicio".
Para jugar sin la compu, hay que publicar la carpeta en un hosting estático (GitHub Pages, Netlify…).

## Los casos
| Caso | Tipo | Duración | Dificultad |
|---|---|---|---|
| `caso-001-joyeria` | robo | ~40 min | ★ (tutorial) |
| `caso-002-calandria` | asesinato | ~150 min | ★★★ |
| `caso-003-zorzal` | robo | ~120 min | ★★★ |

## Mecánicas del juego
- **Candados:** cada capítulo tiene uno o varios. Hay que resolver todos para pasar al siguiente. Resolver uno suele revelar pistas nuevas.
- **Códigos secretos:** teléfonos, internos, claves que aparecen en las pistas y se prueban desde la pantalla del caso.
- **Bloqueo:** 3 errores seguidos en un candado y hay que esperar (30 s, luego el doble). No se puede adivinar al azar.
- **Ayudas:** aparecen con el tiempo (8 min por ayuda desde que se abre el capítulo).
- **Acusación final:** culpable + motivo + método + momento. Solo se resuelve si todo es correcto; dice cuántas acertaron.
- **Archivo, fichas y notas:** el archivo junta todas las pruebas; las notas se guardan en el celular.

## Diseño (la app se llama «Letra chica»; el nombre se cambia en `NOMBRE` de `js/app.js` y en el cartel de `ventana()`)
Ambiente de turno de noche en una comisaría: escritorio a oscuras, lámpara que sigue el dedo, lluvia afuera.
- **Sonido sintetizado** (sin archivos): lluvia y zumbido de tubo de fondo, y efectos de papel, teclas, sello y cerradura.
  Baja solo mientras habla la narración. Se silencia con el parlante de arriba a la derecha. Necesita un toque para
  arrancar (por eso la pantalla de entrada). En Android también vibra al sellar.
- **Cada papel tiene su material**: actas a máquina, registros de sistema en papel continuo, notas a mano, rótulos
  de evidencia. Se decide por el título de la pista; para forzarlo, agregá `"estilo": "maquina|registro|manuscrito|rotulo"`
  a la pista en el JSON del caso.
- **Escenas** en pantalla completa, una línea por vez, con quién habla.
- **Cerradura con teclado** para los códigos numéricos; renglón a mano para respuestas escritas.
- Las fojas son una pila de papeles que se levantan al tocarlos. La numeración «Fs.» es fija por caso.
- El dock son los separadores de un archivo; el teclado es de baquelita con teclas de marfil.
- Las cerraduras dan 4 intentos y después una pausa (15 s, 30 s, 60 s…) con un intento más por pausa. El teclado físico escribe en la cerradura que tocaste.
- La primera vez que se abre un caso aparece «Cómo se juega»; después se lo encuentra en la portada o con «Releer cómo se juega» dentro del caso.
- Cada foja se puede **anclar**: queda a la vista arriba de las cerraduras y en la pestaña Clave (hasta 4), plegada con «Ver completa», para no tener que memorizar datos.
- Los efectos de luz (lámpara, viñeta y grano) se pueden apagar desde la entrada o con el botón de la bombita arriba a la derecha. La pestaña principal del dock y el botón de vuelta se llaman «Expediente».
- «Cómo se juega» aparece abierto la primera vez y después queda plegado en el mismo lugar. Si una cerradura falla, la hoja guarda lo que ya probaron; tras 4 errores hay una pausa de 15, 30 y 60 s (máximo).
- La cerradura es compacta (≈300 px) para que entren pregunta, visor y «Abrir» juntos en pantallas chicas; el visor vacío muestra el formato esperado (por ejemplo «HHMM»). La primera vez que se abre una foja aparece un consejo para anclarla.
- La acusación incompleta marca con borde punteado qué preguntas faltan.
- Movimiento: todo lo que se repite es corto (≈140–240 ms) con la curva `--ease-out`; la lámpara se mueve solo con `transform` sobre una capa grande de gradiente fijo; las líneas de la escena aparecen al instante si se avanza a mano; con «reducir movimiento» del sistema quedan fundidos de 150 ms en lugar de nada.
- Si el dispositivo no tiene voz, la escena sigue sola con el tiempo de lectura.
- Las fojas que el grupo deja abiertas se recuerdan mientras la app esté abierta, aunque se resuelva un candado. «Cuerpos» del dock vuelve al cuerpo en curso. Arriba de cada cuerpo hay un resumen «Candados 1 de 3» con saltos a cada uno.
- El cartel de la portada hace el gesto de la nota al pie: «LETRA*» y debajo, con una regla fina, «* chica. Casos policiales.».
- «Reiniciar este caso» pide confirmación con una hoja propia, no con el cuadro del sistema.
- Íconos de instalación: `icons/icon-192.png`, `icon-512.png` e `icon-maskable-512.png` (se generan desde los SVG con `magick`).
- Tipografías locales en `fonts/`, así que todo funciona sin internet.

## Voces
Sin audios, la app usa la voz del navegador (suena robótica y cambia según el celular).
Para generar las voces buenas (una sola vez por caso):
```bash
python3 -m venv .venv && .venv/bin/pip install edge-tts
.venv/bin/python generar_audio.py casos/caso-002-calandria.json
```

## Biblioteca de acertijos (para crear casos)
Ver `generador/README.md`. Son 14 tipos de acertijos que calculan su propia respuesta y verifican que sea única.
`python3 -m generador.test_acertijos` los prueba.

## Crear un caso nuevo
El caso 003 se genera con `python3 casos/_fuente/caso_003.py` (ver el flujo en `generador/README.md`).

## Agregar o revisar un caso
1. Poné el JSON en `casos/` y agregá su nombre a `casos/index.json`.
2. Validalo: `python3 validar_caso.py casos/<caso>.json` (revisa referencias, códigos, voces y preguntas finales).
3. Generá sus audios con `generar_audio.py`.

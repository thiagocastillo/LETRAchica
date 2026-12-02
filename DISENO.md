# Casos Policiales: diseño

## Decisiones tomadas
- **Idioma:** español rioplatense (voseo) como base. Algún personaje puede tener voz de España.
- **Voces:** gratis. Se generan una sola vez como mp3 con Edge TTS y quedan guardadas en el proyecto.
- **Formato:** web app (PWA) para un solo celular compartido por un grupo.
- **Pistas:** cada pista existe en la app y también tiene versión imprimible (PDF/hoja A4).
- **Tipo de casos:** clásicos de robos y asesinatos.

## Cómo se juega
1. El grupo abre la app y elige un caso. Un narrador lee la introducción.
2. Cada capítulo tiene una escena narrada y pistas. Las pistas se ven en la app o se imprimen.
3. Para pasar al capítulo siguiente hay que **deducir un código** (4 dígitos o una palabra) a partir de las pistas.
4. Al final el grupo acusa: culpable, motivo y método. La app dice si acertaron y lee la resolución.
5. Hay pistas de ayuda por capítulo (hasta 3, cada una más directa), por si se traban.

## Estructura de un caso (`casos/*.json`)
| Campo | Qué es |
|---|---|
| `id`, `titulo`, `tipo` | Identificación. `tipo` = `robo` o `asesinato` |
| `dificultad`, `duracion_min` | 1 a 3 y minutos aproximados |
| `personajes` | Narrador, sospechosos y otros, cada uno con su `voz` (ver `voces.json`) |
| `capitulos[]` | Escena narrada (`guion`), pistas (`pistas`), `desbloqueo` (código) y `ayudas` |
| `pistas{}` | Cada pista: tipo (texto/imagen/documento), contenido, si es imprimible |
| `solucion` | Culpable, motivo, método, y la explicación que se lee al final |
| `validacion` | Cómo se deduce cada código y qué pistas son falsas (para el validador) |

## Reglas para que un caso sea justo (las revisa el validador)
- Todo código se puede deducir con pistas **ya disponibles** en ese capítulo.
- Hay una sola solución: el culpable queda determinado por al menos 2 pistas que se cruzan.
- Cada sospechoso inocente tiene una coartada o explicación verificable.
- Las pistas falsas (red herrings) tienen una explicación en la solución.
- Ninguna pista del capítulo N depende de información que aparece en el capítulo N+1.

## Etapas de construcción
1. **Diseño y formato** (este documento + caso de ejemplo `caso-001`)
2. **Voces:** `voces.json` y script que genera los mp3 de cada línea de guion
3. **App del celular:** lector de caso, ingreso de código, progreso, notas, acusación final
4. **Impresión:** hoja con las pistas del capítulo lista para imprimir
5. **Generador de casos con IA** + validador de reglas
6. **Ambientación:** sonidos, música, estilo visual

## Cartel de la portada («Letra chica», tachada)
Reemplaza la ventana con lluvia. Fondo de letra chica legal (Cutive Mono, aria-hidden) con tres barras tipo censura: LETRA (negra), CHICA (roja) y «Casos policiales» (negra). Tamaños en `cqw` (el cartel es un contenedor), alto 236 px; la versión `alta` se usa en la entrada. Diseñado en Figma (archivo «Letra chica - portada», propuesta 3 «Censurado»). Sin lluvia ni halo; la lluvia solo queda en el sonido ambiente.

## Mejoras de la crítica (fojas y cuerpos)
- Cada foja tiene una chincheta (44 px) junto a «Fs. N» para anclarla; las ancladas se ven como fichas de una línea y se despliegan de a una.
- Las fojas reveladas por un candado quedan marcadas «Nueva» hasta que se las toca; un contador arriba lista cuántas faltan (se guarda en `vistas`).
- El índice muestra los cuerpos abiertos más el siguiente; el resto se resume en una línea.
- El cartel hace entrar la barra roja como un sello (solo en la pantalla de entrada).

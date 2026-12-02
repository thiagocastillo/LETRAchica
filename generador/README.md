# Biblioteca de acertijos

Cada acertijo calcula su propia respuesta y comprueba que sea única. Misma semilla = mismo acertijo.

```python
import random
from generador.acertijos import asientos, cesar
r = random.Random(42)
a = asientos(r, {"a": "Ana", "b": "Bruno", "c": "Clara", "d": "Diego"}, cabecera="a", objetivos=["b", "c"])
a.pregunta     # texto para el jugador
a.codigo       # respuesta correcta
a.pistas       # {"mesa": {...}} listas para el campo "pistas" del caso
a.candado("c1")                   # dict para capitulos[].candados
a.pistas_con_prefijo("p_cap1")    # {"p_cap1_mesa": {...}}
a.autor                           # explicación para quien escribe el caso (no se muestra)
```

| Acertijo | Qué plantea | Respuesta | Cómo se garantiza |
|---|---|---|---|
| `cesar` | Mensaje cifrado + marcador con la clave | Una palabra del mensaje | Se descifra y se compara con el original |
| `asientos` | Mesa redonda: ¿dónde se sentó cada uno? | Números de silla | Fuerza bruta: una sola disposición posible |
| `ubicaciones` | ¿Quién estaba en qué lugar de una hilera? | Un lugar (1 palabra) | Fuerza bruta: la ubicación del objetivo es única |
| `pastillas` | Faltan comprimidos de un blíster | Faltantes + mg sin coma | Cálculo exacto con decimales |
| `arqueo` | Caja de un comercio con tickets anulados | Dinero faltante | Cálculo exacto |
| `huella_talle` | Largo de huella → talle → cuántos lo calzan | Talle + cantidad | Tabla generada con la misma fórmula |
| `cronologia` | Ordenar hechos por hora | Letras en orden | Horas distintas (se exige) |
| `caja_fuerte` | Fechas de nacimiento con una regla | 8 o 12 dígitos | Años distintos (se exige) |
| `ventana_cerrada` | Cuándo estuvo vacío y cerrado un lugar | HHMM HHMM | Cálculo directo del registro |
| `dato_compartido` | Un teléfono coincide con una tarjeta | 8 dígitos | Los demás números se fuerzan a ser distintos |
| `cuenta_total` | Oferta con renglones y seña | Total o seña | Seña entera (se exige) |
| `hora_mas_duracion` | Coartada: comienzo + duración | HHMM | Cálculo directo |
| `acceso_cruzado` | Registro de una puerta + directorio de tarjetas: ¿quién entró a tal hora? | Apellido | Hora clave única (se exige) |
| `diferencia_peso` | Dos pesajes del mismo estuche con distinto contenido | Gramos de diferencia | Cálculo directo |

Importante: las pistas de un acertijo dan los datos del acertijo, **no** la historia. Las horas, nombres
y personajes de la historia (por ejemplo, las horas de `cronologia`) tienen que aparecer en otras pistas
o declaraciones del caso; eso lo arma quien escribe el caso.

## Pruebas
```bash
python3 -m generador.test_acertijos          # 150 semillas por acertijo + integración con el validador
python3 -m generador.test_acertijos --demo   # además muestra un ejemplo de cada uno
```

## Cómo se arma un caso (el flujo que usamos en el caso 003)
1. **Esqueleto** (`generador/esqueleto.py`): se escribe primero la verdad oculta: culpable, motivo, método, línea de
   tiempo, qué descarta a cada inocente, qué pistas son falsas y qué las refuta.
2. **Script del caso** (`casos/_fuente/caso_NNN.py`): usa la biblioteca para los acertijos (los códigos y horas los
   calcula el código) y escribe la historia alrededor. Si la historia necesita horas fijas, se las pasa a los
   acertijos con parámetros (`fijo=`, `ini_rango=`, `extras=`, `ids=`).
3. **Verificación automática**: el script cruza el esqueleto con el caso y falla si algo no cierra
   (inocente sin descarte, pocas pruebas del culpable, pista falsa sin refutación, hora que no figura en la
   pista que dice sostenerla…). Imprime la matriz de sospechosos para revisarla a ojo.
4. `python3 validar_caso.py casos/<caso>.json` y `generar_audio.py` para las voces.

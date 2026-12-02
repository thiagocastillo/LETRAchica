"""Biblioteca de acertijos verificados para los casos policiales.

Cada función recibe un `random.Random` (la misma semilla da siempre el mismo acertijo) y
devuelve un `Acertijo` con: las pistas a mostrar, la pregunta, el código correcto y 3 ayudas.
Las respuestas las calcula el código, no una persona de memoria, y los acertijos de lógica
comprueban por fuerza bruta que la solución sea ÚNICA. Si no se puede garantizar, lanzan error.

Uso básico:
    import random
    from generador.acertijos import cesar
    a = cesar(random.Random(7), "EL ESCRIBANO SE LLAMA PAREDES", extraer="paredes")
    candado = a.candado("c1")            # dict listo para capitulos[].candados
    pistas  = a.pistas_con_prefijo("p")  # dict listo para el campo "pistas" del caso
"""
from __future__ import annotations

import itertools
import re
import unicodedata
from dataclasses import dataclass, field
from decimal import Decimal


# ----------------------------------------------------------------- utilidades
def sin_acentos(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def hhmm(minutos: int) -> str:
    minutos %= 24 * 60
    return f"{minutos // 60:02d}{minutos % 60:02d}"


def hh_mm(minutos: int) -> str:
    minutos %= 24 * 60
    return f"{minutos // 60:02d}:{minutos % 60:02d}"


def a_minutos(hora: str) -> int:
    h, m = hora.split(":")
    return int(h) * 60 + int(m)


def _a(lugar: str) -> str:
    return "al " + lugar[3:] if lugar.startswith("el ") else "a " + lugar


def _de(lugar: str) -> str:
    return "del " + lugar[3:] if lugar.startswith("el ") else "de " + lugar


def _pista(titulo: str, contenido: list[str], tipo: str = "documento", imprimible: bool = True) -> dict:
    return {"titulo": titulo, "tipo": tipo, "imprimible": imprimible, "contenido": contenido}


@dataclass
class Acertijo:
    tipo: str                      # nombre del módulo que lo generó
    pistas: dict                   # clave corta -> pista (formato del caso)
    pregunta: str
    codigo: str
    tipo_codigo: str               # "numero" | "texto"
    ayudas: list
    autor: dict = field(default_factory=dict)   # explicación para quien escribe el caso (no se muestra)

    def candado(self, id: str, revela: dict | None = None, opcional: bool = False) -> dict:
        c = {"id": id, "tipo": self.tipo_codigo, "pregunta": self.pregunta, "codigo": self.codigo, "ayudas": self.ayudas}
        if revela: c["revela"] = revela
        if opcional: c["opcional"] = True
        return c

    def pistas_con_prefijo(self, prefijo: str) -> dict:
        return {f"{prefijo}_{k}": v for k, v in self.pistas.items()}


# ----------------------------------------------------------------- 1. cifrado César
def cesar(rng, mensaje: str, extraer: str, pregunta: str, desplazamiento: int | None = None) -> Acertijo:
    """Mensaje cifrado con César. La respuesta es una palabra del mensaje (`extraer`).
    Los números deben estar escritos con letras (los dígitos no se cifran y delatarían datos)."""
    if re.search(r"\d", mensaje):
        raise ValueError("escriban los números con letras en el mensaje cifrado")
    plano = sin_acentos(mensaje).upper().replace("Ñ", "N")
    if extraer.upper() not in re.findall(r"[A-Z]+", plano):
        raise ValueError(f"'{extraer}' no es una palabra del mensaje")
    k = desplazamiento or rng.randint(3, 11)
    cif = "".join(chr((ord(c) - 65 + k) % 26 + 65) if "A" <= c <= "Z" else c for c in plano)
    # el descifrado debe recuperar exactamente el mensaje
    assert "".join(chr((ord(c) - 65 - k) % 26 + 65) if "A" <= c <= "Z" else c for c in cif) == plano

    lineas, actual = [], ""
    for palabra in cif.split(" "):
        if len(actual) + len(palabra) + 1 > 58 and actual:
            lineas.append(actual); actual = palabra
        else:
            actual = (actual + " " + palabra).strip()
    lineas.append(actual)
    return Acertijo(
        "cesar",
        {
            "cifrado": _pista("Mensaje en clave", lineas),
            "marcador": _pista("Marcador de libro", [f"Marcador de cuero con una inscripción grabada: «AVE CAESAR · {k}»."], "descripcion"),
            "descifrado": _pista("Mensaje descifrado", [mensaje.upper()]),
        },
        pregunta,
        extraer.lower(), "texto",
        ["Piensen en un método de cifrado clásico asociado a un emperador romano.",
         "Es un cifrado César: cada letra se corrió siempre la misma cantidad de lugares.",
         f"La inscripción dice {k}: para leerlo, retrocedan {k} letras (la {chr(65 + k)} pasa a ser la A)."],
        {"desplazamiento": k, "mensaje": mensaje},
    )


# ----------------------------------------------------------------- 2. lógica de asientos
def asientos(rng, personas: dict, cabecera: str, objetivos: list[str]) -> Acertijo:
    """Mesa redonda con sillas 1..n en sentido horario. Genera testimonios hasta que haya UNA sola
    ubicación posible. `personas`: {clave: nombre}. La respuesta son los números de silla de `objetivos`."""
    claves = list(personas)
    n = len(claves)
    if not 4 <= n <= 8 or cabecera not in claves:
        raise ValueError("entre 4 y 8 personas, y la cabecera debe estar entre ellas")
    otros = [k for k in claves if k != cabecera]

    def cumple(c, s):
        t = c[0]
        d = (s[c[1]] - s[c[2]]) % n if len(c) > 2 else 0
        if t == "junto": return d in (1, n - 1)
        if t == "enfrente": return d == n // 2
        if t == "sigue": return s[c[2]] == s[c[1]] % n + 1
        if t == "entre": return {s[c[2]], s[c[3]]} == {(s[c[1]] - 2) % n + 1, s[c[1]] % n + 1}

    todas = [{cabecera: 1, **{k: i + 2 for i, k in enumerate(p)}} for p in itertools.permutations(otros)]
    sol = rng.choice(todas)

    cands = []
    for a, b in itertools.permutations(claves, 2):
        cands += [("junto", a, b), ("sigue", a, b)]
        if n % 2 == 0: cands.append(("enfrente", a, b))
    for a in claves:
        for b, c in itertools.combinations([x for x in claves if x != a], 2):
            cands.append(("entre", a, b, c))
    cands = [c for c in cands if cumple(c, sol)]
    rng.shuffle(cands)

    vivos, elegidas = todas, []
    for c in cands:
        nuevos = [s for s in vivos if cumple(c, s)]
        if len(nuevos) < len(vivos):
            elegidas.append(c); vivos = nuevos
            if len(vivos) == 1: break
    if len(vivos) != 1:
        raise RuntimeError("no se logró una solución única")
    for c in list(elegidas):                      # quitar testimonios redundantes
        resto = [x for x in elegidas if x != c]
        if sum(all(cumple(x, s) for x in resto) for s in todas) == 1:
            elegidas = resto

    N = personas
    def texto(c):
        t, a = c[0], c[1]
        if t == "junto": return f"{N[a]}: «Yo me senté al lado de {N[c[2]]}.»"
        if t == "enfrente": return f"{N[a]}: «Justo enfrente mío tenía a {N[c[2]]}.»"
        if t == "sigue": return f"{N[a]}: «Siguiendo las agujas del reloj, después de mí venía {N[c[2]]}.»"
        return f"{N[a]}: «Me tocó sentarme entre {N[c[2]]} y {N[c[3]]}.»"
    lineas = [f"Las sillas de la mesa redonda están numeradas del 1 al {n} en el sentido de las agujas del reloj. La 1 es la cabecera.",
              f"{N[cabecera]}: ocupaba la cabecera (silla 1)."] + [texto(c) for c in elegidas]
    codigo = "".join(str(sol[o]) for o in objetivos)
    nom = ", ".join(N[o] for o in objetivos)
    return Acertijo(
        "asientos", {"mesa": _pista("Declaraciones sobre la mesa", lineas)},
        f"Ubiquen a cada comensal con las declaraciones. Ingresen el número de silla de {nom}, en ese orden, pegados ({len(objetivos)} dígitos).",
        codigo, "numero",
        ["Empiecen por lo que se sabe seguro: quién está en la cabecera y quién está enfrente (si hay).",
         "Marquen las sillas del 1 al %d en un papel y probá las posibilidades; cada declaración descarta varias." % n,
         "Busquen la declaración que ubica a alguien en un solo lugar posible y a partir de ahí completen en orden horario."],
        {"solucion": {personas[k]: sol[k] for k in claves}, "declaraciones": len(elegidas)},
    )


# ----------------------------------------------------------------- 3. dónde estaba cada uno
def ubicaciones(rng, personas: dict, lugares: list[str], objetivo: str, fijo: dict | None = None) -> Acertijo:
    """Cada persona estaba en un lugar distinto de una hilera (ordenada desde la entrada).
    Se dan declaraciones hasta que la ubicación de `objetivo` sea única. Respuesta: el lugar (texto)."""
    claves = list(personas)
    n = len(claves)
    if n != len(lugares) or not 3 <= n <= 6:
        raise ValueError("misma cantidad de personas que de lugares (3 a 6)")
    palabra = lambda l: sin_acentos(l.split()[-1]).lower()
    if len({palabra(l) for l in lugares}) != n:
        raise ValueError("cada lugar debe terminar en una palabra distinta (ej.: «en el hall», «en la cocina»)")

    def cumple(c, s):
        t = c[0]
        if t == "no": return s[c[1]] != c[2]
        if t == "antes": return s[c[1]] < s[c[2]]
        if t == "junto": return abs(s[c[1]] - s[c[2]]) == 1
        if t == "en": return s[c[1]] == c[2]

    todas = [dict(zip(claves, p)) for p in itertools.permutations(range(n))]
    if fijo:   # {clave: índice de lugar} para que coincida con la historia
        sol = {k: fijo[k] for k in claves}
        if sorted(sol.values()) != list(range(n)): raise ValueError("`fijo` debe ubicar a cada persona en un lugar distinto")
    else:
        sol = rng.choice(todas)
    cands = []
    for p in claves:
        for l in range(n):
            if sol[p] != l: cands.append(("no", p, l))
            elif p != objetivo: cands.append(("en", p, l))
    for a, b in itertools.permutations(claves, 2):
        if sol[a] < sol[b]: cands.append(("antes", a, b))
        if abs(sol[a] - sol[b]) == 1: cands.append(("junto", a, b))
    rng.shuffle(cands)

    def objetivo_unico(vs): return len({s[objetivo] for s in vs}) == 1
    vivos, elegidas = todas, []
    for c in cands:
        nuevos = [s for s in vivos if cumple(c, s)]
        if len(nuevos) < len(vivos):
            elegidas.append(c); vivos = nuevos
            if objetivo_unico(vivos): break
    if not objetivo_unico(vivos):
        raise RuntimeError("no se logró una solución única")
    for c in list(elegidas):
        resto = [x for x in elegidas if x != c]
        if objetivo_unico([s for s in todas if all(cumple(x, s) for x in resto)]):
            elegidas = resto

    N = personas
    def texto(c):
        t = c[0]
        if t == "no": return f"{N[c[1]]}: «Yo no estaba {lugares[c[2]]}.»"
        if t == "en": return f"{N[c[1]]}: «Yo estaba {lugares[c[2]]}.»"
        if t == "antes": return f"{N[c[1]]}: «Yo estaba más cerca de la entrada que {N[c[2]]}.»"
        return f"{N[c[1]]}: «{N[c[2]]} estaba justo en el lugar de al lado del mío.»"
    orden = " → ".join(lugares)
    return Acertijo(
        "ubicaciones",
        {"declaraciones": _pista("Declaraciones sobre quién estaba dónde",
                                 [f"Orden de los lugares, desde la entrada: {orden}."] + [texto(c) for c in elegidas])},
        f"Según las declaraciones, ¿dónde estaba {N[objetivo]}? Escriban solo el nombre del lugar, en una palabra (sin «en el» ni «en la»).",
        palabra(lugares[sol[objetivo]]), "texto",
        ["Hagan una tabla: personas en filas, lugares en columnas, y tachen lo que cada declaración descarta.",
         "Las declaraciones «no estaba en…» eliminan opciones; las de «más cerca de la entrada» ordenan a las personas.",
         "Completen primero a las personas que quedan con una sola opción posible; la respuesta sale por descarte."],
        {"solucion": {N[k]: lugares[sol[k]] for k in claves}},
    )


# ----------------------------------------------------------------- 4. inventario de pastillas
def pastillas(rng, medicamento: str = "digoxina", dosis_mg: str = "0.25", comprimidos: int = 30,
              inicio: str = "1 de junio", ultima_toma: str = "viernes 13 de junio", noches_tomadas: int = 13) -> Acertijo:
    """Faltan comprimidos: se calcula cuántos y cuántos mg suman. Código: faltantes + mg sin coma."""
    dosis = Decimal(dosis_mg)
    esperado = comprimidos - noches_tomadas
    faltan = rng.randint(max(6, esperado // 2 - 2), max(8, esperado - 2))
    quedan = esperado - faltan
    if quedan < 0: raise ValueError("parámetros incoherentes")

    def mg(n: int) -> str:
        return format((dosis * n).normalize(), "f").replace(".", "")
    ejemplo = faltan + 3 if faltan + 3 != faltan else faltan + 4
    cod = f"{faltan}{mg(faltan)}"
    coma = lambda d: format(d.normalize(), "f").replace(".", ",")
    return Acertijo(
        "pastillas",
        {"ticket": _pista("Ticket de farmacia", [f"Compra: {medicamento.upper()} {coma(dosis)} mg · {comprimidos} comprimidos · {inicio}.",
                                                 "Posología: 1 comprimido por noche."]),
         "blister": _pista("Blíster hallado", [f"Blíster de {medicamento} {coma(dosis)} mg. Quedan {quedan} comprimidos sin usar.",
                                               f"El tratamiento empezó el {inicio}. Última toma confirmada: {ultima_toma} ({noches_tomadas} noches)."], "descripcion")},
        f"¿Cuántos comprimidos faltan y cuántos miligramos suman? Ingresen primero la cantidad y después los mg sin coma "
        f"(ej.: {ejemplo} comprimidos de {coma(dosis)} mg = {coma(dosis * ejemplo)} mg → «{ejemplo}{mg(ejemplo)}»).",
        cod, "numero",
        ["Calculen cuántos comprimidos deberían quedar si tomó solo uno por noche.",
         f"Si compró {comprimidos} y tomó {noches_tomadas}, deberían quedar {esperado}. Comparen con los que quedan.",
         f"Faltan {faltan}. Cada uno tiene {coma(dosis)} mg: multiplicá."],
        {"faltan": faltan, "mg_total": coma(dosis * faltan)},
    )


# ----------------------------------------------------------------- 5. arqueo de caja (robos)
def arqueo(rng, comercio: str = "la joyería", fondo: int = 20000) -> Acertijo:
    """Planilla de ventas con tickets anulados, un retiro autorizado y el efectivo hallado.
    Respuesta: cuánto dinero falta."""
    n = rng.randint(6, 8)
    ventas = [rng.randrange(1500, 18000, 500) for _ in range(n)]
    anulados = set(rng.sample(range(n), 2))
    retiro = rng.randrange(5000, 15000, 1000)
    validas = sum(v for i, v in enumerate(ventas) if i not in anulados)
    esperado = fondo + validas - retiro
    falta = rng.randrange(8000, 60000, 500)
    hallado = esperado - falta
    if hallado <= 0: return arqueo(rng, comercio, fondo)
    lineas = [f"Ticket {i + 1:02d}: $ {v:,}".replace(",", ".") + ("   ANULADO" if i in anulados else "") for i, v in enumerate(ventas)]
    p = lambda x: f"$ {x:,}".replace(",", ".")
    return Acertijo(
        "arqueo",
        {"ventas": _pista(f"Planilla de ventas de {comercio}", [f"Fondo de caja al abrir: {p(fondo)}"] + lineas),
         "retiro": _pista("Retiro autorizado", [f"Retiro parcial a depósito, firmado por el encargado: {p(retiro)}."]),
         "acta": _pista("Acta de arqueo", [f"Efectivo hallado en la caja al cerrar: {p(hallado)}."])},
        "¿Cuánto dinero falta en la caja? Ingresen el monto en pesos, sin puntos ni signos.",
        str(falta), "numero",
        ["Los tickets ANULADOS no cuentan como ventas.",
         "Esperado = fondo + ventas válidas − retiro autorizado.",
         "Resten lo que se halló al esperado: esa diferencia es lo que falta."],
        {"esperado": esperado, "hallado": hallado, "falta": falta},
    )


# ----------------------------------------------------------------- 6. huella y talle
def huella_talle(rng, personas: dict, autor: str, comparten: int = 2) -> Acertijo:
    """El largo de una huella se convierte a talle con una tabla. `comparten` personas (incluido
    el autor) calzan ese talle. Respuesta: talle + cantidad."""
    claves = list(personas)
    if autor not in claves or not 1 <= comparten <= len(claves):
        raise ValueError("parámetros inválidos")
    talle = rng.randint(37, 42)
    otros = [k for k in claves if k != autor]
    rng.shuffle(otros)
    talles = {autor: talle}
    for k in otros[:comparten - 1]: talles[k] = talle
    libres = [t for t in range(35, 47) if t != talle]
    rng.shuffle(libres)
    for k in otros[comparten - 1:]: talles[k] = libres.pop()
    largo = 23.5 + (talle - 35) * 0.5
    c = lambda x: f"{x:.1f}".replace(".", ",")
    tabla = [f"{c(23.5 + (t - 35) * 0.5)} cm → {t}" for t in range(35, 47)]
    cant = sum(1 for t in talles.values() if t == talle)
    return Acertijo(
        "huella_talle",
        {"huella": _pista("Molde de yeso de una huella", [f"Bota de goma, largo de la suela: {c(largo)} cm."], "descripcion"),
         "tabla": _pista("Tabla de talles (largo de suela → talle)", ["   ·   ".join(tabla[i:i + 4]) for i in range(0, len(tabla), 4)]),
         "botas": _pista("Botinero: talles de las botas", ["Talles anotados con marcador:", " · ".join(f"{personas[k]} {talles[k]}" for k in claves)])},
        "Con el largo de la huella y la tabla, determinen el talle. ¿Cuántas personas de la casa calzan ese talle? Ingresen el talle seguido de la cantidad.",
        f"{talle}{cant}", "numero",
        [f"Busquen el largo de la huella ({c(largo)} cm) en la tabla de talles.",
         f"El talle es {talle}. Ahora miren la lista de botas.",
         f"Cuenten cuántas personas figuran con talle {talle}."],
        {"talle": talle, "calzan": [personas[k] for k in claves if talles[k] == talle]},
    )


# ----------------------------------------------------------------- 7. cronología
def cronologia(rng, eventos: list[tuple[str, str]]) -> Acertijo:
    """`eventos`: [(texto, "HH:MM"), ...] con horas distintas. Se muestran desordenados con letras.
    Respuesta: las letras en orden cronológico. Las horas deben estar en otras pistas del caso."""
    if not 4 <= len(eventos) <= 10: raise ValueError("entre 4 y 10 eventos")
    if len({h for _, h in eventos}) != len(eventos): raise ValueError("horas repetidas")
    letras = rng.sample("BCDFGHJKLMNPRSTVXZ", len(eventos))
    marcados = [(l, t, h) for l, (t, h) in zip(letras, eventos)]
    orden = "".join(l for l, _, h in sorted(marcados, key=lambda x: a_minutos(x[2])))
    mostrados = marcados[:]
    rng.shuffle(mostrados)
    return Acertijo(
        "cronologia",
        {"eventos": _pista("Hechos (sin hora)", [f"{l} — {t}" for l, t, _ in mostrados])},
        f"Ordenen los {len(eventos)} hechos cronológicamente, del primero al último, y escriban las letras seguidas.",
        orden.lower(), "texto",
        ["Cada hecho tiene una hora en alguna pista o declaración. Armen una lista con esas horas.",
         f"El primero cronológicamente es «{[t for l, t, h in marcados if l == orden[0]][0]}».",
         f"Las dos primeras letras son {orden[:2]}."],
        {"orden": orden, "horas": {l: h for l, _, h in marcados}},
    )


# ----------------------------------------------------------------- 8. caja fuerte con fechas
def caja_fuerte(rng, hijos: dict, ruido: dict | None = None, parentesco: str = "hijos") -> Acertijo:
    """La combinación sale de fechas de nacimiento con una regla. `hijos`: {clave: nombre} (2 o 3).
    `ruido`: otras personas de la ficha familiar que no entran en la combinación.
    Devuelve además `regla` en `autor` para ponerla en un diario o nota."""
    if not 2 <= len(hijos) <= 3: raise ValueError("2 o 3 hijos")
    claves = list(hijos)
    anios = rng.sample(range(1975, 1996), len(claves))
    fechas = {k: (rng.randint(1, 28), rng.randint(1, 12), a) for k, a in zip(claves, anios)}
    regla = rng.choice([("menor", "dia_mes"), ("mayor", "dia_mes"), ("menor", "mes_dia")])
    orden = sorted(claves, key=lambda k: fechas[k][2], reverse=(regla[0] == "menor"))
    parte = lambda k: f"{fechas[k][0]:02d}{fechas[k][1]:02d}" if regla[1] == "dia_mes" else f"{fechas[k][1]:02d}{fechas[k][0]:02d}"
    codigo = "".join(parte(k) for k in orden)
    lineas = [f"{hijos[k]} · nacido/a el {fechas[k][0]:02d}/{fechas[k][1]:02d}/{fechas[k][2]}" for k in claves]
    for k, nombre in (ruido or {}).items():
        lineas.append(f"{nombre} · nacido/a el {rng.randint(1, 28):02d}/{rng.randint(1, 12):02d}/{rng.randint(1950, 1980)}")
    rng.shuffle(lineas)
    frase = {"menor": "el menor primero", "mayor": "el mayor primero"}[regla[0]] + (", día y mes" if regla[1] == "dia_mes" else ", mes y día")
    return Acertijo(
        "caja_fuerte",
        {"ficha": _pista("Ficha familiar", lineas),
         "caja": _pista("La caja fuerte", [f"Caja fuerte con teclado numérico de {len(codigo)} dígitos. No tiene signos de haber sido forzada."], "descripcion", False)},
        f"Abran la caja fuerte. Ingresen los {len(codigo)} dígitos de la combinación.",
        codigo, "numero",
        ["Busquen en las notas de la víctima qué fechas hay que usar y en qué orden.",
         f"La regla es: «{frase}». Fíjense en el AÑO de nacimiento para saber quién es mayor o menor.",
         "Armen cada bloque con la regla de formato (día y mes, o mes y día, con dos cifras) y únanlos en orden."],
        {"regla": frase, "frase_para_nota": f"La caja se abre con los nacimientos de mis {parentesco}: {frase}."},
    )


# ----------------------------------------------------------------- 9. ventana de tiempo
def ventana_cerrada(rng, lugar: str = "el estudio", dueno: str = "Aurelio", visitantes: dict | None = None,
                    otros_lugares: tuple = ("la cocina", "el hall")) -> Acertijo:
    """Registro de movimientos con visitas al lugar. La respuesta es la ventana en que el lugar estuvo
    vacío y cerrado con llave: hora en que se cerró + hora en que volvió a abrirse (HHMMHHMM)."""
    visitantes = visitantes or {"v1": "el médico", "v2": "su hijo"}
    nombres = list(visitantes.values())
    t0 = rng.randrange(16 * 60, 17 * 60 + 30, 5)
    sale1 = t0 + rng.randrange(20, 45, 5)
    cierra = sale1 + rng.randrange(20, 120, 5)
    abre = cierra + rng.randrange(100, 190, 5)
    vuelve = abre + rng.randrange(10, 25, 5)
    ev = [(t0, f"{nombres[0].capitalize()} entra {_a(lugar)}."), (sale1, f"{nombres[0].capitalize()} sale {_de(lugar)}."),
          (cierra, f"{dueno} sale {_de(lugar)} y lo cierra con llave."), (abre, f"{dueno} abre {lugar} con su llave y entra."),
          (vuelve, f"{nombres[-1].capitalize()} entra {_a(lugar)}.")]
    for _ in range(3):  # ruido: movimientos en otros lugares durante la ventana
        ev.append((rng.randrange(cierra + 5, abre - 5, 5), f"Movimiento en {rng.choice(otros_lugares)} (no en {lugar})."))
    ev.sort()
    return Acertijo(
        "ventana_cerrada",
        {"registro": _pista(f"Registro de movimientos {_de(lugar)}", [f"{hh_mm(t)}  {txt}" for t, txt in ev])},
        f"{lugar.capitalize()} solo pudo ser manipulado mientras estuvo vacío y cerrado con llave. ¿Entre qué dos horas fue eso? "
        "Ingresen la hora de cierre y la de reapertura (HHMM HHMM), pegadas (8 dígitos).",
        hhmm(cierra) + hhmm(abre), "numero",
        ["Busquen cuándo se cerró con llave y cuándo se volvió a abrir.",
         "Las visitas anteriores y posteriores no cuentan, ni los movimientos en otros lugares.",
         f"Se cerró a las {hh_mm(cierra)}."],
        {"cierra": hh_mm(cierra), "abre": hh_mm(abre)},
    )


# ----------------------------------------------------------------- 10. dato compartido
def dato_compartido(rng, personas: dict, culpable: str, organizacion: str = "Calandria Inversiones S.R.L.") -> Acertijo:
    """Una oferta anónima trae un teléfono que coincide con la tarjeta de UNA persona; las demás
    tienen números parecidos (mismo comienzo o mismo final). Respuesta: los 8 dígitos."""
    claves = list(personas)
    base = rng.randint(4000, 4799)
    def numero(): return f"{base if rng.random() < .5 else rng.randint(4000, 4799)}{rng.randint(1000, 9999)}"
    nums = {}
    for k in claves:
        nums[k] = numero()
    nums[culpable] = f"{rng.randint(4300, 4399)}{rng.randint(1000, 9999)}"
    for k in claves:   # parecidos al del culpable, pero distintos
        if k != culpable:
            while True:
                n = nums[culpable][:4] + f"{rng.randint(1000, 9999)}" if rng.random() < .5 else f"{rng.randint(4000, 4799)}" + nums[culpable][4:]
                if n != nums[culpable] and n not in nums.values():
                    nums[k] = n; break
    f = lambda n: f"{n[:4]}-{n[4:]}"
    tarjetas = [f"{personas[k]} · Tel. {f(nums[k])}" for k in claves]
    rng.shuffle(tarjetas)
    return Acertijo(
        "dato_compartido",
        {"oferta": _pista(f"Oferta de {organizacion}", [f"De: {organizacion}", f"Contacto: Tel. {f(nums[culpable])}"]),
         "tarjetas": _pista("Tarjetas personales halladas", tarjetas)},
        "Un número de teléfono figura en la oferta y también en la tarjeta de una persona. Ingresen los 8 dígitos, sin guion.",
        nums[culpable], "numero",
        ["Miren el contacto de la oferta y compárenlo con cada tarjeta.",
         "Varios números son parecidos: comparen los 8 dígitos completos, no solo el comienzo.",
         f"Termina en {nums[culpable][-4:]}."],
        {"coincide": personas[culpable]},
    )


# ----------------------------------------------------------------- 11. cuenta total
def cuenta_total(rng, items: int = 3, moneda: str = "USD", unidad: str = "ha", precio: int | None = None,
                 sena_pct: int = 30, pide: str = "total") -> Acertijo:
    """Una oferta con varios renglones (cantidad × precio unitario). Pide el total o la seña."""
    cantidades = [rng.randrange(40, 160, 10) for _ in range(items)]
    precio = precio or rng.randrange(2000, 6000, 500)
    total = sum(cantidades) * precio
    sena = total * sena_pct // 100
    if total * sena_pct % 100: raise RuntimeError("la seña no da entera")
    miles = lambda x: f"{x:,}".replace(",", ".")
    lineas = [f"Renglón {i + 1}: {c} {unidad}" for i, c in enumerate(cantidades)]
    lineas += [f"Precio: {moneda} {miles(precio)} por {unidad}.", f"Seña: {sena_pct}% a la firma."]
    resp = total if pide == "total" else sena
    return Acertijo(
        "cuenta_total",
        {"oferta": _pista("Oferta de venta", lineas),
         "comprobante": _pista("Comprobante de pago", [f"Transferencia {moneda} {miles(sena)}. Concepto: seña."])},
        f"Según la oferta, ¿cuántos {moneda} suma el precio total de los {items} renglones? (sin puntos)" if pide == "total"
        else f"Según la oferta, ¿cuántos {moneda} es la seña? (sin puntos)",
        str(resp), "numero",
        [f"Sumen las {unidad} de todos los renglones.", f"Son {sum(cantidades)} {unidad} en total.",
         f"{sum(cantidades)} × {miles(precio)} = {miles(total)}." + ("" if pide == "total" else f" La seña es el {sena_pct}% de eso.")],
        {"total": total, "sena": sena},
    )


# ----------------------------------------------------------------- 12. hora + duración
def hora_mas_duracion(rng, evento: str = "la función de cine", ini_rango: tuple = (18 * 60, 21 * 60 + 30)) -> Acertijo:
    """Una coartada falsa: la entrada dice cuándo empezó y la cartelera cuánto duraba. Respuesta: hora de fin."""
    ini = rng.randrange(ini_rango[0], ini_rango[1] + 1, 30)
    dur = rng.randrange(95, 185, 5)
    fin = ini + dur
    return Acertijo(
        "hora_mas_duracion",
        {"entrada": _pista("Entrada", [f"{evento[:1].upper() + evento[1:]}: comienzo {hh_mm(ini)} hs."]),
         "cartelera": _pista("Cartelera", [f"Duración: {dur // 60} h {dur % 60:02d} min."])},
        f"¿A qué hora terminó {evento}? Ingresen HHMM.",
        hhmm(fin), "numero",
        ["La entrada dice cuándo empezó; la cartelera, cuánto dura.", f"Empezó a las {hh_mm(ini)}.", f"Sumale {dur // 60} h {dur % 60} min."],
        {"fin": hh_mm(fin)},
    )


# ----------------------------------------------------------------- 13. registro de accesos cruzado
def acceso_cruzado(rng, personas: dict, objetivo: str, hora: str, lugar: str, accion: str = "ENTRA",
                   ids: dict | None = None, extras: list | None = None) -> Acertijo:
    """Registro de una puerta con tarjetas numeradas + directorio de tarjetas. Hay que cruzar los dos para saber
    quién hizo `accion` a la `hora` indicada. `ids` fija los números de tarjeta (para reutilizar el directorio
    en otros acertijos); `extras`: [(hora, clave, acción)] eventos fijos de la historia."""
    if ids is None:
        ids = dict(zip(personas, rng.sample(range(1000, 9999), len(personas))))
    t = a_minutos(hora)
    eventos = [(t, objetivo, accion)] + [(a_minutos(h), k, a) for h, k, a in (extras or [])]
    otros = [k for k in personas if k != objetivo]
    for _ in range(3):   # ruido de la noche: otros movimientos, lejos de la hora clave
        m = t - rng.randrange(35, 140, 5)
        if all(abs(m - e[0]) >= 4 for e in eventos):
            eventos.append((m, rng.choice(otros), rng.choice(["ENTRA", "SALE"])))
    if sum(1 for e in eventos if e[0] == t and e[2] == accion) != 1:
        raise RuntimeError("la hora clave no es única")
    eventos.sort()
    apellido = personas[objetivo].split()[-1]
    return Acertijo(
        "acceso_cruzado",
        {"registro": _pista(f"Registro de la puerta de {lugar}", [f"{hh_mm(m)}  {accion_} · tarjeta {ids[k]}" for m, k, accion_ in eventos]),
         "directorio": _pista("Directorio de tarjetas de acceso", [f"Tarjeta {ids[k]} · {personas[k]}" for k in sorted(ids, key=ids.get)])},
        f"Crucen el registro con el directorio de tarjetas. ¿Quién figura con «{accion}» a las {hora} en la puerta de {lugar}? Escriban su apellido.",
        sin_acentos(apellido).lower(), "texto",
        [f"Busquen en el registro la línea de las {hora} y anoten el número de tarjeta.",
         f"La tarjeta es la {ids[objetivo]}.",
         "Ahora busquen ese número en el directorio de tarjetas."],
        {"ids": ids, "tarjeta": ids[objetivo]},
    )


# ----------------------------------------------------------------- 14. diferencia de peso
def diferencia_peso(rng, objeto: str = "violín", hora1: str = "17:35", lugar1: str = "sala de tasación",
                    hora2: str = "21:45", lugar2: str = "balanza automática de la bóveda") -> Acertijo:
    """Dos pesajes del mismo estuche con otro contenido: la diferencia de peso neto prueba un cambio."""
    tara = rng.randrange(1200, 1600, 10)
    neto1 = rng.randrange(2000, 2400, 5)
    dif = rng.randrange(120, 320, 5)
    neto2 = neto1 - dif
    g = lambda x: f"{x:,}".replace(",", ".") + " g"
    return Acertijo(
        "diferencia_peso",
        {"pesaje1": _pista(f"Comprobante de pesaje · {lugar1}", [f"{hora1}: estuche con {objeto}. Peso bruto: {g(neto1 + tara)}.", f"Tara (estuche vacío): {g(tara)}."]),
         "pesaje2": _pista(f"Comprobante de pesaje · {lugar2}", [f"{hora2}: estuche con {objeto}. Peso bruto: {g(neto2 + tara)}.", f"Tara (estuche vacío): {g(tara)}."])},
        f"¿Cuántos gramos menos pesaba el {objeto} (peso neto, sin el estuche) en el segundo pesaje que en el primero? Ingresen solo el número.",
        str(dif), "numero",
        ["El peso neto es el peso bruto menos la tara del estuche.",
         f"Primer pesaje: {g(neto1)} netos. Calculen el segundo.",
         f"El segundo pesaje da {g(neto2)} netos; resten."],
        {"neto1": neto1, "neto2": neto2, "dif": dif},
    )


# ----------------------------------------------------------------- catálogo
CATALOGO = {f.__name__: f for f in
            (cesar, asientos, ubicaciones, pastillas, arqueo, huella_talle, cronologia, caja_fuerte,
             ventana_cerrada, dato_compartido, cuenta_total, hora_mas_duracion, acceso_cruzado, diferencia_peso)}

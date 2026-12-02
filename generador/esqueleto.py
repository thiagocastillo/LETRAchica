"""Plantilla de esqueleto: la VERDAD oculta de un caso, separada del texto que ven los jugadores.

Se escribe primero el esqueleto (culpable, motivo, método, línea de tiempo, qué descarta a cada
sospechoso, qué pistas son falsas) y recién después se arma el caso. `verificar()` cruza el esqueleto
con el caso ya armado y avisa si algo no cierra:

  · cada sospechoso inocente tiene una forma verificable de ser descartado (y esa pista existe y es alcanzable)
  · el culpable queda señalado por varias pruebas independientes
  · cada pista falsa tiene explicación y algo que la refuta
  · cada hora de la línea de tiempo aparece realmente en las pistas que dicen sostenerla
  · nada que descarte o pruebe depende de un capítulo que todavía no se desbloqueó al final del caso

Uso:
    esq = Esqueleto(...)
    errores = verificar(esq, caso_dict)       # lista vacía = todo coherente
    print(matriz(esq, caso_dict))             # tabla para revisar a ojo
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Hecho:
    hora: str                      # "21:12"
    texto: str                     # qué pasó (lo sabe el autor)
    fuentes: list[str]             # ids de pistas donde la hora aparece escrita como HH:MM


@dataclass
class Sospechoso:
    clave: str                     # clave del personaje en el caso
    motivo: str                    # por qué podría haberlo hecho
    oportunidad: str               # por qué podría haber podido
    descartado_por: list[str] = field(default_factory=list)   # pistas que lo descartan (vacío solo para el culpable)
    por_que: str = ""              # explicación humana del descarte
    miente_sobre: str = ""         # algo que oculta (y por qué) aunque sea inocente


@dataclass
class PistaFalsa:
    pista: str                     # id de la pista engañosa
    apunta_a: str                  # clave del sospechoso al que parece señalar
    explicacion: str               # qué es en realidad
    refutada_por: list[str]        # pistas que la desmontan


@dataclass
class Esqueleto:
    titulo: str
    culpable: str
    motivo: str
    metodo: str
    sospechosos: list[Sospechoso]
    hechos: list[Hecho]
    pistas_falsas: list[PistaFalsa]
    pruebas_culpable: list[str]    # ≥ 3 pistas independientes que lo señalan
    min_pruebas: int = 3


# ----------------------------------------------------------------- utilidades sobre el caso armado
def _capitulo_de_pistas(caso: dict) -> dict:
    """pista -> índice (1..n) del primer capítulo en el que el jugador puede verla. Los secretos cuentan
    desde su capítulo `desde`; lo revelado por un candado cuenta desde el capítulo que lo contiene."""
    donde = {}
    for i, cap in enumerate(caso["capitulos"], 1):
        for pid in cap["pistas"]:
            donde.setdefault(pid, i)
        for cd in cap["candados"]:
            for pid in cd.get("revela", {}).get("pistas", []):
                donde.setdefault(pid, i)
    for s in caso.get("secretos", []):
        for pid in s.get("pistas", []):
            donde.setdefault(pid, s.get("desde", 1))
    return donde


def _texto(pista: dict) -> str:
    return " ".join(pista["contenido"])


# ----------------------------------------------------------------- verificación
def verificar(esq: Esqueleto, caso: dict) -> list[str]:
    errores = []
    pers, pistas = caso["personajes"], caso["pistas"]
    donde = _capitulo_de_pistas(caso)
    n_caps = len(caso["capitulos"])

    def existe(pid, contexto):
        if pid not in pistas:
            errores.append(f"{contexto}: la pista '{pid}' no existe en el caso")
            return False
        if pid not in donde:
            errores.append(f"{contexto}: la pista '{pid}' existe pero ningún capítulo ni secreto la entrega")
            return False
        return True

    # culpable
    if esq.culpable not in pers or not pers[esq.culpable].get("rol"):
        errores.append(f"culpable '{esq.culpable}' no es un personaje con 'rol'")
    if caso["solucion"]["culpable"] != esq.culpable:
        errores.append("el culpable del esqueleto no coincide con solucion.culpable del caso")
    if len(set(esq.pruebas_culpable)) < esq.min_pruebas:
        errores.append(f"el culpable tiene {len(set(esq.pruebas_culpable))} pruebas; se piden al menos {esq.min_pruebas}")
    for pid in esq.pruebas_culpable:
        existe(pid, "prueba del culpable")
    caps_pruebas = {donde[p] for p in esq.pruebas_culpable if p in donde}
    if len(caps_pruebas) < 2:
        errores.append("las pruebas del culpable están todas en el mismo capítulo: conviene repartirlas")

    # sospechosos
    claves = [s.clave for s in esq.sospechosos]
    for k, v in pers.items():
        if v.get("rol") and k not in claves:
            errores.append(f"el personaje '{k}' tiene rol pero falta en el esqueleto")
    for s in esq.sospechosos:
        if s.clave not in pers:
            errores.append(f"sospechoso '{s.clave}' no existe en el caso"); continue
        if not s.motivo.strip() or not s.oportunidad.strip():
            errores.append(f"{s.clave}: faltan motivo u oportunidad")
        if s.clave == esq.culpable:
            continue
        if not s.descartado_por or not s.por_que.strip():
            errores.append(f"{s.clave}: es inocente pero no tiene forma verificable de ser descartado")
        for pid in s.descartado_por:
            existe(pid, f"descarte de {s.clave}")

    # pistas falsas
    for pf in esq.pistas_falsas:
        existe(pf.pista, "pista falsa")
        if pf.apunta_a not in pers: errores.append(f"pista falsa {pf.pista}: apunta a '{pf.apunta_a}' que no existe")
        if not pf.explicacion.strip(): errores.append(f"pista falsa {pf.pista}: sin explicación")
        if not pf.refutada_por: errores.append(f"pista falsa {pf.pista}: nada la refuta")
        for r in pf.refutada_por:
            existe(r, f"refutación de {pf.pista}")

    # línea de tiempo: la hora tiene que estar escrita en las fuentes
    horas = [h.hora for h in esq.hechos]
    if len(set(horas)) != len(horas):
        errores.append("hay hechos con la misma hora en la línea de tiempo; hay que desambiguar")
    for h in esq.hechos:
        if not h.fuentes:
            errores.append(f"hecho {h.hora} «{h.texto}»: sin fuentes"); continue
        for pid in h.fuentes:
            if existe(pid, f"fuente del hecho {h.hora}") and h.hora not in _texto(pistas[pid]):
                errores.append(f"hecho {h.hora} «{h.texto}»: la pista '{pid}' no menciona la hora {h.hora}")

    # el culpable tiene que ser accesible: todas las pruebas deben estar al alcance antes de la acusación
    for pid in esq.pruebas_culpable:
        if pid in donde and donde[pid] > n_caps:
            errores.append(f"prueba '{pid}' queda fuera de los capítulos del caso")
    return errores


def matriz(esq: Esqueleto, caso: dict) -> str:
    """Tabla para el autor: quién, motivo, oportunidad, cómo se lo descarta y en qué capítulo."""
    donde = _capitulo_de_pistas(caso)
    filas = ["SOSPECHOSO         MOTIVO / OPORTUNIDAD                                   DESCARTE (cap.)"]
    for s in esq.sospechosos:
        nombre = caso["personajes"][s.clave]["nombre"]
        if s.clave == esq.culpable:
            desc = "★ CULPABLE · pruebas: " + ", ".join(f"{p} (cap.{donde.get(p, '?')})" for p in esq.pruebas_culpable)
        else:
            desc = ", ".join(f"{p} (cap.{donde.get(p, '?')})" for p in s.descartado_por) + f" → {s.por_que}"
        filas.append(f"{nombre:18s} {s.motivo[:28]:28s} / {s.oportunidad[:22]:22s} {desc}")
        if s.miente_sobre: filas.append(f"{'':18s} (oculta: {s.miente_sobre})")
    filas.append("")
    filas.append("PISTAS FALSAS")
    for pf in esq.pistas_falsas:
        filas.append(f"  {pf.pista} → apunta a {caso['personajes'][pf.apunta_a]['nombre']}: {pf.explicacion} · refutada por {', '.join(pf.refutada_por)}")
    filas.append("")
    filas.append("LÍNEA DE TIEMPO")
    for h in sorted(esq.hechos, key=lambda x: x.hora):
        filas.append(f"  {h.hora}  {h.texto}  [{', '.join(h.fuentes)}]")
    return "\n".join(filas)

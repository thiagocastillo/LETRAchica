#!/usr/bin/env python3
"""Valida la estructura y la coherencia de un caso.

Uso:  python3 validar_caso.py casos/caso-002-calandria.json
Revisa lo que una máquina puede revisar (referencias, códigos, voces, preguntas finales).
La lógica del misterio (que el culpable se pueda deducir) sigue necesitando una lectura humana.
"""
import json, sys, re, unicodedata
from pathlib import Path

RAIZ = Path(__file__).parent
errores, avisos = [], []
err = errores.append
aviso = avisos.append


def norm(s):
    s = unicodedata.normalize("NFD", str(s).strip().lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def main(ruta):
    c = json.loads(Path(ruta).read_text(encoding="utf-8"))
    voces = json.loads((RAIZ / "voces.json").read_text(encoding="utf-8"))["voces"]
    pers, pistas = c["personajes"], c["pistas"]

    for k, v in pers.items():
        if v.get("voz") not in voces:
            err(f"personaje {k}: voz '{v.get('voz')}' no existe en voces.json")

    def revisar_guion(nombre, guion):
        if not guion:
            err(f"{nombre}: guion vacío")
        for i, l in enumerate(guion or []):
            if l.get("habla") not in pers:
                err(f"{nombre}[{i}]: habla '{l.get('habla')}' no es un personaje")
            if not l.get("texto", "").strip():
                err(f"{nombre}[{i}]: texto vacío")

    revisar_guion("intro", c["intro"])
    usadas, codigos = set(), {}
    ids_cap = set()
    for n, cap in enumerate(c["capitulos"], 1):
        if cap["id"] in ids_cap:
            err(f"capítulo duplicado: {cap['id']}")
        ids_cap.add(cap["id"])
        revisar_guion(cap["id"], cap["guion"])
        for pid in cap["pistas"]:
            if pid not in pistas: err(f"{cap['id']}: pista '{pid}' no existe")
            usadas.add(pid)
        if not cap["candados"]:
            err(f"{cap['id']}: sin candados (no se podría avanzar)")
        ids_cand = set()
        for cd in cap["candados"]:
            k = f"{cap['id']}/{cd['id']}"
            if cd["id"] in ids_cand: err(f"{k}: candado duplicado")
            ids_cand.add(cd["id"])
            if not norm(cd["codigo"]): err(f"{k}: código vacío tras normalizar")
            if cd["tipo"] == "numero" and not re.fullmatch(r"[0-9]+", cd["codigo"]): err(f"{k}: tipo número pero el código no es numérico")
            if len(norm(cd["codigo"])) < 3: aviso(f"{k}: código corto ({cd['codigo']}), fácil de adivinar")
            if len(cd.get("ayudas", [])) < 2: aviso(f"{k}: menos de 2 ayudas")
            if norm(cd["codigo"]) in codigos: err(f"{k}: código repetido con {codigos[norm(cd['codigo'])]}")
            codigos[norm(cd["codigo"])] = k
            rv = cd.get("revela", {})
            for pid in rv.get("pistas", []):
                if pid not in pistas: err(f"{k}: revela pista '{pid}' que no existe")
                usadas.add(pid)
            if "guion" in rv: revisar_guion(k + ".revela", rv["guion"])

    for s in c.get("secretos", []):
        if norm(s["codigo"]) in codigos: err(f"secreto {s['id']}: código repetido con {codigos[norm(s['codigo'])]}")
        codigos[norm(s["codigo"])] = "secreto " + s["id"]
        if s.get("desde", 1) > len(c["capitulos"]): err(f"secreto {s['id']}: 'desde' fuera de rango")
        for pid in s.get("pistas", []):
            if pid not in pistas: err(f"secreto {s['id']}: pista '{pid}' no existe")
            usadas.add(pid)
        if "guion" in s: revisar_guion("secreto " + s["id"], s["guion"])

    for pid in pistas:
        if pid not in usadas: aviso(f"pista '{pid}' no está en ningún capítulo ni secreto")
        p = pistas[pid]
        if p["tipo"] not in ("documento", "descripcion"): err(f"pista {pid}: tipo inválido")
        if not p["contenido"]: err(f"pista {pid}: sin contenido")

    sol = c["solucion"]
    if sol["culpable"] not in pers or not pers[sol["culpable"]].get("rol"):
        err("solución: el culpable no es un personaje con 'rol'")
    revisar_guion("solucion.explicacion", sol["explicacion"])
    for q in sol.get("preguntas", []):
        if not 0 <= q["correcta"] < len(q["opciones"]): err(f"pregunta final '{q['pregunta']}': 'correcta' fuera de rango")
        if len(set(q["opciones"])) != len(q["opciones"]): err(f"pregunta final '{q['pregunta']}': opciones repetidas")

    print(f"{c['titulo']}: {len(c['capitulos'])} capítulos, "
          f"{sum(len(x['candados']) for x in c['capitulos'])} candados, "
          f"{len(c.get('secretos', []))} secretos, {len(pistas)} pistas")
    for a in avisos: print("  aviso:", a)
    for e in errores: print("  ERROR:", e)
    print("OK" if not errores else f"{len(errores)} errores")
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]) if len(sys.argv) == 2 else print(__doc__) or 2)

#!/usr/bin/env python3
"""Genera los mp3 de un caso con Edge TTS (gratis, necesita internet solo al generar).

Uso:  python3 generar_audio.py casos/caso-001-joyeria.json
Crea: audio/<id-caso>/<tramo>-<n>.mp3   (tramo = intro, cap1, cap1-c1, sec-s1, solucion…)
Los que ya existen se saltean, así que se puede repetir sin problema.
"""
import asyncio, json, sys
from pathlib import Path

import edge_tts

RAIZ = Path(__file__).parent


def tramos(caso):
    """Mismos nombres de tramo que usa la app (js/app.js)."""
    yield "intro", caso["intro"]
    for cap in caso["capitulos"]:
        yield cap["id"], cap["guion"]
        for cd in cap["candados"]:
            if "guion" in cd.get("revela", {}):
                yield f"{cap['id']}-{cd['id']}", cd["revela"]["guion"]
    for s in caso.get("secretos", []):
        if "guion" in s:
            yield f"sec-{s['id']}", s["guion"]
    yield "solucion", caso["solucion"]["explicacion"]


async def main(ruta):
    caso = json.loads(Path(ruta).read_text(encoding="utf-8"))
    voces = json.loads((RAIZ / "voces.json").read_text(encoding="utf-8"))["voces"]
    salida = RAIZ / "audio" / caso["id"]
    salida.mkdir(parents=True, exist_ok=True)

    hechos = saltados = 0
    for clave, lineas in tramos(caso):
        for i, linea in enumerate(lineas):
            destino = salida / f"{clave}-{i}.mp3"
            if destino.exists():
                saltados += 1
                continue
            v = voces[caso["personajes"][linea["habla"]]["voz"]]
            await edge_tts.Communicate(linea["texto"], v["voz"], rate=v["rate"], pitch=v["pitch"]).save(str(destino))
            hechos += 1
            print("✔", destino.relative_to(RAIZ))
    print(f"Listo: {hechos} generados, {saltados} ya existían.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    asyncio.run(main(sys.argv[1]))

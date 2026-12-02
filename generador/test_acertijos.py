#!/usr/bin/env python3
"""Pruebas de la biblioteca de acertijos.  Uso (desde la carpeta del proyecto):

    python3 -m generador.test_acertijos          # pruebas
    python3 -m generador.test_acertijos --demo   # además muestra un ejemplo de cada acertijo
"""
import json, random, sys, tempfile
from pathlib import Path

from generador import acertijos as A

RAIZ = Path(__file__).resolve().parent.parent
GENTE = {"a": "Ana Paz", "b": "Bruno Sosa", "c": "Clara Ríos", "d": "Diego Luna", "e": "Elena Vera", "f": "Fabián Gil"}
LUGARES = ["en el hall", "en la cocina", "en el garaje", "en el jardín", "en el sótano"]

CASOS = {
    "cesar": lambda r: A.cesar(r, "EL ESCRIBANO SE LLAMA PAREDES Y LA CITA ES EL LUNES POR LA MAÑANA", "paredes", "¿Cómo se llama el escribano?"),
    "asientos": lambda r: A.asientos(r, GENTE, "a", ["b", "c", "d"]),
    "ubicaciones": lambda r: A.ubicaciones(r, {k: GENTE[k] for k in "abcde"}, LUGARES, "c"),
    "pastillas": lambda r: A.pastillas(r),
    "arqueo": lambda r: A.arqueo(r),
    "huella_talle": lambda r: A.huella_talle(r, GENTE, "c", 2),
    "cronologia": lambda r: A.cronologia(r, [("Se corta la luz", "22:15"), ("Llega la policía", "23:40"), ("Cena", "20:00"), ("Brindis", "21:30"), ("Primer grito", "22:20")]),
    "caja_fuerte": lambda r: A.caja_fuerte(r, {"x": "Ignacio", "y": "Julieta"}, {"z": "Valeria"}),
    "ventana_cerrada": lambda r: A.ventana_cerrada(r),
    "dato_compartido": lambda r: A.dato_compartido(r, GENTE, "d"),
    "cuenta_total": lambda r: A.cuenta_total(r),
    "hora_mas_duracion": lambda r: A.hora_mas_duracion(r),
    "acceso_cruzado": lambda r: A.acceso_cruzado(r, GENTE, "e", "21:12", "la oficina", extras=[("21:18", "a", "ENTRA"), ("21:20", "a", "SALE")]),
    "diferencia_peso": lambda r: A.diferencia_peso(r),
}


def verificar(nombre, a):
    assert a.codigo and a.codigo == a.codigo.strip(), f"{nombre}: código vacío"
    assert a.tipo_codigo in ("numero", "texto")
    if a.tipo_codigo == "numero": assert a.codigo.isdigit(), f"{nombre}: código numérico inválido {a.codigo}"
    assert len(a.ayudas) == 3, f"{nombre}: debe tener 3 ayudas"
    assert a.pistas and all(p["contenido"] for p in a.pistas.values())
    texto = json.dumps(a.pistas, ensure_ascii=False)
    solo_numerico = a.tipo_codigo == "numero" and a.tipo not in ("dato_compartido",)
    import re
    suelto = re.search(r"(?<![\d.,])" + re.escape(a.codigo) + r"(?![\d.,])", texto) if solo_numerico else None
    assert not suelto, \
        f"{nombre}: el código aparece literal en las pistas"


def main():
    demo = "--demo" in sys.argv
    n_seeds = 150
    for nombre, f in CASOS.items():
        codigos = set()
        for seed in range(n_seeds):
            a = f(random.Random(seed)); b = f(random.Random(seed))
            assert a == b, f"{nombre}: no es determinista (semilla {seed})"
            verificar(nombre, a)
            codigos.add(a.codigo)
        print(f"✔ {nombre:18s} {n_seeds} semillas · {len(codigos)} códigos distintos")
        if demo:
            a = f(random.Random(3))
            print("   PREGUNTA:", a.pregunta); print("   CÓDIGO:  ", a.codigo)
            for k, p in a.pistas.items():
                print(f"   [{p['titulo']}]"); [print("     ", l) for l in p["contenido"]]
            print()
    # integración: armar un mini-caso con la biblioteca y pasarlo por el validador y el formato del motor
    r = random.Random(11)
    nombres = {"narrador": {"nombre": "Narrador", "voz": "narrador"}, "detective": {"nombre": "Ferrer", "voz": "detective"},
               "ana": {"nombre": "Ana Paz", "rol": "Sospechosa", "voz": "mujer_joven"}}
    ac = [CASOS["cesar"](r), CASOS["pastillas"](r), CASOS["asientos"](r)]
    pistas, caps = {}, []
    for i, a in enumerate(ac, 1):
        pistas.update(a.pistas_con_prefijo(f"p{i}"))
        caps.append({"id": f"cap{i}", "titulo": f"Capítulo {i}", "guion": [{"habla": "detective", "texto": "Revisen las pistas."}],
                     "pistas": [f"p{i}_{k}" for k in a.pistas if k != "descifrado"], "candados": [a.candado("c1")]})
    caso = {"id": "caso-prueba", "titulo": "Prueba", "tipo": "robo", "dificultad": 1, "duracion_min": 10, "personajes": nombres,
            "intro": [{"habla": "narrador", "texto": "Prueba."}], "capitulos": caps, "pistas": pistas,
            "solucion": {"culpable": "ana", "motivo": "x", "metodo": "y", "explicacion": [{"habla": "detective", "texto": "Fin."}]}}
    import validar_caso
    with tempfile.TemporaryDirectory() as d:
        ruta = Path(d) / "caso-prueba.json"
        ruta.write_text(json.dumps(caso, ensure_ascii=False), encoding="utf-8")
        assert validar_caso.main(str(ruta)) == 0, "el validador rechazó el caso armado con la biblioteca"
    print("\n✔ integración: un caso armado con la biblioteca pasa el validador")


if __name__ == "__main__":
    sys.path.insert(0, str(RAIZ))
    main()

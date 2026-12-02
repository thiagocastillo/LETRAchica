#!/usr/bin/env python3
"""Fuente del caso 003: «El violín que no estaba».  Genera casos/caso-003-zorzal.json

    python3 casos/_fuente/caso_003.py

Los acertijos vienen de generador/acertijos.py (calculan sus propias respuestas) y la verdad oculta
vive en un Esqueleto que se verifica contra el caso armado. Si algo no cierra, el script falla.
"""
import json
import random
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))

from generador import acertijos as A                      # noqa: E402
from generador.esqueleto import (Esqueleto, Hecho, PistaFalsa, Sospechoso, matriz, verificar)  # noqa: E402

SALIDA = RAIZ / "casos" / "caso-003-zorzal.json"


# ------------------------------------------------------------------ cómo se dice una hora en voz alta
_U = ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez", "once", "doce", "trece", "catorce", "quince",
      "dieciséis", "diecisiete", "dieciocho", "diecinueve", "veinte", "veintiuno", "veintidós", "veintitrés", "veinticuatro", "veinticinco",
      "veintiséis", "veintisiete", "veintiocho", "veintinueve"]
_D = {30: "treinta", 40: "cuarenta", 50: "cincuenta"}


def num(n: int) -> str:
    if n < 30: return _U[n]
    d, u = n // 10 * 10, n % 10
    return _D[d] if u == 0 else f"{_D[d]} y {_U[u]}"


def dicho(hora: str) -> str:
    """'21:05' -> 'nueve y cinco' (hora de 12 h para hablar)."""
    h, m = map(int, hora.split(":"))
    h12 = h % 12 or 12
    if m == 0: return f"{num(h12)} en punto"
    if m == 15: return f"{num(h12)} y cuarto"
    if m == 30: return f"{num(h12)} y media"
    return f"{num(h12)} y {num(m)}"


def minutos_entre(h1: str, h2: str) -> int:
    m = lambda h: int(h[:2]) * 60 + int(h[3:])
    return m(h2) - m(h1)


def pesos(n: int) -> str:
    return "$ " + f"{n:,}".replace(",", ".")


# ------------------------------------------------------------------ hechos fijos de la historia
H = dict(
    pesaje1="17:35", vitrina_abre1="19:10", vitrina_cierra1="19:25", vitrina_abre2="21:05",
    oficina_dolores="21:12", ubic="21:15", lucia_entra="21:18", lucia_sale="21:20",
    taller_entra="21:26", taller_sale="21:29", dvr_fin="21:32", camino_boveda="21:35", cierre="21:45",
    apertura="08:03",
)

PERSONAS = {  # nombres completos
    "ramiro": "Ramiro Bellavista", "dolores": "Dolores Cánepa", "gonzalo": "Gonzalo Peña",
    "marcela": "Marcela Ibarra", "tomas": "Tomás Villalba", "duarte": "Anselmo Duarte", "lucia": "Lucía Paz",
}
EMPLEADOS = {k: PERSONAS[k] for k in ("ramiro", "dolores", "gonzalo", "marcela", "tomas", "lucia")}   # con tarjeta de acceso

LUGARES = ["en la recepción", "en la sala principal", "en la caja", "en el patio", "en el depósito", "en la oficina de seguridad"]
UBIC_FIJA = {"gonzalo": 0, "ramiro": 1, "lucia": 2, "marcela": 3, "tomas": 4, "dolores": 5}


def construir() -> dict:
    # ---------------------------------------------------------------- acertijos de la biblioteca
    teatro = A.hora_mas_duracion(random.Random(31), "la función de ópera de Anselmo Duarte", ini_rango=(20 * 60 + 30, 21 * 60))
    teatro_ini = teatro.pistas["entrada"]["contenido"][0].split("comienzo ")[1].split(" ")[0]
    teatro_fin = teatro.autor["fin"]

    ubic = A.ubicaciones(random.Random(5), {k: EMPLEADOS[k] for k in UBIC_FIJA}, LUGARES, "dolores", fijo=UBIC_FIJA)

    puerta = A.acceso_cruzado(
        random.Random(8), EMPLEADOS, "dolores", H["oficina_dolores"], "la oficina de seguridad", "ENTRA",
        extras=[(H["lucia_entra"], "lucia", "ENTRA"), (H["lucia_sale"], "lucia", "SALE"), (H["dvr_fin"], "dolores", "SALE")])
    ids = puerta.autor["ids"]

    peso = A.diferencia_peso(random.Random(2), "violín", H["pesaje1"], "la sala de tasación (Marcela Ibarra, perito del seguro)",
                             H["cierre"], "la balanza automática de la bóveda")

    arq = A.arqueo(random.Random(14), "la casa de subastas (venta de catálogos y entradas)", 15000)
    falta = arq.autor["falta"]

    caja = A.caja_fuerte(random.Random(6), {"x": "Matías", "y": "Sofía"}, {"z": "Irma Lanús"}, parentesco="nietos")

    cif = A.cesar(random.Random(9),
                  "EL COMPRADOR ES HALLER. ENTREGA EL LUNES EN MONTEVIDEO. EL ZORZAL ESTA GUARDADO EN EL TALLER, "
                  "DENTRO DEL ESTUCHE DE VIOLONCHELO. NO LO TOQUES HASTA EL LUNES.",
                  extraer="violonchelo", pregunta="Descifren la nota que apareció en el forro del estuche. ¿Dentro de qué estuche de instrumento está escondido el violín? (una palabra)")

    haller = A.dato_compartido(random.Random(12), PERSONAS, "dolores", "Haller Antigüedades")
    tel_dolores = haller.codigo

    cron = A.cronologia(random.Random(4), [
        ("Marcela pesa el estuche con el violín auténtico en la sala de tasación.", H["pesaje1"]),
        ("Se abre la vitrina para la visita privada de Anselmo Duarte.", H["vitrina_abre1"]),
        ("El violín sale de la vitrina.", H["vitrina_abre2"]),
        ("Dolores entra a la oficina de seguridad con el estuche.", H["oficina_dolores"]),
        ("Lucía entra a la oficina de seguridad a dejar una bolsa de efectivo.", H["lucia_entra"]),
        ("Dolores entra al taller del segundo piso.", H["taller_entra"]),
        ("Termina el tramo borrado de las cámaras.", H["dvr_fin"]),
        ("La bóveda se cierra con la cerradura temporizada.", H["cierre"]),
    ])

    # ---------------------------------------------------------------- personajes
    ficha = lambda *xs: [{"desde": d, "texto": t} for d, t in xs]
    personajes = {
        "narrador": {"nombre": "Narrador", "voz": "narrador"},
        "detective": {"nombre": "Inspector Ferrer", "voz": "detective"},
        "ramiro": {"nombre": PERSONAS["ramiro"], "rol": "Dueño y rematador", "voz": "hombre_mayor",
                   "ficha": ficha((1, "63 años. Dueño de la Casa de Subastas Bellavista, fundada en 1893 por su bisabuelo."),
                                  (5, "Subió el valor asegurado del violín hace dos meses, a pedido del seguro."))},
        "dolores": {"nombre": PERSONAS["dolores"], "rol": "Jefa de seguridad", "voz": "mujer_media",
                    "ficha": ficha((1, "41 años. Jefa de seguridad desde hace siete. Tiene llave maestra de todo el edificio."),
                                   (3, "Administradora del sistema de cámaras, junto con el dueño."))},
        "gonzalo": {"nombre": PERSONAS["gonzalo"], "rol": "Luthier y tasador", "voz": "hombre_joven",
                    "ficha": ficha((1, "47 años. Restaura y tasa instrumentos para la casa. Tiene su taller en el segundo piso."))},
        "marcela": {"nombre": PERSONAS["marcela"], "rol": "Perito del seguro", "voz": "mujer_joven",
                    "ficha": ficha((1, "35 años. Perito de la aseguradora. Certificó el violín antes de la exhibición."))},
        "tomas": {"nombre": PERSONAS["tomas"], "rol": "Guardia nocturno", "voz": "capataz",
                  "ficha": ficha((1, "52 años. Empieza su guardia a las 21:00 y hace rondas por el edificio."))},
        "duarte": {"nombre": PERSONAS["duarte"], "rol": "Coleccionista", "voz": "espana_hombre",
                   "ficha": ficha((1, "71 años. Coleccionista español, invitado de honor de la exhibición."),
                                  (2, "Ofreció comprar el violín de forma privada, antes de la subasta."))},
        "lucia": {"nombre": PERSONAS["lucia"], "rol": "Asistente y cajera", "voz": "empleada",
                  "ficha": ficha((1, "27 años. Asistente administrativa. Atendió la caja de la exhibición."))},
    }

    # ---------------------------------------------------------------- pistas
    P = {}
    P["p_plano"] = {"titulo": "Plano de la Casa de Subastas Bellavista", "tipo": "documento", "imprimible": True, "contenido": [
        "CASA DE SUBASTAS BELLAVISTA · desde 1893 · San Telmo",
        "Planta baja: Recepción · Sala principal (vitrina del violín) · Caja · Patio · Depósito · Oficina de seguridad · Bóveda",
        "Segundo piso: Taller del luthier (puerta con tarjeta; llave maestra en Seguridad).",
        "Recorrido interno (desde la entrada): recepción → sala principal → caja → patio → depósito → oficina de seguridad.",
        "Bóveda: cerradura temporizada. Una vez cerrada, no se abre hasta la hora programada."]}
    P["p_hallazgo"] = {"titulo": "Acta del hallazgo", "tipo": "documento", "imprimible": True, "contenido": [
        f"Sábado {H['apertura']}: la bóveda se abre por la cerradura temporizada. El estuche del violín «El Zorzal» está en su lugar, con el precinto N.º 0417 intacto.",
        "Sábado 09:00: el luthier Gonzalo Peña abre el estuche y declara que el instrumento es una réplica. El original, valuado en USD 2.400.000, no está."]}
    P["p_registro_boveda"] = {"titulo": "Registro de la bóveda", "tipo": "documento", "imprimible": True, "contenido": [
        f"Viernes {H['camino_boveda']}  Apertura con llave y clave (Bellavista) para guardar el estuche precintado.",
        f"Viernes {H['cierre']}  CIERRE. Cerradura temporizada programada hasta las 08:00 del sábado.",
        f"Sábado {H['apertura']}  APERTURA por el temporizador. Usuario: Bellavista.",
        "No hay otros accesos registrados."]}
    P["p_alarma_vitrina"] = {"titulo": "Registro de la alarma de la vitrina", "tipo": "documento", "imprimible": True, "contenido": [
        "17:28  Desarmada · usuario Ibarra (inspección del seguro)",
        "17:50  Armada",
        f"{H['vitrina_abre1']}  Desarmada · usuario Bellavista (visita privada)",
        f"{H['vitrina_cierra1']}  Armada",
        f"{H['vitrina_abre2']}  Desarmada · usuario Bellavista. Violín retirado de la vitrina.",
        "La vitrina no volvió a armarse esa noche."]}
    P["p_actas"] = {"titulo": "Actas de las declaraciones", "tipo": "documento", "imprimible": True, "contenido": [
        f"RAMIRO BELLAVISTA: sacó el violín de la vitrina a las {H['vitrina_abre2']} con Dolores. Ella lo pesó y precintó en su oficina. Él volvió a la sala principal al brindis. A las {H['camino_boveda']} fueron juntos a la bóveda. Cierre a las {H['cierre']}.",
        f"DOLORES CÁNEPA: llevó el estuche a su oficina a las {H['vitrina_abre2']}, lo pesó y lo precintó. A las {H['ubic']} estaba de vuelta en la recepción atendiendo invitados. A las {H['camino_boveda']} fue con Ramiro a la bóveda.",
        "GONZALO PEÑA: examinó el violín por la mañana. Su copia de exhibición estaba en su taller, bajo llave. Anoche estuvo en la recepción y en el brindis.",
        f"MARCELA IBARRA: inspeccionó el violín a las 17:30 con luz UV; lo pesó a las {H['pesaje1']} y firmó. A las {H['ubic']} estaba en el patio atendiendo una llamada de trabajo.",
        f"TOMÁS VILLALBA: guardia desde las 21:00. A las {H['ubic']} estaba en el depósito contando estantes. Vio cerrar la bóveda a las {H['cierre']}.",
        f"ANSELMO DUARTE: vio el violín en mano a las {H['vitrina_abre1']}. Se fue a las 20:30 al teatro; la función empezaba a las {teatro_ini}.",
        "LUCÍA PAZ: dice que estuvo toda la noche en la caja, sin moverse."]}
    P["p_oferta_duarte"] = {"titulo": "Carta de Anselmo Duarte a Ramiro Bellavista", "tipo": "documento", "imprimible": True, "contenido": [
        "«Estimado Ramiro: le ofrezco USD 2.000.000 por El Zorzal, hoy mismo y sin subasta. No pienso volver a España sin ese violín.»",
        "(Ramiro rechazó la oferta por escrito.)"]}
    P["p_fotos_brindis"] = {"titulo": "Fotografías del brindis (con fecha y hora)", "tipo": "descripcion", "imprimible": True, "contenido": [
        "21:14  Ramiro Bellavista levanta una copa rodeado de doce invitados, en la sala principal.",
        "21:20  Ramiro Bellavista firma catálogos en la sala principal.",
        "21:28  Ramiro Bellavista posa con el rematador invitado, en la sala principal."]}
    P["p_dvr"] = {"titulo": "Informe del sistema de cámaras", "tipo": "documento", "imprimible": True, "contenido": [
        f"El grabador no tiene imágenes de las cámaras 2, 3 y 5 entre las {H['oficina_dolores']} y las {H['dvr_fin']} del viernes.",
        "No fue un corte de energía: el tramo fue borrado manualmente.",
        "Solo dos usuarios tienen permiso para borrar: el dueño y la jefa de seguridad."]}
    P["p_auditoria_dvr"] = {"titulo": "Auditoría del grabador (archivo protegido)", "tipo": "documento", "imprimible": True, "contenido": [
        f"{H['oficina_dolores']}  BORRADO MANUAL iniciado · usuario: DCANEPA (administrador)",
        f"{H['dvr_fin']}  Borrado terminado · usuario: DCANEPA"]}
    P["p_informe_replica"] = {"titulo": "Informe del luthier sobre la réplica", "tipo": "documento", "imprimible": True, "contenido": [
        "Gonzalo Peña: «Es una réplica de buena factura. El barniz es moderno y por dentro tiene una marca mía: GP-07. Es la copia de exhibición que hice para un museo y guardaba en mi taller.»",
        "«No sé cómo llegó al estuche. Mi taller estaba cerrado con llave.»"]}
    P["p_nota_ramiro"] = {"titulo": "Nota en la agenda de Ramiro", "tipo": "descripcion", "imprimible": True, "contenido": [
        f"Escrito a mano en la agenda del dueño: «{caja.autor['frase_para_nota']} (clave de mi caja)». La caja está en su oficina, detrás de un cuadro."]}
    P["p_poliza"] = {"titulo": "Póliza de seguro actualizada", "tipo": "documento", "imprimible": True, "contenido": [
        "Hace dos meses el valor asegurado de El Zorzal pasó de USD 1.200.000 a USD 2.400.000.",
        "Motivo: nueva tasación pedida por la aseguradora. El cambio lo exigió la aseguradora, no Ramiro."]}
    P["p_carta_haller"] = {"titulo": "Carta de Haller Antigüedades a Ramiro", "tipo": "documento", "imprimible": True, "contenido": [
        "«Estimado señor Bellavista: represento a un cliente que pagaría una suma considerable por El Zorzal, sin pasar por la subasta. Quedo a su disposición. J. Haller.»",
        "Al pie, escrito por Ramiro: «No. El violín se subasta.»"]}
    P["p_decl_lucia2"] = {"titulo": "Lucía Paz: declaración ampliada", "tipo": "documento", "imprimible": True, "contenido": [
        f"Admite que retiró {pesos(falta)} de la caja para pagar el tratamiento de su madre y que por eso mintió sobre sus movimientos.",
        f"A las {H['lucia_entra']} entró a la oficina de seguridad a dejar una bolsa de efectivo. Dolores estaba sola con el estuche del violín. Sobre el escritorio había dos estuches iguales."]}
    P["p_puerta_taller"] = {"titulo": "Registro de la puerta del taller (segundo piso)", "tipo": "documento", "imprimible": True, "contenido": [
        f"{H['taller_entra']}  ENTRA · tarjeta {ids['dolores']}",
        f"{H['taller_sale']}  SALE · tarjeta {ids['dolores']}",
        "No hay más movimientos en el taller entre las 19:00 y las 23:00."]}
    P["p_llaves_taller"] = {"titulo": "Llaves y tarjetas del taller", "tipo": "documento", "imprimible": True, "contenido": [
        "Gonzalo Peña tiene una llave. La otra es la llave maestra del edificio, guardada en la oficina de seguridad.",
        "El taller está dentro del recorrido de la jefa de seguridad: ella tiene acceso a todas las puertas."]}
    P["p_deudas_dolores"] = {"titulo": "Intimación de pago", "tipo": "documento", "imprimible": True, "contenido": [
        "Financiera del Sur S.A. intima a D. Cánepa al pago de USD 180.000 antes del 30 de junio, bajo apercibimiento de embargo.",
        "Hallada en el cajón del escritorio de la oficina de seguridad."]}

    P.update(teatro.pistas_con_prefijo("p_teatro"))
    P.update(ubic.pistas_con_prefijo("p_ubic"))
    P.update(puerta.pistas_con_prefijo("p_puerta"))
    P.update(peso.pistas_con_prefijo("p_peso"))
    P.update(arq.pistas_con_prefijo("p_arq"))
    P.update(caja.pistas_con_prefijo("p_caja"))
    P.update(cif.pistas_con_prefijo("p_cesar"))
    P.update(haller.pistas_con_prefijo("p_haller"))
    P.update(cron.pistas_con_prefijo("p_cron"))
    P["p_cesar_descifrado"]["titulo"] = "Nota del forro del estuche (descifrada)"
    P["p_caja_ficha"]["titulo"] = "Ficha familiar de Ramiro (nietos)"
    P["p_caja_caja"]["titulo"] = "La caja fuerte de la oficina del dueño"
    P["p_haller_oferta"]["titulo"] = "Volante de Haller Antigüedades hallado en la papelera"
    P["p_haller_tarjetas"]["titulo"] = "Tarjetas personales (celulares) del personal e invitados"
    P["p_ubic_declaraciones"]["titulo"] = f"Declaraciones: ¿quién estaba dónde a las {H['ubic']}?"
    P["p_cesar_cifrado"]["titulo"] = "Nota en clave hallada en el forro del estuche"
    P["p_cesar_marcador"]["titulo"] = "Sello del taller del estuche"
    P["p_cesar_marcador"]["contenido"] = ["Sello grabado en la tapa del estuche: «AVE CAESAR · %d»." % cif.autor["desplazamiento"]]
    # el aviso de las horas de ubicaciones: se aclara cuál es la hora de referencia
    P["p_ubic_declaraciones"]["contenido"].insert(0, f"Todas las declaraciones se refieren a las {H['ubic']} del viernes, cuando se borraron las cámaras.")

    # ---------------------------------------------------------------- capítulos
    d = "detective"
    caps = []

    caps.append({
        "id": "cap1", "titulo": "La bóveda",
        "guion": [
            {"habla": d, "texto": "Sábado por la mañana, Casa de Subastas Bellavista, en San Telmo. Anoche fue la exhibición previa de «El Zorzal», un violín del siglo dieciocho valuado en dos millones cuatrocientos mil dólares. La subasta es el martes."},
            {"habla": d, "texto": f"A las ocho y tres abrieron la bóveda con el temporizador. El estuche estaba adentro, con el precinto intacto. Pero a las nueve, cuando el luthier lo abrió, el violín era una réplica. Nadie forzó nada. Alguien hizo un cambio."},
            {"habla": d, "texto": "Primero hay que fijar cuándo salió el violín de la vitrina y cuándo quedó encerrado. Todo lo que pasó en el medio es lo que importa."},
        ],
        "pistas": ["p_plano", "p_hallazgo", "p_registro_boveda", "p_alarma_vitrina"],
        "candados": [
            {"id": "c1", "tipo": "numero", "pregunta": "¿A qué hora salió el violín de la vitrina por última vez? (HHMM)",
             "codigo": H["vitrina_abre2"].replace(":", ""),
             "ayudas": ["Miren el registro de la alarma de la vitrina.", "Hay varias aperturas: busquen la última en la que dice que el violín fue retirado.", f"Fue a las {H['vitrina_abre2']}."]},
            {"id": "c2", "tipo": "numero",
             "pregunta": "¿Cuántos minutos pasaron entre que el violín salió de la vitrina y que se cerró la bóveda?",
             "codigo": str(minutos_entre(H["vitrina_abre2"], H["cierre"])),
             "ayudas": ["Necesitan dos horas: la salida de la vitrina y el cierre de la bóveda.", f"Salió a las {H['vitrina_abre2']} y se cerró a las {H['cierre']}.", f"Entre las dos hay {minutos_entre(H['vitrina_abre2'], H['cierre'])} minutos."]},
            {"id": "c3", "tipo": "numero",
             "pregunta": "¿A qué hora se cerró la bóveda con la cerradura temporizada? (HHMM)",
             "codigo": H["cierre"].replace(":", ""),
             "ayudas": ["Miren el registro de la bóveda.", "Busquen la línea que dice CIERRE.", f"Se cerró a las {H['cierre']}."]},
        ],
    })

    caps.append({
        "id": "cap2", "titulo": "Las coartadas",
        "guion": [
            {"habla": d, "texto": "Hablé con los siete. Todos dicen lo mismo en lo esencial: el violín salió de la vitrina, se precintó y se guardó. Veamos qué agrega cada uno."},
            {"habla": "ramiro", "texto": f"Con Dolores sacamos el violín a las {dicho(H['vitrina_abre2'])}. Ella se lo llevó a su oficina para pesarlo y precintarlo, como manda el protocolo. Yo volví a la sala porque tenía el brindis. A las {dicho(H['camino_boveda'])} fuimos juntos a la bóveda y vi el precinto intacto. Cerré a las {dicho(H['cierre'])}."},
            {"habla": "dolores", "texto": f"Lo pesé y lo precinté en mi oficina. No me llevó más de unos minutos. A las {dicho(H['ubic'])} ya estaba otra vez en la recepción, atendiendo a los invitados que se iban. Después fui con don Ramiro a la bóveda."},
            {"habla": "gonzalo", "texto": "Soy luthier. Esta mañana abrí el estuche y vi enseguida que era una réplica. Mi copia de exhibición, la que hice para un museo, estaba en mi taller, bajo llave. Anoche estuve en la recepción y en el brindis, saludando clientes."},
            {"habla": "marcela", "texto": f"Soy perito del seguro. A las cinco y media inspeccioné el violín con luz ultravioleta y lo pesé a las {dicho(H['pesaje1'])}. Era el auténtico, sin dudas. Después anduve por la sala; a las {dicho(H['ubic'])} estaba en el patio atendiendo una llamada de trabajo."},
            {"habla": "tomas", "texto": f"Mi guardia empieza a las nueve de la noche. A las {dicho(H['ubic'])} estaba en el depósito, contando estantes. La bóveda la vi cerrar a las {dicho(H['cierre'])}, y desde ahí nadie se acercó."},
            {"habla": "duarte", "texto": f"Anselmo Duarte, coleccionista. Tuve el violín en las manos a las {dicho(H['vitrina_abre1'])}, un cuarto de hora, un privilegio. Es cierto que le ofrecí dos millones a Ramiro, pero me dijo que no. Me fui a las ocho y media a la ópera; la función empezaba a las {dicho(teatro_ini)}."},
            {"habla": "lucia", "texto": "Yo estuve toda la noche en la caja, vendiendo catálogos y entradas. No me moví de ahí. No vi nada."},
        ],
        "pistas": ["p_actas", "p_oferta_duarte"],
        "candados": [
            {"id": "c1", "tipo": "numero",
             "pregunta": "Duarte dice que se fue a una función de ópera. La entrada indica cuándo empezó y la cartelera cuánto duraba. ¿A qué hora terminó la función? (HHMM)",
             "codigo": teatro.codigo, "ayudas": teatro.ayudas}],
    })
    caps[-1]["pistas"] += ["p_teatro_entrada", "p_teatro_cartelera"]

    caps.append({
        "id": "cap3", "titulo": "La puerta de seguridad",
        "guion": [
            {"habla": d, "texto": f"Hay un dato que no se puede discutir: entre las {dicho(H['oficina_dolores'])} y las {dicho(H['dvr_fin'])}, el grabador no tiene imágenes. Alguien lo borró a mano, y eso solo pueden hacerlo dos personas."},
            {"habla": d, "texto": f"Revisen quién dice haber estado dónde a las {dicho(H['ubic'])} y comparen con el registro de la puerta de la oficina de seguridad. Las tarjetas están numeradas: hay que cruzarlas con el directorio."},
        ],
        "pistas": ["p_dvr", "p_fotos_brindis", "p_ubic_declaraciones", "p_puerta_registro", "p_puerta_directorio"],
        "candados": [
            {"id": "c1", "tipo": "texto",
             "pregunta": f"Las declaraciones ubican a cada empleado a las {H['ubic']}. Por descarte, ¿en qué lugar estaba Dolores Cánepa? (una palabra)",
             "codigo": ubic.codigo, "ayudas": ubic.ayudas},
            {"id": "c2", "tipo": "texto", "pregunta": puerta.pregunta, "codigo": puerta.codigo, "ayudas": puerta.ayudas},
        ],
    })

    caps.append({
        "id": "cap4", "titulo": "El peso del estuche",
        "guion": [
            {"habla": d, "texto": "Si el violín que entró a la bóveda no era el original, el cambio no fue un robo en la bóveda: fue un reemplazo antes del cierre. Los dos pesajes lo van a confirmar."},
            {"habla": "gonzalo", "texto": "Ahora entiendo. La réplica es mía, la hice para un museo y la guardaba en mi taller. Pero mi taller estaba cerrado con llave. Quien la sacó tenía acceso a todo el edificio."},
        ],
        "pistas": ["p_peso_pesaje1", "p_peso_pesaje2", "p_informe_replica"],
        "candados": [
            {"id": "c1", "tipo": "numero", "pregunta": peso.pregunta, "codigo": peso.codigo, "ayudas": peso.ayudas},
            {"id": "c2", "tipo": "numero",
             "pregunta": "El cambio de violín tuvo que hacerse dentro de un lapso. Usen el registro de la vitrina y el pesaje de la bóveda: ¿entre qué dos horas? Ingresen la hora inicial y la final (HHMM HHMM), pegadas (8 dígitos).",
             "codigo": H["vitrina_abre2"].replace(":", "") + H["cierre"].replace(":", ""),
             "ayudas": ["El violín auténtico salió de la vitrina en un momento y el estuche pesó distinto al entrar a la bóveda.", "El cambio ocurrió entre esos dos momentos.", f"Desde las {H['vitrina_abre2']} hasta las {H['cierre']}."]},
        ],
    })

    caps.append({
        "id": "cap5", "titulo": "Plata y secretos",
        "guion": [
            {"habla": d, "texto": "Todos esconden algo. Faltan fondos en la caja de la exhibición, y el dueño tiene una caja fuerte en su oficina con papeles que no quiso mostrar. Vamos por partes."},
            {"habla": d, "texto": "No todo lo que parece sospechoso tiene que ver con el violín. Separen lo que es un delito de lo que es el robo."},
        ],
        "pistas": ["p_arq_ventas", "p_arq_retiro", "p_arq_acta", "p_nota_ramiro", "p_caja_ficha", "p_caja_caja"],
        "candados": [
            {"id": "c1", "tipo": "numero", "pregunta": arq.pregunta, "codigo": arq.codigo, "ayudas": arq.ayudas,
             "revela": {"pistas": ["p_decl_lucia2"], "guion": [
                 {"habla": "lucia", "texto": f"Está bien. Saqué {pesos(falta)} de la caja. Mi mamá necesita un tratamiento y no me alcanzaba. Por eso dije que no me había movido. Pero a las nueve y dieciocho fui a la oficina de seguridad a dejar la bolsa de efectivo. Dolores estaba sola. Y arriba del escritorio había dos estuches iguales. Pensé que eran el de exhibición y el vacío de siempre. Me dio miedo decirlo."}]}},
            {"id": "c2", "tipo": "numero", "pregunta": caja.pregunta + " (La nota de la agenda de Ramiro explica la regla.)", "codigo": caja.codigo, "ayudas": caja.ayudas,
             "revela": {"pistas": ["p_poliza", "p_carta_haller"], "guion": [
                 {"habla": d, "texto": "La caja se abrió. Hay una póliza actualizada y una carta de un tal Haller que quería comprar el violín por fuera de la subasta. Ramiro rechazó la oferta. Y la póliza la subió la aseguradora, no él. Tengan eso en cuenta antes de acusarlo."}]}},
        ],
    })

    caps.append({
        "id": "cap6", "titulo": "El comprador",
        "guion": [
            {"habla": d, "texto": "En el forro del estuche de la réplica apareció una nota en clave. Quien la escribió era cuidadoso: usó un cifrado clásico, y dejó el sello del taller del estuche con un número."},
            {"habla": d, "texto": "También encontramos en la papelera de la oficina de seguridad un volante de una casa de antigüedades. Hay un teléfono. Comparen con las tarjetas del personal."},
        ],
        "pistas": ["p_cesar_cifrado", "p_cesar_marcador", "p_haller_oferta", "p_haller_tarjetas", "p_puerta_taller"],
        "candados": [
            {"id": "c1", "tipo": "texto", "pregunta": cif.pregunta, "codigo": cif.codigo, "ayudas": cif.ayudas,
             "revela": {"pistas": ["p_cesar_descifrado"], "guion": [
                 {"habla": d, "texto": "El violín está escondido en el taller del segundo piso, dentro de un estuche de violonchelo. El comprador es Haller, y la entrega es el lunes. Todavía estamos a tiempo de recuperarlo."}]}},
            {"id": "c2", "tipo": "numero", "pregunta": haller.pregunta, "codigo": haller.codigo, "ayudas": haller.ayudas,
             "revela": {"pistas": ["p_llaves_taller", "p_deudas_dolores"], "guion": [
                 {"habla": d, "texto": "Ese teléfono es el celular personal de la jefa de seguridad. En su escritorio había una intimación de pago por ciento ochenta mil dólares. Y la llave maestra del taller está en su oficina."}]}},
        ],
    })

    caps.append({
        "id": "cap7", "titulo": "La reconstrucción",
        "guion": [
            {"habla": d, "texto": "Última prueba antes de acusar: reconstruyan la noche entera. Cada hecho tiene una letra y una hora escondida en alguna pista. Si lo ordenan bien, van a ver quién se movió y cuándo."},
        ],
        "pistas": ["p_cron_eventos"],
        "candados": [{"id": "c1", "tipo": "texto", "pregunta": cron.pregunta, "codigo": cron.codigo, "ayudas": cron.ayudas}],
    })

    secretos = [{
        "id": "s1", "codigo": "1893", "desde": 3,
        "titulo": "Auditoría del grabador (se abre con el año de fundación de la casa)",
        "guion": [{"habla": d, "texto": "El archivo de auditoría del grabador estaba protegido con una clave: el año en que se fundó la casa. Ahí figura quién inició el borrado."}],
        "pistas": ["p_auditoria_dvr"],
    }]

    # ---------------------------------------------------------------- solución
    solucion = {
        "culpable": "dolores",
        "motivo": "Dolores Cánepa debía USD 180.000 y vendió el violín a un comprador privado, Haller, a cambio de dinero para saldar la deuda.",
        "metodo": f"Cambió el violín por la réplica del taller de Gonzalo en su oficina, mientras borraba las cámaras (de {H['oficina_dolores']} a {H['dvr_fin']}), precintó el estuche y escondió el original en el taller, dentro de un estuche de violonchelo.",
        "preguntas": [
            {"pregunta": "¿Cuál fue el motivo?", "opciones": [
                "Cobrar el seguro de la casa de subastas",
                "Pagar una deuda personal vendiendo el violín a un comprador privado",
                "Impedir que se subastara un violín que creía falso",
                "Vengarse del dueño por un despido"], "correcta": 1},
            {"pregunta": "¿Cómo lo hizo?", "opciones": [
                "Forzó la bóveda durante la noche",
                "Sacó el violín de la vitrina frente a todos los invitados",
                "Cambió el violín por una réplica en su oficina, con las cámaras borradas, y precintó el estuche",
                "Entró a la bóveda con una copia de la llave"], "correcta": 2},
            {"pregunta": "¿Cuándo se hizo el cambio?", "opciones": [
                "Entre las 17:35 y las 19:10",
                "Entre las 19:25 y las 21:05",
                f"Entre las {H['oficina_dolores']} y las {H['dvr_fin']}",
                f"Entre las {H['cierre']} y las {H['apertura']}"], "correcta": 2},
            {"pregunta": "¿Dónde está ahora el violín original?", "opciones": [
                "En la bóveda, detrás de la réplica",
                "En la casa de Ramiro Bellavista",
                "En el auto de Marcela Ibarra",
                "En el taller, dentro de un estuche de violonchelo"], "correcta": 3},
        ],
        "explicacion": [
            {"habla": d, "texto": f"Todo ocurrió en veinte minutos. A las {dicho(H['vitrina_abre2'])}, Ramiro y Dolores sacaron el violín de la vitrina. Ramiro volvió al brindis y confió en su jefa de seguridad. A las {dicho(H['oficina_dolores'])}, Dolores entró sola a su oficina con el estuche. Ese mismo minuto empezó el borrado de las cámaras, hecho con su usuario de administradora."},
            {"habla": d, "texto": f"Ahí cambió el violín auténtico por la réplica que Gonzalo había hecho para un museo, y que ella había retirado del taller de Gonzalo con la llave maestra. A las {dicho(H['lucia_entra'])}, Lucía entró a dejar una bolsa y vio dos estuches iguales sobre el escritorio. No dijo nada porque ella misma estaba robando de la caja."},
            {"habla": d, "texto": f"A las {dicho(H['taller_entra'])}, Dolores subió al taller con el original, lo escondió en un estuche de violonchelo y bajó. A las {dicho(H['camino_boveda'])} guió a Ramiro a la bóveda con el estuche de la réplica, precintado con el N.º 0417. La balanza de la bóveda marcó {peso.autor['dif']} gramos menos que el pesaje de Marcela, pero nadie comparó los dos comprobantes."},
            {"habla": d, "texto": "Ramiro tenía el seguro subido, pero lo exigió la aseguradora, y estaba rodeado de invitados en las fotos del brindis. Duarte quería el violín, pero estaba en la ópera. Gonzalo hizo la réplica, pero la llave maestra no era suya. Marcela y Tomás estaban en otro lugar. Lucía robó, pero solo dinero."},
            {"habla": d, "texto": "El comprador, Haller, usaba el teléfono de Dolores. Ella debía ciento ochenta mil dólares. El violín está en el taller. Todavía estamos a tiempo."},
        ],
    }

    caso = {
        "id": "caso-003", "titulo": "El violín que no estaba", "tipo": "robo", "dificultad": 3, "duracion_min": 120,
        "espera_ayuda_min": 8, "personajes": personajes,
        "intro": [
            {"habla": "narrador", "texto": "San Telmo, viernes por la noche. La Casa de Subastas Bellavista abre sus puertas para una exhibición previa: «El Zorzal», un violín del siglo dieciocho, será el lote estrella de la subasta del martes."},
            {"habla": "narrador", "texto": "Doscientos invitados, un brindis, una vitrina con alarma y una bóveda con cerradura temporizada. A la mañana siguiente, el estuche está en su lugar, con el precinto intacto. Pero el violín que contiene no es el verdadero."},
            {"habla": d, "texto": "Soy el inspector Ferrer. Nadie forzó una puerta, ninguna alarma sonó y la bóveda no se abrió en toda la noche. Esto fue un cambio hecho desde adentro. Vamos a ordenar los horarios, escuchar a los siete involucrados y cruzar cada registro. Los códigos que ingresen son sus conclusiones; no hay atajos."},
        ],
        "capitulos": caps, "secretos": secretos, "pistas": P, "solucion": solucion,
    }

    # ---------------------------------------------------------------- esqueleto (la verdad oculta)
    esq = Esqueleto(
        titulo=caso["titulo"], culpable="dolores",
        motivo=solucion["motivo"], metodo=solucion["metodo"],
        sospechosos=[
            Sospechoso("ramiro", "Subió la póliza y tiene un comprador privado interesado", "Tiene la clave de la bóveda y es administrador del grabador",
                       ["p_fotos_brindis"], "En las fotos fechadas está en la sala principal durante todo el tramo borrado", "Confió en su jefa de seguridad y no revisó el estuche"),
            Sospechoso("dolores", "Debe USD 180.000 y tiene un comprador (Haller)", "Estuvo sola con el estuche y borró las cámaras con su usuario"),
            Sospechoso("gonzalo", "Su réplica fue usada y es luthier", "Conoce el violín como nadie",
                       ["p_ubic_declaraciones", "p_llaves_taller"], "Estaba en la recepción; la llave maestra del taller la tiene Seguridad"),
            Sospechoso("marcela", "Peritó el violín y conoce su valor", "Lo pesó a las 17:35",
                       ["p_ubic_declaraciones"], "Estaba en el patio en el momento del cambio", "Atendía una llamada de trabajo"),
            Sospechoso("tomas", "Guardia nocturno", "Cerró la bóveda con el estuche",
                       ["p_registro_boveda", "p_ubic_declaraciones"], "La bóveda no se abrió y él estaba en el depósito"),
            Sospechoso("duarte", "Quería el violín y ofreció USD 2.000.000", "Lo tuvo en las manos a las 19:10",
                       ["p_teatro_entrada", "p_teatro_cartelera"], "Estaba en la ópera hasta después del cierre de la bóveda"),
            Sospechoso("lucia", "Necesita dinero", "Entró a la oficina de seguridad a las 21:18",
                       ["p_decl_lucia2", "p_puerta_taller"], "Su único delito es haber retirado efectivo de la caja", "Robó de la caja para el tratamiento de su madre"),
        ],
        hechos=[
            Hecho(H["pesaje1"], "Marcela pesa el violín auténtico", ["p_peso_pesaje1"]),
            Hecho(H["vitrina_abre1"], "Visita privada de Duarte", ["p_alarma_vitrina"]),
            Hecho(H["vitrina_abre2"], "El violín sale de la vitrina", ["p_alarma_vitrina"]),
            Hecho(H["oficina_dolores"], "Dolores entra a la oficina y empieza el borrado", ["p_puerta_registro", "p_dvr", "p_auditoria_dvr"]),
            Hecho(H["lucia_entra"], "Lucía entra a la oficina y ve dos estuches", ["p_puerta_registro"]),
            Hecho(H["taller_entra"], "Dolores esconde el original en el taller", ["p_puerta_taller"]),
            Hecho(H["dvr_fin"], "Termina el borrado", ["p_dvr", "p_auditoria_dvr"]),
            Hecho(H["cierre"], "Se cierra la bóveda", ["p_registro_boveda", "p_peso_pesaje2"]),
        ],
        pistas_falsas=[
            PistaFalsa("p_poliza", "ramiro", "La póliza la subió la aseguradora", ["p_fotos_brindis"]),
            PistaFalsa("p_carta_haller", "ramiro", "Ramiro rechazó la oferta de Haller", ["p_haller_oferta", "p_fotos_brindis"]),
            PistaFalsa("p_informe_replica", "gonzalo", "La réplica era suya pero la sacó quien tiene la llave maestra", ["p_llaves_taller"]),
            PistaFalsa("p_oferta_duarte", "duarte", "Ofreció dinero pero estaba en la ópera", ["p_teatro_cartelera"]),
            PistaFalsa("p_arq_acta", "lucia", "La plata faltante es de la caja, no del violín", ["p_decl_lucia2"]),
        ],
        pruebas_culpable=["p_ubic_declaraciones", "p_puerta_registro", "p_auditoria_dvr", "p_puerta_taller", "p_decl_lucia2", "p_deudas_dolores"],
    )

    errores = verificar(esq, caso)
    print(matriz(esq, caso))
    if errores:
        print("\nERRORES DEL ESQUELETO:")
        for e in errores: print("  ✗", e)
        sys.exit(1)
    print("\n✔ esqueleto coherente con el caso")
    return caso


if __name__ == "__main__":
    caso = construir()
    SALIDA.write_text(json.dumps(caso, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✔ escrito {SALIDA.relative_to(RAIZ)}")

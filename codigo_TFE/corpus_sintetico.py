# -*- coding: utf-8 -*-
"""
Generador de un corpus SINTETICO de documentos administrativos de una alcaldia
de categoria 4-6 (Colombia). Sirve unicamente para validar el pipeline tecnico
(prueba de concepto). NO representa documentos reales ni sustituye la validacion
con un corpus real anonimizado.
"""
import random, re

MUNICIPIOS = ["San Isidro", "La Esperanza", "El Carmen", "Villa Nueva", "Santa Rosa",
              "San Antonio", "Buenavista", "La Union", "El Paraiso", "Las Palmas",
              "San Jose", "Puerto Claro", "Altamira", "Monteverde", "La Primavera"]
NOMBRES = ["Maria Rodriguez", "Jose Perez", "Luz Garcia", "Carlos Mendoza", "Ana Torres",
           "Pedro Castro", "Marta Salazar", "Luis Herrera", "Rosa Ortiz", "Jorge Vargas",
           "Elena Rios", "Hector Mora", "Gloria Pinto", "Andres Diaz", "Nelly Cruz"]
VEREDAS = ["El Roble", "La Cumbre", "San Pablo", "Alto Bonito", "Los Pinos", "La Palma",
           "Quebrada Honda", "El Mirador", "Santa Ines", "La Floresta"]

GENERICAS = [
    "Cordial saludo.", "Se remite para su conocimiento y tramite correspondiente.",
    "Agradecemos su atencion y colaboracion.", "Quedamos atentos a cualquier inquietud.",
    "De conformidad con la normatividad vigente.", "Se solicita dar tramite dentro de los terminos de ley.",
    "Anexo los documentos soporte requeridos.", "Para los fines pertinentes.",
    "Se deja constancia de lo anterior.", "Atentamente.", "Adjunto folios en copia simple.",
]
CIERRES = ["Atentamente,", "Cordialmente,", "Respetuosamente,"]

CLASES = {
 "PQRSD": dict(
    asuntos=["Derecho de peticion", "Queja por prestacion del servicio", "Reclamo ante la administracion",
             "Solicitud de informacion publica", "Sugerencia ciudadana"],
    frases=["El suscrito, en ejercicio del derecho de peticion consagrado en el articulo 23 de la Constitucion, solicita respuesta de fondo.",
            "Presento queja formal por la demora en el arreglo de la via de la vereda {vereda}.",
            "Solicito copia de los documentos que reposan en el expediente relacionado con mi caso.",
            "Reclamo la falta de respuesta a la solicitud anterior radicada hace mas de quince dias habiles.",
            "Pido se informe el estado actual del tramite y el funcionario responsable.",
            "La comunidad de la vereda {vereda} solicita atencion a la problematica del alumbrado publico.",
            "Solicito se me indique el procedimiento para acceder a la informacion solicitada.",
            "Manifiesto mi inconformidad con la atencion recibida en la ventanilla de la alcaldia."]),
 "CERTIFICADOS": dict(
    asuntos=["Solicitud de certificado de residencia", "Solicitud de paz y salvo", "Solicitud de certificado de estratificacion",
             "Constancia de tiempo de servicio", "Solicitud de certificado de nomenclatura"],
    frases=["Solicito la expedicion de un certificado de residencia para {nombre}, quien habita en la vereda {vereda}.",
            "El interesado requiere paz y salvo de impuestos municipales para adelantar un tramite notarial.",
            "Se solicita certificado de estratificacion del predio ubicado en la zona urbana.",
            "Adjunto fotocopia de la cedula de ciudadania y recibo de servicio publico como prueba de residencia.",
            "El certificado sera presentado ante una entidad bancaria para estudio de credito.",
            "Se requiere constancia de que el solicitante no registra deudas con el municipio.",
            "Solicito certificado de sisben y de vecindad para tramite escolar.",
            "La presente constancia se expide a solicitud del interesado para los fines que estime convenientes."]),
 "ACTOS": dict(
    asuntos=["Decreto municipal", "Resolucion de la alcaldia", "Decreto por el cual se adopta", "Resolucion por la cual se ordena",
             "Decreto de delegacion de funciones"],
    frases=["El alcalde municipal, en uso de sus facultades constitucionales y legales, en especial las conferidas por la Ley 136 de 1994, DECRETA.",
            "Articulo primero. Adoptese el manual de funciones y competencias laborales de la entidad.",
            "Articulo segundo. El presente decreto rige a partir de la fecha de su publicacion.",
            "La alcaldia resuelve ordenar la apertura del proceso y notificar a las partes interesadas.",
            "Considerando que es necesario expedir el acto administrativo correspondiente, se resuelve.",
            "Publiquese, comuniquese y cumplase. Dado en el despacho del alcalde.",
            "Por medio de la presente resolucion se delega en el secretario de gobierno la facultad de suscribir los actos.",
            "Articulo tercero. Contra la presente resolucion procede el recurso de reposicion dentro de los diez dias siguientes."]),
 "CONTRATACION": dict(
    asuntos=["Estudios previos de contratacion", "Contrato de prestacion de servicios", "Certificado de disponibilidad presupuestal",
             "Acta de inicio de contrato", "Informe de supervision contractual"],
    frases=["El contratista se obliga a ejecutar el objeto del contrato conforme a los estudios previos y la propuesta presentada.",
            "El valor del contrato asciende a la suma pactada, con cargo al certificado de disponibilidad presupuestal respectivo.",
            "El plazo de ejecucion es de tres meses contados a partir de la suscripcion del acta de inicio.",
            "El supervisor certifica el cumplimiento de las obligaciones contractuales para efectos del pago.",
            "La modalidad de seleccion es contratacion directa de acuerdo con la Ley 80 de 1993 y la Ley 1150 de 2007.",
            "El contratista debe constituir la garantia unica de cumplimiento y la poliza de responsabilidad civil.",
            "Se publica el proceso en la plataforma SECOP II para conocimiento de los proponentes.",
            "Se suscribe otrosi al contrato para ampliar el plazo y adicionar el valor."]),
 "HACIENDA": dict(
    asuntos=["Cuenta de cobro", "Factura de venta", "Liquidacion de impuesto predial", "Orden de pago", "Declaracion de industria y comercio"],
    frases=["Se liquida el impuesto predial unificado correspondiente a la vigencia fiscal con sus intereses de mora.",
            "La tesoreria municipal registra el recaudo y expide el recibo oficial de pago.",
            "Adjunto cuenta de cobro por concepto de suministros para la administracion municipal.",
            "El contribuyente presenta declaracion de industria y comercio avisos y tableros del periodo gravable.",
            "Se ordena el pago de la factura una vez verificado el registro presupuestal y la retencion en la fuente.",
            "Solicito acuerdo de pago por la deuda de impuesto predial acumulada de vigencias anteriores.",
            "El saldo en bancos y la conciliacion bancaria fueron presentados a la secretaria de hacienda.",
            "Se anexa comprobante de egreso y soporte de transferencia electronica."]),
 "PLANEACION": dict(
    asuntos=["Solicitud de licencia de construccion", "Concepto de uso del suelo", "Solicitud de certificado de nomenclatura",
             "Tramite de licencia de urbanismo", "Revision del plan de ordenamiento territorial"],
    frases=["Solicito licencia de construccion para vivienda de dos pisos en el lote ubicado en el barrio centro.",
            "El concepto de uso del suelo se emite de acuerdo con el esquema de ordenamiento territorial vigente.",
            "Se adjuntan planos arquitectonicos y estructurales firmados por profesional competente.",
            "La oficina de planeacion verifica el cumplimiento de las normas urbanisticas y retiros obligatorios.",
            "Se solicita visita tecnica al predio para verificar la zona de riesgo y la ronda hidrica.",
            "Se requiere el certificado de libertad y tradicion actualizado del inmueble.",
            "El proyecto de loteo requiere aprobacion de la oficina asesora de planeacion municipal.",
            "Se informa sobre la expedicion de la licencia y el pago de las expensas correspondientes."]),
 "TALENTO": dict(
    asuntos=["Hoja de vida del aspirante", "Solicitud de vacaciones", "Incapacidad medica", "Liquidacion de nomina", "Solicitud de licencia"],
    frases=["El funcionario solicita el disfrute de quince dias habiles de vacaciones correspondientes al periodo anterior.",
            "Se adjunta incapacidad medica expedida por la EPS por tres dias para tramite de nomina.",
            "Se remite la hoja de vida con soportes de estudio y experiencia para verificacion de requisitos.",
            "La liquidacion de prestaciones sociales incluye cesantias, intereses y prima de servicios.",
            "El servidor publico presenta renuncia protocolizada para aceptacion por parte del alcalde.",
            "Se solicita certificacion laboral con funciones del cargo y asignacion basica mensual.",
            "La evaluacion del desempeno del empleado de carrera corresponde al periodo anual.",
            "Se reporta novedad de nomina por ingreso y retiro del personal de planta."]),
 "SOCIAL_SALUD": dict(
    asuntos=["Inscripcion al programa adulto mayor", "Jornada de vacunacion", "Solicitud de encuesta del Sisben",
             "Entrega de subsidio", "Programa de atencion a victimas"],
    frases=["Se solicita inclusion del beneficiario en el programa de proteccion al adulto mayor del municipio.",
            "La secretaria de salud programa jornada de vacunacion en las veredas del municipio.",
            "El hogar solicita encuesta del Sisben para acceder a programas sociales y subsidios.",
            "Se reporta la entrega de mercados y apoyo alimentario a familias vulnerables.",
            "El centro de salud informa sobre brotes de dengue y acciones de promocion y prevencion.",
            "La comunidad victima del conflicto solicita atencion psicosocial y ayuda humanitaria.",
            "Se coordina con la EPS la afiliacion de la poblacion al regimen subsidiado.",
            "El programa de nutricion infantil atiende a ninos menores de cinco anos del sector rural."]),
 "CONCEJO": dict(
    asuntos=["Proyecto de acuerdo municipal", "Citacion a sesion del concejo", "Proposicion de debate", "Acta de sesion ordinaria", "Informe de comision"],
    frases=["El presidente del concejo municipal cita a sesion ordinaria para el estudio del proyecto de acuerdo.",
            "Los honorables concejales aprueban en primer debate el proyecto de acuerdo presentado por el alcalde.",
            "Se presenta proposicion para citar al secretario de planeacion a debate de control politico.",
            "Acta de la sesion con verificacion del quorum deliberatorio y decisorio.",
            "La comision de presupuesto rinde informe de ponencia para segundo debate.",
            "Se autoriza al alcalde para comprometer vigencias futuras mediante acuerdo municipal.",
            "El concejo sanciona el acuerdo que adopta el presupuesto de rentas y gastos.",
            "La mesa directiva convoca a periodo de sesiones extraordinarias."]),
 "CONTROL": dict(
    asuntos=["Requerimiento de la Contraloria", "Oficio de la Procuraduria", "Solicitud de informacion de la Personeria",
             "Auditoria regular", "Plan de mejoramiento"],
    frases=["La contraloria departamental requiere la rendicion de la cuenta y los soportes de la ejecucion presupuestal.",
            "La procuraduria provincial solicita copia de los documentos relacionados con la investigacion disciplinaria.",
            "La personeria municipal pone en conocimiento una presunta vulneracion de derechos fundamentales.",
            "Se comunica el informe preliminar de auditoria con hallazgos administrativos.",
            "La entidad debe suscribir plan de mejoramiento y remitir avances en los plazos establecidos.",
            "Se requiere respuesta al oficio dentro de los cinco dias habiles siguientes bajo apremio de sancion.",
            "El control interno presenta informe de seguimiento al mapa de riesgos institucional.",
            "Se remite informacion al sistema unico de informacion de personal y al CHIP de la Contaduria."]),
}
ETIQUETAS = list(CLASES)

def _ruido_ocr(txt, rng, tasa):
    out = []
    for ch in txt:
        r = rng.random()
        if ch.isalpha() and r < tasa:
            m = rng.random()
            if m < 0.4: continue                       # borrado
            elif m < 0.8: out.append(rng.choice("aeiorlnstu"))  # sustitucion
            else: out.append(ch); out.append(ch)       # duplicado
        else: out.append(ch)
    return "".join(out)

NIVELES = {
    'base':  dict(p_mezcla=0.12, n_ajenas=1, p_ocr=0.30, tasas=(0.01, 0.02, 0.03), k=(3, 6)),
    'media': dict(p_mezcla=0.40, n_ajenas=2, p_ocr=0.60, tasas=(0.02, 0.03, 0.05), k=(2, 4)),
    'alta':  dict(p_mezcla=0.70, n_ajenas=3, p_ocr=1.00, tasas=(0.03, 0.05, 0.07), k=(2, 3)),
}

def _sub(lista, pool):
    """Devuelve la mitad de la lista (pool=0 primera mitad, pool=1 segunda); sin pool devuelve todo.
    Permite generar dos corpus con frases, asuntos y frases genericas DISJUNTOS (prueba E2)."""
    if pool is None:
        return lista
    h = (len(lista) + 1) // 2
    return lista[:h] if pool == 0 else lista[h:]


def generar(n_por_clase=100, seed=42, p_mezcla=0.12, p_ocr=0.30, n_ajenas=1, tasas=(0.01, 0.02, 0.03), k=(3, 6), pool=None):
    rng = random.Random(seed)
    docs, y = [], []
    for ci, nombre in enumerate(ETIQUETAS):
        c = CLASES[nombre]
        for _ in range(n_por_clase):
            m = rng.choice(MUNICIPIOS)
            partes = [f"Alcaldia Municipal de {m}", f"Radicado No. {rng.randint(1000,99999)} del {rng.randint(1,28)}/{rng.randint(1,12)}/20{rng.randint(23,26)}",
                      f"Asunto: {rng.choice(_sub(c['asuntos'], pool))}"]
            frs = _sub(c["frases"], pool)
            kk = min(rng.randint(*k), len(frs))
            for fr in rng.sample(frs, kk):
                partes.append(fr.format(vereda=rng.choice(VEREDAS), nombre=rng.choice(NOMBRES)))
            if rng.random() < p_mezcla:  # documento ambiguo: mezcla con otras series
                for _a in range(n_ajenas):
                    otra = CLASES[rng.choice([e for e in ETIQUETAS if e != nombre])]
                    partes.insert(rng.randint(3, len(partes)), rng.choice(_sub(otra["frases"], pool)).format(vereda=rng.choice(VEREDAS), nombre=rng.choice(NOMBRES)))
            for g in rng.sample(_sub(GENERICAS, pool), rng.randint(1, 3)):
                partes.insert(rng.randint(3, len(partes)), g)
            partes += [rng.choice(CIERRES), rng.choice(NOMBRES)]
            t = "\n".join(partes)
            if rng.random() < p_ocr:
                t = _ruido_ocr(t, rng, rng.choice(list(tasas)))
            docs.append(t); y.append(ci)
    idx = list(range(len(docs))); rng.shuffle(idx)
    return [docs[i] for i in idx], [y[i] for i in idx]

if __name__ == "__main__":
    d, y = generar(); print(len(d), "documentos;", len(ETIQUETAS), "series"); print(d[0])

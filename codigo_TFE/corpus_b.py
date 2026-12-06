# -*- coding: utf-8 -*-
"""
Corpus B: segundo generador SINTETICO, escrito de forma independiente al corpus A.
Comparte con A solo las 10 series documentales (la misma TRD simulada) y NADA de sus
plantillas: redaccion distinta, otro vocabulario, otras frases genericas, tres formatos
de encabezado distintos (OFICIO, FORMATO DE TRAMITE, REF) y otro proceso de ruido.
Se usa para medir hasta que punto los resultados dependen de las plantillas de A.
Sigue siendo sintetico: no sustituye la validacion con documentos reales.
"""
import random
from corpus_sintetico import ETIQUETAS, MUNICIPIOS, NOMBRES, VEREDAS, _ruido_ocr

B = {
 "PQRSD": (["Peticion respetuosa a la alcaldia", "Inconformidad por servicio recibido",
            "Requerimiento de informacion ciudadana", "Reclamacion por falta de respuesta"],
  ["Me dirijo a ustedes para exigir una contestacion clara a mi solicitud presentada hace semanas, conforme al derecho fundamental de peticion.",
   "Los habitantes del sector {vereda} denuncian que el servicio de recoleccion de basuras no se presta desde hace un mes.",
   "Requiero que me entreguen copia integra del expediente y me indiquen quien lleva mi asunto.",
   "Mi reclamo se basa en que nadie respondio dentro del plazo legal y deseo conocer las razones del retraso.",
   "Quiero dejar constancia de mi molestia por el maltrato recibido en la oficina de atencion al ciudadano.",
   "Pedimos respetuosamente que se repare el puente peatonal de {vereda}, pues pone en riesgo a los ninos.",
   "Sugiero habilitar una linea telefonica para que la gente pueda consultar el estado de sus peticiones."]),
 "CERTIFICADOS": (["Peticion de constancia de vecindad", "Requerimiento de certificacion de residencia",
            "Solicitud de documento de estrato", "Expedicion de constancia de no deuda"],
  ["Ruego expedir constancia que acredite que {nombre} vive en el sector {vereda} desde hace varios anos.",
   "Necesito el documento que certifique mi estrato socioeconomico para inscribirme en la universidad.",
   "La constancia de no deuda con el municipio me la piden en la notaria para firmar una escritura.",
   "Aporto copia de mi documento de identidad y una factura de energia que demuestra mi direccion.",
   "Se requiere certificado de vecindad con destino a una entidad financiera que estudia un prestamo.",
   "Solicito que la certificacion sea emitida con firma del funcionario competente y sello de la entidad.",
   "El documento se pide para presentarlo ante la institucion educativa donde estudia mi hijo."]),
 "ACTOS": (["Acto administrativo del despacho", "Resolucion de ordenacion del gasto",
            "Decreto de adopcion de manual", "Resolucion de reconocimiento"],
  ["El suscrito alcalde, en ejercicio de las atribuciones que le confiere la ley, expide el siguiente acto administrativo.",
   "Paragrafo unico. Las disposiciones aqui contenidas seran de obligatorio cumplimiento para las dependencias.",
   "Articulo cuarto. La presente resolucion comienza a regir desde su expedicion y deroga las normas que le sean contrarias.",
   "Se ordena notificar personalmente al interesado y publicar el acto en la cartelera oficial.",
   "Se delega en el jefe de la oficina juridica la representacion de la entidad en el proceso.",
   "Considerando la necesidad del servicio y las facultades otorgadas, el despacho dispone lo siguiente.",
   "Contra este acto proceden los recursos de ley, que podran interponerse dentro del termino legal."]),
 "CONTRATACION": (["Documento del proceso contractual", "Minuta de contrato de apoyo a la gestion",
            "Informe del supervisor del convenio", "Acta de liquidacion"],
  ["El contratista se compromete a prestar sus servicios profesionales de apoyo a la gestion durante la vigencia del contrato.",
   "Los honorarios se pagaran en mensualidades vencidas previa presentacion del informe de actividades y la certificacion del supervisor.",
   "La disponibilidad presupuestal respalda el compromiso adquirido con cargo al rubro de funcionamiento.",
   "El proceso de seleccion abreviada se adelanta por la plataforma del SECOP con los pliegos de condiciones.",
   "Se prorroga el termino del convenio por dos meses mas y se adiciona el valor inicial.",
   "El oferente anexa la poliza de cumplimiento y el certificado de antecedentes fiscales.",
   "Se suscribe acta de liquidacion bilateral una vez verificado el recibo a satisfaccion del objeto contractual."]),
 "HACIENDA": (["Soporte de pago a proveedor", "Recibo de impuesto municipal",
            "Cobro de obligacion tributaria", "Comprobante de tesoreria"],
  ["Remito la cuenta de cobro por la compra de papeleria y elementos de aseo con destino a la secretaria.",
   "El predio presenta mora en el pago del predial y se liquidan los intereses causados hasta la fecha.",
   "La tesoreria giro el valor de la obligacion a la cuenta bancaria registrada por el beneficiario.",
   "Se presenta la declaracion privada del impuesto de industria y comercio con el pago respectivo.",
   "Pido que me concedan facilidad de pago para cancelar la deuda tributaria en cuotas mensuales.",
   "El registro presupuestal y el comprobante de egreso quedan archivados junto con la factura.",
   "Se practica la retencion en la fuente y se descuentan las estampillas del valor a pagar."]),
 "PLANEACION": (["Tramite urbanistico", "Peticion de permiso para edificar",
            "Concepto tecnico sobre el predio", "Consulta sobre norma de usos del suelo"],
  ["Deseo construir una casa de un piso en mi lote y pido el permiso correspondiente de la oficina de planeacion.",
   "El predio se encuentra en zona de expansion urbana segun el plan de ordenamiento territorial.",
   "Adjunto los disenos, los calculos estructurales y la matricula profesional del arquitecto responsable.",
   "Solicito inspeccion al terreno porque colinda con una quebrada y podria existir amenaza por inundacion.",
   "Anexo el folio de matricula inmobiliaria reciente para verificar la titularidad del lote.",
   "La curaduria o la oficina competente debe pronunciarse sobre el aislamiento y la altura permitida.",
   "Se liquidan las expensas y el impuesto de delineacion urbana antes de entregar la licencia."]),
 "TALENTO": (["Novedad de personal", "Peticion de descanso remunerado",
            "Soporte de ausencia por enfermedad", "Documentos de vinculacion laboral"],
  ["Pido autorizacion para tomar mis dias de descanso anuales a partir del proximo lunes.",
   "Adjunto la excusa medica de la EPS que justifica mi ausencia durante la ultima semana.",
   "Presento mis soportes academicos y certificados de experiencia para ocupar el empleo vacante.",
   "La nomina del mes incluye el pago de horas extras, primas y los aportes a seguridad social.",
   "Presento carta de dimision al cargo que he desempenado en la planta de personal.",
   "Se requiere constancia laboral que indique el cargo, el salario y la fecha de ingreso.",
   "El comite de convivencia recibio una queja y se programa reunion con los servidores involucrados."]),
 "SOCIAL_SALUD": (["Solicitud de ayuda social", "Convocatoria a brigada de salud",
            "Peticion de inclusion en beneficios", "Reporte de programa comunitario"],
  ["Pido que incluyan a mi madre anciana en el programa de apoyo economico para personas mayores.",
   "La brigada de salud visitara las veredas para aplicar vacunas a los menores y a las gestantes.",
   "Mi familia necesita la encuesta de clasificacion socioeconomica para recibir los auxilios del gobierno.",
   "Se repartieron paquetes alimentarios entre los hogares con mayor vulnerabilidad del municipio.",
   "Solicito traslado de mi afiliacion al regimen subsidiado porque perdi el empleo.",
   "Las victimas del desplazamiento piden acompanamiento psicologico y ayuda de emergencia.",
   "El hospital local reporta casos de enfermedad respiratoria y adelanta campanas de prevencion."]),
 "CONCEJO": (["Convocatoria a la corporacion", "Iniciativa de acuerdo",
            "Constancia de la sesion plenaria", "Informe de ponencia"],
  ["Se convoca a los concejales a la plenaria para discutir el proyecto de acuerdo sobre el presupuesto anual.",
   "La corporacion aprobo en segundo debate el acuerdo y lo remite al alcalde para su sancion.",
   "El honorable concejal propone un debate de control al secretario de gobierno por la ejecucion de obras.",
   "En el acta consta la asistencia de los miembros y la existencia de quorum para deliberar.",
   "La comision rinde ponencia favorable al proyecto tras estudiar sus articulos y el impacto fiscal.",
   "El presidente de la corporacion designa a los ponentes y fija fecha para el primer debate.",
   "Se autoriza al ejecutivo municipal para celebrar contratos y comprometer recursos del siguiente periodo."]),
 "CONTROL": (["Comunicacion de organismo de vigilancia", "Respuesta a requerimiento fiscal",
            "Observaciones de auditoria", "Seguimiento al plan correctivo"],
  ["El ente de vigilancia fiscal solicita los documentos de soporte de la cuenta rendida por la administracion.",
   "La procuraduria pide informacion sobre una actuacion disciplinaria adelantada contra un servidor.",
   "La personeria informa una posible violacion de derechos de un ciudadano y solicita explicaciones.",
   "Los auditores comunican hallazgos de la revision y otorgan plazo para controvertirlos.",
   "La administracion debe formular acciones correctivas y reportar su cumplimiento periodicamente.",
   "Se exige contestar el requerimiento en cinco dias habiles, de lo contrario se iniciara proceso sancionatorio.",
   "La oficina de control interno entrega el informe de evaluacion del sistema de gestion y los riesgos."]),
}
RELLENO = ["Gracias por su atencion.", "Quedo pendiente de su respuesta.", "Se anexa lo pertinente.",
           "Para su conocimiento.", "Sin otro particular.", "Reciba un saludo.", "Se envia por competencia."]
DEST = ["Despacho del Alcalde", "Secretaria General", "Oficina de Atencion al Ciudadano", "Secretaria de Gobierno"]


def generar_b(n_por_clase=100, seed=11, p_ocr=0.5, p_mezcla=0.2):
    rng = random.Random(seed)
    docs, y = [], []
    for ci, nombre in enumerate(ETIQUETAS):
        asuntos, frases = B[nombre]
        for _ in range(n_por_clase):
            m = rng.choice(MUNICIPIOS); num = rng.randint(100, 9999)
            asunto = rng.choice(asuntos)
            cuerpo = [f.format(vereda=rng.choice(VEREDAS), nombre=rng.choice(NOMBRES))
                      for f in rng.sample(frases, rng.randint(2, 5))]
            if rng.random() < p_mezcla:
                otra = B[rng.choice([e for e in ETIQUETAS if e != nombre])][1]
                cuerpo.insert(rng.randint(0, len(cuerpo)), rng.choice(otra).format(vereda=rng.choice(VEREDAS), nombre=rng.choice(NOMBRES)))
            for g in rng.sample(RELLENO, rng.randint(1, 2)):
                cuerpo.insert(rng.randint(0, len(cuerpo)), g)
            fmt = rng.choice(["oficio", "formato", "ref"])
            firma = rng.choice(NOMBRES)
            if fmt == "oficio":
                t = f"OFICIO No. {num}\nMunicipio de {m}\nPara: {rng.choice(DEST)}\nAsunto: {asunto}\n\n" + "\n".join(cuerpo) + f"\n\nCordial saludo,\n{firma}"
            elif fmt == "formato":
                t = f"FORMATO DE TRAMITE - {m}\nConsecutivo {num}\nTema: {asunto}\nDescripcion: " + " ".join(cuerpo) + f"\nFirma: {firma}"
            else:
                t = f"REF: {asunto}\n" + " ".join(cuerpo) + f"\nAtentamente {firma}, {m}"
            if rng.random() < p_ocr:
                t = _ruido_ocr(t, rng, rng.choice((0.01, 0.02, 0.04)))
            docs.append(t); y.append(ci)
    idx = list(range(len(docs))); rng.shuffle(idx)
    return [docs[i] for i in idx], [y[i] for i in idx]

if __name__ == "__main__":
    d, y = generar_b(5); print(d[0]); print("---"); print(d[1])

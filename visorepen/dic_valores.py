# -*- coding: utf-8 -*-
# Catalogo codigo -> texto, extraido de los cuestionarios EPEN 2026 (empleo + ingresos).
# Solo se incluyen codigos confirmados en el cuestionario. Lo no listado se muestra como numero.

SI_NO = {"1": "Si", "2": "No"}

VALORES = {
    # ---------------- Roster / Caracteristicas de los miembros (200) ----------------
    "C203": {"1": "Jefe/a", "2": "Esposo/a o companero/a", "3": "Hijo/a o hijastro/a",
             "4": "Yerno o nuera", "5": "Nieto/a", "6": "Padre/madre/suegro/a",
             "7": "Hermano/a", "8": "Otro pariente", "9": "Trabajador/a del hogar",
             "10": "Pensionista", "11": "Otro no pariente", "98": "No residente"},
    "C204": dict(SI_NO),
    "C205": dict(SI_NO),
    "C207": {"1": "Hombre", "2": "Mujer"},
    "C209": {"1": "Conviviente", "2": "Casado/a", "3": "Viudo/a",
             "4": "Divorciado/a", "5": "Separado/a", "6": "Soltero/a"},
    "C210A": {"1": "Dio su numero", "2": "No quiso dar numero", "3": "No tiene", "4": "No sabe"},

    # ---------------- Empleo (300): preguntas Si/No ----------------
    "C303": dict(SI_NO), "C303A": dict(SI_NO), "C304": dict(SI_NO), "C305": dict(SI_NO),
    "C306A": dict(SI_NO), "C307B": dict(SI_NO), "C310A": dict(SI_NO), "C310B": dict(SI_NO),
    "C313A": dict(SI_NO),

    # ---------------- Empleo (300): categoricas ----------------
    "C307A": {"1": "Turno/horario flexible, naturaleza del trabajo",
              "2": "Vacaciones, dias feriados", "3": "Enfermedad, dolencia, accidente",
              "4": "Licencia por maternidad/paternidad", "5": "Licencia por estudios/capacitacion",
              "6": "Otra licencia personal", "7": "Suspension temporal, menos clientes, pausa",
              "8": "Mal clima, desastres naturales", "9": "Huelga o conflicto laboral",
              "10": "Discapacidad de larga duracion", "11": "Trabajo de temporada", "12": "Otro"},
    "C310": {"1": "Empleador o patrono", "2": "Trabajador independiente", "3": "Empleado u obrero",
             "4": "Ayudante en negocio de la familia", "5": "Ayudante en el empleo de un familiar",
             "6": "Trabajador del hogar", "7": "Aprendiz/practicante remunerado",
             "8": "Practicante sin remuneracion", "9": "Ayudante en negocio de la familia de otro hogar",
             "10": "Ayudante en el empleo de un familiar de otro hogar"},
    "C310C": {"1": "Solo para la venta", "2": "Principalmente para la venta",
              "3": "Principalmente para uso familiar", "4": "Solo para uso familiar",
              "5": "Actividad diferente a agricultura/crianza/pesca"},
    "C311": {"1": "Fuerzas Armadas/PNP (militares)", "2": "Administracion publica",
             "3": "Empresa publica", "4": "Empresas especiales de servicios (SERVICE)",
             "5": "Empresa o patrono privado", "6": "Otra"},
    "C312": {"1": "Persona juridica (SA, SRL, Soc. Civil, EIRL, etc.)",
             "2": "Persona natural con RUC (RUS, RER u otro)", "3": "No esta registrado (no tiene RUC)"},
    "C315": {"1": "Contrato indefinido/nombrado/permanente", "2": "Contrato a plazo fijo (sujeto a modalidad)",
             "3": "Convenio Formacion Laboral Juvenil / Practicas Pre-Profesionales",
             "4": "Locacion de servicios (honorarios, RUC) / SNP",
             "5": "Contrato Administrativo de Servicios (CAS)", "6": "Otro", "7": "Sin contrato"},
    "C315A": {"1": "Si, contrato escrito", "2": "Si, acuerdo verbal", "3": "No / No sabe"},
    "C317": {"1": "Hasta 20 personas", "2": "De 21 a 50 personas", "3": "De 51 a 100 personas",
             "4": "De 101 a 500 personas", "5": "Mas de 500 personas"},
}

# 306_1..306_11 (realizo alguna actividad...?) son Si/No
for _i in range(1, 12):
    VALORES["C306_%d" % _i] = dict(SI_NO)

# ---------------- Resultado de la visita / entrevista ----------------
RESULTADO = {"1": "Completa", "2": "Incompleta", "3": "Rechazo", "4": "Ausente",
             "5": "Vivienda desocupada", "6": "No se inicio la entrevista",
             "16": "Otro", "20": "Revision en gabinete"}
for _k in ("RESVIS", "RESVIS_PER", "RESVIS_PER_FIN", "VRESFIN", "RESULT"):
    VALORES[_k] = dict(RESULTADO)

# Motivo de ausencia (columna AUSENTE del resultado)
VALORES["MOT_AUSENTE"] = {"1": "No dispone de tiempo", "2": "No le importa dar informacion",
                          "3": "Familiares lo niegan", "4": "Es el horario de estudio o trabajo",
                          "5": "No se ubica al informante", "8": "Otro"}


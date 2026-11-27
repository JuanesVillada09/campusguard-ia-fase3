"""
Proyecto Integrador - Fase 3: Agente Basado en Conocimiento (KB-Agent)
Caso de Estudio: CampusGuard UMNG (Alerta Temprana de Deserción Estudiantil)
Arquitectura: Base de Conocimiento Declarativa (PropKB) + Motor de Inferencia (Modus Ponens)
Interfaz: Modelo TELL-ASK (Russell & Norvig, 2010)
"""


class PropKB:
    """
    Base de Conocimiento Proposicional (KB) desacoplada de las reglas de negocio.
    Implementa la interfaz estándar TELL (ingresar conocimiento/perceptos) y ASK (consultar),
    junto con un motor de inferencia basado en encadenamiento hacia adelante (Modus Ponens).
    """

    def __init__(self, nombre_sistema="CampusGuard UMNG"):
        self.nombre_sistema = nombre_sistema
        self.hechos = set()      # Conjunto de proposiciones atómicas verdaderas
        self.reglas = []         # Lista de reglas condicionales: (premisas, conclusion, id_regla, descripcion)
        self.traza = []          # Historial auditable de perceptos, inferencias y consultas

    def tell_regla(self, id_regla, premisas, conclusion, descripcion=""):
        """
        TELL (Reglas): Registra una regla normativa condicional (Premisas -> Conclusión)
        en la base declarativa sin codificar lógica imperativa if-else.
        """
        self.reglas.append((set(premisas), conclusion, id_regla, descripcion))

    def tell(self, hecho, instante_t, detalle=""):
        """
        TELL (Perceptos): Inserta un nuevo hecho observado del entorno en el instante t
        y activa automáticamente el motor de inferencia.
        """
        if hecho not in self.hechos:
            self.hechos.add(hecho)
            nota = f" ({detalle})" if detalle else ""
            self.traza.append(f"[t={instante_t}] [TELL] Percepto ingresado: {hecho}{nota}")
            self._motor_inferencia(instante_t)

    def _motor_inferencia(self, instante_t):
        """
        Motor de Inferencia (Forward Chaining / Modus Ponens):
        Evalúa iterativamente todas las reglas de la KB. Si todas las premisas de una regla
        están presentes en la base de hechos, deduce e incorpora automáticamente la conclusión.
        """
        nuevo_hecho_inferido = True
        while nuevo_hecho_inferido:
            nuevo_hecho_inferido = False
            for premisas, conclusion, id_regla, desc in self.reglas:
                # Regla de Modus Ponens: si (P1 ^ P2 ^ ...) está en KB y (P1 ^ P2 ^ ... -> Q), inferir Q
                if premisas.issubset(self.hechos) and conclusion not in self.hechos:
                    self.hechos.add(conclusion)
                    premisas_str = " ^ ".join(sorted(premisas))
                    self.traza.append(
                        f"[t={instante_t}] [INFERENCIA - {id_regla}] ({premisas_str}) -> {conclusion} | {desc}"
                    )
                    nuevo_hecho_inferido = True

    def ask(self, consulta, instante_t):
        """
        ASK: Consulta a la Base de Conocimiento si una proposición se deduce lógicamente (KB |= consulta).
        Retorna True si el hecho está probado en la KB, o False en caso contrario.
        """
        resultado = consulta in self.hechos
        estado_txt = "SÍ (True)" if resultado else "NO (False)"
        self.traza.append(f"[t={instante_t}] [ASK]  ¿KB |= {consulta}? -> {estado_txt}")
        return resultado


class AgenteCampusGuard:
    """
    Agente Basado en Conocimiento (KB-Agent) para monitoreo de alerta temprana
    de deserción estudiantil en la Universidad Militar Nueva Granada.
    """

    def __init__(self, id_estudiante):
        self.id_estudiante = id_estudiante
        self.kb = PropKB("CampusGuard UMNG")
        self._cargar_politicas_institucionales()

    def _cargar_politicas_institucionales(self):
        """
        Carga declarativa de las 4 reglas normativas condicionales (R1 - R4)
        sobre las 8 proposiciones atómicas del micro-dominio.
        """
        # R1: (P1 ^ P2) -> P5
        self.kb.tell_regla(
            "R1",
            premisas=["P1_PromedioBajo", "P2_AusentismoModerado"],
            conclusion="P5_SeguimientoPreventivo",
            descripcion="Activar seguimiento preventivo por correo institucional",
        )
        # R2: (P1 ^ P3) -> P6
        self.kb.tell_regla(
            "R2",
            premisas=["P1_PromedioBajo", "P3_AusentismoCritico"],
            conclusion="P6_AlertaCritica",
            descripcion="Activar alerta crítica de riesgo de deserción",
        )
        # R3: P6 -> P7
        self.kb.tell_regla(
            "R3",
            premisas=["P6_AlertaCritica"],
            conclusion="P7_TutorObligatorio",
            descripcion="Asignar tutor pedagógico obligatorio",
        )
        # R4: (P6 ^ P4) -> P8
        self.kb.tell_regla(
            "R4",
            premisas=["P6_AlertaCritica", "P4_MoraFinanciera"],
            conclusion="P8_NotificarBienestar",
            descripcion="Escalar caso a Bienestar Universitario por apoyo financiero",
        )

    def percibir(self, percepto, instante_t, detalle=""):
        """Envía un percepto del entorno a la KB mediante TELL."""
        self.kb.tell(percepto, instante_t, detalle)

    def evaluar_estado(self, instante_t):
        """Consulta las decisiones institucionales vigentes mediante ASK."""
        return {
            "Seguimiento Preventivo (P5)": self.kb.ask("P5_SeguimientoPreventivo", instante_t),
            "Alerta Crítica (P6)": self.kb.ask("P6_AlertaCritica", instante_t),
            "Tutor Pedagógico Obligatorio (P7)": self.kb.ask("P7_TutorObligatorio", instante_t),
            "Escalamiento a Bienestar (P8)": self.kb.ask("P8_NotificarBienestar", instante_t),
        }


# ==============================================================================
# SIMULACIÓN DE TRAZA DE EJECUCIÓN (INSTANTES t=0 y t=1)
# ==============================================================================
if __name__ == "__main__":
    print("=" * 80)
    print(" SISTEMA EXPERTO CAMPUSGUARD UMNG - SIMULACIÓN DE AGENTE LÓGICO (TELL-ASK)")
    print("=" * 80)

    agente = AgenteCampusGuard(id_estudiante="EST-2026-014")

    # --------------------------------------------------------------------------
    # INSTANTE t = 0: Promedio acumulado bajo (2.7), ausentismo moderado (22%).
    # Resultado esperado: Solo seguimiento preventivo; NO se activa alerta crítica.
    # --------------------------------------------------------------------------
    print(f"\n>>> INSTANTE t=0 | Estudiante: {agente.id_estudiante}")
    agente.percibir("P1_PromedioBajo", instante_t=0, detalle="Promedio acumulado = 2.7 < 3.0")
    agente.percibir("P2_AusentismoModerado", instante_t=0, detalle="Ausentismo LMS = 22% (entre 15% y 40%)")

    decisiones_t0 = agente.evaluar_estado(instante_t=0)

    # --------------------------------------------------------------------------
    # INSTANTE t = 1: Ingresa nuevo reporte de ausentismo en LMS superior al 40% (45%).
    # Resultado esperado: Se infiere Alerta Crítica (R2) y Tutor Obligatorio (R3).
    # --------------------------------------------------------------------------
    print(f">>> INSTANTE t=1 | Estudiante: {agente.id_estudiante}")
    agente.percibir("P3_AusentismoCritico", instante_t=1, detalle="Ausentismo LMS = 45% > 40%")

    decisiones_t1 = agente.evaluar_estado(instante_t=1)

    # Impresión completa de la traza de inferencia paso a paso
    print("\n--- TRAZA COMPLETA DE OPERACIONES TELL / INFERENCIA / ASK ---")
    for evento in agente.kb.traza:
        print(evento)

    print("\n--- RESUMEN COMPARATIVO DE DECISIONES DEL AGENTE ---")
    print("Estado en t=0:", decisiones_t0)
    print("Estado en t=1:", decisiones_t1)
    print("\nBase de hechos final deducida:", sorted(agente.kb.hechos))

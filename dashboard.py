# =========================================================
# dashboard.py
# =========================================================

import json
import os
import random
from datetime import datetime

from motor_decisao import MotorDecisao
from ui import UI


class Dashboard:

    def __init__(self, estudante):

        self.estudante = estudante

        self.plano = []

        self.backlog = []

    # =====================================================
    # GERAR PLANO
    # =====================================================
    def gerar_plano(self):

        tarefas = []

        for disciplina in self.estudante.disciplinas:

            for tarefa in disciplina.tarefas:

                if tarefa.estado != "Concluída":

                    MotorDecisao.calcular_prioridade(
                        tarefa
                    )

                    tarefas.append(tarefa)

        tarefas.sort(
            key=lambda t: t.prioridade,
            reverse=True
        )

        tempo = self.estudante.disponibilidade

        for tarefa in tarefas:

            if tempo >= tarefa.duracao:

                self.plano.append(tarefa)

                tempo -= tarefa.duracao

            else:

                self.backlog.append(tarefa)

    # =====================================================
    # MOSTRAR DASHBOARD
    # =====================================================
    def mostrar_dashboard(self):

        UI.titulo(
            "ADVANCED STUDENT PLANNER"
        )

        print(
            f"Estudante             : "
            f"{self.estudante.nome}"
        )

        print(
            f"Objetivo              : "
            f"{self.estudante.objetivo}"
        )

        print(
            f"Disponibilidade       : "
            f"{self.estudante.disponibilidade}h"
        )

        print(
            f"Energia Diária        : "
            f"{self.estudante.energia_diaria}"
        )

        print(
            f"Progresso Global      : "
            f"{self.estudante.progresso_total()}%"
        )

        UI.titulo("PLANO SEMANAL")

        if len(self.plano) == 0:

            print(
                "Sem tarefas planeadas"
            )

        else:

            for tarefa in self.plano:

                print(tarefa)

                if tarefa.dias_restantes() <= 2:

                    print(
                        "AVISO: prazo próximo"
                    )

    # =====================================================
    # ANALYTICS
    # =====================================================
    def analytics(self):

        UI.titulo(
            "ANÁLISE AVANÇADA"
        )

        total_tarefas = (
            self.estudante.total_tarefas()
        )

        tarefas_concluidas = 0

        tarefas_criticas = 0

        horas_totais = 0

        produtividade = []

        for disciplina in (
            self.estudante.disciplinas
        ):

            produtividade.append(
                disciplina.produtividade()
            )

            for tarefa in disciplina.tarefas:

                horas_totais += tarefa.duracao

                if tarefa.estado == "Concluída":

                    tarefas_concluidas += 1

                if tarefa.prioridade >= 18:

                    tarefas_criticas += 1

        # =================================================
        # CÁLCULOS
        # =================================================
        taxa_conclusao = round(

            (
                tarefas_concluidas /
                total_tarefas
            ) * 100,

            2
        )

        produtividade_media = round(

            sum(produtividade) /
            len(produtividade),

            2
        )

        stress = round(

            (
                tarefas_criticas * 8 +
                horas_totais * 1.5
            ) / 10,

            2
        )

        eficiencia = round(

            (
                produtividade_media *
                random.uniform(0.8, 1.2)
            ),

            2
        )

        foco = random.choice([

            "Elevado",
            "Bom",
            "Moderado",
            "Baixo"
        ])

        # =================================================
        # RESULTADOS
        # =================================================
        print(
            f"Total de Tarefas      : "
            f"{total_tarefas}"
        )

        print(
            f"Tarefas Concluídas    : "
            f"{tarefas_concluidas}"
        )

        print(
            f"Horas Planeadas       : "
            f"{horas_totais}"
        )

        print(
            f"Tarefas Críticas      : "
            f"{tarefas_criticas}"
        )

        print(
            f"Taxa de Conclusão     : "
            f"{taxa_conclusao}%"
        )

        print(
            f"Produtividade Média   : "
            f"{produtividade_media}%"
        )

        print(
            f"Eficiência Estimada   : "
            f"{eficiencia}%"
        )

        print(
            f"Nível de Stress       : "
            f"{stress}/10"
        )

        print(
            f"Nível de Foco         : "
            f"{foco}"
        )

        # =================================================
        # PERFORMANCE
        # =================================================
        if eficiencia >= 85:

            resultado = "Excelente"

        elif eficiencia >= 65:

            resultado = "Boa"

        elif eficiencia >= 45:

            resultado = "Moderada"

        else:

            resultado = "Fraca"

        print(
            f"Performance Geral     : "
            f"{resultado}"
        )

    # =====================================================
    # RANKING
    # =====================================================
    def ranking(self):

        UI.titulo(
            "RANKING DISCIPLINAS"
        )

        ranking = sorted(

            self.estudante.disciplinas,

            key=lambda d: d.nota,

            reverse=True
        )

        for i, disciplina in enumerate(ranking):

            print(

                f"{i+1:02d} | "

                f"{disciplina.nome:<20} | "

                f"Nota: {disciplina.nota:<5} | "

                f"Produtividade: "
                f"{disciplina.produtividade()}%"
            )

    # =====================================================
    # BACKLOG
    # =====================================================
    def mostrar_backlog(self):

        UI.titulo("BACKLOG")

        if len(self.backlog) == 0:

            print(
                "Sem tarefas pendentes"
            )

        else:

            for tarefa in self.backlog:

                print(
                    f"- {tarefa.nome}"
                )

    # =====================================================
    # PREVISÃO
    # =====================================================
    def previsao(self):

        UI.titulo(
            "PREVISÃO SEMANAL"
        )

        horas = sum(

            tarefa.duracao
            for tarefa in self.plano
        )

        percentagem = round(

            (
                horas /
                self.estudante.disponibilidade
            ) * 100,

            2
        )

        print(
            f"Carga Semanal         : "
            f"{horas}h"
        )

        print(
            f"Utilização Horária    : "
            f"{percentagem}%"
        )

        if percentagem > 90:

            print(
                "Estado                : "
                "Sobrecarga"
            )

        elif percentagem > 70:

            print(
                "Estado                : "
                "Carga Elevada"
            )

        else:

            print(
                "Estado                : "
                "Equilibrado"
            )

    # =====================================================
    # EXPORTAR JSON
    # =====================================================
    def exportar_json(self):

        # Criar pasta automaticamente
        os.makedirs(
            "data",
            exist_ok=True
        )

        dados = {

            "estudante":
            self.estudante.nome,

            "objetivo":
            self.estudante.objetivo,

            "energia_diaria":
            self.estudante.energia_diaria,

            "progresso":
            self.estudante.progresso_total(),

            "timestamp":
            datetime.now().strftime(
                "%d/%m/%Y %H:%M:%S"
            ),

            "tarefas": []
        }

        # ================================================
        # ADICIONAR TAREFAS
        # ================================================
        for disciplina in (
            self.estudante.disciplinas
        ):

            for tarefa in disciplina.tarefas:

                dados["tarefas"].append({

                    "nome":
                    tarefa.nome,

                    "disciplina":
                    tarefa.disciplina.nome,

                    "categoria":
                    tarefa.categoria,

                    "prioridade":
                    tarefa.prioridade,

                    "nivel":
                    tarefa.nivel(),

                    "risco":
                    tarefa.risco(),

                    "estado":
                    tarefa.estado,

                    "progresso":
                    tarefa.progresso,

                    "dias_restantes":
                    tarefa.dias_restantes()
                })

        # ================================================
        # EXPORTAR
        # ================================================
        with open(

            "data/student_report.json",

            "w",

            encoding="utf-8"

        ) as ficheiro:

            json.dump(

                dados,

                ficheiro,

                indent=4,

                ensure_ascii=False
            )

        UI.titulo(
            "EXPORTAÇÃO"
        )

        print(
            "Relatório exportado "
            "com sucesso"
        )

        print(
            "Ficheiro criado em:"
        )

        print(
            "data/student_report.json"
        )
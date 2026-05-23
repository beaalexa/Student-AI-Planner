# =========================================================
# plano_estudo.py  — PlanoEstudo (RD04)
# =========================================================

from motor_decisao import MotorDecisao


class PlanoEstudo:
    """
    Gera e distribui o plano de estudo semanal (RN04, RN10).
    Relaciona-se com Estudante e utiliza MotorDecisao (RD04).
    """

    def __init__(self, estudante):
        self.estudante = estudante
        self.tarefas_priorizadas = []
        self.calendario = []
        self.backlog = []

    def gerar_plano(self):
        self.tarefas_priorizadas = []
        self.calendario = []
        self.backlog = []

        pendentes = []
        for disciplina in self.estudante.disciplinas:
            for tarefa in disciplina.tarefas:
                if tarefa.estado != "Concluída":
                    MotorDecisao.calcular_prioridade(tarefa)
                    pendentes.append(tarefa)

        self.tarefas_priorizadas = sorted(
            pendentes, key=lambda t: t.prioridade, reverse=True
        )

        tempo_restante = self.estudante.disponibilidade
        for tarefa in self.tarefas_priorizadas:
            if tempo_restante >= tarefa.duracao:
                self.calendario.append(tarefa)
                tempo_restante -= tarefa.duracao
            else:
                self.backlog.append(tarefa)

    def gerar_recomendacoes(self):
        recomendacoes = []

        criticas = [t for t in self.tarefas_priorizadas if t.dias_restantes() <= 2]
        if criticas:
            nomes = ", ".join(t.nome for t in criticas)
            recomendacoes.append(f"⚠️  Prazo crítico (≤ 2 dias): {nomes}")

        fracas = [d for d in self.estudante.disciplinas if d.nota < 10]
        for d in fracas:
            recomendacoes.append(
                f"📚  Dedica mais tempo a {d.nome} (nota atual: {d.nota}/20)"
            )

        horas_plano = sum(t.duracao for t in self.calendario)
        disp = self.estudante.disponibilidade
        uso = round(horas_plano / disp * 100) if disp else 0

        if uso > 90:
            recomendacoes.append("🔴  Semana sobrecarregada — considera reduzir tarefas.")
        elif uso < 50:
            recomendacoes.append("🟢  Tens tempo livre — aproveita para rever matéria.")

        if self.backlog:
            recomendacoes.append(
                f"📋  {len(self.backlog)} tarefa(s) ficaram no backlog por falta de disponibilidade."
            )

        if not recomendacoes:
            recomendacoes.append("✅  Plano equilibrado. Bom estudo!")

        return recomendacoes

from datetime import datetime


class Tarefa:

    def __init__(
        self,
        nome,
        disciplina,
        prazo,
        dificuldade,
        duracao,
        categoria,
        energia
    ):

        self.nome = nome

        self.disciplina = disciplina

        self.prazo = prazo

        self.dificuldade = dificuldade

        self.duracao = duracao

        self.categoria = categoria

        self.energia = energia

        self.estado = "Pendente"

        self.prioridade = 0

        self.progresso = 0

        self.sessoes_estudo = 0

    def dias_restantes(self):

        hoje = datetime.now().date()

        return (self.prazo - hoje).days

    def atualizar_progresso(self, valor):

        self.progresso = valor

        if valor >= 100:

            self.estado = "Concluída"

    def adicionar_sessao(self):

        self.sessoes_estudo += 1

    def risco(self):

        if (
            self.dias_restantes() <= 2
            and self.progresso < 50
        ):

            return "Elevado"

        elif self.dias_restantes() <= 5:

            return "Médio"

        return "Baixo"

    def nivel(self):

        if self.prioridade >= 22:
            return "Crítica"

        elif self.prioridade >= 16:
            return "Alta"

        elif self.prioridade >= 10:
            return "Média"

        return "Baixa"

    def __str__(self):

        return (

            f"\n"

            f"{'=' * 55}\n"

            f"Tarefa               : {self.nome}\n"

            f"Disciplina           : {self.disciplina.nome}\n"

            f"Categoria            : {self.categoria}\n"

            f"Prazo                : {self.prazo}\n"

            f"Dias Restantes       : {self.dias_restantes()}\n"

            f"Dificuldade          : {self.dificuldade}\n"

            f"Duração              : {self.duracao}h\n"

            f"Energia Necessária   : {self.energia}\n"

            f"Prioridade           : {self.prioridade}\n"

            f"Nível Prioridade     : {self.nivel()}\n"

            f"Risco                : {self.risco()}\n"

            f"Estado               : {self.estado}\n"

            f"Progresso            : {self.progresso}%\n"

            f"Sessões Estudo       : {self.sessoes_estudo}\n"

            f"{'=' * 55}\n"
        )
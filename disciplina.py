class Disciplina:

    def __init__(self, nome, nota):

        self.nome = nome

        self.nota = nota

        self.tarefas = []

    def adicionar_tarefa(self, tarefa):

        self.tarefas.append(tarefa)

    def produtividade(self):

        concluidas = 0

        for tarefa in self.tarefas:

            if tarefa.estado == "Concluída":

                concluidas += 1

        if len(self.tarefas) == 0:
            return 0

        return round(
            (
                concluidas /
                len(self.tarefas)
            ) * 100,
            2
        )
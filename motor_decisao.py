class MotorDecisao:

    @staticmethod
    def urgencia(dias):

        if dias <= 1:
            return 10

        elif dias <= 3:
            return 8

        elif dias <= 7:
            return 5

        return 2

    @staticmethod
    def dificuldade(valor):

        tabela = {

            "baixa": 2,

            "média": 5,

            "alta": 8
        }

        return tabela.get(
            valor.lower(),
            0
        )

    @staticmethod
    def desempenho(nota):

        if nota < 10:
            return 8

        elif nota < 14:
            return 5

        return 2

    @staticmethod
    def energia(valor):

        tabela = {

            "baixa": 2,

            "média": 5,

            "alta": 8
        }

        return tabela.get(
            valor.lower(),
            0
        )

    @classmethod
    def calcular_prioridade(cls, tarefa):

        prioridade = (

            cls.urgencia(
                tarefa.dias_restantes()
            )

            +

            cls.dificuldade(
                tarefa.dificuldade
            )

            +

            cls.desempenho(
                tarefa.disciplina.nota
            )

            +

            cls.energia(
                tarefa.energia
            )

        )

        tarefa.prioridade = prioridade
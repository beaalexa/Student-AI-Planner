class UI:

    @staticmethod
    def linha():

        print("═" * 80)

    @staticmethod
    def titulo(texto):

        UI.linha()

        print(
            texto.center(80)
        )

        UI.linha()
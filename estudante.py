import os
import xml.etree.ElementTree as ET


class Estudante:

    def __init__(
        self,
        nome,
        disponibilidade,
        objetivo,
        energia_diaria
    ):

        self.nome = nome

        self.disponibilidade = disponibilidade

        self.objetivo = objetivo

        self.energia_diaria = energia_diaria

        self.disciplinas = []

    # =====================================================
    # ADICIONAR DISCIPLINA
    # =====================================================
    def adicionar_disciplina(self, disciplina):

        self.disciplinas.append(disciplina)

    # =====================================================
    # TOTAL TAREFAS
    # =====================================================
    def total_tarefas(self):

        total = 0

        for disciplina in self.disciplinas:

            total += len(disciplina.tarefas)

        return total

    # =====================================================
    # PROGRESSO GLOBAL
    # =====================================================
    def progresso_total(self):

        tarefas = []

        for disciplina in self.disciplinas:

            tarefas.extend(
                disciplina.tarefas
            )

        if len(tarefas) == 0:
            return 0

        total = sum(

            tarefa.progresso

            for tarefa in tarefas
        )

        return round(

            total / len(tarefas),

            2
        )

    # =====================================================
    # EXPORTAR XML
    # =====================================================
    def exportar_xml(self, ficheiro="estudantes.xml"):

        if os.path.exists(ficheiro):
            tree = ET.parse(ficheiro)
            root = tree.getroot()
            if root.tag == "estudante":
                antigo = root
                root = ET.Element("estudantes")
                root.append(antigo)
            elif root.tag != "estudantes":
                root = ET.Element("estudantes")
        else:
            root = ET.Element("estudantes")

        atualizado = False
        for child in list(root.findall("estudante")):
            nome_el = child.find("nome")
            if nome_el is not None and nome_el.text == self.nome:
                root.remove(child)
                root.append(self._to_xml_element())
                atualizado = True
                break

        if not atualizado:
            root.append(self._to_xml_element())

        ET.indent(root, space="    ")
        tree = ET.ElementTree(root)
        tree.write(ficheiro, encoding="utf-8", xml_declaration=True)

        print(f"\nEstudante exportado para XML com sucesso: {ficheiro}\n")

    # =====================================================
    # CONVERTER PARA ELEMENTO XML
    # =====================================================
    def _to_xml_element(self):

        estudante_el = ET.Element("estudante")
        ET.SubElement(estudante_el, "nome").text = self.nome
        ET.SubElement(estudante_el, "disponibilidade").text = str(self.disponibilidade)
        ET.SubElement(estudante_el, "objetivo").text = self.objetivo
        ET.SubElement(estudante_el, "energia").text = self.energia_diaria
        return estudante_el

    # =====================================================
    # CRIAR OBJETO A PARTIR DE ELEMENTO XML
    # =====================================================
    @classmethod
    def _from_xml_element(cls, elemento):

        nome = elemento.find("nome")
        disponibilidade = elemento.find("disponibilidade")
        objetivo = elemento.find("objetivo")
        energia = elemento.find("energia")

        if nome is None or disponibilidade is None or objetivo is None or energia is None:
            raise ValueError("Faltam campos obrigatórios no ficheiro XML.")

        return cls(
            nome.text,
            float(disponibilidade.text),
            objetivo.text,
            energia.text
        )

    # =====================================================
    # CARREGAR TODOS OS ESTUDANTES DO XML
    # =====================================================
    @classmethod
    def carregar_todos_xml(cls, ficheiro="estudantes.xml"):

        if not os.path.exists(ficheiro):
            return []

        tree = ET.parse(ficheiro)
        root = tree.getroot()
        estudantes = []

        if root.tag == "estudante":
            estudantes.append(cls._from_xml_element(root))
        elif root.tag == "estudantes":
            for child in root.findall("estudante"):
                estudantes.append(cls._from_xml_element(child))
        else:
            raise ValueError("Formato XML não reconhecido.")

        return estudantes

    # =====================================================
    # IMPORTAR UM ESTUDANTE DO XML
    # =====================================================
    @staticmethod
    def importar_xml(ficheiro, nome=None):

        estudantes = Estudante.carregar_todos_xml(ficheiro)

        if nome is None:
            if not estudantes:
                raise ValueError("Nenhum estudante encontrado no ficheiro XML.")
            return estudantes[0]

        for estudante in estudantes:
            if estudante.nome == nome:
                return estudante

        raise ValueError(f"Estudante '{nome}' não encontrado em {ficheiro}.")
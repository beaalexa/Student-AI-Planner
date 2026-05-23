# 🎓 Student AI Planner

> **Planeia. Prioriza. Conquista.**  
> Aplicação inteligente de apoio ao estudo desenvolvida em Python com interface gráfica CustomTkinter.

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)
![CustomTkinter](https://img.shields.io/badge/CustomTkinter-5.x-1B4F8A)
![XML](https://img.shields.io/badge/Persistência-XML-22C55E)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 📋 Índice

- [Sobre o Projeto](#-sobre-o-projeto)
- [Funcionalidades](#-funcionalidades)
- [Estrutura do Projeto](#-estrutura-do-projeto)
- [Instalação](#-instalação)
- [Como Usar](#-como-usar)
- [Persistência XML](#-persistência-xml)
- [Motor de Decisão](#-motor-de-decisão)
- [Screenshots](#-screenshots)
- [Tecnologias](#-tecnologias)
- [Equipa](#-equipa)

---

## 📖 Sobre o Projeto

O **Student AI Planner** é uma aplicação desenvolvida no âmbito da unidade curricular de **Gestão de Projetos de Sistemas de Informação** da Universidade Atlântica.

O sistema gera planos de estudo personalizados com base em quatro fatores determinísticos:

```
prioridade = urgência + dificuldade + desempenho + energia
```

Os perfis dos estudantes são guardados automaticamente num ficheiro **XML local**, permitindo carregar os dados em sessões futuras sem necessidade de os reintroduzir. Numa fase futura, esta camada de persistência será migrada para **MySQL**.

---

## ✨ Funcionalidades

| Funcionalidade | Descrição |
|---|---|
| 👤 Registo de Estudante | Nome, disponibilidade semanal, objetivo e energia |
| 📚 Gestão de Disciplinas | Adicionar disciplinas com nota atual (0–20) |
| ✅ Gestão de Tarefas | Criar tarefas com prazo DD-MM-AAAA, dificuldade e duração |
| 📅 Plano Semanal | Geração automática ordenada por prioridade |
| ⚠️ Alertas | Avisos automáticos para prazos a ≤ 2 dias |
| 💡 Recomendações | Sugestões personalizadas baseadas em dados reais |
| 📊 Progresso | Barras de progresso por disciplina e global |
| 💾 Persistência XML | Guardar e carregar perfis entre sessões |
| 📤 Exportação JSON | Relatório completo em `data/student_report.json` |

---

## 📁 Estrutura do Projeto

```
Student_AI_Planner/
│
├── main.py              # Interface gráfica CustomTkinter (6 ecrãs)
├── estudante.py         # Classe Estudante + persistência XML
├── disciplina.py        # Classe Disciplina
├── tarefa.py            # Classe Tarefa (atributos, risco, progresso)
├── plano_estudo.py      # Geração do plano + recomendações
├── motor_decisao.py     # Algoritmo de priorização (4 fatores)
├── dashboard.py         # Analytics, ranking e exportação JSON
├── ui.py                # Utilitários de formatação terminal
│
├── estudantes.xml       # Base de dados local (gerado automaticamente)
└── data/
    └── student_report.json  # Relatório exportado (gerado automaticamente)
```

---

## 🚀 Instalação

### Pré-requisitos

- Python **3.9** ou superior (necessário para `ET.indent()`)
- pip

### 1. Clonar o repositório

```bash
git clone https://github.com/teu-utilizador/student-ai-planner.git
cd student-ai-planner
```

### 2. Instalar dependências

```bash
pip install customtkinter
```

> Todas as outras dependências (`xml.etree.ElementTree`, `json`, `datetime`, `os`) fazem parte da biblioteca padrão do Python.

### 3. Executar

```bash
python main.py
```

---

## 📖 Como Usar

### 1. Registar o estudante
- Preenche o nome, disponibilidade semanal (horas), objetivo e nível de energia
- Clica em **"Guardar Estudante"** — o perfil é guardado automaticamente no `estudantes.xml`

### 2. Adicionar disciplinas
- Vai ao ecrã **Disciplinas**
- Introduz o nome da disciplina e a nota atual (0–20)

### 3. Criar tarefas
- Vai ao ecrã **Tarefas**
- Preenche: nome, disciplina, prazo no formato `DD-MM-AAAA`, dificuldade, duração estimada em horas
- Usa o slider para atualizar o progresso de cada tarefa

### 4. Gerar o plano semanal
- Vai ao ecrã **Plano Semanal**
- Clica em **"Gerar / Atualizar Plano"**
- O sistema ordena as tarefas por prioridade e distribui pelo tempo disponível

### 5. Carregar um perfil guardado
- No ecrã **Estudante**, seleciona um nome no dropdown **"Estudantes guardados"**
- Clica em **"Carregar estudante guardado"**
- Os campos são preenchidos automaticamente

---

## 💾 Persistência XML

Os dados dos estudantes são guardados no ficheiro `estudantes.xml` usando o módulo `xml.etree.ElementTree` da biblioteca padrão do Python.

### Estrutura do ficheiro

```xml
<?xml version='1.0' encoding='utf-8'?>
<estudantes>
    <estudante>
        <nome>diogo</nome>
        <disponibilidade>25.0</disponibilidade>
        <objetivo>Preparar exames</objetivo>
        <energia>média</energia>
    </estudante>
    <estudante>
        <nome>beatriz</nome>
        <disponibilidade>14.0</disponibilidade>
        <objetivo>Melhorar notas</objetivo>
        <energia>alta</energia>
    </estudante>
</estudantes>
```

### Métodos implementados

| Método | Descrição |
|---|---|
| `exportar_xml()` | Guarda ou atualiza o estudante no ficheiro (upsert) |
| `importar_xml(ficheiro, nome)` | Carrega um estudante pelo nome |
| `carregar_todos_xml()` | Devolve lista de todos os estudantes guardados |
| `_to_xml_element()` | Converte o objeto Estudante para elemento XML |
| `_from_xml_element()` | Reconstrói um Estudante a partir de XML |

### Integração futura com MySQL

A arquitetura modular permite migrar para MySQL substituindo apenas os métodos `exportar_xml()` e `importar_xml()` na classe `Estudante`. Todos os outros módulos ficam intactos.

```python
# Dependência futura (não obrigatória agora)
# pip install mysql-connector-python
```

---

## ⚙️ Motor de Decisão

O `motor_decisao.py` calcula a prioridade de cada tarefa com base em quatro fatores:

| Fator | Alta | Média | Baixa |
|---|---|---|---|
| **Urgência** (dias restantes) | ≤ 1 dia → 10 pts | ≤ 7 dias → 5 pts | > 7 dias → 2 pts |
| **Dificuldade** | Alta → 8 pts | Média → 5 pts | Baixa → 2 pts |
| **Desempenho** (nota) | < 10 → 8 pts | < 14 → 5 pts | ≥ 14 → 2 pts |
| **Energia** | Alta → 8 pts | Média → 5 pts | Baixa → 2 pts |

> **Nota:** o algoritmo é totalmente determinístico — o fator aleatório foi removido para garantir resultados consistentes e reproduzíveis.

---

## 📸 Screenshots

| Ecrã | Descrição |
|---|---|
| 👤 Estudante | Registo com dropdown de perfis guardados em XML |
| 📅 Plano Semanal | Tarefas ordenadas por prioridade com alertas a vermelho |
| 💡 Recomendações | Sugestões personalizadas + ranking de disciplinas |

---

## 🛠️ Tecnologias

- **Python 3.9+**
- **CustomTkinter** — interface gráfica moderna
- **xml.etree.ElementTree** — persistência local em XML
- **json** — exportação de relatórios
- **datetime** — gestão de prazos
- **Programação Orientada a Objetos** (POO)

---

## 👥 Equipa

Desenvolvido por:

| Nome | Papel |
|---|---|
| **Ângelo Neves** | Gestor de Projeto · Analista Funcional |
| **Beatriz Cansado** | Technical Writer · Engenheira de Testes |
| **Diogo David** | Engenheiro de Software · Especialista de Algoritmo |
| **Rúben Gonçalves** | Desenvolvedor UI/UX · Gestor de Configuração |

**Docente:** Prof. Dr. Rui Pascoal  
**Universidade Atlântica** — Mestrado em Gestão de Sistemas e Tecnologias da Informação  
**Data:** 22 de maio de 2026

---

*Student AI Planner — Gestão de Projetos de Sistemas de Informação, Universidade Atlântica*

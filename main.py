# =========================================================
# main.py — Student AI Planner  (RF01–RF12 / RNF01–RNF08)
# Interface gráfica CustomTkinter
# =========================================================

import customtkinter as ctk
from tkinter import messagebox, ttk
import tkinter as tk
from datetime import datetime, timedelta, date
import json, os

from estudante   import Estudante
from disciplina  import Disciplina
from tarefa      import Tarefa
from plano_estudo import PlanoEstudo

# ── Aparência global ────────────────────────────────────────
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

AZUL      = "#1B4F8A"
AZUL_CLR  = "#2E75B6"
VERDE     = "#1D6A47"
BRANCO    = "#FFFFFF"
CINZA_BG  = "#F4F6F9"
CINZA_HDR = "#E8EEF5"
VERMELHO  = "#C0392B"
AMARELO   = "#D4AC0D"


# ══════════════════════════════════════════════════════════
# APP PRINCIPAL
# ══════════════════════════════════════════════════════════
class StudentAIPlanner(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Student AI Planner")
        self.geometry("1100x720")
        self.minsize(960, 640)
        self.configure(fg_color=CINZA_BG)

        # ── Dados em memória ─────────────────────────────
        self.estudante: Estudante | None = None
        self.plano:     PlanoEstudo | None = None

        # ── Layout raiz ──────────────────────────────────
        self._build_sidebar()
        self._build_main_area()

        # Mostrar registo no arranque
        self._show_frame("registo")

    # ══════════════════════════════════════════════════════
    # SIDEBAR
    # ══════════════════════════════════════════════════════
    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=210, fg_color=AZUL, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Logo / título
        ctk.CTkLabel(
            self.sidebar, text="Student\nAI Planner",
            font=ctk.CTkFont("Calibri", 22, "bold"),
            text_color=BRANCO, justify="center"
        ).pack(pady=(28, 4))

        ctk.CTkLabel(
            self.sidebar, text="Aplicação Inteligente\nde Apoio ao Estudo",
            font=ctk.CTkFont("Calibri", 11),
            text_color="#A8C8E8", justify="center"
        ).pack(pady=(0, 24))

        ctk.CTkFrame(self.sidebar, height=1, fg_color="#2E5F9A").pack(fill="x", padx=16)

        # Botões de navegação
        nav = [
            ("👤  Estudante",     "registo"),
            ("📚  Disciplinas",   "disciplinas"),
            ("✅  Tarefas",       "tarefas"),
            ("📅  Plano Semanal", "plano"),
            ("📊  Progresso",     "progresso"),
            ("💡  Recomendações", "recomendacoes"),
        ]
        self._nav_btns = {}
        for label, key in nav:
            btn = ctk.CTkButton(
                self.sidebar, text=label,
                font=ctk.CTkFont("Calibri", 13),
                fg_color="transparent", text_color=BRANCO,
                hover_color="#2E5F9A", anchor="w",
                height=40, corner_radius=8,
                command=lambda k=key: self._show_frame(k)
            )
            btn.pack(fill="x", padx=12, pady=3)
            self._nav_btns[key] = btn

        # Botão exportar JSON no fundo
        ctk.CTkFrame(self.sidebar, height=1, fg_color="#2E5F9A").pack(fill="x", padx=16, side="bottom", pady=(0, 4))
        ctk.CTkButton(
            self.sidebar, text="💾  Exportar JSON",
            font=ctk.CTkFont("Calibri", 12),
            fg_color="#144073", hover_color="#1a5090",
            text_color=BRANCO, height=36, corner_radius=8,
            command=self._exportar_json
        ).pack(fill="x", padx=12, pady=8, side="bottom")

    # ══════════════════════════════════════════════════════
    # ÁREA PRINCIPAL
    # ══════════════════════════════════════════════════════
    def _build_main_area(self):
        self.main = ctk.CTkFrame(self, fg_color=CINZA_BG, corner_radius=0)
        self.main.pack(side="left", fill="both", expand=True)

        self.frames = {}
        for name, builder in [
            ("registo",       self._build_registo),
            ("disciplinas",   self._build_disciplinas),
            ("tarefas",       self._build_tarefas),
            ("plano",         self._build_plano),
            ("progresso",     self._build_progresso),
            ("recomendacoes", self._build_recomendacoes),
        ]:
            frame = ctk.CTkFrame(self.main, fg_color=CINZA_BG, corner_radius=0)
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)
            builder(frame)
            self.frames[name] = frame

    def _show_frame(self, name):
        # Destacar botão activo
        for k, b in self._nav_btns.items():
            b.configure(fg_color="#2E5F9A" if k == name else "transparent")
        # Atualizar conteúdo dinâmico antes de mostrar
        if name == "plano":          self._refresh_plano()
        elif name == "progresso":    self._refresh_progresso()
        elif name == "recomendacoes":self._refresh_recomendacoes()
        elif name == "tarefas":      self._refresh_tarefas()
        elif name == "disciplinas":  self._refresh_disciplinas()
        elif name == "registo":      self._refresh_estudantes_salvos()
        self.frames[name].lift()

    # ══════════════════════════════════════════════════════
    # 1 — REGISTO DO ESTUDANTE  (RF01 / RN01)
    # ══════════════════════════════════════════════════════
    def _build_registo(self, f):
        self._header(f, "👤  Registo do Estudante", "Preenche os teus dados para começar.")

        saved_frame = ctk.CTkFrame(f, fg_color=BRANCO, corner_radius=12)
        saved_frame.pack(padx=32, pady=(16, 6), fill="x")

        ctk.CTkLabel(saved_frame, text="Estudantes guardados",
                     font=ctk.CTkFont("Calibri", 13, "bold"),
                     text_color=AZUL, anchor="w").grid(
            row=0, column=0, padx=20, pady=(14, 2), sticky="w")

        self._reg_saved_var = ctk.StringVar(value="—")
        self._reg_saved_option = ctk.CTkOptionMenu(
            saved_frame, values=["—"], variable=self._reg_saved_var,
            height=36, font=ctk.CTkFont("Calibri", 12)
        )
        self._reg_saved_option.grid(row=1, column=0, padx=20, pady=(0, 14), sticky="ew")
        saved_frame.columnconfigure(0, weight=1)

        form = ctk.CTkFrame(f, fg_color=BRANCO, corner_radius=12)
        form.pack(padx=32, pady=(0, 16), fill="x")

        fields = [
            ("Nome completo",          "nome"),
            ("Disponibilidade semanal (horas)", "disp"),
            ("Objetivo de estudo",     "obj"),
            ("Nível de energia diária (baixa / média / alta)", "energia"),
        ]
        self._reg_vars = {}
        for i, (lbl, key) in enumerate(fields):
            ctk.CTkLabel(form, text=lbl, font=ctk.CTkFont("Calibri", 13, "bold"),
                         text_color=AZUL, anchor="w").grid(
                row=i*2, column=0, padx=20, pady=(14, 2), sticky="w")
            var = ctk.StringVar()
            ctk.CTkEntry(form, textvariable=var, height=36,
                         font=ctk.CTkFont("Calibri", 13)).grid(
                row=i*2+1, column=0, padx=20, pady=(0, 4), sticky="ew")
            self._reg_vars[key] = var
        form.columnconfigure(0, weight=1)

        ctk.CTkButton(
            f, text="💾  Guardar Estudante",
            font=ctk.CTkFont("Calibri", 13, "bold"),
            fg_color=AZUL, hover_color=AZUL_CLR,
            height=42, corner_radius=10,
            command=self._guardar_estudante
        ).pack(padx=32, pady=(12, 6), fill="x")

        ctk.CTkButton(
            f, text="�  Carregar estudante guardado",
            font=ctk.CTkFont("Calibri", 13, "bold"),
            fg_color="#2E75B6", hover_color="#1a5090",
            height=42, corner_radius=10,
            command=self._importar_estudante_xml
        ).pack(padx=32, pady=(0, 12), fill="x")

        # Label de confirmação
        self._reg_status = ctk.CTkLabel(f, text="", font=ctk.CTkFont("Calibri", 12),
                                        text_color=VERDE)
        self._reg_status.pack()

    def _guardar_estudante(self):
        nome   = self._reg_vars["nome"].get().strip()
        disp   = self._reg_vars["disp"].get().strip()
        obj    = self._reg_vars["obj"].get().strip()
        energia= self._reg_vars["energia"].get().strip().lower()

        if not nome:
            messagebox.showerror("Erro", "O nome é obrigatório.")
            return
        try:
            disp_h = float(disp)
            if disp_h <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Erro", "Disponibilidade deve ser um número positivo.")
            return
        if energia not in ("baixa", "média", "media", "alta"):
            messagebox.showerror("Erro", "Energia deve ser: baixa, média ou alta.")
            return

        energia = energia.replace("media", "média")

        # Preservar disciplinas se estudante já existia
        disciplinas_antigas = self.estudante.disciplinas if self.estudante else []
        self.estudante = Estudante(nome, disp_h, obj or "—", energia)
        self.estudante.disciplinas = disciplinas_antigas
        self.plano = PlanoEstudo(self.estudante)
        self.estudante.exportar_xml("estudantes.xml")
        self._refresh_estudantes_salvos()

        self._reg_status.configure(
            text=f"✅  Estudante '{nome}' registado e guardado em estudantes.xml."
        )

    def _refresh_estudantes_salvos(self):
        ficheiro = "estudantes.xml"
        nomes = ["—"]
        if os.path.exists(ficheiro):
            try:
                estudantes = Estudante.carregar_todos_xml(ficheiro)
                nomes = [e.nome for e in estudantes] or ["—"]
            except Exception:
                nomes = ["—"]

        self._reg_saved_option.configure(values=nomes)
        if self._reg_saved_var.get() not in nomes:
            self._reg_saved_var.set(nomes[0])

    def _importar_estudante_xml(self):
        ficheiro = "estudantes.xml"
        if not os.path.exists(ficheiro):
            messagebox.showerror("Erro", f"Ficheiro '{ficheiro}' não encontrado.")
            return

        nome = self._reg_saved_var.get()
        if not nome or nome == "—":
            messagebox.showerror("Erro", "Seleciona um estudante guardado antes de carregar.")
            return

        try:
            estudante = Estudante.importar_xml(ficheiro, nome)
        except Exception as erro:
            messagebox.showerror("Erro ao importar XML", f"Formato inválido ou estudante não encontrado.\nDetalhes: {erro}")
            return

        if not estudante:
            messagebox.showerror("Erro", "Não foi possível importar o estudante. Verifica o ficheiro XML.")
            return

        self.estudante = estudante
        self.plano = PlanoEstudo(self.estudante)

        self._reg_vars["nome"].set(estudante.nome)
        self._reg_vars["disp"].set(str(estudante.disponibilidade))
        self._reg_vars["obj"].set(estudante.objetivo)
        self._reg_vars["energia"].set(estudante.energia_diaria)

        self._reg_status.configure(
            text=f"✅  Estudante importado de {ficheiro}."
        )












    # ══════════════════════════════════════════════════════
    # 2 — DISCIPLINAS  (RF02 / RN02)
    # ══════════════════════════════════════════════════════
    def _build_disciplinas(self, f):
        self._header(f, "📚  Disciplinas",
                     "Adiciona as disciplinas e a nota atual.")

        # Formulário
        form = ctk.CTkFrame(f, fg_color=BRANCO, corner_radius=12)
        form.pack(padx=32, pady=(0, 10), fill="x")

        ctk.CTkLabel(form, text="Nome da disciplina",
                     font=ctk.CTkFont("Calibri", 13, "bold"),
                     text_color=AZUL, anchor="w").grid(row=0, column=0, padx=20, pady=(14,2), sticky="w")
        self._disc_nome = ctk.StringVar()
        ctk.CTkEntry(form, textvariable=self._disc_nome, height=36,
                     font=ctk.CTkFont("Calibri", 13)).grid(row=1, column=0, padx=20, sticky="ew")

        ctk.CTkLabel(form, text="Nota atual (0–20)",
                     font=ctk.CTkFont("Calibri", 13, "bold"),
                     text_color=AZUL, anchor="w").grid(row=0, column=1, padx=20, pady=(14,2), sticky="w")
        self._disc_nota = ctk.StringVar()
        ctk.CTkEntry(form, textvariable=self._disc_nota, height=36,
                     font=ctk.CTkFont("Calibri", 13), width=120).grid(row=1, column=1, padx=20, sticky="w")
        form.columnconfigure(0, weight=1)

        ctk.CTkButton(
            form, text="➕  Adicionar Disciplina",
            font=ctk.CTkFont("Calibri", 13, "bold"),
            fg_color=AZUL, hover_color=AZUL_CLR, height=38, corner_radius=8,
            command=self._adicionar_disciplina
        ).grid(row=2, column=0, columnspan=2, padx=20, pady=12, sticky="ew")

        # Lista
        self._disc_lista_frame = ctk.CTkScrollableFrame(
            f, fg_color=BRANCO, corner_radius=12, label_text="Disciplinas registadas",
            label_font=ctk.CTkFont("Calibri", 13, "bold"), label_text_color=AZUL)
        self._disc_lista_frame.pack(padx=32, pady=(0, 16), fill="both", expand=True)

    def _adicionar_disciplina(self):
        if not self._verificar_estudante(): return
        nome = self._disc_nome.get().strip()
        nota_str = self._disc_nota.get().strip()
        if not nome:
            messagebox.showerror("Erro", "Indica o nome da disciplina.")
            return
        try:
            nota = float(nota_str)
            if not (0 <= nota <= 20): raise ValueError
        except ValueError:
            messagebox.showerror("Erro", "Nota deve ser um número entre 0 e 20.")
            return
        # Evitar duplicados
        nomes = [d.nome.lower() for d in self.estudante.disciplinas]
        if nome.lower() in nomes:
            messagebox.showerror("Erro", f"A disciplina '{nome}' já existe.")
            return

        self.estudante.adicionar_disciplina(Disciplina(nome, nota))
        self._disc_nome.set("")
        self._disc_nota.set("")
        self._refresh_disciplinas()

    def _refresh_disciplinas(self):
        for w in self._disc_lista_frame.winfo_children():
            w.destroy()
        if not self.estudante or not self.estudante.disciplinas:
            ctk.CTkLabel(self._disc_lista_frame, text="Nenhuma disciplina adicionada.",
                         text_color="#888").pack(pady=12)
            return
        for d in self.estudante.disciplinas:
            row = ctk.CTkFrame(self._disc_lista_frame, fg_color=CINZA_HDR, corner_radius=8)
            row.pack(fill="x", padx=8, pady=4)
            cor = VERMELHO if d.nota < 10 else (AMARELO if d.nota < 14 else VERDE)
            ctk.CTkLabel(row, text=f"📗  {d.nome}",
                         font=ctk.CTkFont("Calibri", 13, "bold"), text_color=AZUL).pack(side="left", padx=14, pady=8)
            ctk.CTkLabel(row, text=f"Nota: {d.nota}/20  |  Tarefas: {len(d.tarefas)}",
                         font=ctk.CTkFont("Calibri", 12), text_color=cor).pack(side="right", padx=14)

    # ══════════════════════════════════════════════════════
    # 3 — TAREFAS  (RF03 / RF04 / RF09 / RN02 / RN03)
    # ══════════════════════════════════════════════════════
    def _build_tarefas(self, f):
        self._header(f, "✅  Tarefas", "Cria tarefas e acompanha o seu progresso.")

        # Formulário
        form = ctk.CTkFrame(f, fg_color=BRANCO, corner_radius=12)
        form.pack(padx=32, pady=(0, 10), fill="x")

        labels = ["Nome da tarefa", "Disciplina", "Prazo (DD-MM-AAAA)",
                  "Dificuldade", "Duração (h)", "Categoria", "Energia"]
        self._tar_vars = {}
        defaults = {"Dificuldade": ["alta", "média", "baixa"],
                    "Energia":     ["alta", "média", "baixa"]}

        for i, lbl in enumerate(labels):
            r, c = divmod(i, 2)
            ctk.CTkLabel(form, text=lbl, font=ctk.CTkFont("Calibri", 12, "bold"),
                         text_color=AZUL, anchor="w").grid(row=r*2, column=c, padx=16, pady=(10,2), sticky="w")
            key = lbl.split(" ")[0].lower()
            if lbl in defaults:
                var = ctk.StringVar(value=defaults[lbl][0])
                ctk.CTkOptionMenu(form, values=defaults[lbl], variable=var,
                                  height=34, font=ctk.CTkFont("Calibri", 12)).grid(
                    row=r*2+1, column=c, padx=16, sticky="ew")
            elif lbl == "Disciplina":
                var = ctk.StringVar()
                self._disc_menu_var = var
                self._disc_menu = ctk.CTkOptionMenu(form, values=["—"], variable=var,
                                                     height=34, font=ctk.CTkFont("Calibri", 12))
                self._disc_menu.grid(row=r*2+1, column=c, padx=16, sticky="ew")
            else:
                var = ctk.StringVar()
                ctk.CTkEntry(form, textvariable=var, height=34,
                             font=ctk.CTkFont("Calibri", 12)).grid(
                    row=r*2+1, column=c, padx=16, sticky="ew")
            self._tar_vars[key] = var

        form.columnconfigure(0, weight=1)
        form.columnconfigure(1, weight=1)

        ctk.CTkButton(
            form, text="➕  Adicionar Tarefa",
            font=ctk.CTkFont("Calibri", 13, "bold"),
            fg_color=AZUL, hover_color=AZUL_CLR, height=38, corner_radius=8,
            command=self._adicionar_tarefa
        ).grid(row=8, column=0, columnspan=2, padx=16, pady=12, sticky="ew")

        # Lista de tarefas com progresso
        self._tar_lista = ctk.CTkScrollableFrame(
            f, fg_color=BRANCO, corner_radius=12,
            label_text="Tarefas registadas",
            label_font=ctk.CTkFont("Calibri", 13, "bold"), label_text_color=AZUL)
        self._tar_lista.pack(padx=32, pady=(0, 16), fill="both", expand=True)

    def _adicionar_tarefa(self):
        if not self._verificar_estudante(): return
        if not self.estudante.disciplinas:
            messagebox.showerror("Erro", "Adiciona pelo menos uma disciplina primeiro.")
            return

        nome     = self._tar_vars["nome"].get().strip()
        disc_nome= self._disc_menu_var.get()
        prazo_s  = self._tar_vars["prazo"].get().strip()
        dific    = self._tar_vars["dificuldade"].get()
        dur_s    = self._tar_vars["duração"].get().strip()
        cat      = self._tar_vars["categoria"].get().strip() or "Geral"
        energia  = self._tar_vars["energia"].get()

        if not nome:
            messagebox.showerror("Erro", "O nome da tarefa é obrigatório."); return
        try:
            prazo = datetime.strptime(prazo_s, "%d-%m-%Y").date()
        except ValueError:
            messagebox.showerror("Erro", "Prazo inválido. Usa o formato DD-MM-AAAA (ex: 25-06-2026)."); return
        try:
            dur = float(dur_s)
            if dur <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Erro", "Duração deve ser um número positivo."); return

        disc = next((d for d in self.estudante.disciplinas if d.nome == disc_nome), None)
        if not disc:
            messagebox.showerror("Erro", "Seleciona uma disciplina válida."); return

        t = Tarefa(nome, disc, prazo, dific, dur, cat, energia)
        disc.adicionar_tarefa(t)
        self._tar_vars["nome"].set("")
        self._tar_vars["prazo"].set("")
        self._tar_vars["duração"].set("")
        self._tar_vars["categoria"].set("")
        self._refresh_tarefas()

    def _refresh_tarefas(self):
        # Atualizar menu de disciplinas
        if self.estudante and self.estudante.disciplinas:
            nomes = [d.nome for d in self.estudante.disciplinas]
            self._disc_menu.configure(values=nomes)
            if self._disc_menu_var.get() not in nomes:
                self._disc_menu_var.set(nomes[0])
        else:
            self._disc_menu.configure(values=["—"])
            self._disc_menu_var.set("—")

        for w in self._tar_lista.winfo_children():
            w.destroy()

        if not self.estudante:
            return

        todas = [(d, t) for d in self.estudante.disciplinas for t in d.tarefas]
        if not todas:
            ctk.CTkLabel(self._tar_lista, text="Nenhuma tarefa adicionada.",
                         text_color="#888").pack(pady=12)
            return

        for disc, t in todas:
            card = ctk.CTkFrame(self._tar_lista, fg_color=CINZA_HDR, corner_radius=10)
            card.pack(fill="x", padx=8, pady=5)

            top = ctk.CTkFrame(card, fg_color="transparent")
            top.pack(fill="x", padx=12, pady=(8, 2))

            cor_estado = VERDE if t.estado == "Concluída" else (
                VERMELHO if t.dias_restantes() <= 2 else AZUL)
            ctk.CTkLabel(top, text=f"📌  {t.nome}",
                         font=ctk.CTkFont("Calibri", 13, "bold"),
                         text_color=cor_estado).pack(side="left")
            ctk.CTkLabel(top, text=f"{disc.nome}  |  {t.prazo}  |  {t.dificuldade}  |  {t.duracao}h",
                         font=ctk.CTkFont("Calibri", 11), text_color="#555").pack(side="right")

            # Barra de progresso (RF12)
            prog_row = ctk.CTkFrame(card, fg_color="transparent")
            prog_row.pack(fill="x", padx=12, pady=(2, 4))

            prog_bar = ctk.CTkProgressBar(prog_row, height=10, corner_radius=5,
                                          progress_color=VERDE if t.progresso == 100 else AZUL_CLR)
            prog_bar.set(t.progresso / 100)
            prog_bar.pack(side="left", fill="x", expand=True, pady=4)

            ctk.CTkLabel(prog_row, text=f"  {t.progresso}%",
                         font=ctk.CTkFont("Calibri", 11), text_color="#444").pack(side="left")

            # Slider para atualizar progresso (RF09)
            def _make_update(tarefa, bar, lbl_pct):
                def _update(val):
                    v = int(float(val))
                    tarefa.atualizar_progresso(v)
                    bar.set(v / 100)
                    lbl_pct.configure(text=f"  {v}%")
                    bar.configure(
                        progress_color=VERDE if v == 100 else AZUL_CLR)
                return _update

            slider_row = ctk.CTkFrame(card, fg_color="transparent")
            slider_row.pack(fill="x", padx=12, pady=(0, 8))
            ctk.CTkLabel(slider_row, text="Progresso:",
                         font=ctk.CTkFont("Calibri", 11), text_color="#666").pack(side="left")

            # hack: criar label separado para o slider referenciar
            lbl_s = ctk.CTkLabel(slider_row, text=f"  {t.progresso}%",
                                 font=ctk.CTkFont("Calibri", 11), text_color="#444")

            sl = ctk.CTkSlider(slider_row, from_=0, to=100, number_of_steps=20,
                               button_color=AZUL, progress_color=AZUL_CLR,
                               command=_make_update(t, prog_bar, lbl_s))
            sl.set(t.progresso)
            sl.pack(side="left", fill="x", expand=True, padx=6)
            lbl_s.pack(side="left")

    # ══════════════════════════════════════════════════════
    # 4 — PLANO SEMANAL  (RF07 / RF08 / RF10 / RN04 / RN10)
    # ══════════════════════════════════════════════════════
    def _build_plano(self, f):
        self._header(f, "📅  Plano Semanal",
                     "Geração automática do plano de estudo ordenado por prioridade.")

        ctk.CTkButton(
            f, text="🔄  Gerar / Atualizar Plano",
            font=ctk.CTkFont("Calibri", 13, "bold"),
            fg_color=AZUL, hover_color=AZUL_CLR, height=42, corner_radius=10,
            command=self._gerar_plano
        ).pack(padx=32, pady=(0, 10), fill="x")

        self._plano_scroll = ctk.CTkScrollableFrame(
            f, fg_color=BRANCO, corner_radius=12,
            label_text="Tarefas planeadas esta semana",
            label_font=ctk.CTkFont("Calibri", 13, "bold"), label_text_color=AZUL)
        self._plano_scroll.pack(padx=32, pady=(0, 8), fill="both", expand=True)

        self._backlog_scroll = ctk.CTkScrollableFrame(
            f, fg_color=BRANCO, corner_radius=12, height=110,
            label_text="Backlog (sem disponibilidade suficiente)",
            label_font=ctk.CTkFont("Calibri", 12, "bold"), label_text_color=VERMELHO)
        self._backlog_scroll.pack(padx=32, pady=(0, 16), fill="x")

    def _gerar_plano(self):
        if not self._verificar_estudante(): return
        if self.estudante.total_tarefas() == 0:
            messagebox.showerror("Erro", "Adiciona pelo menos uma tarefa antes de gerar o plano."); return
        self.plano = PlanoEstudo(self.estudante)
        self.plano.gerar_plano()
        self._refresh_plano()

    def _refresh_plano(self):
        for w in self._plano_scroll.winfo_children(): w.destroy()
        for w in self._backlog_scroll.winfo_children(): w.destroy()

        if not self.plano or not self.plano.tarefas_priorizadas:
            ctk.CTkLabel(self._plano_scroll,
                         text="Carrega 'Gerar Plano' para ver o plano semanal.",
                         text_color="#888").pack(pady=16)
            return

        for i, t in enumerate(self.plano.calendario):
            self._tarefa_card_plano(self._plano_scroll, i + 1, t)

        if not self.plano.calendario:
            ctk.CTkLabel(self._plano_scroll, text="Sem tarefas planeadas.", text_color="#888").pack(pady=12)

        for t in self.plano.backlog:
            row = ctk.CTkFrame(self._backlog_scroll, fg_color="#FDF2F2", corner_radius=8)
            row.pack(fill="x", padx=8, pady=3)
            ctk.CTkLabel(row, text=f"📌  {t.nome}  — {t.duracao}h  |  {t.disciplina.nome}",
                         font=ctk.CTkFont("Calibri", 12), text_color=VERMELHO).pack(
                side="left", padx=12, pady=6)

    def _tarefa_card_plano(self, parent, pos, t):
        cor = VERMELHO if t.dias_restantes() <= 2 else AZUL
        card = ctk.CTkFrame(parent, fg_color=CINZA_HDR, corner_radius=10)
        card.pack(fill="x", padx=8, pady=5)

        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=12, pady=(8, 2))

        ctk.CTkLabel(top,
                     text=f"#{pos:02d}  {t.nome}",
                     font=ctk.CTkFont("Calibri", 13, "bold"), text_color=cor).pack(side="left")
        ctk.CTkLabel(top,
                     text=f"Prioridade: {t.prioridade}  |  {t.nivel()}",
                     font=ctk.CTkFont("Calibri", 11), text_color="#555").pack(side="right")

        info = ctk.CTkFrame(card, fg_color="transparent")
        info.pack(fill="x", padx=12, pady=(0, 6))
        ctk.CTkLabel(info,
                     text=(f"📗 {t.disciplina.nome}   📅 {t.prazo}   "
                           f"⏱ {t.duracao}h   🎯 {t.dificuldade}   "
                           f"⚡ {t.energia}   🔴 {t.risco()}"),
                     font=ctk.CTkFont("Calibri", 11), text_color="#444").pack(side="left")

        # Alerta prazo próximo (RF10 / RN09)
        if t.dias_restantes() <= 2:
            ctk.CTkLabel(card,
                         text=f"⚠️  PRAZO EM {t.dias_restantes()} DIA(S) — URGENTE!",
                         font=ctk.CTkFont("Calibri", 11, "bold"),
                         text_color=VERMELHO, fg_color="#FDF2F2", corner_radius=6).pack(
                fill="x", padx=12, pady=(0, 8))

    # ══════════════════════════════════════════════════════
    # 5 — PROGRESSO  (RF12)
    # ══════════════════════════════════════════════════════
    def _build_progresso(self, f):
        self._header(f, "📊  Progresso", "Visão geral do progresso por disciplina e tarefa.")
        self._prog_scroll = ctk.CTkScrollableFrame(
            f, fg_color=BRANCO, corner_radius=12)
        self._prog_scroll.pack(padx=32, pady=(0, 16), fill="both", expand=True)

    def _refresh_progresso(self):
        for w in self._prog_scroll.winfo_children(): w.destroy()

        if not self.estudante or not self.estudante.disciplinas:
            ctk.CTkLabel(self._prog_scroll, text="Sem dados para mostrar.", text_color="#888").pack(pady=16)
            return

        # Progresso global
        pg = self.estudante.progresso_total()
        gcard = ctk.CTkFrame(self._prog_scroll, fg_color=CINZA_HDR, corner_radius=10)
        gcard.pack(fill="x", padx=8, pady=6)
        ctk.CTkLabel(gcard, text="Progresso Global",
                     font=ctk.CTkFont("Calibri", 14, "bold"), text_color=AZUL).pack(anchor="w", padx=14, pady=(10,2))
        pb = ctk.CTkProgressBar(gcard, height=16, corner_radius=8,
                                 progress_color=VERDE if pg >= 80 else AZUL_CLR)
        pb.set(pg / 100)
        pb.pack(fill="x", padx=14, pady=(0, 4))
        ctk.CTkLabel(gcard, text=f"{pg}%", font=ctk.CTkFont("Calibri", 12),
                     text_color="#444").pack(anchor="e", padx=14, pady=(0, 8))

        for disc in self.estudante.disciplinas:
            dp = disc.produtividade()
            card = ctk.CTkFrame(self._prog_scroll, fg_color=CINZA_HDR, corner_radius=10)
            card.pack(fill="x", padx=8, pady=5)

            hdr = ctk.CTkFrame(card, fg_color="transparent")
            hdr.pack(fill="x", padx=12, pady=(8, 2))
            ctk.CTkLabel(hdr, text=f"📗  {disc.nome}",
                         font=ctk.CTkFont("Calibri", 13, "bold"), text_color=AZUL).pack(side="left")
            cor_nota = VERMELHO if disc.nota < 10 else (AMARELO if disc.nota < 14 else VERDE)
            ctk.CTkLabel(hdr, text=f"Nota: {disc.nota}/20   Produtividade: {dp}%",
                         font=ctk.CTkFont("Calibri", 11), text_color=cor_nota).pack(side="right")

            brd = ctk.CTkProgressBar(card, height=10, corner_radius=5,
                                      progress_color=VERDE if dp >= 80 else AZUL_CLR)
            brd.set(dp / 100)
            brd.pack(fill="x", padx=12, pady=(0, 8))

            for t in disc.tarefas:
                t_row = ctk.CTkFrame(card, fg_color="#EAEFF6", corner_radius=6)
                t_row.pack(fill="x", padx=12, pady=2)
                ctk.CTkLabel(t_row, text=f"  {t.nome}",
                             font=ctk.CTkFont("Calibri", 11), text_color="#333").pack(side="left", padx=8, pady=4)
                cor_e = VERDE if t.estado == "Concluída" else VERMELHO if t.dias_restantes() <= 2 else "#555"
                ctk.CTkLabel(t_row, text=f"{t.estado}  {t.progresso}%",
                             font=ctk.CTkFont("Calibri", 11), text_color=cor_e).pack(side="right", padx=8)

    # ══════════════════════════════════════════════════════
    # 6 — RECOMENDAÇÕES  (RF11)
    # ══════════════════════════════════════════════════════
    def _build_recomendacoes(self, f):
        self._header(f, "💡  Recomendações",
                     "Sugestões personalizadas baseadas no teu perfil e no plano atual.")
        self._rec_scroll = ctk.CTkScrollableFrame(
            f, fg_color=BRANCO, corner_radius=12)
        self._rec_scroll.pack(padx=32, pady=(0, 16), fill="both", expand=True)

    def _refresh_recomendacoes(self):
        for w in self._rec_scroll.winfo_children(): w.destroy()

        if not self.plano or not self.plano.tarefas_priorizadas:
            ctk.CTkLabel(self._rec_scroll,
                         text="Gera o plano semanal primeiro para ver recomendações.",
                         text_color="#888").pack(pady=16)
            return

        recs = self.plano.gerar_recomendacoes()
        for rec in recs:
            card = ctk.CTkFrame(self._rec_scroll, fg_color=CINZA_HDR, corner_radius=10)
            card.pack(fill="x", padx=8, pady=5)
            cor = (VERMELHO if rec.startswith("⚠️") or rec.startswith("🔴")
                   else VERDE if rec.startswith("✅") or rec.startswith("🟢")
                   else AZUL)
            ctk.CTkLabel(card, text=rec, font=ctk.CTkFont("Calibri", 13),
                         text_color=cor, wraplength=650, justify="left", anchor="w").pack(
                padx=16, pady=12, fill="x")

        # Ranking de disciplinas (bonus visual)
        sep = ctk.CTkFrame(self._rec_scroll, fg_color=BRANCO, corner_radius=12)
        sep.pack(fill="x", padx=8, pady=(10, 4))
        ctk.CTkLabel(sep, text="🏆  Ranking de Disciplinas por Nota",
                     font=ctk.CTkFont("Calibri", 13, "bold"), text_color=AZUL).pack(
            anchor="w", padx=14, pady=(10, 4))
        ranking = sorted(self.estudante.disciplinas, key=lambda d: d.nota, reverse=True)
        for i, d in enumerate(ranking):
            r_row = ctk.CTkFrame(sep, fg_color=CINZA_HDR, corner_radius=6)
            r_row.pack(fill="x", padx=12, pady=3)
            medal = ["🥇", "🥈", "🥉"][i] if i < 3 else f"{i+1}."
            cor = VERMELHO if d.nota < 10 else (AMARELO if d.nota < 14 else VERDE)
            ctk.CTkLabel(r_row,
                         text=f"  {medal}  {d.nome}",
                         font=ctk.CTkFont("Calibri", 12, "bold"), text_color=AZUL).pack(side="left", padx=10, pady=6)
            ctk.CTkLabel(r_row,
                         text=f"Nota: {d.nota}/20   Produtividade: {d.produtividade()}%",
                         font=ctk.CTkFont("Calibri", 11), text_color=cor).pack(side="right", padx=10)
        sep.pack(fill="x", padx=8, pady=(0, 16))

    # ══════════════════════════════════════════════════════
    # EXPORTAR JSON
    # ══════════════════════════════════════════════════════
    def _exportar_json(self):
        if not self._verificar_estudante(): return
        if not self.plano:
            messagebox.showinfo("Info", "Gera o plano primeiro."); return

        os.makedirs("data", exist_ok=True)
        dados = {
            "estudante":    self.estudante.nome,
            "objetivo":     self.estudante.objetivo,
            "energia_diaria": self.estudante.energia_diaria,
            "progresso":    self.estudante.progresso_total(),
            "timestamp":    datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "tarefas": []
        }
        for d in self.estudante.disciplinas:
            for t in d.tarefas:
                dados["tarefas"].append({
                    "nome":          t.nome,
                    "disciplina":    d.nome,
                    "categoria":     t.categoria,
                    "prioridade":    t.prioridade,
                    "nivel":         t.nivel(),
                    "risco":         t.risco(),
                    "estado":        t.estado,
                    "progresso":     t.progresso,
                    "dias_restantes":t.dias_restantes()
                })
        with open("data/student_report.json", "w", encoding="utf-8") as fh:
            json.dump(dados, fh, indent=4, ensure_ascii=False)
        messagebox.showinfo("Exportação", "✅  Relatório guardado em data/student_report.json")


        

    # ══════════════════════════════════════════════════════
    # UTILIDADES
    # ══════════════════════════════════════════════════════
    def _header(self, parent, title, subtitle=""):
        hdr = ctk.CTkFrame(parent, fg_color=AZUL, corner_radius=0, height=68)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text=title,
                     font=ctk.CTkFont("Calibri", 18, "bold"),
                     text_color=BRANCO).pack(side="left", padx=24, pady=4)
        if subtitle:
            ctk.CTkLabel(hdr, text=subtitle,
                         font=ctk.CTkFont("Calibri", 11),
                         text_color="#A8C8E8").pack(side="left", padx=4)

    def _verificar_estudante(self):
        if not self.estudante:
            messagebox.showwarning("Atenção", "Regista o estudante primeiro (menu 'Estudante').")
            self._show_frame("registo")
            return False
        return True


# ══════════════════════════════════════════════════════════
if __name__ == "__main__":
    app = StudentAIPlanner()
    app.mainloop()

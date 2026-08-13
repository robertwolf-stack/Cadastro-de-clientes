import tkinter as tk
from tkinter import ttk, messagebox, colorchooser
import sqlite3
import re
import os


# ============================================================
# CONFIGURAÇÕES
# ============================================================

APP_NAME = "Client.net"
DATABASE_NAME = "client_net.db"


# ============================================================
# BANCO DE DADOS
# ============================================================

class Database:

    def __init__(self):
        self.connection = sqlite3.connect(DATABASE_NAME)
        self.connection.execute("PRAGMA journal_mode=WAL")
        self.connection.execute("PRAGMA synchronous=NORMAL")
        self.create_table()

    def create_table(self):
        cursor = self.connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                cpf TEXT NOT NULL UNIQUE,
                rg TEXT NOT NULL,
                telefone TEXT NOT NULL
            )
        """)

        self.connection.commit()

    def adicionar_cliente(self, nome, cpf, rg, telefone):

        cursor = self.connection.cursor()

        cursor.execute("""
            INSERT INTO clientes (nome, cpf, rg, telefone)
            VALUES (?, ?, ?, ?)
        """, (nome, cpf, rg, telefone))

        self.connection.commit()

    def atualizar_cliente(self, cliente_id, nome, cpf, rg, telefone):

        cursor = self.connection.cursor()

        cursor.execute("""
            UPDATE clientes
            SET nome = ?, cpf = ?, rg = ?, telefone = ?
            WHERE id = ?
        """, (nome, cpf, rg, telefone, cliente_id))

        self.connection.commit()

    def excluir_cliente(self, cliente_id):

        cursor = self.connection.cursor()

        cursor.execute("""
            DELETE FROM clientes
            WHERE id = ?
        """, (cliente_id,))

        self.connection.commit()

    def buscar_clientes(self, pesquisa="", ordem="ASC"):

        cursor = self.connection.cursor()

        ordem = "DESC" if ordem == "DESC" else "ASC"

        pesquisa = pesquisa.strip()

        if pesquisa:

            cursor.execute(f"""
                SELECT id, nome, cpf, rg, telefone
                FROM clientes
                WHERE nome LIKE ?
                   OR cpf LIKE ?
                   OR rg LIKE ?
                   OR telefone LIKE ?
                ORDER BY nome {ordem}
            """, (
                f"%{pesquisa}%",
                f"%{pesquisa}%",
                f"%{pesquisa}%",
                f"%{pesquisa}%"
            ))

        else:

            cursor.execute(f"""
                SELECT id, nome, cpf, rg, telefone
                FROM clientes
                ORDER BY nome {ordem}
            """)

        return cursor.fetchall()

    def fechar(self):
        self.connection.close()


# ============================================================
# APLICAÇÃO PRINCIPAL
# ============================================================

class ClientNetApp:

    def __init__(self, root):

        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("1100x680")
        self.root.minsize(850, 550)

        self.db = Database()

        self.cliente_selecionado = None
        self.ordem_atual = "ASC"

        # Cores padrão
        self.cor_fundo = "#F2F2F2"
        self.cor_planilha = "#FFFFFF"
        self.cor_cabecalho = "#D9D9D9"
        self.cor_texto = "#222222"

        self.criar_estilo()
        self.criar_interface()
        self.criar_atalhos()

        self.carregar_clientes()

        self.root.protocol("WM_DELETE_WINDOW", self.fechar_aplicacao)

    # ========================================================
    # ESTILO
    # ========================================================

    def criar_estilo(self):

        style = ttk.Style()

        try:
            style.theme_use("clam")
        except:
            pass

        style.configure(
            "Treeview",
            background=self.cor_planilha,
            foreground=self.cor_texto,
            rowheight=32,
            fieldbackground=self.cor_planilha,
            font=("Segoe UI", 10)
        )

        style.configure(
            "Treeview.Heading",
            background=self.cor_cabecalho,
            foreground="#111111",
            font=("Segoe UI", 10, "bold"),
            padding=8
        )

        style.map(
            "Treeview",
            background=[
                ("selected", "#BDBDBD")
            ],
            foreground=[
                ("selected", "#000000")
            ]
        )

        style.configure(
            "TButton",
            font=("Segoe UI", 10),
            padding=7
        )

        style.configure(
            "TLabel",
            font=("Segoe UI", 10)
        )

    # ========================================================
    # INTERFACE
    # ========================================================

    def criar_interface(self):

        # ----------------------------------------------------
        # CABEÇALHO
        # ----------------------------------------------------

        self.header = tk.Frame(
            self.root,
            bg="#4A4A4A",
            height=70
        )

        self.header.pack(
            side="top",
            fill="x"
        )

        titulo = tk.Label(
            self.header,
            text="Client.net",
            font=("Segoe UI", 23, "bold"),
            fg="white",
            bg="#4A4A4A"
        )

        titulo.pack(
            side="left",
            padx=25,
            pady=15
        )

        subtitulo = tk.Label(
            self.header,
            text="Gerenciamento de Clientes",
            font=("Segoe UI", 10),
            fg="#DADADA",
            bg="#4A4A4A"
        )

        subtitulo.pack(
            side="left",
            padx=0,
            pady=22
        )

        # ----------------------------------------------------
        # ÁREA PRINCIPAL
        # ----------------------------------------------------

        self.main = tk.Frame(
            self.root,
            bg=self.cor_fundo
        )

        self.main.pack(
            fill="both",
            expand=True
        )

        # ----------------------------------------------------
        # ÁREA DE CADASTRO
        # ----------------------------------------------------

        cadastro_frame = tk.LabelFrame(
            self.main,
            text=" Cadastro de Cliente ",
            font=("Segoe UI", 10, "bold"),
            bg=self.cor_fundo,
            fg="#333333",
            padx=15,
            pady=12
        )

        cadastro_frame.pack(
            fill="x",
            padx=15,
            pady=(15, 8)
        )

        # Nome
        tk.Label(
            cadastro_frame,
            text="Nome completo:",
            bg=self.cor_fundo
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=5,
            pady=5
        )

        self.nome_entry = ttk.Entry(
            cadastro_frame,
            width=35
        )

        self.nome_entry.grid(
            row=1,
            column=0,
            padx=5,
            pady=(0, 5)
        )

        # CPF
        tk.Label(
            cadastro_frame,
            text="CPF:",
            bg=self.cor_fundo
        ).grid(
            row=0,
            column=1,
            sticky="w",
            padx=5
        )

        self.cpf_entry = ttk.Entry(
            cadastro_frame,
            width=20
        )

        self.cpf_entry.grid(
            row=1,
            column=1,
            padx=5
        )

        # RG
        tk.Label(
            cadastro_frame,
            text="RG:",
            bg=self.cor_fundo
        ).grid(
            row=0,
            column=2,
            sticky="w",
            padx=5
        )

        self.rg_entry = ttk.Entry(
            cadastro_frame,
            width=20
        )

        self.rg_entry.grid(
            row=1,
            column=2,
            padx=5
        )

        # Telefone
        tk.Label(
            cadastro_frame,
            text="Telefone:",
            bg=self.cor_fundo
        ).grid(
            row=0,
            column=3,
            sticky="w",
            padx=5
        )

        self.telefone_entry = ttk.Entry(
            cadastro_frame,
            width=20
        )

        self.telefone_entry.grid(
            row=1,
            column=3,
            padx=5
        )

        # Botão adicionar
        self.btn_adicionar = ttk.Button(
            cadastro_frame,
            text="＋ Adicionar",
            command=self.adicionar_cliente
        )

        self.btn_adicionar.grid(
            row=1,
            column=4,
            padx=10
        )

        # ----------------------------------------------------
        # BARRA DE FERRAMENTAS
        # ----------------------------------------------------

        ferramentas = tk.Frame(
            self.main,
            bg=self.cor_fundo
        )

        ferramentas.pack(
            fill="x",
            padx=15,
            pady=5
        )

        # Busca
        tk.Label(
            ferramentas,
            text="🔎 Buscar:",
            font=("Segoe UI", 10, "bold"),
            bg=self.cor_fundo
        ).pack(
            side="left",
            padx=(0, 5)
        )

        self.busca_entry = ttk.Entry(
            ferramentas,
            width=35
        )

        self.busca_entry.pack(
            side="left",
            padx=5
        )

        self.busca_entry.bind(
            "<KeyRelease>",
            lambda event: self.carregar_clientes()
        )

        # Botão limpar busca
        ttk.Button(
            ferramentas,
            text="Limpar",
            command=self.limpar_busca
        ).pack(
            side="left",
            padx=5
        )

        # Ordenação
        ttk.Button(
            ferramentas,
            text="A → Z",
            command=self.ordenar_az
        ).pack(
            side="left",
            padx=(15, 3)
        )

        ttk.Button(
            ferramentas,
            text="Z → A",
            command=self.ordenar_za
        ).pack(
            side="left",
            padx=3
        )

        # Cor
        ttk.Button(
            ferramentas,
            text="🎨 Cor da planilha",
            command=self.escolher_cor
        ).pack(
            side="right",
            padx=3
        )

        # Editar
        ttk.Button(
            ferramentas,
            text="✎ Editar",
            command=self.editar_cliente
        ).pack(
            side="right",
            padx=3
        )

        # Excluir
        ttk.Button(
            ferramentas,
            text="🗑 Excluir",
            command=self.excluir_cliente
        ).pack(
            side="right",
            padx=3
        )

        # ----------------------------------------------------
        # TABELA
        # ----------------------------------------------------

        tabela_frame = tk.Frame(
            self.main,
            bg=self.cor_fundo
        )

        tabela_frame.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=10
        )

        colunas = (
            "id",
            "nome",
            "cpf",
            "rg",
            "telefone"
        )

        self.tabela = ttk.Treeview(
            tabela_frame,
            columns=colunas,
            show="headings",
            selectmode="browse"
        )

        self.tabela.heading(
            "id",
            text="ID"
        )

        self.tabela.heading(
            "nome",
            text="Nome completo"
        )

        self.tabela.heading(
            "cpf",
            text="CPF"
        )

        self.tabela.heading(
            "rg",
            text="RG"
        )

        self.tabela.heading(
            "telefone",
            text="Telefone"
        )

        self.tabela.column(
            "id",
            width=60,
            anchor="center"
        )

        self.tabela.column(
            "nome",
            width=350,
            anchor="w"
        )

        self.tabela.column(
            "cpf",
            width=150,
            anchor="center"
        )

        self.tabela.column(
            "rg",
            width=150,
            anchor="center"
        )

        self.tabela.column(
            "telefone",
            width=170,
            anchor="center"
        )

        # Scroll vertical
        scroll_vertical = ttk.Scrollbar(
            tabela_frame,
            orient="vertical",
            command=self.tabela.yview
        )

        # Scroll horizontal
        scroll_horizontal = ttk.Scrollbar(
            tabela_frame,
            orient="horizontal",
            command=self.tabela.xview
        )

        self.tabela.configure(
            yscrollcommand=scroll_vertical.set,
            xscrollcommand=scroll_horizontal.set
        )

        self.tabela.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        scroll_vertical.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        scroll_horizontal.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        tabela_frame.grid_rowconfigure(
            0,
            weight=1
        )

        tabela_frame.grid_columnconfigure(
            0,
            weight=1
        )

        self.tabela.bind(
            "<Double-1>",
            lambda event: self.editar_cliente()
        )

        self.tabela.bind(
            "<<TreeviewSelect>>",
            self.selecionar_cliente
        )

        # ----------------------------------------------------
        # RODAPÉ
        # ----------------------------------------------------

        self.footer = tk.Label(
            self.main,
            text="Clientes cadastrados: 0",
            font=("Segoe UI", 9),
            bg="#DCDCDC",
            fg="#444444",
            anchor="w",
            padx=15
        )

        self.footer.pack(
            fill="x",
            side="bottom"
        )

    # ========================================================
    # ATALHOS
    # ========================================================

    def criar_atalhos(self):

        self.root.bind(
            "<Control-f>",
            self.atalho_busca
        )

        self.root.bind(
            "<Control-F>",
            self.atalho_busca
        )

        self.root.bind(
            "<Control-n>",
            lambda event: self.limpar_formulario()
        )

        self.root.bind(
            "<Delete>",
            lambda event: self.excluir_cliente()
        )

    def atalho_busca(self, event=None):

        self.busca_entry.focus_set()

        self.busca_entry.selection_range(
            0,
            tk.END
        )

        return "break"

    # ========================================================
    # VALIDAÇÕES
    # ========================================================

    def validar_nome(self, nome):

        nome = nome.strip()

        if not nome:
            return False

        # Aceita letras, espaços e acentos
        padrao = r"^[A-Za-zÀ-ÖØ-öø-ÿ\s]+$"

        return bool(re.fullmatch(padrao, nome))

    def validar_cpf(self, cpf):

        numeros = re.sub(
            r"\D",
            "",
            cpf
        )

        if len(numeros) != 11:
            return False

        if numeros == numeros[0] * 11:
            return False

        soma = 0

        for i in range(9):
            soma += int(numeros[i]) * (10 - i)

        resto = (soma * 10) % 11

        if resto == 10:
            resto = 0

        if resto != int(numeros[9]):
            return False

        soma = 0

        for i in range(10):
            soma += int(numeros[i]) * (11 - i)

        resto = (soma * 10) % 11

        if resto == 10:
            resto = 0

        if resto != int(numeros[10]):
            return False

        return True

    def validar_rg(self, rg):

        numeros = re.sub(
            r"\D",
            "",
            rg
        )

        return 5 <= len(numeros) <= 14

    def validar_telefone(self, telefone):

        numeros = re.sub(
            r"\D",
            "",
            telefone
        )

        return 10 <= len(numeros) <= 11

    # ========================================================
    # FORMATAÇÕES
    # ========================================================

    def formatar_cpf(self, cpf):

        numeros = re.sub(
            r"\D",
            "",
            cpf
        )

        if len(numeros) > 11:
            numeros = numeros[:11]

        if len(numeros) <= 3:
            return numeros

        if len(numeros) <= 6:
            return f"{numeros[:3]}.{numeros[3:]}"

        if len(numeros) <= 9:
            return f"{numeros[:3]}.{numeros[3:6]}.{numeros[6:]}"

        return (
            f"{numeros[:3]}."
            f"{numeros[3:6]}."
            f"{numeros[6:9]}-"
            f"{numeros[9:]}"
        )

    def formatar_telefone(self, telefone):

        numeros = re.sub(
            r"\D",
            "",
            telefone
        )

        if len(numeros) > 11:
            numeros = numeros[:11]

        if len(numeros) <= 2:
            return numeros

        if len(numeros) <= 7:
            return f"({numeros[:2]}) {numeros[2:]}"

        if len(numeros) == 11:
            return (
                f"({numeros[:2]}) "
                f"{numeros[2:7]}-"
                f"{numeros[7:]}"
            )

        return (
            f"({numeros[:2]}) "
            f"{numeros[2:6]}-"
            f"{numeros[6:]}"
        )

    # ========================================================
    # CADASTRO
    # ========================================================

    def adicionar_cliente(self):

        nome = self.nome_entry.get().strip()
        cpf = self.cpf_entry.get().strip()
        rg = self.rg_entry.get().strip()
        telefone = self.telefone_entry.get().strip()

        if not self.validar_nome(nome):

            messagebox.showwarning(
                "Nome inválido",
                "Digite um nome válido usando apenas letras e espaços."
            )

            self.nome_entry.focus_set()

            return

        if not self.validar_cpf(cpf):

            messagebox.showwarning(
                "CPF inválido",
                "Digite um CPF válido com 11 números."
            )

            self.cpf_entry.focus_set()

            return

        if not self.validar_rg(rg):

            messagebox.showwarning(
                "RG inválido",
                "Digite um RG válido."
            )

            self.rg_entry.focus_set()

            return

        if not self.validar_telefone(telefone):

            messagebox.showwarning(
                "Telefone inválido",
                "Digite um telefone válido."
            )

            self.telefone_entry.focus_set()

            return

        cpf = self.formatar_cpf(cpf)
        telefone = self.formatar_telefone(telefone)

        try:

            self.db.adicionar_cliente(
                nome,
                cpf,
                rg,
                telefone
            )

        except sqlite3.IntegrityError:

            messagebox.showerror(
                "CPF duplicado",
                "Já existe um cliente cadastrado com este CPF."
            )

            return

        messagebox.showinfo(
            "Cadastro realizado",
            f"O cliente {nome} foi cadastrado com sucesso."
        )

        self.limpar_formulario()
        self.carregar_clientes()

    # ========================================================
    # SELECIONAR
    # ========================================================

    def selecionar_cliente(self, event=None):

        selecionado = self.tabela.selection()

        if not selecionado:
            self.cliente_selecionado = None
            return

        item = self.tabela.item(
            selecionado[0]
        )

        valores = item["values"]

        if valores:
            self.cliente_selecionado = valores[0]

    # ========================================================
    # EDITAR
    # ========================================================

    def editar_cliente(self):

        selecionado = self.tabela.selection()

        if not selecionado:

            messagebox.showwarning(
                "Nenhum cliente",
                "Selecione um cliente para editar."
            )

            return

        item = self.tabela.item(
            selecionado[0]
        )

        valores = item["values"]

        cliente_id = valores[0]

        janela = tk.Toplevel(self.root)

        janela.title("Editar cliente")
        janela.geometry("450x350")
        janela.resizable(False, False)

        janela.configure(
            bg="#F2F2F2"
        )

        janela.transient(
            self.root
        )

        janela.grab_set()

        frame = tk.Frame(
            janela,
            bg="#F2F2F2",
            padx=25,
            pady=20
        )

        frame.pack(
            fill="both",
            expand=True
        )

        # Nome
        tk.Label(
            frame,
            text="Nome completo:",
            bg="#F2F2F2"
        ).pack(
            anchor="w"
        )

        nome = ttk.Entry(
            frame,
            width=45
        )

        nome.pack(
            fill="x",
            pady=(3, 12)
        )

        nome.insert(
            0,
            valores[1]
        )

        # CPF
        tk.Label(
            frame,
            text="CPF:",
            bg="#F2F2F2"
        ).pack(
            anchor="w"
        )

        cpf = ttk.Entry(
            frame,
            width=45
        )

        cpf.pack(
            fill="x",
            pady=(3, 12)
        )

        cpf.insert(
            0,
            valores[2]
        )

        # RG
        tk.Label(
            frame,
            text="RG:",
            bg="#F2F2F2"
        ).pack(
            anchor="w"
        )

        rg = ttk.Entry(
            frame,
            width=45
        )

        rg.pack(
            fill="x",
            pady=(3, 12)
        )

        rg.insert(
            0,
            valores[3]
        )

        # Telefone
        tk.Label(
            frame,
            text="Telefone:",
            bg="#F2F2F2"
        ).pack(
            anchor="w"
        )

        telefone = ttk.Entry(
            frame,
            width=45
        )

        telefone.pack(
            fill="x",
            pady=(3, 15)
        )

        telefone.insert(
            0,
            valores[4]
        )

        def salvar():

            novo_nome = nome.get().strip()
            novo_cpf = cpf.get().strip()
            novo_rg = rg.get().strip()
            novo_telefone = telefone.get().strip()

            if not self.validar_nome(novo_nome):

                messagebox.showwarning(
                    "Nome inválido",
                    "Digite um nome válido.",
                    parent=janela
                )

                return

            if not self.validar_cpf(novo_cpf):

                messagebox.showwarning(
                    "CPF inválido",
                    "Digite um CPF válido.",
                    parent=janela
                )

                return

            if not self.validar_rg(novo_rg):

                messagebox.showwarning(
                    "RG inválido",
                    "Digite um RG válido.",
                    parent=janela
                )

                return

            if not self.validar_telefone(novo_telefone):

                messagebox.showwarning(
                    "Telefone inválido",
                    "Digite um telefone válido.",
                    parent=janela
                )

                return

            novo_cpf = self.formatar_cpf(
                novo_cpf
            )

            novo_telefone = self.formatar_telefone(
                novo_telefone
            )

            try:

                self.db.atualizar_cliente(
                    cliente_id,
                    novo_nome,
                    novo_cpf,
                    novo_rg,
                    novo_telefone
                )

            except sqlite3.IntegrityError:

                messagebox.showerror(
                    "CPF duplicado",
                    "Outro cliente já utiliza este CPF.",
                    parent=janela
                )

                return

            janela.destroy()

            self.carregar_clientes()

            messagebox.showinfo(
                "Sucesso",
                "Cliente atualizado com sucesso."
            )

        ttk.Button(
            frame,
            text="Salvar alterações",
            command=salvar
        ).pack(
            pady=5
        )

        nome.focus_set()

    # ========================================================
    # EXCLUIR
    # ========================================================

    def excluir_cliente(self):

        selecionado = self.tabela.selection()

        if not selecionado:

            messagebox.showwarning(
                "Nenhum cliente",
                "Selecione um cliente para excluir."
            )

            return

        item = self.tabela.item(
            selecionado[0]
        )

        valores = item["values"]

        cliente_id = valores[0]
        nome = valores[1]

        confirmar = messagebox.askyesno(
            "Confirmar exclusão",
            f"Tem certeza que deseja excluir:\n\n{nome}?"
        )

        if not confirmar:
            return

        self.db.excluir_cliente(
            cliente_id
        )

        self.carregar_clientes()

        messagebox.showinfo(
            "Cliente excluído",
            "O cliente foi removido do banco de dados."
        )

    # ========================================================
    # CARREGAR TABELA
    # ========================================================

    def carregar_clientes(self):

        for item in self.tabela.get_children():

            self.tabela.delete(item)

        pesquisa = self.busca_entry.get()

        clientes = self.db.buscar_clientes(
            pesquisa,
            self.ordem_atual
        )

        for cliente in clientes:

            self.tabela.insert(
                "",
                "end",
                values=cliente
            )

        total = len(
            self.db.buscar_clientes()
        )

        encontrados = len(clientes)

        if pesquisa:

            self.footer.config(
                text=(
                    f"Total de clientes: {total}  |  "
                    f"Encontrados: {encontrados}"
                )
            )

        else:

            self.footer.config(
                text=f"Clientes cadastrados: {total}"
            )

    # ========================================================
    # ORDENAÇÃO
    # ========================================================

    def ordenar_az(self):

        self.ordem_atual = "ASC"

        self.carregar_clientes()

    def ordenar_za(self):

        self.ordem_atual = "DESC"

        self.carregar_clientes()

    # ========================================================
    # LIMPAR BUSCA
    # ========================================================

    def limpar_busca(self):

        self.busca_entry.delete(
            0,
            tk.END
        )

        self.carregar_clientes()

        self.busca_entry.focus_set()

    # ========================================================
    # LIMPAR FORMULÁRIO
    # ========================================================

    def limpar_formulario(self):

        self.nome_entry.delete(
            0,
            tk.END
        )

        self.cpf_entry.delete(
            0,
            tk.END
        )

        self.rg_entry.delete(
            0,
            tk.END
        )

        self.telefone_entry.delete(
            0,
            tk.END
        )

        self.nome_entry.focus_set()

    # ========================================================
    # ESCOLHER COR DA PLANILHA
    # ========================================================

    def escolher_cor(self):

        cor = colorchooser.askcolor(
            title="Escolha a cor da planilha"
        )

        if not cor or not cor[1]:
            return

        self.cor_planilha = cor[1]

        style = ttk.Style()

        style.configure(
            "Treeview",
            background=self.cor_planilha,
            fieldbackground=self.cor_planilha,
            foreground=self.cor_texto
        )

        # Atualiza o mapa de seleção
        style.map(
            "Treeview",
            background=[
                ("selected", "#BDBDBD")
            ],
            foreground=[
                ("selected", "#000000")
            ]
        )

        self.tabela.update_idletasks()

    # ========================================================
    # FECHAR
    # ========================================================

    def fechar_aplicacao(self):

        self.db.fechar()

        self.root.destroy()


# ============================================================
# INICIALIZAÇÃO
# ============================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = ClientNetApp(root)

    root.mainloop()
"""Protótipo acadêmico para validação simples de arquivos CSV."""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "motor_dados.db"


def conectar_banco():
    """Abre o banco local e cria as tabelas básicas, se necessário."""
    conexao = sqlite3.connect(DB_PATH)
    conexao.execute(
        """CREATE TABLE IF NOT EXISTS importacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            arquivo TEXT NOT NULL,
            data_importacao TEXT NOT NULL,
            total_linhas INTEGER NOT NULL,
            total_problemas INTEGER NOT NULL
        )"""
    )
    conexao.execute(
        """CREATE TABLE IF NOT EXISTS registros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            importacao_id INTEGER NOT NULL,
            numero_linha INTEGER NOT NULL,
            dados TEXT NOT NULL,
            FOREIGN KEY(importacao_id) REFERENCES importacoes(id)
        )"""
    )
    conexao.execute(
        """CREATE TABLE IF NOT EXISTS problemas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            importacao_id INTEGER NOT NULL,
            numero_linha INTEGER NOT NULL,
            coluna TEXT,
            tipo TEXT NOT NULL,
            descricao TEXT NOT NULL,
            FOREIGN KEY(importacao_id) REFERENCES importacoes(id)
        )"""
    )
    conexao.commit()
    return conexao


def validar_dataframe(df):
    """Retorna uma lista simples de inconsistências encontradas no arquivo."""
    problemas = []

    for indice, linha in df.iterrows():
        numero_linha = int(indice) + 2  # considera a primeira linha como cabeçalho

        if all(str(valor).strip() == "" for valor in linha.tolist()):
            problemas.append({
                "linha": numero_linha,
                "coluna": "-",
                "tipo": "Linha vazia",
                "descricao": "A linha não possui nenhum valor preenchido.",
            })
            continue

        for coluna, valor in linha.items():
            if str(valor).strip() == "":
                problemas.append({
                    "linha": numero_linha,
                    "coluna": str(coluna),
                    "tipo": "Campo vazio",
                    "descricao": f"O campo '{coluna}' não foi preenchido.",
                })

    duplicados = df.duplicated(keep=False)
    for indice in df[duplicados].index:
        problemas.append({
            "linha": int(indice) + 2,
            "coluna": "-",
            "tipo": "Registro duplicado",
            "descricao": "Este registro aparece mais de uma vez no arquivo.",
        })

    return problemas


def salvar_importacao(nome_arquivo, df, problemas):
    conexao = conectar_banco()
    cursor = conexao.cursor()
    cursor.execute(
        "INSERT INTO importacoes (arquivo, data_importacao, total_linhas, total_problemas) VALUES (?, ?, ?, ?)",
        (nome_arquivo, datetime.now().isoformat(timespec="seconds"), len(df), len(problemas)),
    )
    importacao_id = cursor.lastrowid

    for indice, (_, linha) in enumerate(df.iterrows(), start=2):
        cursor.execute(
            "INSERT INTO registros (importacao_id, numero_linha, dados) VALUES (?, ?, ?)",
            (importacao_id, indice, json.dumps(linha.to_dict(), ensure_ascii=False)),
        )

    for problema in problemas:
        cursor.execute(
            "INSERT INTO problemas (importacao_id, numero_linha, coluna, tipo, descricao) VALUES (?, ?, ?, ?, ?)",
            (
                importacao_id,
                problema["linha"],
                problema["coluna"],
                problema["tipo"],
                problema["descricao"],
            ),
        )

    conexao.commit()
    conexao.close()


def carregar_arquivo(caminho):
    """Lê um CSV e devolve o DataFrame e os problemas encontrados."""
    df = pd.read_csv(caminho, dtype=str, keep_default_na=False, sep=None, engine="python")
    problemas = validar_dataframe(df)
    salvar_importacao(Path(caminho).name, df, problemas)
    return df, problemas


class JanelaPrincipal:
    def __init__(self, janela):
        self.janela = janela
        self.janela.title("Motor Inteligente de Processamento de Informações - Beta")
        self.janela.geometry("900x560")
        self.problemas_atual = []

        topo = ttk.Frame(janela, padding=12)
        topo.pack(fill="x")
        ttk.Label(
            topo,
            text="Motor Inteligente de Processamento de Informações",
            font=("Arial", 15, "bold"),
        ).pack(anchor="w")
        ttk.Label(topo, text="Protótipo beta para importar e verificar arquivos CSV.").pack(anchor="w", pady=(4, 10))

        botoes = ttk.Frame(janela, padding=(12, 0))
        botoes.pack(fill="x")
        ttk.Button(botoes, text="Importar arquivo CSV", command=self.importar).pack(side="left")
        ttk.Button(botoes, text="Exportar problemas", command=self.exportar).pack(side="left", padx=8)

        self.resumo = ttk.Label(janela, text="Nenhum arquivo importado.", padding=12)
        self.resumo.pack(anchor="w")

        colunas = ("linha", "coluna", "tipo", "descricao")
        self.tabela = ttk.Treeview(janela, columns=colunas, show="headings", height=17)
        for coluna, titulo, largura in [
            ("linha", "Linha", 70),
            ("coluna", "Coluna", 150),
            ("tipo", "Tipo de problema", 170),
            ("descricao", "Descrição", 480),
        ]:
            self.tabela.heading(coluna, text=titulo)
            self.tabela.column(coluna, width=largura, anchor="w")
        self.tabela.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    def importar(self):
        caminho = filedialog.askopenfilename(
            title="Selecione um arquivo CSV",
            filetypes=[("Arquivos CSV", "*.csv"), ("Todos os arquivos", "*.*")],
        )
        if not caminho:
            return

        try:
            df, problemas = carregar_arquivo(caminho)
            self.problemas_atual = problemas
            for item in self.tabela.get_children():
                self.tabela.delete(item)
            for problema in problemas:
                self.tabela.insert(
                    "",
                    "end",
                    values=(problema["linha"], problema["coluna"], problema["tipo"], problema["descricao"]),
                )
            self.resumo.config(
                text=f"Arquivo: {Path(caminho).name} | Registros: {len(df)} | Problemas encontrados: {len(problemas)}"
            )
            messagebox.showinfo("Importação concluída", "O arquivo foi analisado e salvo no banco local.")
        except Exception as erro:
            messagebox.showerror("Erro ao importar", f"Não foi possível processar o arquivo.\n\nDetalhes: {erro}")

    def exportar(self):
        if not self.problemas_atual:
            messagebox.showinfo("Exportação", "Não há problemas para exportar.")
            return
        caminho = filedialog.asksaveasfilename(
            title="Salvar relatório",
            defaultextension=".csv",
            filetypes=[("Arquivo CSV", "*.csv")],
            initialfile="relatorio_problemas.csv",
        )
        if not caminho:
            return
        pd.DataFrame(self.problemas_atual).to_csv(caminho, index=False, encoding="utf-8-sig")
        messagebox.showinfo("Exportação concluída", "Relatório salvo com sucesso.")


if __name__ == "__main__":
    janela = tk.Tk()
    JanelaPrincipal(janela)
    janela.mainloop()

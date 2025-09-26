import sqlite3
from datetime import datetime


# ==============================================================================
# CLASSE DE GEREENCIAMENTO DO BANCO DE DADOS
# ==============================================================================

class GerenciadorTarefas:
    """Gerencia todas as interações com o banco de dados SQLite."""

    def __init__(self, db_name="tarefas.db"):
        self.banco = sqlite3.connect(db_name)
        self.sql = self.banco.cursor()
        self._inicializar_tabela()

    def _inicializar_tabela(self):
        """Cria a tabela 'tarefas' se ela não existir."""
        self.sql.execute("""
        CREATE TABLE IF NOT EXISTS tarefas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            descricao TEXT,
            prioridade TEXT NOT NULL,
            concluida INTEGER DEFAULT 0,
            criada_em TEXT
        )
        """)
        self.banco.commit()

    def adicionar_tarefa(self, titulo, descricao, prioridade):
        """Insere uma nova tarefa no banco de dados."""
        criada_em = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        self.sql.execute(
            "INSERT INTO tarefas (titulo, descricao, prioridade, criada_em) VALUES (?, ?, ?, ?)",
            (titulo, descricao, prioridade, criada_em)
        )
        self.banco.commit()
        return self.sql.lastrowid

    def listar_tarefas(self, filtro=None, valor=None):
        """Busca tarefas com base em filtros opcionais."""
        if filtro and valor is not None:
            if filtro == "prioridade":
                self.sql.execute("SELECT * FROM tarefas WHERE prioridade = ?", (valor,))
            elif filtro == "concluida":
                self.sql.execute("SELECT * FROM tarefas WHERE concluida = ?", (valor,))
        else:
            self.sql.execute("SELECT * FROM tarefas ORDER BY prioridade DESC, id DESC")

        return self.sql.fetchall()

    def concluir_tarefa(self, tarefa_id):
        """Marca uma tarefa como concluída e retorna o número de linhas afetadas."""
        self.sql.execute("UPDATE tarefas SET concluida = 1 WHERE id = ?", (tarefa_id,))
        self.banco.commit()
        return self.sql.rowcount

    def remover_tarefa(self, tarefa_id):
        """Remove uma tarefa e retorna o número de linhas afetadas."""
        self.sql.execute("DELETE FROM tarefas WHERE id = ?", (tarefa_id,))
        self.banco.commit()
        return self.sql.rowcount

    def fechar_conexao(self):
        """Fecha a conexão com o banco de dados."""
        self.banco.close()


# ==============================================================================
# FUNÇÕES DE INTERAÇÃO COM O USUÁRIO (MENU)
# ==============================================================================

DB_MANAGER = GerenciadorTarefas()


def nova_tarefa():
    """Solicita dados da tarefa e a salva, com validação de prioridade."""
    print("\n--- Nova Tarefa ---")
    titulo = input("Título: ").strip()
    descricao = input("Descrição (opcional): ").strip()

    # Validação de Prioridade
    PRIORIDADES = ['baixa', 'media', 'alta']
    while True:
        prioridade = input(f"Prioridade ({', '.join(PRIORIDADES)}): ").lower().strip()
        # Ajuste: aceitar 'média' mas salvar como 'media' para evitar problemas de encoding.
        if prioridade == 'média':
            prioridade = 'media'

        if prioridade in PRIORIDADES:
            break
        print(f"❌ Prioridade inválida! Por favor, use: {', '.join(PRIORIDADES)}")

    if not titulo:
        print("❌ O título não pode ser vazio. Tarefa não salva.")
        return

    DB_MANAGER.adicionar_tarefa(titulo, descricao, prioridade)
    print("✔ Tarefa salva com sucesso!")


def mostrar_tarefas():
    """Exibe a lista de tarefas, aplicando filtros conforme a escolha do usuário."""
    print("\n--- Listar Tarefas ---")
    print("(1) Todas | (2) Por Prioridade | (3) Por Status")
    escolha = input("Opção: ").strip()

    filtro, valor = None, None

    if escolha == "2":
        prio = input("Qual prioridade (baixa/média/alta): ").lower().strip()
        if prio in ['baixa', 'media', 'alta', 'média']:
            filtro = "prioridade"
            valor = 'media' if prio == 'média' else prio
        else:
            print("⚠️ Filtro de prioridade inválido. Exibindo todas as tarefas.")

    elif escolha == "3":
        st_input = input("Status (0=pendente | 1=concluída): ").strip()
        if st_input in ['0', '1']:
            filtro = "concluida"
            valor = int(st_input)
        else:
            print("⚠️ Filtro de status inválido. Exibindo todas as tarefas.")

    tarefas = DB_MANAGER.listar_tarefas(filtro, valor)

    print("\n================ TAREFAS ================")
    if not tarefas:
        print("    Nenhuma tarefa encontrada.   ")

    # Exibição com formatação aprimorada
    for t in tarefas:
        id_val, titulo, _, prioridade, concluida, criada_em = t
        status_icone = "✅" if concluida == 1 else "⏳"

        # Formatação para alinhar: ID (3 dígitos), Título (30 caracteres), Prioridade (5 caracteres)
        print(
            f"[{id_val:^3}] {status_icone} | "
            f"{titulo:<30.30} | Prio: {prioridade:<5} | "
            f"Criação: {criada_em}"
        )
    print("=========================================\n")


def finalizar_tarefa():
    """Marca uma tarefa como concluída, validando o ID."""
    tarefa_id = input("ID da tarefa a concluir: ").strip()

    if not tarefa_id.isdigit():
        print("❌ ID inválido. Por favor, insira um número.")
        return

    sucesso = DB_MANAGER.concluir_tarefa(tarefa_id)

    if sucesso > 0:
        print(f"✔ Tarefa com ID {tarefa_id} concluída com sucesso!")
    else:
        print(f"❌ Nenhuma tarefa pendente encontrada com o ID {tarefa_id}.")


def remover_tarefa():
    """Exclui uma tarefa, validando o ID."""
    tarefa_id = input("ID da tarefa a excluir: ").strip()

    if not tarefa_id.isdigit():
        print("❌ ID inválido. Por favor, insira um número.")
        return

    sucesso = DB_MANAGER.remover_tarefa(tarefa_id)

    if sucesso > 0:
        print(f"✘ Tarefa com ID {tarefa_id} removida!")
    else:
        print(f"❌ Nenhuma tarefa encontrada com o ID {tarefa_id}.")


def menu():
    """Exibe o menu principal e processa as escolhas do usuário."""
    while True:
        print("\n==== TO-DO LIST (v2.0) ====")
        print("1 - Nova tarefa")
        print("2 - Listar tarefas")
        print("3 - Concluir tarefa")
        print("4 - Excluir tarefa")
        print("0 - Sair")
        opc = input("Escolha: ").strip()

        if opc == "1":
            nova_tarefa()
        elif opc == "2":
            mostrar_tarefas()
        elif opc == "3":
            finalizar_tarefa()
        elif opc == "4":
            remover_tarefa()
        elif opc == "0":
            print("Até logo! O banco de dados foi fechado.")
            break
        else:
            print("❌ Opção inválida!")


if __name__ == "__main__":
    try:
        menu()
    finally:
        # Garante que a conexão seja fechada, mesmo em caso de erro.
        DB_MANAGER.fechar_conexao()
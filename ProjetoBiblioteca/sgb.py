import sqlite3
import random
import math


# CONEXÃO E  CRIATION DO BANCO
def conectar():
    return sqlite3.connect("biblioteca.db")

def criar_banco():
    conn = conectar()
    cursor = conn.cursor()

    # Criar tabelas
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS alunos (
        ra INTEGER PRIMARY KEY,
        nome TEXT NOT NULL,
        senha TEXT NOT NULL,
        saldo_devedor REAL DEFAULT 0
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS livros (
        id_livro INTEGER PRIMARY KEY,
        titulo TEXT NOT NULL,
        autor TEXT NOT NULL,
        area TEXT NOT NULL,
        status TEXT NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS emprestimos (
        id_emprestimo INTEGER PRIMARY KEY AUTOINCREMENT,
        ra_aluno INTEGER,
        id_livro INTEGER
    )
    """)

    # Popular alunos
    alunos = [
        (202301, 'Ana Silva', 'senha123', 0.00),
        (202302, 'Carlos Souza', 'python20', 15.50),
        (202303, 'Beatriz Costa', 'livrosbr', 0.00),
        (202304, 'Daniel Oliveira', '123456', 4.00),
        (202305, 'Elena Martins', 'elena_m', 0.00)
    ]
    cursor.executemany("INSERT OR IGNORE INTO alunos VALUES (?,?,?,?)", alunos)

    # Popular livros
    livros = [
        (1, 'Python Fluente', 'Luciano Ramalho', 'Tecnologia', 'Disponível'),
        (2, 'O Senhor dos Anéis', 'J.R.R. Tolkien', 'Fantasia', 'Emprestado'),
        (3, 'Código Limpo', 'Robert C. Martin', 'Tecnologia', 'Disponível'),
        (4, 'Dom Casmurro', 'Machado de Assis', 'Literatura', 'Disponível'),
        (5, 'Entendendo Algoritmos', 'Aditya Bhargava', 'Tecnologia', 'Emprestado'),
        (6, '1984', 'George Orwell', 'Ficção', 'Disponível'),
        (7, 'Harry Potter e a Pedra Filosofal', 'J.K. Rowling', 'Fantasia', 'Disponível')
    ]
    cursor.executemany("INSERT OR IGNORE INTO livros VALUES (?,?,?,?,?)", livros)

    # Empréstimos iniciais
    emprestimos = [
        (202301, 2),
        (202303, 5)
    ]
    cursor.executemany("INSERT OR IGNORE INTO emprestimos (ra_aluno,id_livro) VALUES (?,?)", emprestimos)

    conn.commit()
    conn.close()


# LOGIN

def login():
    conn = conectar()
    cursor = conn.cursor()

    while True:
        try:
            ra = int(input("RA: "))
            senha = input("Senha: ")
            cursor.execute("SELECT * FROM alunos WHERE ra=? AND senha=?", (ra, senha))
            aluno = cursor.fetchone()
            if aluno:
                print(f"\nBem-vindo {aluno[1]}!")
                conn.close()
                return ra
            else:
                print("RA ou senha incorretos, tente novamente.\n")
        except:
            print("Digite um número válido para o RA.\n")


# CONSULTAR ACERVO

def consultar():
    conn = conectar()
    cursor = conn.cursor()

    print("\nPesquisar por: 1-Título  2-Autor  3-Área")
    opc = input("Escolha: ")

    if opc == "1":
        termo = input("Digite o título: ")
        cursor.execute("SELECT * FROM livros WHERE titulo LIKE ?", ('%'+termo+'%',))
    elif opc == "2":
        termo = input("Digite o autor: ")
        cursor.execute("SELECT * FROM livros WHERE autor LIKE ?", ('%'+termo+'%',))
    elif opc == "3":
        termo = input("Digite a área: ")
        cursor.execute("SELECT * FROM livros WHERE area LIKE ?", ('%'+termo+'%',))
    else:
        print("Opção inválida")
        conn.close()
        return

    resultados = list(cursor.fetchall())
    if resultados:
        print("\nID | Título | Autor | Área | Status")
        for l in resultados:
            print(f"{l[0]} | {l[1]} | {l[2]} | {l[3]} | {l[4]}")
    else:
        print("Nenhum livro encontrado.")
    conn.close()


# FAZER EMPRESTIMO NUBANK KKK

def emprestar(ra):
    conn = conectar()
    cursor = conn.cursor()
    try:
        id_livro = int(input("ID do livro que deseja emprestar: "))
        cursor.execute("SELECT status FROM livros WHERE id_livro=?", (id_livro,))
        status = cursor.fetchone()
        if status is None:
            print("Livro não encontrado.")
        elif status[0] != "Disponível":
            print("Livro indisponível.")
        else:
            cursor.execute("UPDATE livros SET status='Emprestado' WHERE id_livro=?", (id_livro,))
            cursor.execute("INSERT INTO emprestimos (ra_aluno,id_livro) VALUES (?,?)", (ra,id_livro))
            protocolo = random.randint(1000,9999)
            print(f"Empréstimo realizado! Protocolo: {protocolo}")
            conn.commit()
    except:
        print("Digite um número válido.")
    conn.close()

# DEVOLVER LIVRO

def devolver(ra):
    conn = conectar()
    cursor = conn.cursor()
    try:
        id_livro = int(input("ID do livro que deseja devolver: "))
        cursor.execute("SELECT id_emprestimo FROM emprestimos WHERE ra_aluno=? AND id_livro=?", (ra,id_livro))
        emprestimo = cursor.fetchone()
        if emprestimo is None:
            print("Você não tem esse livro emprestado.")
            conn.close()
            return

        dias = int(input("Houve atraso na devolução? Digite a quantidade de dias (0 se não houve): "))
        if dias > 0:
            multa = dias * 2.50
            multa = math.ceil(multa)
            cursor.execute("UPDATE alunos SET saldo_devedor = saldo_devedor + ? WHERE ra=?", (multa, ra))
            print(f"Multa aplicada: R${multa}")

        cursor.execute("UPDATE livros SET status='Disponível' WHERE id_livro=?", (id_livro,))
        cursor.execute("DELETE FROM emprestimos WHERE id_emprestimo=?", (emprestimo[0],))
        conn.commit()
        print("Livro devolvido com sucesso!")
    except:
        print("Digite números válidos.")
    conn.close()

# PAGAR OQUE DEVE KK
def pagar_multa(ra):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT saldo_devedor FROM alunos WHERE ra=?", (ra,))
    saldo = cursor.fetchone()[0]
    print(f"Seu saldo devedor atual: R${saldo}")
    if saldo > 0:
        opc = input("Deseja pagar a multa? (s/n): ")
        if opc.lower() == "s":
            cursor.execute("UPDATE alunos SET saldo_devedor=0 WHERE ra=?", (ra,))
            conn.commit()
            print("Multa quitada!")
    conn.close()


# MENUZIN
def menu(ra):
    while True:
        print("\n--- MENU ---")
        print("1- Consultar Acervo")
        print("2- Realizar Empréstimo")
        print("3- Devolver Livro")
        print("4- Pagar Multa")
        print("5- Sair")
        op = input("Escolha: ")
        if op == "1":
            consultar()
        elif op == "2":
            emprestar(ra)
        elif op == "3":
            devolver(ra)
        elif op == "4":
            pagar_multa(ra)
        elif op == "5":
            print("Saindo...")
            break
        else:
            print("Opção inválida.")

# EXEC
criar_banco()
ra_usuario = login()
menu(ra_usuario)
import os

import json
from time import sleep
import SegurancaHelper as sh
import GestorThreads as gt

import nota
import utilizador


def clear(withTime = False):                                                    # Função para limpar o ecrã
    if withTime:                                                                #  withTime: Se for True espera 2.5 segundos antes de limpar o ecrã
        sleep(2.5)
    os.system("cls" if os.name == "nt" else "clear")


directory = os.path.dirname(os.path.abspath(__file__))                          # Obtém o diretório do arquivo atual
project = os.path.dirname(directory)                                            # Obtém o diretório do projeto
data_path = os.path.join(project, "data")

file_path = os.path.join(data_path, "cofre.json")                               # Cria o caminho completo para o arquivo cofre.json
block = gt.TemporizadorBloqueio()       # tem de ficar fora da função para o bloqueio se manter

#==============================================================================================================#
#                                                                                                              #
#   DATA MANAGEMENT FUNCTIONS                                                                                  #
#                                                                                                              #
#==============================================================================================================#

def loadData():
    try:
        with open(file_path, "r", encoding = "utf-8") as file:
            return json.load(file)

    except FileNotFoundError:
        print("O ficheiro 'cofre.json' não foi encontrado. Certifique-se de que o ficheiro existe.")
        return {"utilizadores": {}}

def storeData(dados):
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(dados, file, indent=4, ensure_ascii=False)                    # Escreve os dados no arquivo JSON com indentação de 4 espaços (indent=4) e preserva caracteres especiais (ensure_ascii=False)

#==============================================================================================================#

#==============================================================================================================#
#                                                                                                              #
#   NOTES MANAGEMENT FUNCTIONS                                                                                 #
#                                                                                                              #
#==============================================================================================================#

def criar_nota(username, salt):
    if block.esta_bloqueado():
        print("System is blocked.")
        clear(withTime=True)
        return
    
    for t in range(3):

        dados = loadData()

        password = sh.pedir_password_com_asteriscos("Password: ")

        if sh.verificar_password(password, dados["users"][username]["hash"], salt):
            clear(False)

            titulo = input("Título: ")
            conteudo = input("Conteúdo: ")

            conteudo_cifrado = sh.cifrar_texto(conteudo, password, salt)

            nova_nota = nota.Nota(titulo, conteudo_cifrado)

            dados = loadData()
            dados["users"][username]["notes"].append(nova_nota.to_dict())
            storeData(dados)

            clear(withTime=False)
            print("Nota guardada e cifrada!")
            clear(withTime=True)
            return
        else:
            print("Password incorreta, tente novamente")

            clear(withTime=True)
    clear(withTime=False)
    block.iniciar_bloqueio(30)
    clear(withTime=True)


def listar_notas(username, password, salt):
    if block.esta_bloqueado():
        print("System is blocked.")
        clear(withTime=True)
        return
    
    for t in range(3):

        dados = loadData()
        
        password = sh.pedir_password_com_asteriscos("Password: ")

        if sh.verificar_password(password, dados["users"][username]["hash"], salt):
            clear(False)

            notas = dados["users"][username]["notes"]

            print("== Minhas Notas ==\n")

            if len(notas) == 0:
                print("Ainda não tem notas.")
            
            for n in notas:
                texto = sh.decifrar_texto(n["conteudo_cifrado"], password, salt)
                print(f"- {n['titulo']}: {texto} \n\n==================")

            input("\nPrima Enter para voltar...")
            clear(False)
            return
        else:
            print("Password incorreta, tente novamente")
            
            clear(withTime=True)

    clear(withTime=False)
    block.iniciar_bloqueio(30)
    clear(withTime=True)

#==============================================================================================================#

def auth_menu(l_name, l_password, salt):
    while True:
        print(f"""========================================
  PYVALT: COFRE DIGITAL CLI
========================================
--- MENU DO COFRE ({l_name}) ---
1. Criar Nova Nota
2. Listar e Decifrar Notas
0. Terminar Sessão (Logout)
----------------------------------------""")
        
        try:
            option = int(input("Escolha uma opção: "))
        except ValueError:
            print("Opção inválida.")
            clear(withTime=True)
            continue

        clear()
        match option:
            case 1:
                criar_nota(l_name, salt)
            case 2:
                listar_notas(l_name, l_password, salt)
            case 0:
                print("Sessão terminada.")
                clear(withTime=True)
                return
            case _:
                print("Opção inexistente.")
                clear(withTime=True)


#==============================================================================================================#
#                                                                                                              #
#   REGISTRETION AND LOGIN FUNCTIONS                                                                           #
#                                                                                                              #
#==============================================================================================================#

def reg():

    data = loadData()                                                           # Carrega os dados do arquivo JSON

    r_name = input("Username: ")

    if r_name in data["users"]:                                                 # Verifica se existe pelo menos um 'user' com o 'user.name' igual a 'r_name'
        print("User already exists, please try again")
        clear(withTime=True)
        return

    r_password = sh.pedir_password_com_asteriscos("Password: ")
    hashpass, salt = sh.criar_hash_password(r_password)                         # Cria a 'hashpass' e o 'salt' da password introduzida
    
    user = utilizador.User(r_name, hashpass, salt)                              # Cria um novo objeto 'User' com o name, hash e salt

    data["users"][user.name] ={                                                 # Acede ao dicionario 'users', depois 'user.name' e guarda a 'hash', 'salt' e 'notes'
        "hash": hashpass,                                                       #   dic[users] -> dic[user.name] -> dic[hash, salt, notes]
        "salt": salt,
        "notes": []
        }

    storeData(data)                                                             # Guarda os dados atualizados no arquivo JSON

    clear(withTime=False)
    print(f"welcome {user.name}")
    clear(withTime=True)

    auth_menu(r_name, r_password, salt)                                         # Chama a função auth_menu() que mostra o menu do cofre digital

            
def log():
    if block.esta_bloqueado():
        print("System is blocked.")
        clear(withTime=True)
        return

    dados = loadData()

    for t in range(3):

        l_name = input("Username: ")
        l_password = sh.pedir_password_com_asteriscos("Password: ")

        if l_name in dados["users"]:

            user_data = dados["users"][l_name]

            hashpass = user_data["hash"]
            salt = user_data["salt"]

            if sh.verificar_password(l_password, hashpass, salt):
                clear(withTime=False)
                print(f"Welcome back {l_name}")
                clear(withTime=True)
                auth_menu(l_name, l_password, salt)
                return
        
            else:
                clear(withTime=False)
                print ("Wrong password, try again")
                clear(withTime=True)

        else:
            clear(withTime=False)
            print("Oops, looks like you are not registered, please try again")
            clear(withTime=True)
            return

    clear(withTime=False)
    block.iniciar_bloqueio(30)
    clear(withTime=True)

#==============================================================================================================#

def main_menu():
    while True:
        print("""========================================
  PYVALT: COFRE DIGITAL CLI
========================================
--- MENU PRINCIPAL ---
1. Registo de Utilizador
2. Iniciar Sessão (Login)
0. Sair do Programa
----------------------------------------""")
        try:                                                                    # Impede um possivel ValueError na escolha da opção
            option = int(input("Opção: "))                                      #   caso o input não seja um int
            match option:                                                       # match: Verifica se a variavel 'option' tem os valores [0, 1, 2]
                case 1:                                                         #   server para reduzir o uso de if option == n:
                    clear(withTime=False)
                    reg()                                                       # Chama a função reg() que regista novos utilizadores
                case 2:
                    clear(withTime=False)
                    log()                                                       # Chama a função log() que inicia sessão numa conta existente
                case 0:
                    clear(withTime=False)
                    print("A sair do programa...")
                    sleep(2.5)
                    os.system("cls" if os.name == "nt" else "clear")
                    os._exit(0)                                                 # Termina o programa
                case default:                                                   # Caso nenhuma opção seja escolhida o codigo do defaut é executado
                    clear(withTime=False)
                    print("Opção inexistente. \nPor favor, escolha uma das opções disponíveis.")
                    clear(withTime=True)
        
        except ValueError:                                                      # Caso o codigo receba um ValueError
            clear(withTime=False)
            print("Opção inválida. \nPor favor, escolha uma opção válida.")
            clear(withTime=True)

main_menu()                                                                     # Quando o programa inicia a função main_menu() é chamada
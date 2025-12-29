import json
from datetime import datetime

# ==============================================================================
# PROJETO: SISTEMA DE LOCKERS - YAGO RAMOS
# ==============================================================================

#Projeto final para cadeira de programação orientada ao objeto no qual consiste 
#na criação de um sistema de lockers para receber entregas.

# --- CLASSE MÃE (Superclasse) ---
# Aqui defini a base de todos os armários. 
class Locker:
    def __init__(self, id, tamanho):
        # ENCAPSULAMENTO: Usei o __ (underline duplo) para proteger os dados.
        # Ninguém mexe nisso direto, tem que passar pelos métodos certos.
        self.__id = id
        self.__tamanho = tamanho
        self.__status = "livre" 
        self.__reservadopor = None
        self.data_reserva = None 

    # Simulação do Hardware (Ação física)
    def abrir(self):
        print(f"--- [HARDWARE] A porta do Locker {self.__id} foi DESTRANCADA. ---")

    def fechar(self):
        print(f"--- [HARDWARE] A porta do Locker {self.__id} foi TRANCADA. ---")

    def reservar(self, usuario):
        if self.status == "livre":
            self.status = "ocupado"
            self.__reservadopor = usuario
            self.data_reserva = datetime.now() # Marquei a hora pra usar no histórico depois
            print(f"Locker reservado com sucesso por {usuario.nome}!")
            self.abrir()
        else:
            print(f"Reserva indisponível. Status atual: {self.status}")

    def liberar(self):
        if self.status == "ocupado":
            self.status = "livre"
            self.__reservadopor = None
            self.data_reserva = None
            print("Locker liberado novamente para reservas.")
            self.fechar()
        else:
            print("Este locker já está livre.")

    # Serialização: Método pra transformar o Objeto em Dicionário pro JSON entender
    def to_dict(self):
        nome_usuario = self.reservadopor.nome if self.reservadopor else None
        
        data_texto = None
        if self.data_reserva:
            data_texto = self.data_reserva.strftime("%d/%m/%Y %H:%M")

        return {
            "id": self.id,
            "tamanho": self.tamanho,
            "status": self.status,
            "reservado_por_nome": nome_usuario,
            "data_reserva": data_texto
        }

    # --- GETTERS E SETTERS ---
    # Aqui eu controlo o acesso às variáveis privadas (Encapsulamento de novo).
    @property
    def status(self):
        return self.__status

    @status.setter
    def status(self, novo_status):
        # Validação: Só deixo mudar se for um status permitido.
        status_valido = ["livre", "ocupado", "em manutenção"]
        if novo_status.lower() in status_valido:
            self.__status = novo_status.lower()
        else:
            print("Status inválido")

    @property
    def id(self):
        return self.__id

    @property
    def tamanho(self):
        return self.__tamanho
    
    @property
    def reservadopor(self):
        return self.__reservadopor

# --- SUBCLASSES (Herança e Polimorfismo) ---
# Aqui usei HERANÇA: LockerPequeno herda tudo de Locker, mas já nasce configurado.
class LockerPequeno(Locker):
    def __init__(self, id):
        # O super() chama a classe mãe pra configurar o ID e o nome "Pequeno"
        super().__init__(id, "Pequeno") 
        self.tempo_maximo = 1 

class LockerMedio(Locker):
    def __init__(self, id):
        super().__init__(id, "Médio")
        self.tempo_maximo = 2

class LockerGrande(Locker):
    def __init__(self, id):
        super().__init__(id, "Grande")
        self.tempo_maximo = 4

# --- USUÁRIOS ---
class User:
    def __init__(self, nome, senha):
        self.__nome = nome
        self.__senha = senha
        self.__locker_reservado = None

    @property
    def nome(self):
        return self.__nome
    
    @property
    def senha(self):
        return self.__senha
    
    def to_dict(self):
        return {
            "nome": self.nome,
            "senha": self.senha,
            "tipo": "User"
        }
    
    def reservar_locker(self, locker):
        locker.reservar(self)

    def liberar_locker(self, locker):
        locker.liberar()

# HERANÇA: O Admin é um User, mas com um "tipo" diferente pro sistema reconhecer
class Admin(User):
    def to_dict(self):
        return {
            "nome": self.nome,
            "senha": self.senha,
            "tipo": "Admin" # Diferencial pra salvar no JSON
        }

# --- INTERFACE (MENU) ---
class Menu:
    def __init__(self, sistema):
        self.__sistema = sistema

    def iniciar_menu(self):
        while True:
            print("\n" + "="*30)
            print("   SISTEMA DE LOCKERS")
            print("="*30)
            print("1. Login")
            print("2. Cadastro")
            print("3. Sair")
            
            opcao = input("Escolha uma opção: ")

            if opcao == "1":
                nome = input("Usuário: ")
                senha = input("Senha: ")
                if self.__sistema.fazer_login(nome, senha):
                    # Checagem de tipo (isinstance) pra saber qual menu mostrar
                    if isinstance(self.__sistema.usuario_logado, Admin):
                        self.menu_principal_admin()
                    else:
                        self.menu_principal()
                else:
                    print("Usuário ou senha incorretos.")

            elif opcao == "2":
                nome = input("Crie seu usuário: ")
                senha = input("Crie sua senha: ")
                self.__sistema.cadastrar_usuario(nome, senha)

            elif opcao == "3":
                print("Encerrando sistema...")
                break 
            else:
                print("Opção inválida!")

    def menu_principal(self):
        while True:
            usuario = self.__sistema.usuario_logado.nome
            print(f"\n--- PAINEL DE {usuario.upper()} ---")
            print("1. Ver Lockers Disponíveis")
            print("2. Reservar Locker")
            print("3. Liberar Locker")
            print("4. Logout (Sair)")
            
            opcao = input("Escolha: ")

            if opcao == "1":
                self.__sistema.listar_lockers()
            
            elif opcao == "2":
                self.__sistema.listar_lockers()
                id_desejado = input("Digite o ID do locker para reservar: ")
                self.__sistema.realizar_reserva(id_desejado)
            
            elif opcao == "3":
                id_desejado = input("Digite o ID do locker para liberar: ")
                self.__sistema.liberar_reserva(id_desejado)

            elif opcao == "4":
                self.__sistema.salvar_dados() # Garante que salva antes de sair
                self.__sistema.usuario_logado = None
                print("Fazendo logout...")
                break 
            else:
                print("Opção inválida!")

    def menu_principal_admin(self):
        while True:
            nome_admin = self.__sistema.usuario_logado.nome
            print(f"\n--- PAINEL ADMIN: {nome_admin.upper()} ---")
            print("1. Criar Locker")
            print("2. Ver Lockers")
            print("3. Colocar em Manutenção")
            print("4. Remover Locker")
            print("5. Ver Histórico de Uso")
            print("6. Logout (Sair)")

            opcao = input("Escolha: ")

            if opcao == "1":
                tipo = input("Tamanho (pequeno/medio/grande): ").lower()
                try:
                    id_locker = int(input("ID do locker (número): "))
                    self.__sistema.criar_locker(tipo, id_locker)
                except ValueError:
                    print("Erro: O ID deve ser um número inteiro!")

            elif opcao == "2":
                self.__sistema.listar_lockers()

            elif opcao == "3":
                self.__sistema.listar_lockers()
                id_locker = input("ID para manutenção: ")
                self.__sistema.colocar_em_manutencao(id_locker)

            elif opcao == "4":
                self.__sistema.listar_lockers()
                id_locker = input("ID para remover: ")
                self.__sistema.remover_locker(id_locker)
            
            elif opcao == "5":
                self.__sistema.ver_historico()
                input("Pressione Enter para continuar...")

            elif opcao == "6":
                self.__sistema.salvar_dados() # Salvando tudo no JSON
                self.__sistema.usuario_logado = None 
                print("Fazendo logout de Admin...")
                break 
            else:
                print("Opção inválida!")

# --- O CÉREBRO DO SISTEMA ---
# Essa classe gerencia todas as listas e a lógica principal
class SistemaLocker:
    def __init__(self):
        self.lockers = [] 
        self.usuarios = [] 
        self.historico = [] 
        self.usuario_logado = None

    def cadastrar_usuario(self, nome, senha):
        novo_usuario = User(nome, senha) 
        self.usuarios.append(novo_usuario)
        print(f"Usuário {nome} cadastrado com sucesso!")

    #Cria o locker certo dependendo do tipo (Polimorfismo na criação)
    def criar_locker(self, tipo, id):
        tipo_ajustado = tipo.lower() 
        novo_locker = None

        if tipo_ajustado == "pequeno":
            novo_locker = LockerPequeno(id)
        elif tipo_ajustado == "medio": 
            novo_locker = LockerMedio(id)
        elif tipo_ajustado == "grande":
            novo_locker = LockerGrande(id)
        
        if novo_locker:
            self.lockers.append(novo_locker)
            print(f"Locker {id} ({tipo}) criado com sucesso!")
        else:
            print("Tipo inválido. Use: pequeno, medio ou grande.")

    def fazer_login(self, nome, senha):
        for usuario in self.usuarios:
            if usuario.nome == nome and usuario.senha == senha:
                self.usuario_logado = usuario
                print(f"Bem-vindo, {nome}!")
                return True       
        return False
    
    def listar_lockers(self):
        print("\n--- LISTA DE LOCKERS ---")
        if not self.lockers:
            print("(Nenhum locker cadastrado)")
        for locker in self.lockers:
            print(f"ID: {locker.id} | Tamanho: {locker.tamanho} | Status: {locker.status.upper()}")

    def realizar_reserva(self, id_locker):
        usuario_atual = self.usuario_logado.nome
        
        # Regra de Negócio: Usuário só pode ter 1 locker por vez
        for locker in self.lockers:
            if locker.reservadopor is not None and locker.reservadopor.nome == usuario_atual:
                print(f"Erro: Você já reservou o Locker {locker.id}. Libere-o antes de reservar outro!")
                return
        
        try:
            id_locker = int(id_locker)
        except ValueError:
            print("Erro: O ID deve ser um número!")
            return

        locker_encontrado = None
        for locker in self.lockers:
            if locker.id == id_locker:
                locker_encontrado = locker
                break 
        
        if locker_encontrado:
            locker_encontrado.reservar(self.usuario_logado)
        else:
            print("Locker não encontrado com esse ID.")
    
    def liberar_reserva(self, id_locker):
        try:
            id_locker = int(id_locker)
        except ValueError:
            print("Erro: ID deve ser número.")
            return

        locker_encontrado = None
        for locker in self.lockers:
            if locker.id == id_locker:
                locker_encontrado = locker
                break

        if locker_encontrado:
            if locker_encontrado.status == "ocupado":
                # --- Lógica do Histórico ---
                # Aqui eu pego a hora que entrou e a hora que saiu pra salvar no log
                hora_saida = datetime.now()
                hora_entrada = locker_encontrado.data_reserva
                
                entrada_str = "N/A"
                if hora_entrada:
                    entrada_str = hora_entrada.strftime("%d/%m/%Y %H:%M:%S")
                
                saida_str = hora_saida.strftime("%d/%m/%Y %H:%M:%S")
                usuario_nome = locker_encontrado.reservadopor.nome

                registro = {
                    "locker_id": id_locker,
                    "usuario": usuario_nome,
                    "entrada": entrada_str,
                    "saida": saida_str
                }
                
                self.historico.append(registro)
                print("Registro salvo no histórico.")
                # -----------------------------

                locker_encontrado.liberar()
            else:
                print("Este locker já está livre.")
        else:
            print("Locker não encontrado.")

    def ver_historico(self):
        print("\n=== HISTÓRICO COMPLETO ===")
        if not self.historico:
            print("Nenhum registro encontrado ainda.")
        
        for reg in self.historico:
            print(f"Locker: {reg['locker_id']} | Usuário: {reg['usuario']}")
            print(f"   Entrada: {reg['entrada']}")
            print(f"   Saída:   {reg['saida']}")
            print("-" * 30)

    # --- PERSISTÊNCIA (JSON) ---
    # Aqui transformo todas as listas em um arquivo .json pra não perder os dados
    def salvar_dados(self):
        lista_users = []
        for u in self.usuarios:
            lista_users.append(u.to_dict())

        lista_lockers = []
        for l in self.lockers:
            lista_lockers.append(l.to_dict())

        dados = {
            "usuarios": lista_users,
            "lockers": lista_lockers,
            "historico": self.historico
        }

        try:
            with open("dados_sistema.json", "w", encoding='utf-8') as arq:
                json.dump(dados, arq, indent=4, ensure_ascii=False)
            print("Relatório JSON gerado com sucesso!")
        except Exception as e:
            print(f"Erro ao salvar: {e}")

    # Funcionalidades exclusivas do Admin
    def colocar_em_manutencao(self, id_locker):
        try:
            id_locker = int(id_locker)
        except ValueError:
            print("Erro: O ID deve ser um número!")
            return
        
        for locker in self.lockers:
            if id_locker == locker.id:
                if locker.status == "livre":
                    locker.status = "em manutenção"
                    print("Locker alterado para em manutenção")
                    return
                if locker.status == "ocupado":
                    print("Não é possível colocar em manutenção um locker ocupado")
                    return
        print("ID do locker não encontrado")

    def remover_locker(self, id_locker):
        try:
            id_locker = int(id_locker)
        except ValueError:
            print("Erro: O ID deve ser um número!")
            return
        
        for locker in self.lockers:
            if locker.id == id_locker:
                if locker.status != "ocupado":
                    self.lockers.remove(locker)
                    print(f"Locker {locker.id} removido")
                    return
                else:
                    print("Não é possível remover um locker ocupado")
                    return
        print("ID do locker não encontrado")


# --- INICIALIZAÇÃO DO PROGRAMA ---
sistema = SistemaLocker()

# Criei esse Admin padrão pro professor conseguir entrar na primeira vez
admin = Admin("Yago", "admin123")
sistema.usuarios.append(admin)
# Criei uns lockers iniciais pra facilitar o teste
sistema.criar_locker("pequeno", 101)
sistema.criar_locker("medio", 102)

# Inicia o Loop do Menu
menu = Menu(sistema)
menu.iniciar_menu()
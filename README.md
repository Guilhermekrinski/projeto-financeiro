# Sistema Financeiro Simplificado

## Descrição do Sistema

Este projeto consiste em uma aplicação web de controle financeiro pessoal desenvolvida em Python com o framework Flask. Ele permite que usuários registrem suas receitas e despesas, categorizem seus lançamentos e gerenciem suas contas. O sistema foi projetado para ser simples e intuitivo, focando nas funcionalidades essenciais para o controle financeiro diário.

## Estrutura do Banco de Dados

O banco de dados relacional (SQLite, por padrão) é composto por quatro tabelas principais, interligadas para garantir a integridade e consistência dos dados:

| Tabela        | Descrição                                                              | Relacionamentos                                   |
|---------------|------------------------------------------------------------------------|---------------------------------------------------|
| `users`       | Armazena informações dos usuários (nome de usuário, senha, email).     | 1:N com `accounts`, `categories`, `transactions`  |
| `accounts`    | Registra as contas financeiras de cada usuário (ex: Conta Corrente, Poupança). | N:1 com `users`, 1:N com `transactions`           |
| `categories`  | Armazena as categorias de receitas e despesas (ex: Alimentação, Salário). | N:1 com `users`, 1:N com `transactions`           |
| `transactions`| Registra cada lançamento financeiro (descrição, valor, tipo, data).    | N:1 com `users`, `accounts`, `categories`         |

### Diagrama de Entidade-Relacionamento (DER)

```mermaid
erDiagram
    users ||--o{ accounts : "has"
    users ||--o{ categories : "has"
    users ||--o{ transactions : "has"
    accounts ||--o{ transactions : "contains"
    categories ||--o{ transactions : "categorizes"

    users {
        int id PK
        string username UK
        string password
        string email UK
    }
    accounts {
        int id PK
        string name
        float balance
        int user_id FK
    }
    categories {
        int id PK
        string name
        int user_id FK
    }
    transactions {
        int id PK
        string description
        float amount
        string type "income/expense"
        datetime date
        int user_id FK
        int account_id FK
        int category_id FK
    }
```

## Regras de Negócio Implementadas

1.  **Validação de Lançamento:** Todo lançamento financeiro deve possuir um **valor positivo**. Valores iguais ou menores que zero são rejeitados.
2.  **Associação Obrigatória:** Cada lançamento deve ser obrigatoriamente associado a uma **conta** e a uma **categoria** válidas do usuário.
3.  **Classificação de Lançamento:** Lançamentos são classificados como `income` (receita) ou `expense` (despesa), garantindo consistência semântica.
4.  **Atualização de Saldo:** O saldo da conta associada é automaticamente atualizado ao adicionar, editar ou excluir uma transação.
5.  **Exclusão de Contas/Categorias:** Uma conta ou categoria **não pode ser excluída** se houver transações associadas a ela, prevenindo a perda de dados históricos.
6.  **Unicidade de Usuário:** Nomes de usuário e emails devem ser **únicos** no sistema para evitar duplicidade de registros.
7.  **Unicidade de Categoria por Usuário:** Cada usuário não pode ter duas categorias com o mesmo nome.

## Rotas Disponíveis

As seguintes rotas estão disponíveis na aplicação:

| Método | Rota                     | Descrição                                         | Protegida por Login |
|--------|--------------------------|---------------------------------------------------|---------------------|
| `GET`  | `/`                      | Página inicial.                                   | Não                 |
| `GET`  | `/register`              | Exibe formulário de registro.                     | Não                 |
| `POST` | `/register`              | Processa o registro de um novo usuário.           | Não                 |
| `GET`  | `/login`                 | Exibe formulário de login.                        | Não                 |
| `POST` | `/login`                 | Processa o login do usuário.                      | Não                 |
| `GET`  | `/logout`                | Desconecta o usuário.                             | Sim                 |
| `GET`  | `/dashboard`             | Dashboard do usuário com resumo financeiro.       | Sim                 |
| `GET`  | `/accounts`              | Lista todas as contas do usuário.                 | Sim                 |
| `GET`  | `/add_account`           | Exibe formulário para adicionar nova conta.       | Sim                 |
| `POST` | `/add_account`           | Adiciona uma nova conta.                          | Sim                 |
| `GET`  | `/edit_account/<id>`     | Exibe formulário para editar conta.               | Sim                 |
| `POST` | `/edit_account/<id>`     | Atualiza uma conta existente.                     | Sim                 |
| `POST` | `/delete_account/<id>`   | Deleta uma conta.                                 | Sim                 |
| `GET`  | `/categories`            | Lista todas as categorias do usuário.             | Sim                 |
| `GET`  | `/add_category`          | Exibe formulário para adicionar nova categoria.   | Sim                 |
| `POST` | `/add_category`          | Adiciona uma nova categoria.                      | Sim                 |
| `GET`  | `/edit_category/<id>`    | Exibe formulário para editar categoria.           | Sim                 |
| `POST` | `/edit_category/<id>`    | Atualiza uma categoria existente.                 | Sim                 |
| `POST` | `/delete_category/<id>`  | Deleta uma categoria.                             | Sim                 |
| `GET`  | `/transactions`          | Lista todas as transações do usuário.             | Sim                 |
| `GET`  | `/add_transaction`       | Exibe formulário para adicionar nova transação.   | Sim                 |
| `POST` | `/add_transaction`       | Adiciona uma nova transação.                      | Sim                 |
| `GET`  | `/edit_transaction/<id>` | Exibe formulário para editar transação.           | Sim                 |
| `POST` | `/edit_transaction/<id>` | Atualiza uma transação existente.                 | Sim                 |
| `POST` | `/delete_transaction/<id>`| Deleta uma transação.                             | Sim                 |

## Instruções para Execução do Projeto

Siga os passos abaixo para configurar e executar o projeto em seu ambiente local:

### 1. Clonar o Repositório (se aplicável)

```bash
git clone <URL_DO_REPOSITORIO>
cd projeto_financeiro
```

### 2. Configurar Ambiente Virtual

É altamente recomendável usar um ambiente virtual para isolar as dependências do projeto.

```bash
python3.11 -m venv venv
source venv/bin/activate  # No Windows: .\venv\Scripts\activate
```

### 3. Instalar Dependências

Instale todas as bibliotecas Python necessárias usando `pip`:

```bash
pip install Flask Flask-SQLAlchemy Flask-Migrate python-dotenv Flask-Login
```

### 4. Configurar Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto (no mesmo nível de `run.py`) com as seguintes variáveis:

```dotenv
SECRET_KEY="sua_chave_secreta_aqui"
DATABASE_URL="sqlite:///site.db"
```

-   `SECRET_KEY`: Uma chave secreta forte para segurança da sessão do Flask. Pode ser qualquer string aleatória.
-   `DATABASE_URL`: A URL de conexão com o banco de dados. Para SQLite, `sqlite:///site.db` criará um arquivo `site.db` na raiz do projeto.

### 5. Inicializar e Aplicar Migrations do Banco de Dados

Certifique-se de que seu ambiente virtual está ativado e que a variável `FLASK_APP` está configurada.

```bash
export FLASK_APP=run.py # No Windows: set FLASK_APP=run.py
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

Estes comandos criarão o diretório `migrations`, gerarão o script da primeira migration e aplicarão as mudanças no banco de dados, criando as tabelas `users`, `accounts`, `categories` e `transactions`.

### 6. Executar a Aplicação

Com o ambiente virtual ativado e as migrations aplicadas, você pode iniciar o servidor de desenvolvimento do Flask:

```bash
flask run
```

Ou, se preferir usar o `run.py` diretamente:

```bash
python run.py
```

A aplicação estará disponível em `http://127.0.0.1:5000/`.

## Vídeo de Demonstração

Um vídeo de demonstração (3 a 5 minutos) deverá ser preparado, cobrindo:

-   Execução das principais funcionalidades (registro, login, adição/edição/exclusão de contas, categorias e transações).
-   Demonstração de pelo menos uma regra de negócio (ex: tentativa de deletar conta com transações, adicionar transação com valor negativo).
-   Explicação geral do funcionamento da aplicação.

--- 

**Autor:** Manus AI
**Data:** 14 de Abril de 2026

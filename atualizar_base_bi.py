from pathlib import Path
from datetime import datetime
import shutil
import sqlite3
import subprocess
import sys
import traceback
import pandas as pd

# =====================================================
# 1. Caminhos principais
# =====================================================

PASTA_BASE = Path(
    r"C:\Users\edilania.gomes\OneDrive - LAFAE\Documentos - FINANCEIRO\Financeiro_Bi"
)

PASTA_SCRIPTS = PASTA_BASE / "Scripts"
PASTA_BANCO = PASTA_BASE / "Banco"
PASTA_LOGS = PASTA_BASE / "Logs"

CAMINHO_BANCO = PASTA_BANCO / "base_financeira_projetos.db"

PASTA_LOGS.mkdir(parents=True, exist_ok=True)
PASTA_BANCO.mkdir(parents=True, exist_ok=True)

data_hora_inicio = datetime.now()
data_hora_texto = data_hora_inicio.strftime("%Y-%m-%d_%H-%M-%S")

CAMINHO_LOG = PASTA_LOGS / f"log_atualizacao_base_bi_{data_hora_texto}.txt"
CAMINHO_BACKUP = PASTA_BANCO / f"backup_base_financeira_projetos_{data_hora_texto}.db"

# =====================================================
# 2. Função para registrar mensagens no terminal e no log
# =====================================================

def registrar(mensagem: str):
    print(mensagem)

    with open(CAMINHO_LOG, "a", encoding="utf-8") as arquivo_log:
        arquivo_log.write(mensagem + "\n")


# =====================================================
# 3. Função para executar scripts Python
# =====================================================

def executar_script(nome_script: str):
    caminho_script = PASTA_SCRIPTS / nome_script

    if not caminho_script.exists():
        raise FileNotFoundError(f"Script não encontrado: {caminho_script}")

    registrar("=" * 80)
    registrar(f"Executando: {nome_script}")
    registrar("=" * 80)

    resultado = subprocess.run(
        [sys.executable, str(caminho_script)],
        cwd=str(PASTA_SCRIPTS),
        capture_output=True,
        text=True
    )

    if resultado.stdout:
        registrar("Saída do script:")
        registrar(resultado.stdout)

    if resultado.stderr:
        registrar("Mensagens/erros do script:")
        registrar(resultado.stderr)

    if resultado.returncode != 0:
        raise RuntimeError(f"O script {nome_script} terminou com erro.")

    registrar(f"Script concluído com sucesso: {nome_script}")
    registrar("")


# =====================================================
# 4. Função para gravar controle da atualização no SQLite
# =====================================================

def gravar_controle_atualizacao(status: str, observacao: str):
    quantidade_saldo = None
    quantidade_fluxo = None

    if CAMINHO_BANCO.exists():
        try:
            conexao = sqlite3.connect(CAMINHO_BANCO)

            try:
                quantidade_saldo = pd.read_sql_query(
                    "SELECT COUNT(*) AS qtd FROM saldo_por_item_atual;",
                    conexao
                )["qtd"].iloc[0]
            except Exception:
                quantidade_saldo = None

            try:
                quantidade_fluxo = pd.read_sql_query(
                    "SELECT COUNT(*) AS qtd FROM fluxo_caixa_mensal;",
                    conexao
                )["qtd"].iloc[0]
            except Exception:
                quantidade_fluxo = None

            controle = pd.DataFrame([{
                "data_hora_inicio": data_hora_inicio.strftime("%Y-%m-%d %H:%M:%S"),
                "data_hora_fim": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "status": status,
                "linhas_saldo_por_item": quantidade_saldo,
                "linhas_fluxo_caixa": quantidade_fluxo,
                "observacao": observacao,
                "arquivo_log": str(CAMINHO_LOG)
            }])

            controle.to_sql(
                "controle_atualizacao",
                conexao,
                if_exists="append",
                index=False
            )

            conexao.close()

        except Exception as erro:
            registrar("Não foi possível gravar a tabela controle_atualizacao.")
            registrar(str(erro))


# =====================================================
# 5. Início da rotina
# =====================================================

registrar("INÍCIO DA ATUALIZAÇÃO DA BASE BI")
registrar(f"Data/hora de início: {data_hora_inicio.strftime('%d/%m/%Y %H:%M:%S')}")
registrar(f"Pasta base: {PASTA_BASE}")
registrar(f"Banco SQLite: {CAMINHO_BANCO}")
registrar(f"Log: {CAMINHO_LOG}")
registrar("")

# =====================================================
# 6. Criar backup do banco antes da atualização
# =====================================================

backup_criado = False

try:
    if CAMINHO_BANCO.exists():
        shutil.copy2(CAMINHO_BANCO, CAMINHO_BACKUP)
        backup_criado = True
        registrar(f"Backup criado em: {CAMINHO_BACKUP}")
    else:
        registrar("Banco ainda não existe. Nenhum backup foi criado.")

    registrar("")

    # =====================================================
    # 7. Executar scripts na ordem correta
    # =====================================================

    scripts_para_executar = [
        "consolidar_saldo_por_item.py",
        "criar_banco_sqlite.py",
        "consolidar_fluxo_caixa.py",
        "gravar_fluxo_caixa_sqlite.py"
    ]

    for script in scripts_para_executar:
        executar_script(script)

    # =====================================================
    # 8. Atualização concluída com sucesso
    # =====================================================

    registrar("=" * 80)
    registrar("ATUALIZAÇÃO CONCLUÍDA COM SUCESSO")
    registrar("=" * 80)
    registrar(f"Data/hora de fim: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    registrar("")

    gravar_controle_atualizacao(
        status="sucesso",
        observacao="Base atualizada com sucesso."
    )

    registrar("Tabela controle_atualizacao gravada no banco.")
    registrar("Processo finalizado com sucesso.")

except Exception as erro:
    registrar("=" * 80)
    registrar("ERRO NA ATUALIZAÇÃO DA BASE BI")
    registrar("=" * 80)
    registrar(str(erro))
    registrar("")
    registrar("Detalhes técnicos do erro:")
    registrar(traceback.format_exc())

    # =====================================================
    # 9. Restaurar backup em caso de erro
    # =====================================================

    if backup_criado and CAMINHO_BACKUP.exists():
        try:
            shutil.copy2(CAMINHO_BACKUP, CAMINHO_BANCO)
            registrar("")
            registrar("Backup restaurado com sucesso.")
            registrar("O banco voltou para a versão anterior à tentativa de atualização.")
        except Exception as erro_backup:
            registrar("")
            registrar("Não foi possível restaurar o backup automaticamente.")
            registrar(str(erro_backup))
    else:
        registrar("")
        registrar("Nenhum backup disponível para restauração.")

    gravar_controle_atualizacao(
        status="erro",
        observacao=str(erro)
    )

    registrar("")
    registrar("Processo finalizado com erro.")
    registrar("Verifique o log antes de usar o BI.")

    raise





# Automação de Base Financeira com Python, SQLite e Power BI

Este projeto tem como objetivo automatizar a consolidação de informações financeiras de projetos, a partir de planilhas Excel, estruturando os dados em um banco SQLite para posterior conexão com dashboards no Power BI.

## Contexto do projeto

Em controles financeiros baseados em múltiplas planilhas, é comum que as informações fiquem espalhadas em diferentes arquivos, abas e formatos. Isso dificulta a atualização de relatórios, a análise de saldo por item, o acompanhamento do fluxo de caixa e a criação de dashboards confiáveis.

Este projeto propõe uma solução para organizar esse processo, criando uma base de dados estruturada e atualizável.

## Objetivos

- Consolidar dados financeiros de múltiplas planilhas Excel
- Extrair informações de saldo por item
- Estruturar dados mensais de fluxo de caixa
- Criar um banco de dados SQLite
- Facilitar a conexão com o Power BI
- Reduzir etapas manuais de atualização

## Tecnologias utilizadas

- Python
- Pandas
- SQLite
- Excel
- Power BI

## Estrutura geral do projeto

```text
automacao-base-financeira-bi
├── scripts
│   ├── consolidar_saldo_por_item.py
│   ├── consolidar_fluxo_caixa.py
│   └── atualizar_base_bi.py
├── dados_exemplo
│   └── modelo_controle_projetos.xlsx
├── documentacao
│   └── guia_projeto.pdf
├── imagens
│   └── dashboard_exemplo.png
└── README.md


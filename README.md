# Motor Inteligente de Processamento de Informações

**Curso:** Análise e Desenvolvimento de Sistemas (ADS)  
**Estado:** Protótipo beta / projeto acadêmico demonstrativo

## Sobre o projeto

Aplicação desktop simples para importar arquivos CSV, verificar problemas comuns nos dados e guardar o histórico da importação em um banco SQLite local.

A primeira versão verifica:

- campos não preenchidos;
- linhas totalmente vazias;
- registros duplicados.

Também permite exportar os problemas encontrados para outro arquivo CSV.

## Tecnologias

- Python 3.10 ou superior;
- Pandas;
- SQLite, incluído na biblioteca padrão do Python;
- Tkinter, para a interface desktop.

## Como executar

1. Instale o Python 3.10 ou superior.
2. Abra o terminal nesta pasta.
3. Crie e ative um ambiente virtual (opcional, mas recomendado):

   ```bash
   python -m venv .venv
   ```

4. Instale a dependência:

   ```bash
   pip install -r requirements.txt
   ```

5. Execute:

   ```bash
   python app.py
   ```

6. Clique em **Importar arquivo CSV** e selecione `dados_exemplo.csv` para testar.

> Em algumas distribuições Linux, o Tkinter precisa ser instalado separadamente pelo gerenciador de pacotes do sistema.

## Testes básicos

```bash
python -m unittest discover -s tests
```

## Limitações desta versão beta

- Trabalha somente com arquivos CSV.
- As regras de validação são simples e genéricas.
- O banco é local e não possui controle de usuários.
- Não substitui uma ferramenta profissional de qualidade de dados.

## Observação sobre a origem

Este repositório contém uma reconstrução demonstrativa de um possível projeto integrador acadêmico. O código foi preparado agora para representar um protótipo de escopo inicial; não é um registro histórico de código produzido durante o período letivo.

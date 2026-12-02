# FluxoOK — triagem de registros para automação

Projeto demonstrativo em Python que analisa uma planilha CSV, aplica regras simples de qualidade de dados e separa registros prontos para automação daqueles que precisam de revisão humana.

> **Importante:** este é um protótipo de estudo. Os dados de exemplo são fictícios e o projeto não é conectado ao Grupo GR, à Loggi ou a qualquer sistema empresarial.
>
> Este protótipo foi preparado com apoio de uma ferramenta de IA como material de estudo. Revise o código e personalize pelo menos uma regra antes de apresentá-lo como trabalho próprio; esteja pronta para explicar as decisões e limitações.

## Problema que o projeto demonstra

Automatizar dados incompletos ou inconsistentes pode propagar erros. O FluxoOK simula uma etapa anterior à automação: valida cada registro, explica as exceções e deixa a decisão duvidosa para uma pessoa.

## O que ele faz

- Lê um CSV de solicitações.
- Verifica campos obrigatórios, datas, valores positivos e protocolos duplicados.
- Classifica cada linha como **Pronto para automação** ou **Revisão humana**.
- Mostra totais e percentual de registros prontos.
- Permite baixar o resultado com o status e os motivos da revisão.

## Tecnologias

- Python
- Streamlit
- pandas
- CSV

## Executar localmente

1. Instale Python 3.10 ou superior.
2. No terminal, entre na pasta `projetos/fluxook` (ou na pasta do projeto, se baixou apenas essa pasta).
3. Crie e ative um ambiente virtual:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

   No Windows PowerShell, use:

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

4. Instale as dependências e inicie o app:

   ```bash
   pip install -r requirements.txt
   streamlit run app.py
   ```

5. O Streamlit abre o app no navegador. Sem enviar arquivo, ele usa `sample_data/solicitacoes.csv`.

## Formato do CSV

O arquivo deve conter estas colunas: `protocolo`, `solicitante`, `tipo`, `data` e `valor`. O separador pode ser vírgula ou ponto e vírgula. O valor pode usar vírgula decimal, como `120,50`.

## Como explicar em uma entrevista

> “Montei um protótipo de estudo, com apoio de uma ferramenta de IA, para praticar triagem antes da automação. Ele lê registros de um CSV, aplica regras de qualidade, mostra os motivos das exceções e encaminha o que precisa de julgamento para revisão humana. Também exibe métricas e exporta o resultado para facilitar o acompanhamento.”

## Próximas melhorias possíveis

- Adicionar filtros por tipo e resultado.
- Registrar execuções em um banco de dados.
- Criar testes automatizados para as regras de validação.
- Integrar com uma automação real usando uma API ou ferramenta RPA.

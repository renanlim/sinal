# Sinal | Previsão de cancelamento em telecom

**Renan Alves Lima • MVP de Engenharia de Software para Sistemas Inteligentes**

O Sinal simula a triagem de uma equipe de retenção. O atendente informa seis atributos, o navegador envia os valores para uma API Flask e o modelo devolve **0 (permanência)** ou **1 (cancelamento)**. A aplicação só faz inferência. O treino acontece separadamente no notebook.

[Relatório e treinamento](notebooks/Sinal.ipynb) · [Vídeo de demonstração com legendas, 54 s](demo.mp4) · [Testes](tests/test_sinal.py)

## 1. Conheça os dados

Fonte original — [Iranian Churn (2020), UCI Machine Learning Repository](https://doi.org/10.24432/C5JW3Z), licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). A amostra de teste redistribuída aqui deriva da base original, com seleção de linhas, seis atributos renomeados e o alvo.

A base descreve 3.150 clientes de uma operadora iraniana. As variáveis resumem os primeiros nove meses de observação. O alvo indica a situação no fim do mês 12. Um cliente pode ter contrato anterior à janela observada. O projeto trata de cancelamento. Para estudar transbordo SAC–Ouvidoria seria preciso saber quais protocolos chegaram ao segundo nível dentro de um prazo definido.

O notebook lê diretamente o [ZIP oficial](https://archive.ics.uci.edu/static/public/563/iranian+churn+dataset.zip). Para inspecionar os registros manualmente, baixe o ZIP, extraia Customer Churn.csv e abra usando vírgula como separador. O aplicativo local já contém o modelo e funciona sem baixar a base.

## 2. Entenda a estrutura

| Arquivo | Responsabilidade |
|---|---|
| notebooks/Sinal.ipynb | Baixar a base, separar, comparar, treinar, avaliar e exportar |
| modelo/sinal.joblib | Pipeline treinado com escala e classificador |
| modelo/teste.csv | Amostra de avaliação fixa, excluída do treinamento |
| app.py | Servir a página, validar o JSON e chamar predict |
| templates/index.html | Formulário, exemplos e painel de resposta |
| static/style.css | Cores, tipografia e layout responsivo |
| static/app.js | Interações e envio ao servidor com fetch |
| tests/test_sinal.py | Desempenho, integração e entradas inválidas |
| requirements.txt | Versões das bibliotecas do aplicativo e do PyTest |
| .github/workflows/testes.yml | Rodar a suíte no GitHub Actions a cada push ou pull request |
| demo.mp4 | Demonstração legendada, sem áudio |

## 3. Execute no computador

Instale [Python 3.12](https://www.python.org/downloads/) e, se preferir um editor, [VS Code](https://code.visualstudio.com/). Extraia o ZIP do projeto. No VS Code, abra a pasta **sinal** que contém app.py. Abra **Terminal → Novo Terminal**. Se já clonou o repositório, abra a pasta do clone.

**macOS ou Linux**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -qs
python app.py
```

**Windows PowerShell** (usando diretamente o Python do ambiente)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -qs
.\.venv\Scripts\python.exe app.py
```

O primeiro comando cria um ambiente isolado. O pip instala as bibliotecas. O PyTest confere o modelo antes de iniciar a aplicação. Espere **10 passed**. Com o último comando rodando, abra [http://127.0.0.1:5050](http://127.0.0.1:5050). Para encerrar use Ctrl+C. Nas próximas vezes, basta reativar o ambiente e iniciar o servidor.

Se faltar o arquivo requirements.txt, confira a pasta aberta. Se a porta estiver ocupada, encerre a execução anterior ou use `python -m flask --app app run --port 5051` e abra a porta 5051. O servidor é para demonstração local.

## 4. Faça sua primeira previsão

1. Clique em **Perfil A** e depois em **Classificar perfil**. Confira a previsão de permanência.
2. Clique em **Perfil B**, altere as falhas para 10 e classifique. Confira o alerta de cancelamento.
3. Digite 40 em falhas e tente classificar. O navegador deve bloquear. A API também valida limites, campos extras, tipos e valores ausentes.
4. Para ver a integração, abra as ferramentas do desenvolvedor do navegador, entre em **Rede / Network**, classifique novamente com dados válidos e abra a requisição **prever**. Veja os campos em Payload e o resultado em Response.

| Campo JSON | Significado e domínio aceito | Perfil A | Perfil B |
|---|---|---:|---:|
| reclamacao | 0 sem queixa, 1 com queixa | 0 | 1 |
| status | 1 ativa, 2 inativa | 1 | 2 |
| meses | Tempo de contrato de 3 a 47 meses | 38 | 36 |
| chamadas | Total de 0 a 255 | 71 | 44 |
| sms | Mensagens de 0 a 522 | 5 | 34 |
| falhas | Falhas de chamada de 0 a 36 | 8 | 9 |

Os limites correspondem aos valores observados nesta amostra. O painel mostra a classe prevista, sem estimar probabilidade individual. Para testar a API diretamente em um segundo terminal no macOS ou Linux, execute

```bash
curl -X POST http://127.0.0.1:5050/prever -H 'Content-Type: application/json' -d '{"reclamacao":1,"status":2,"meses":36,"chamadas":44,"sms":34,"falhas":10}'
```

A resposta esperada é `{"classe":1,"resultado":"Cancelamento"}`.

## 5. Reproduza o treinamento no Colab

1. Entre no [Google Colab](https://colab.research.google.com/). Em **Arquivo → Fazer upload de notebook**, escolha o arquivo da pasta notebooks. Use uma sessão Python com CPU e internet.
2. Selecione **Ambiente de execução → Executar tudo**. Não é preciso montar o Drive, subir dados ou iniciar o Flask.
3. Acompanhe a carga pela URL, o tratamento dos nomes e a separação de perfis iguais. A primeira divisão reserva cerca de 20% para teste. As outras cinco dobras de validação são criadas apenas no treino.
4. Confira as 48 combinações de escala e hiperparâmetros, avaliadas em cinco dobras cada. Compare F1, precisão e recall. Observe a matriz final. Na linha dos cancelamentos, a coluna de permanência representa casos perdidos.
5. No painel de arquivos do Colab, atualize a lista e abra a pasta modelo. Baixe sinal.joblib e teste.csv se quiser guardar a execução. O repositório já inclui ambos.
6. Antes de salvar, compare os resultados com a conclusão escrita. Diferenças entre versões podem mudar as partições e o vencedor. A referência usa Python 3.12 e scikit-learn 1.8.0.

**Para reconstruir do zero**, crie uma pasta vazia com a estrutura da seção 2. Comece pelo notebook, copie os dois artefatos para modelo, instale as dependências e monte app.py. Teste a rota com curl. Depois adicione o HTML, o CSS e o JavaScript. Finalize executando a suíte e verificando os dois exemplos no navegador.

## 6. Entenda a aprovação do modelo

A árvore de profundidade 9, com mínimo de duas amostras por folha e MinMaxScaler, teve F1 médio de 77,6% na validação. A tabela resume o teste independente de 627 registros.

| Medida | Resultado | Piso do PyTest |
|---|---:|---:|
| F1 de cancelamento | 69,15% | 65% |
| Recall de cancelamento | 67,01% | 65% |
| Precisão de cancelamento | 71,43% | — |
| Acurácia | 90,75% | — |

A regra de sempre prever permanência acertaria 84,53%, mas perderia os 97 cancelamentos. O modelo sinalizou 91 clientes, acertou 65 desses alertas e deixou escapar 32 saídas. A meta de recall tolera até 35% de perdas. O F1 também penaliza falsos alertas. A margem no recall é pequena.

**Substituição segura.** Treine o candidato apenas com o treino original, mantendo as seis entradas na mesma ordem e as mesmas versões de dependências. Em uma branch, troque somente o joblib por um artefato próprio e confiável. Preserve o teste original. Rode `python -m pytest -qs`. Se qualquer teste falhar, mantenha a versão anterior. O workflow sinaliza a falha. Para bloquear merges no GitHub, configure a verificação testar como obrigatória na proteção da branch. Reinicie o servidor após uma troca aprovada, pois a carga acontece na inicialização. Evite ajustar parâmetros consultando repetidamente esse teste. Para uma nova avaliação independente, reserve dados posteriores.

## 7. Segurança e privacidade

O formulário dispensa CPF, telefone, nome e relato livre. A aplicação não salva consultas em banco. Em um cenário real, remova identificadores antes do treino, restrinja a tabela de vinculação, limite retenção e descarte combinações raras de relatórios públicos. Identificadores substituídos por códigos ainda podem permitir reidentificação. Evite dados pessoais em logs, use autenticação e transporte seguro. Nunca carregue joblib de origem desconhecida. O formato pode executar código durante a leitura. Uma revisão humana deve preceder qualquer intervenção. Dados de uma operadora estrangeira não validam o uso em seguradoras brasileiras.

## 8. Publique e confira a entrega

1. Confirme nos materiais da turma se Iranian Churn é inédito. Revise autoria, texto e resultados com suas próprias observações.
2. Instale [Git](https://git-scm.com/downloads). Em [github.com/new](https://github.com/new), crie **sinal** como público e vazio, sem gerar README. Copie a URL HTTPS do repositório.
3. Na pasta do projeto, substitua SEU_USUARIO pelo seu login e execute os comandos abaixo. Revise a lista de arquivos antes do commit. Não envie o ambiente virtual, credenciais ou dados internos.

```bash
git init -b main
git add .
git status
git commit -m "Adiciona MVP Sinal com modelo, aplicação, testes e vídeo"
git remote add origin https://github.com/SEU_USUARIO/sinal.git
git push -u origin main
```

4. Autorize o GitHub quando solicitado. No Colab, use **Arquivo → Salvar uma cópia no GitHub**, selecione o repositório, a branch main e o caminho **notebooks/Sinal.ipynb**. Se o Colab oferecer a opção, inclua o link para abrir no Colab. Depois sincronize o computador com `git pull`.
5. Confira o resultado na aba Actions. Em janela anônima, abra o repositório e o vídeo (baixe o MP4 se o GitHub não o reproduzir). Teste também `https://colab.research.google.com/github/SEU_USUARIO/sinal/blob/main/notebooks/Sinal.ipynb` com seu login no lugar do marcador.
6. Entregue a URL pública da raiz do repositório. Se preferir apresentar com sua voz, use o vídeo como roteiro. Explique o objetivo, mostre os dois perfis, a chamada POST, a matriz e os limites dos testes em até três minutos.

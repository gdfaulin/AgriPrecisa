# Instruções para o Claude: projeto AgriPrecisa

Complemento do QGIS com ferramentas de agricultura de precisão, de Gustavo Di Chiacchio Faulin (Fatec Pompeia "Shunji Nishimura"). Repositório: https://github.com/gdfaulin/AgriPrecisa

## Sobre o autor e como se comunicar

- Responder sempre em português do Brasil, em linguagem clara, sem travessões.
- O autor não é programador. **O Claude cuida de todo o git e do GitHub**; não pedir que ele rode comandos. Quando algo exigir ação dele (por exemplo, enviar o ZIP ao plugins.qgis.org), explicar passo a passo, pelo navegador.
- **Sempre fazer perguntas antes de implementar**, em formato de opções clicáveis, para entender as expectativas do autor e para sugerir melhorias. Mesmo quando o pedido parecer claro, perguntar sobre alternativas, detalhes de comportamento e melhorias possíveis antes de alterar o código.
- Regra permanente: **todo bug corrigido ganha um teste de regressão** (em `tests/` ou em `tests/integration/run_qgis_integration.py`).

## Propósito didático (vale para todos os complementos do autor)

Os complementos são usados em aula (por exemplo, Laboratório de Agricultura de Precisão) e devem **facilitar operações complexas que o autor ensina em sala**, para que os alunos assimilem os conceitos enquanto usam a ferramenta. Por isso:

- Interfaces visuais e autoexplicativas: gráficos, prévias e leitura de valores sob o cursor ajudam o aluno a ligar o número ao que vê.
- Textos que mudam com os valores reservam a altura do texto mais longo possível (`StableLabel`), e o painel de opções mostra sempre a barra de rolagem: as opções nunca sobem nem descem ao mudar um valor (pedido do autor na 2.4.0).
- Valores numéricos em campos com botões de passo (`gui/step_field.py`, desde 2.4.0): um passo fino e um grosso de cada lado, conforme as casas decimais e a amplitude (duas casas: 0,01 e 0,10; uma casa: 0,1 e 1,0 ou 0,1 e 0,5; inteiros: 1 e 5 ou 10), digitação manual (Enter aplica sem avançar o assistente) e botão ↺ para o valor recomendado. Prévias recalculadas só após uma pausa curta (`Debounce`). Não usar barras deslizantes para parâmetros que recalculam prévias (o autor pediu a troca na 2.4.0, porque as barras não respondiam na hora).
- Cada parâmetro técnico vem acompanhado de uma explicação curta, em linguagem simples, do que ele faz e de quando usar cada valor (por exemplo, potência do IDW, raio de busca, tamanho do pixel).
- Mostrar números que ajudam a interpretar o resultado (área, densidade amostral, quantidade de amostras usadas) e avisos claros quando algo está errado (SRC fora de metros).
- Botão de Ajuda em toda janela, explicando o conceito por trás da etapa, não só os campos. **Sempre que possível, além da explicação e das dicas, incluir exemplos ilustrativos**: casos com números reais de campo (por exemplo, café com 3,5 m de espaçamento) e figuras esquemáticas. As figuras ficam em `agriprecisa/help/[idioma]/`, desenhadas por `scripts/make_help_figures.py` (uma versão por idioma) e exibidas por `<img src="arquivo.png">` na janela de Ajuda (`HelpDialog`, não modal e com rolagem).
- Seguir o layout e o padrão das ferramentas nativas do QGIS, para o aluno reconhecer a interface.
- Ao propor uma mudança, avaliar e comentar como ela ajuda (ou atrapalha) o entendimento dos alunos.

## Estrutura

```
agriprecisa/                pasta do complemento (é o que vai no ZIP)
  metadata.txt              versão, changelog, metadados do repositório do QGIS
  core/idw_math.py          matemática pura, sem QGIS (IDW com mínimo e máximo de vizinhas, cobertura, validação cruzada; testada com pytest)
  core/pipeline.py          fluxo IDW (retângulo + 100 m) > células inteiras (só ID 1..n) > estatística zonal (média; célula sem centro de pixel usa o pixel do centro) > recorte > médias em um arquivo (Interpolados.shp) ou um por atributo, e Grade Padrão só com a grade (2.4.0)
  core/mdt_math.py          MDT e altura de plantas em culturas em linhas: matemática pura (abertura morfológica, filtro por declividade de Vosselman, correção de declividade, remoção de sulcos, solo, suavização, máscara e manchas de planta, detecção do espaçamento, valores por cultura; testada com pytest)
  core/batch_export.py      nomes dos arquivos da exportação em lote para shapefile: [camada][sufixo].shp, nomes repetidos com _2, Manter ambos (2.5.0)
  core/compat.py            constantes compatíveis com QGIS 3.x e 4.x
  core/paths.py             pasta de saída padrão, nomes de arquivos (Grade Padrão, Interpolados, um por atributo), arquivos existentes (próximo sufixo livre) e campos Shapefile
  gui/existing_files.py     aviso de arquivos existentes das duas ferramentas: Substituir, Manter ambos (_2, _3...) ou Voltar
  gui/idw_wizard.py         assistente em 4 etapas (Etapas 1 e 2 com painel fixo de explicação à direita)
  gui/params_page.py        Etapa 3: P, raio em Avançado, vizinhas na tabela, ajuste automático
  gui/widgets.py            prévia do mapa
  gui/cv_dialog.py          tabela de erro da validação cruzada
  gui/step_field.py         campo numérico com botões de passo fino e grosso, botão ↺ e Debounce da prévia (2.4.0)
  gui/mdt_wizard.py         assistente do MDT em 4 etapas: MDS/RGB e medição do espaçamento; prévia do MDT com perfil (método, fator, tolerância, declividade, remoção de sulcos), MDT do talhão inteiro ao lado do MDS (cinza ou RdYlGn) e valores sob o cursor; nas Etapas 2 e 3 os desenhos ficam fixos à esquerda e os campos com explicações num painel rolável à direita (split_visual); textos explicativos com altura fixa do texto mais longo (StableLabel), para as opções não se moverem; máscara de planta sobre o RGB (altura mínima, transparência); camadas de saída com pasta, prefixo, caminho e nome. Ajuda com exemplos e figuras (HelpDialog). Zoom (recortes de 30 a 3,75 m) e arraste nas Etapas 1 a 3. Páginas com rolagem e janela ajustada à tela
  processing_provider/      provedor e algoritmos da Caixa de Ferramentas (alg_idw_grid.py; alg_dtm_rows.py = MDT e altura de plantas, menu Raster > AgriPrecisa; alg_batch_shapefile.py = Reprojetar e exportar camadas para shapefile, grupo Utilidades, só na Caixa de Ferramentas, pergunta Manter ambos/Substituir/Cancelar no prepareAlgorithm, que roda na linha principal)
  i18n.py                   textos em pt, en e es (toda chave nos três idiomas)
  help/[pt|en|es]/          figuras da Ajuda do MDT (PNG; regenerar com scripts/make_help_figures.py)
tests/                      testes pytest (sem QGIS)
tests/integration/          teste de ponta a ponta com QGIS real
scripts/build_zip.py        gera dist/agriprecisa-<versão>.zip
docs/GUIA_PUBLICACAO.md     guia para o autor
```

## Fluxo para cada nova versão (automação do git)

### 1. Preparar o repositório
- Anexar com permissão de envio: `add_repo` com owner `gdfaulin`, repo `AgriPrecisa`, access `push`.
- Clonar uma única vez: `git clone --depth 1 https://github.com/gdfaulin/agriprecisa /home/claude/agriprecisa`.
- Antes de criar o ramo: `git fetch origin main` e partir de `origin/main`.

### 2. Implementar
- Textos novos sempre via `tr("chave")` com a chave nos três idiomas em `i18n.py`.
- Números exibidos ao usuário com `fmt()` (separadores conforme o idioma).
- Constantes do QGIS que mudaram entre 3.x e 4.x vão em `core/compat.py`.

### 3. Versão
- Aumentar `version=` em `agriprecisa/metadata.txt` (maior.menor.correção). O plugins.qgis.org recusa versão repetida.
- Acrescentar linha no topo de `changelog=` (metadata.txt, em inglês) e em `CHANGELOG.md`.

### 3b. Atualizar a Ajuda (obrigatório em toda versão)
- Revisar **todos** os textos de Ajuda em `i18n.py`, nos três idiomas: `help_page1` a `help_page4` (botão Ajuda de cada etapa), os textos `*_more` (links "Saiba mais"), `alg_help` (Ajuda do IDW na Caixa de Ferramentas), `mdt_help` (Ajuda do MDT na Caixa de Ferramentas), `mdt_help_page1` a `mdt_help_page4` (assistente do MDT), `bx_help` (Ajuda da exportação em lote para shapefile) e os textos explicativos das barras (`mdt_w2_*_low/mid/high`, `mdt_w2_slope_*`, `mdt_w3_height_*`).
- Atualizar o que a nova versão mudou: novos campos, valores padrão, limites, nomes de botões e de arquivos.
- Acrescentar ou atualizar exemplos com números e, quando ajudar, figuras (`scripts/make_help_figures.py`). Tags permitidas nos textos: b, i, br, ul, li, sub, sup, a, h3, img (teste `test_help_texts_use_only_known_html_tags`); toda figura citada precisa existir nos três idiomas (`test_help_figures_exist_in_every_language`).
- Não usar `<` e `>` em nomes de exemplo (o QGIS interpreta como marcação); usar colchetes, por exemplo `[contorno]`.
- Depois da revisão, definir `HELP_REVIEWED_VERSION` em `i18n.py` igual à nova versão. O teste `test_help_reviewed_for_this_version` falha enquanto isso não for feito.

### 4. Testar (obrigatório antes de publicar)
- `python3 -m pytest -q tests`
- Teste com QGIS real. Se o QGIS não estiver instalado na sessão:
  `DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends python3-qgis qgis-providers python3-gdal`
  O QGIS do Ubuntu usa o `python3.12`, não o `python3` padrão.
- `QT_QPA_PLATFORM=offscreen python3.12 -W ignore tests/integration/run_qgis_integration.py` deve terminar com `ALL INTEGRATION CHECKS PASSED`.
- Gerar o ZIP com `python3 scripts/build_zip.py`, extrair em pasta limpa e rodar o teste de integração contra o ZIP extraído.
- Para mostrar telas ao autor: `AGRIPRECISA_SHOT=/caminho/tela.png` no teste de integração salva uma captura do assistente do IDW; `AGRIPRECISA_MDT_SHOT=/pasta` salva as quatro etapas do assistente do MDT.

### 5. Publicar no GitHub
- Ramo: `versao-X.Y.Z`. Commit em português, terminando com as linhas de atribuição da sessão.
- Não versionar `dist/`, `__pycache__/` nem `.pytest_cache/` (estão no `.gitignore`).
- `git push -u origin versao-X.Y.Z`
- **O GraphQL do GitHub não funciona nesta sessão** (`gh pr create` falha). Usar a API REST:
  - abrir PR: `gh api repos/gdfaulin/agriprecisa/pulls -f base=main -f head=versao-X.Y.Z -f title="Versão X.Y.Z: ..." -F body=@corpo.md`
  - mesclar: `gh api -X PUT repos/gdfaulin/agriprecisa/pulls/<n>/merge -f merge_method=merge -f commit_title="Versão X.Y.Z (#<n>)"`
- O autor pediu publicação automática: abrir e mesclar o PR sem esperar aprovação, depois dos testes passarem.
- **Releases do GitHub não são permitidas nesta sessão** (HTTP 403). Não tentar; entregar o ZIP ao autor pelo chat.

### 6. Entregar ao autor
- Enviar `agriprecisa-X.Y.Z.zip` pelo chat e dizer em uma linha o que mudou.
- Lembrar que o envio ao plugins.qgis.org é feito por ele: página do AgriPrecisa > **Add version** > escolher o ZIP (Etapa 4 e 5 do guia).
- Atualizar `docs/GUIA_PUBLICACAO.md` se o processo mudar.

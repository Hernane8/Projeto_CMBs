# Análise de imagens SWI e candidatos a micro-hemorragias cerebrais (CMBs)

## 1. Visão geral

Este repositório reúne os códigos utilizados em duas frentes do projeto:

1. **Caracterização das imagens e calibração da ferramenta CMB_labeler**, incluindo a comparação de imagens SWI dos grupos HC, 7T e BD e a avaliação de diferenças nas distribuições de intensidade e na resolução espacial.
2. **Análise dos candidatos a CMBs em pacientes submetidos à radioterapia**, incluindo controle de qualidade dos arquivos NIfTI, identificação de componentes conectados, caracterização espacial e volumétrica, associação com o PTV e com o mapa de dose, correspondência espacial entre os períodos pré e pós-RT e análises estatísticas.

As análises foram desenvolvidas principalmente em Python, com execução no Google Colab. Os arquivos de imagem utilizados são volumes NIfTI (`.nii` ou `.nii.gz`).

> **Importante:** os resultados do detector são denominados *candidatos a CMBs*. A identificação computacional, isoladamente, não equivale à confirmação radiológica de cada micro-hemorragia.

---

## 2. Estrutura recomendada do repositório

```text
Projeto_CMBs/
│
├── README.md
├── requirements.txt
│
├── 01_Caracterizacao_Imagens/
│   └── histograma7tbdhc.py
│
├── 02_Controle_Orientacao/
│   └── codrot_swi_corrz_refley.py
│
├── 03_Analise_Pacientes/
│   └── analise_final_dos_cmbs.py
│
├── 04_Resultados/
│   ├── tabelas/
│   ├── figuras/
│   └── relatorios/
│
└── 05_Documentacao/
    └── notas_metodologicas.md
```

A estrutura acima é uma sugestão de organização. Os nomes dos arquivos podem ser ajustados no GitHub, desde que os links e as instruções deste documento sejam atualizados.

### Arquivos recebidos e versões duplicadas

Foram recebidos os seguintes scripts:

- `histograma7tbdhc.py`
- `codrot(swi_corrz+refley).py`
- `codrot(swi_corrz+refley)(1).py`
- `análise_final_dos_cmbs.py`
- `análise_final_dos_cmbs(1).py`

Os arquivos com sufixo `(1)` são cópias idênticas das respectivas versões sem o sufixo. Para evitar duplicação no repositório, recomenda-se manter apenas uma cópia de cada script, preservando os arquivos originais fora do GitHub como backup, se necessário.

Os scripts correspondem a exportações de notebooks do Google Colab. Caso sejam disponibilizados como notebooks `.ipynb`, recomenda-se manter também uma versão `.py` apenas se isso for útil para revisão ou execução automatizada.

---

# PARTE I — CARACTERIZAÇÃO DAS IMAGENS

## 3. Comparação dos histogramas dos grupos HC, 7T e BD

**Arquivo:** `histograma7tbdhc.py`

### 3.1. Objetivo

Caracterizar e comparar as distribuições de intensidade das imagens SWI dos grupos HC, 7T e BD. A análise foi desenvolvida para investigar diferenças de intensidade e resolução espacial entre os conjuntos de imagens, fornecendo subsídios para a adaptação de uma ferramenta originalmente desenvolvida para imagens adquiridas em 7 T às imagens disponíveis em 3 T.

### 3.2. Organização e leitura dos dados

O script utiliza três diretórios, um para cada grupo:

- `HC/`
- `7T/`
- `BD/`

Os volumes NIfTI são localizados nas respectivas pastas e carregados com NiBabel. A função `get_fdata()` é utilizada para obter os dados em ponto flutuante, aplicando a escala definida no cabeçalho NIfTI quando existente.

Os valores são reorganizados em vetores unidimensionais para o cálculo das estatísticas e dos histogramas. São removidos valores não finitos (`NaN` e infinitos), enquanto os voxels de intensidade zero são mantidos nas análises dos histogramas originais.

### 3.3. Estatísticas de intensidade

Para cada imagem, são calculadas:

- número de voxels válidos;
- número de intensidades distintas;
- valores mínimo e máximo;
- média e mediana;
- desvio-padrão e variância;
- assimetria (*skewness*);
- curtose (*kurtosis*).

As estatísticas são organizadas por imagem e resumidas por grupo, utilizando média e desvio-padrão entre as imagens.

### 3.4. Caracterização da resolução espacial

A partir dos espaçamentos indicados no cabeçalho NIfTI, são obtidos:

- dimensões dos voxels nos eixos X, Y e Z;
- área do pixel no plano XY;
- volume físico do voxel.

Essas medidas permitem comparar a resolução espacial dos grupos, independentemente da distribuição de intensidade.

### 3.5. Investigação da escala dos arquivos 7T

O script contém uma etapa diagnóstica específica para os arquivos do grupo 7T. Nela, são comparados os valores armazenados originalmente no arquivo com os valores após a aplicação da escala do cabeçalho NIfTI.

São inspecionados o tipo de dado, `bitpix`, `scl_slope`, `scl_inter`, valores mínimo e máximo, média e número de valores únicos. Essa etapa é diagnóstica e não deve ser confundida com uma normalização de intensidade.

### 3.6. Histogramas de intensidade original

São construídos histogramas com 256 intervalos (*bins*). A frequência pode ser expressa relativamente, permitindo comparar imagens com diferentes números de voxels.

Imagens constantes — isto é, imagens com menos de dois valores de intensidade distintos — são identificadas. Pela configuração do script, elas podem ser mantidas nos resumos estatísticos, mas excluídas dos histogramas comparativos.

A exclusão de imagens constantes não implica remover os voxels de intensidade zero das demais imagens.

### 3.7. Normalização min–max individual

Como análise complementar, cada imagem é normalizada individualmente para o intervalo [0, 1], utilizando seus próprios valores mínimo e máximo:

\[
I_{\mathrm{norm}} = \frac{I-I_{\min}}{I_{\max}-I_{\min}}
\]

Essa operação transforma as intensidades de cada imagem. Portanto, é diferente da normalização da frequência do histograma.

Imagens constantes precisam ser tratadas separadamente, pois o denominador da expressão é zero.

### 3.8. Transformação logarítmica

Também é aplicada a transformação:

\[
I_{\log} = \log_{10}(I+1)
\]

O acréscimo de 1 permite incluir valores iguais a zero. Os histogramas transformados são apresentados com escalas linear e logarítmica no eixo de frequência, para facilitar a visualização de regiões com frequências muito diferentes.

### 3.9. Saídas

O script gera tabelas e figuras relacionadas a:

- estatísticas individuais das imagens;
- resumo estatístico por grupo;
- resolução espacial;
- histogramas de intensidade original;
- histogramas após normalização min–max;
- histogramas após transformação logarítmica;
- proporção de voxels com intensidade zero e estatísticas das intensidades não nulas.

Os arquivos tabulares são exportados em CSV no diretório `resultados_hist`.

---

# PARTE II — CONTROLE DE ORIENTAÇÃO DAS IMAGENS E MÁSCARAS

## 4. Verificação de orientação e correspondência entre SWI e máscaras

**Arquivo:** `codrot(swi_corrz+refley).py`

### 4.1. Objetivo

Inspecionar a correspondência espacial e visual entre imagens SWI escaladas e máscaras de candidatos a CMBs. O script foi desenvolvido para investigar possíveis diferenças de orientação entre os volumes e testar transformações de eixos antes da preparação dos arquivos para análise.

### 4.2. Extração e identificação dos arquivos

O script verifica a integridade de um arquivo ZIP, extrai seu conteúdo e localiza arquivos NIfTI. Em seguida, separa:

- imagens SWI escaladas, identificadas pelo termo `scaled` no nome;
- máscaras de CMBs, identificadas pelo termo `cmbseg`.

A associação entre imagem e máscara é realizada por identificadores derivados dos nomes dos arquivos e pelo diretório de origem, reduzindo o risco de associar arquivos de exames diferentes.

### 4.3. Verificação geométrica

Para cada par identificado, são comparados:

- dimensões dos volumes;
- espaçamento dos voxels;
- matriz affine;
- códigos de orientação obtidos a partir da matriz affine.

Essa verificação permite detectar inconsistências geométricas que podem comprometer a sobreposição entre uma imagem e sua máscara.

### 4.4. Inspeção visual

O script carrega imagens SWI e máscaras e compara cortes axiais. São avaliadas diferentes possibilidades de inversão dos eixos, incluindo:

- inversão simultânea dos eixos X e Y, equivalente a uma rotação de 180° no plano correspondente;
- inversão da ordem dos cortes no eixo Z.

As máscaras também são visualizadas sobre a imagem SWI para verificar se as marcações permanecem alinhadas após a transformação considerada.

### 4.5. Processamento e exportação

O script contém uma etapa de organização dos pares de imagens e máscaras e preparação de arquivos corrigidos em uma pasta de saída.

**Atenção metodológica:** inverter os dados de um array com `numpy.flip` e manter inalterada a matriz affine não garante, por si só, que a orientação espacial do NIfTI esteja correta. Uma transformação espacial deve ser representada de forma consistente nos dados e no cabeçalho. Portanto, as inversões testadas neste script devem ser consideradas procedimentos de inspeção e correção em avaliação; antes de reutilizar os arquivos exportados, é necessário confirmar a orientação no referencial físico e a sobreposição com as imagens de referência.

### 4.6. Saídas

- listagem dos pares SWI–máscara;
- diagnóstico de dimensões, espaçamentos e matrizes affine;
- visualizações comparativas de cortes;
- arquivos NIfTI preparados na pasta de saída, conforme a etapa de processamento executada.

---

# PARTE III — ANÁLISE DOS PACIENTES SUBMETIDOS À RADIOTERAPIA

## 5. Análise integrada dos candidatos a CMBs

**Arquivo:** `análise_final_dos_cmbs.py`

### 5.1. Objetivo geral

Realizar o processamento integrado das imagens e máscaras corregistradas de pacientes submetidos à radioterapia, caracterizando os candidatos a CMBs nos períodos pré e pós-RT e investigando sua distribuição espacial em relação ao PTV e à dose acumulada.

### 5.2. Amostra e organização dos dados

O script foi estruturado para processar 16 pacientes:

`IC_p16`, `IC_p18`, `IC_p22`, `IC_p24`, `IC_p30`, `IC_p33`, `IC_p38`, `IC_p4`, `IC_p41`, `IC_p42`, `IC_p45`, `IC_p47`, `IC_p6`, `IC_p7`, `IC_p8` e `IC_p9`.

Os arquivos são organizados em diretórios individuais por paciente. Para cada indivíduo, são identificados:

- imagem SWI pós-RT, utilizada como referência espacial;
- máscara de candidatos pré-RT;
- máscara de candidatos pós-RT;
- mapa de dose acumulada;
- máscara do PTV.

O script utiliza arquivos previamente corregistrados no espaço de referência da SWI pós-RT.

### 5.3. Inspeção dos arquivos NIfTI

Antes das análises, são extraídas informações dos cabeçalhos NIfTI:

- dimensões;
- espaçamento dos voxels;
- orientação;
- matriz affine;
- volume físico do voxel.

As dimensões e matrizes affine dos arquivos são comparadas com as da imagem de referência. Também são inspecionados os valores presentes nas máscaras e no mapa de dose, incluindo a verificação de valores finitos e da natureza binária das máscaras.

Essas verificações são importantes porque a comparação voxel a voxel e a extração dos valores de dose pressupõem que os volumes estejam no mesmo espaço e tenham geometria compatível.

### 5.4. Diagnóstico das máscaras e comparação de conectividades

As máscaras são convertidas em representações binárias pela condição `dados > 0`.

O script compara três definições de conectividade tridimensional:

- **Conectividade 6:** voxels que compartilham uma face;
- **Conectividade 18:** voxels que compartilham uma face ou uma aresta;
- **Conectividade 26:** voxels que compartilham uma face, aresta ou vértice.

A comparação permite avaliar como a escolha da vizinhança altera o número de componentes identificados. Para a caracterização subsequente dos candidatos, foi adotada conectividade 26.

### 5.5. Identificação dos componentes conectados

A identificação dos candidatos é realizada com `scipy.ndimage.label`, utilizando uma estrutura tridimensional de conectividade 26.

Cada componente conectado da máscara binária recebe um identificador próprio. São calculados:

- identificador do componente;
- número de voxels;
- volume físico;
- centroide espacial.

Os mapas de rótulos são salvos em arquivos NIfTI, preservando a geometria espacial da imagem de entrada. São gerados mapas separados para os períodos pré e pós-RT.

### 5.6. Cálculo do volume

O volume físico de cada componente é obtido pelo produto entre seu número de voxels e o volume de um voxel.

Para os cálculos finais, o volume do voxel é obtido a partir da matriz affine:

\[
V_{\mathrm{voxel}} =
\left|\det(A_{3\times3})\right|
\]

em que \(A_{3\times3}\) corresponde à parte da matriz affine que descreve a transformação espacial dos eixos do voxel.

O volume do componente é:

\[
V_{\mathrm{componente}} =
N_{\mathrm{voxels}}\times V_{\mathrm{voxel}}
\]

O script também contém uma etapa exploratória com valor aproximado fixo para o volume do voxel. Esse valor não deve ser confundido com o cálculo geométrico individual baseado na affine, que é a referência para os resultados finais.

### 5.7. Classificação geométrica em relação ao PTV

Para cada componente, é calculada a quantidade de voxels que coincide com a máscara do PTV. A proporção de sobreposição é:

\[
\mathrm{Sobreposição}(\%) =
\frac{N_{\mathrm{voxels\ no\ PTV}}}
{N_{\mathrm{voxels\ do\ componente}}}
\times 100
\]

A classificação é definida por:

- **Dentro do PTV:** pelo menos 50% dos voxels do candidato estão no interior do PTV;
- **Fora do PTV:** menos de 50% dos voxels do candidato estão no interior do PTV.

O PTV é tratado como uma região geométrica. Portanto, a classificação dentro/fora não equivale a uma classificação por faixa de dose.

### 5.8. Extração dos valores de dose

O mapa de dose é amostrado nos voxels pertencentes a cada componente. São calculadas:

- dose média;
- dose mínima;
- dose máxima.

Os valores são expressos em Gy. A dose média do componente é utilizada como medida principal nas análises por faixa de dose.

Para os candidatos pré-RT, a dose extraída corresponde à dose posteriormente administrada àquela localização anatômica durante a radioterapia; não representa dose recebida antes da aquisição pré-RT.

### 5.9. Tabelas descritivas e comparação pré/pós-RT

Os componentes são organizados por paciente, período e classificação em relação ao PTV. São calculados o número de candidatos, volume médio e estatísticas das doses.

A variação das contagens é calculada por:

\[
\Delta N = N_{\mathrm{pós-RT}}-N_{\mathrm{pré-RT}}
\]

As comparações são realizadas separadamente para candidatos dentro e fora do PTV. Também é examinada a diferença entre as variações observadas nas duas regiões.

Grupos sem candidatos são representados por contagem igual a zero nas tabelas de frequência. Entretanto, valores ausentes de dose ou volume não devem ser substituídos por zero, pois não existe medida de dose de um componente inexistente.

### 5.10. Análise estatística das contagens

O paciente é considerado a unidade independente da análise. As comparações pré/pós são pareadas, pois as duas observações pertencem ao mesmo indivíduo.

São utilizados:

- **Shapiro–Wilk:** avaliação da normalidade das diferenças individuais;
- **teste t pareado:** comparação da média das diferenças entre duas condições relacionadas;
- **teste de Wilcoxon pareado:** abordagem não paramétrica complementar para diferenças pareadas;
- **intervalo de confiança de 95%:** quantificação da precisão da diferença média estimada pelo teste t.

O teste de normalidade é aplicado às diferenças pareadas, e não às distribuições originais de cada período isoladamente.

### 5.11. Correspondência espacial entre candidatos pré e pós-RT

A correspondência espacial é investigada por diferentes medidas:

1. **Sobreposição voxel a voxel:** identifica componentes que compartilham voxels entre os períodos.
2. **Distância entre centroides:** calcula a distância euclidiana entre os centroides dos componentes em coordenadas físicas.
3. **Menor distância entre voxels:** calcula a menor separação espacial entre os voxels de dois componentes.
4. **Proximidade de até 3 mm:** identifica pares cuja menor distância entre voxels é igual ou inferior a 3 mm.
5. **Agrupamento espacial:** organiza as relações entre componentes pré e pós-RT em grupos conectados por proximidade.

Um componente pode participar de mais de um par de proximidade. Portanto, o número de pares não deve ser interpretado como número de candidatos únicos.

A ausência de sobreposição voxel a voxel ou de proximidade dentro do limiar adotado não demonstra, isoladamente, desaparecimento ou surgimento biológico de uma micro-hemorragia.

### 5.12. Seleção dos candidatos exclusivos do pós-RT

São selecionados como **candidatos exclusivos do pós-RT pelo critério de ausência de sobreposição voxel a voxel** os componentes pós-RT que não compartilham voxels com nenhum componente pré-RT do mesmo paciente.

Essa definição é operacional e espacial. Não equivale à confirmação de que os candidatos surgiram biologicamente após a radioterapia.

### 5.13. Distribuição por faixas de dose

A dose média de cada candidato exclusivo do pós-RT é classificada em sete intervalos:

- 0–<10 Gy;
- 10–<20 Gy;
- 20–<30 Gy;
- 30–<40 Gy;
- 40–<50 Gy;
- 50–<60 Gy;
- 60–<70 Gy.

São calculadas as frequências absolutas e relativas por intervalo, a dose média em cada faixa e a distribuição por paciente.

As contagens representam componentes, e não voxels. Como não há normalização pelo volume de tecido cerebral em cada faixa de dose, essas frequências não estimam densidade de candidatos ou risco por unidade de volume.

### 5.14. Cruzamento entre faixa de dose e classificação no PTV

Os candidatos exclusivos do pós-RT são associados à sua classificação geométrica no PTV, utilizando o critério de sobreposição de pelo menos 50%.

É construída uma tabela de contingência entre as sete faixas de dose e as categorias dentro/fora do PTV. São calculadas frequências absolutas e proporções.

Essa análise é descritiva. A localização fora do PTV não significa necessariamente dose zero ou baixa dose, pois regiões externas ao volume-alvo podem receber dose devido à distribuição espacial do plano de radioterapia.

### 5.15. Comparação descritiva das doses dentro e fora do PTV

Para os candidatos exclusivos do pós-RT, as doses médias dos componentes são resumidas separadamente nas categorias dentro e fora do PTV.

São calculados número de candidatos, média, desvio-padrão, mediana, quartis, intervalo interquartil e valores mínimo e máximo.

Essa comparação inicial é descritiva. Os candidatos individuais não são tratados como observações independentes para inferência estatística, pois vários componentes pertencem ao mesmo paciente.

### 5.16. Comparação pareada por paciente das doses médias

Para cada paciente com candidatos nas duas categorias, são calculadas:

- dose média dos candidatos dentro do PTV;
- dose média dos candidatos fora do PTV;
- diferença entre as médias (dentro menos fora).

Pacientes sem candidatos em uma das categorias são documentados e não são incluídos artificialmente na comparação pareada.

A análise utiliza Shapiro–Wilk sobre as diferenças, teste t pareado, teste de Wilcoxon pareado e intervalo de confiança de 95% para a diferença média.

O gráfico de linhas pareadas representa cada paciente por uma linha que conecta sua dose média dentro e fora do PTV.

### 5.17. Validações e conferências

O script inclui verificações para:

- identificação dos arquivos esperados por paciente;
- compatibilidade de dimensões e matrizes affine;
- presença de valores finitos nos mapas de dose;
- natureza binária das máscaras;
- correspondência entre máscaras e mapas de rótulos;
- consistência entre o número de componentes e os registros tabulares;
- soma das contagens por período, paciente e faixa de dose;
- disponibilidade de dados para as comparações pareadas.

---

## 6. Resultados e arquivos derivados

Os códigos geram tabelas, mapas de rótulos, figuras e arquivos compactados. A organização final dos resultados deve separar:

- **dados intermediários:** mapas de rótulos e tabelas utilizadas nas etapas seguintes;
- **resultados tabulares:** CSV e planilhas com características dos componentes e estatísticas;
- **figuras:** histogramas, gráficos de distribuição por dose, gráficos de composição dentro/fora do PTV e gráficos pareados;
- **relatórios:** documentos utilizados para descrever e interpretar os resultados.

Os resultados clínicos e as imagens dos pacientes devem permanecer em ambiente de armazenamento autorizado e não devem ser publicados em repositório público.

---

## 7. Bibliotecas e ambiente computacional

As bibliotecas identificadas nos scripts incluem:

- `numpy` — operações numéricas e manipulação de arrays;
- `nibabel` — leitura e escrita de imagens NIfTI;
- `pandas` — organização e análise de tabelas;
- `scipy` — processamento de componentes conectados, cálculos científicos e testes estatísticos;
- `matplotlib` — visualização e geração de gráficos;
- `pathlib`, `zipfile` e `shutil` — organização, extração e cópia de arquivos.

O código de histogramas também utiliza funções estatísticas de `scipy.stats`.

### Instalação básica

Em um ambiente Python local:

```bash
pip install numpy nibabel pandas scipy matplotlib
```

No Google Colab, o Google Drive é montado por meio de `google.colab.drive`. Os caminhos absolutos presentes nos scripts originais devem ser adaptados à estrutura de pastas do usuário.

> O arquivo `requirements.txt` deve ser conferido e fixado com as versões efetivamente utilizadas antes de uma publicação destinada à reprodução estrita dos resultados.

---

## 8. Sequência recomendada de execução

A sequência depende do objetivo:

### Para caracterização de intensidade

1. Organizar as imagens nas pastas `HC`, `7T` e `BD`.
2. Executar `histograma7tbdhc.py`.
3. Conferir os resumos CSV, as imagens constantes e as figuras geradas.

### Para inspeção de orientação

1. Disponibilizar o ZIP com as imagens SWI escaladas e máscaras correspondentes.
2. Executar `codrot(swi_corrz+refley).py`.
3. Conferir os pares identificados, dimensões, espaçamentos, affine e sobreposição visual.
4. Validar a orientação física dos arquivos de saída antes de utilizá-los em outras análises.

### Para análise dos pacientes

1. Organizar os arquivos corregistrados por paciente.
2. Executar `análise_final_dos_cmbs.py`.
3. Conferir as tabelas de geometria e auditoria.
4. Conferir os mapas de rótulos e a correspondência com as máscaras binárias.
5. Conferir a tabela de candidatos e a extração dos valores de dose.
6. Conferir as tabelas de correspondência espacial, candidatos exclusivos e faixas de dose.
7. Conferir as análises estatísticas e os gráficos finais.

---

## 9. Considerações metodológicas e limitações

1. **Candidatos não equivalem a CMBs confirmadas:** os componentes identificados computacionalmente devem ser denominados candidatos a CMBs até que haja validação radiológica.
2. **Correspondência espacial:** ausência de sobreposição entre máscaras não comprova surgimento ou desaparecimento biológico de uma lesão.
3. **PTV e dose são conceitos distintos:** o PTV é uma estrutura geométrica; a dose varia espacialmente e pode estar presente fora do PTV.
4. **Contagens por faixa de dose:** não representam densidade ou risco sem normalização pelo volume de tecido em cada faixa.
5. **Dependência entre candidatos:** vários candidatos pertencem ao mesmo paciente. Por isso, os testes inferenciais comparativos devem considerar o paciente como unidade independente.
6. **Comparações pareadas incompletas:** pacientes sem observações nas duas condições não devem ser imputados para testes pareados; sua ausência deve ser documentada.
7. **Múltiplas comparações:** os resultados de várias análises devem ser interpretados considerando a possibilidade de multiplicidade de testes.
8. **Orientação NIfTI:** qualquer inversão ou rotação dos dados deve ser acompanhada de atualização coerente da geometria espacial e de validação no referencial físico.
9. **Reprodutibilidade:** os caminhos locais e as versões de bibliotecas precisam ser adaptados e documentados para cada ambiente.

---

## 10. Privacidade e disponibilização dos dados

Este repositório deve priorizar a disponibilização dos códigos e da documentação. Imagens médicas, máscaras, mapas de dose, identificadores clínicos e outros dados potencialmente identificáveis não devem ser publicados em repositório público.

Para permitir a reprodução sem expor dados sensíveis, podem ser disponibilizados:

- exemplos sintéticos;
- estrutura esperada de diretórios;
- nomes genéricos de arquivos;
- instruções para configuração dos caminhos;
- tabelas e figuras devidamente anonimizadas, quando autorizadas.

---

## 11. Referências principais

- **CMB_labeler — LupoLab-UCSF:** https://github.com/LupoLab-UCSF/CMB_labeler
- **NiBabel:** https://nipy.org/nibabel/
- **SciPy:** https://scipy.org/
- **NumPy:** https://numpy.org/
- **Pandas:** https://pandas.pydata.org/
- **Matplotlib:** https://matplotlib.org/


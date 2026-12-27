

# ============================================================
# CÉLULA 1 — MONTAR O GOOGLE DRIVE
# ============================================================

from google.colab import drive

# Monta o Google Drive no ponto padrão do Google Colab.
# IMPORTANTE:
# Não colocar aqui o caminho da pasta "Imagens_Histograma".
# O mountpoint deve ser apenas /content/drive.
drive.mount('/content/drive')

# ============================================================
# CÉLULA 2 — CONFIGURAÇÃO DAS PASTAS
# ============================================================

from pathlib import Path

# Pasta principal onde estão as três pastas:
#
# Imagens_Histograma/
# ├── HC/
# ├── 7T/
# └── BD/
#
BASE_DIR = Path(
    "/content/drive/MyDrive/Documentos ICs_(Hernane)/3° IC/Imagens_Histograma"
)

# As imagens estão diretamente dentro de BASE_DIR,
# organizadas nas subpastas HC, 7T e BD.
IMAGENS_DIR = BASE_DIR

# Pasta onde serão armazenados todos os resultados.
OUTPUT_DIR = BASE_DIR / "resultados_hist"

# Cria a pasta de resultados caso ela ainda não exista.
# parents=True permite criar também pastas intermediárias,
# se necessário.
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Nomes dos três grupos que serão analisados.
GRUPOS = ["HC", "7T", "BD"]

print("Pasta principal:")
print(BASE_DIR)

print("\nPasta existe?")
print(BASE_DIR.exists())

print("\nPasta de resultados:")
print(OUTPUT_DIR)

# ============================================================
# CÉLULA 3 — VERIFICAR AS PASTAS E LOCALIZAR AS IMAGENS
# ============================================================

for grupo in GRUPOS:

    pasta = IMAGENS_DIR / grupo

    print("\n" + "=" * 60)
    print(f"GRUPO: {grupo}")
    print("=" * 60)

    print("Pasta:")
    print(pasta)

    print("Existe?")
    print(pasta.exists())

    if not pasta.exists():
        print("⚠️ Pasta não encontrada.")
        continue

    # Procurar arquivos NIfTI:
    # .nii
    # .nii.gz
    arquivos = sorted(pasta.glob("*.nii*"))

    print(f"\nNúmero de imagens encontradas: {len(arquivos)}")

    for arquivo in arquivos:
        print("  →", arquivo.name)

# ============================================================
# CÉLULA 4 — IMPORTAÇÃO DAS BIBLIOTECAS
# ============================================================

import numpy as np
import nibabel as nib
import pandas as pd
import matplotlib.pyplot as plt

from scipy.stats import skew, kurtosis

print("Bibliotecas carregadas com sucesso.")

# ============================================================
# CÉLULA 5 — CONFIGURAÇÕES DA ANÁLISE
# ============================================================

# Número de intervalos (bins) utilizados nos histogramas.
N_BINS = 256

# ------------------------------------------------------------
# Normalizar o HISTOGRAMA para frequência relativa.
#
# ATENÇÃO:
# Isso NÃO normaliza as intensidades da MRI.
#
# Exemplo:
# intensidade 500 continua sendo 500.
#
# Apenas a frequência é normalizada, permitindo comparar
# imagens com diferentes números de voxels.
# ------------------------------------------------------------
NORMALIZAR_HISTOGRAMA = True

# ------------------------------------------------------------
# Número mínimo de valores distintos para considerar que uma
# imagem possui uma distribuição de intensidade útil para a
# análise de histogramas.
#
# Imagens com apenas um valor, por exemplo:
#
# min = mediana = max = 1
#
# serão identificadas como "constantes".
# ------------------------------------------------------------
MIN_VALORES_UNICOS = 2

# ------------------------------------------------------------
# Se True, imagens constantes serão mantidas no resumo geral,
# mas não serão utilizadas nos histogramas comparativos.
#
# Isso evita que uma imagem que contém apenas um único valor
# de intensidade distorça a comparação das distribuições.
# ------------------------------------------------------------
EXCLUIR_CONSTANTES_DOS_HISTOGRAMAS = True

# ============================================================
# CÉLULA 6 — CARREGAR IMAGEM NIfTI
# ============================================================

def carregar_imagem(caminho):

    # Carrega o arquivo NIfTI.
    img = nib.load(str(caminho))

    # get_fdata() transforma os dados em valores numéricos
    # aplicando, quando existente, a escala definida no
    # cabeçalho NIfTI.
    #
    # float32 reduz o uso de memória em relação a float64.
    data = img.get_fdata(dtype=np.float32)

    return img, data

# ============================================================
# CÉLULA 7 — EXTRAÇÃO DOS VOXELS
# ============================================================

def obter_valores(data):

    # Transforma a matriz 3D em um vetor 1D.
    #
    # Exemplo:
    # (256, 256, 150)
    #
    # vira:
    # (9830400,)
    valores = data.ravel().astype(np.float64)

    # Remove apenas valores NaN e infinito.
    #
    # Valores de intensidade igual a zero são mantidos,
    # pois agora queremos representar o histograma completo
    # da imagem, incluindo o fundo.
    valores = valores[np.isfinite(valores)]

    return valores

# ============================================================
# CÉLULA 8 — ESTATÍSTICAS DE INTENSIDADE
# ============================================================

def calcular_estatisticas(valores):

    if valores.size == 0:
        return None

    estatisticas = {

        # Número de voxels válidos
        "n_voxels": int(valores.size),

        # Número de intensidades diferentes
        "n_unicos": int(np.unique(valores).size),

        # Intensidade mínima
        "min": float(np.min(valores)),

        # Intensidade máxima
        "max": float(np.max(valores)),

        # Média
        "mean": float(np.mean(valores)),

        # Mediana
        "median": float(np.median(valores)),

        # Desvio-padrão
        "std": float(np.std(valores)),

        # Variância
        "var": float(np.var(valores)),

        # Assimetria da distribuição
        "skewness": float(skew(valores)),

        # Curtose da distribuição
        "kurtosis": float(kurtosis(valores))
    }

    return estatisticas

# ============================================================
# CÉLULA 9 — PROCESSAMENTO DE TODAS AS IMAGENS
# ============================================================

dados = []

print("=" * 60)
print("PROCESSANDO IMAGENS")
print("=" * 60)

for grupo in GRUPOS:

    pasta = IMAGENS_DIR / grupo

    if not pasta.exists():
        print(f"\n⚠️ Pasta não encontrada: {pasta}")
        continue

    arquivos = sorted(pasta.glob("*.nii*"))

    print(f"\nGrupo {grupo}: {len(arquivos)} imagens")

    for caminho in arquivos:

        print(f"  → {caminho.name}")

        try:

            # ------------------------------------------------
            # Carregar imagem
            # ------------------------------------------------
            img, data = carregar_imagem(caminho)

            # ------------------------------------------------
            # Extrair voxels válidos
            #
            # Todos os valores finitos são mantidos,
            # incluindo intensidade igual a zero.
            # ------------------------------------------------
            valores = obter_valores(data)

            if valores.size == 0:
                print("     ⚠️ Imagem sem valores válidos.")
                continue

            # ------------------------------------------------
            # Estatísticas de intensidade
            # ------------------------------------------------
            stats = calcular_estatisticas(valores)

            # ------------------------------------------------
            # Informações espaciais
            # ------------------------------------------------
            zooms = img.header.get_zooms()

            dim_x = float(zooms[0])
            dim_y = float(zooms[1])
            dim_z = float(zooms[2])

            # Área de um pixel no plano XY.
            pixel_area = dim_x * dim_y

            # Volume de um voxel.
            voxel_volume = dim_x * dim_y * dim_z

            # ------------------------------------------------
            # Informações de escala do NIfTI
            # ------------------------------------------------
            slope = img.header["scl_slope"]
            intercept = img.header["scl_inter"]

            # ------------------------------------------------
            # Criar registro
            # ------------------------------------------------
            registro = {

                "filename": caminho.name,

                "grupo": grupo,

                "shape": str(data.shape),

                "dim_x": dim_x,

                "dim_y": dim_y,

                "dim_z": dim_z,

                "pixel_area_mm2": pixel_area,

                "voxel_volume_mm3": voxel_volume,

                "scl_slope": float(slope)
                    if np.isfinite(slope) else np.nan,

                "scl_inter": float(intercept)
                    if np.isfinite(intercept) else np.nan,
            }

            registro.update(stats)

            # ------------------------------------------------
            # Identificar imagens constantes
            # ------------------------------------------------
            registro["imagem_constante"] = (
                stats["n_unicos"] < MIN_VALORES_UNICOS
            )

            dados.append(registro)

        except Exception as e:

            print(f"     ❌ Erro: {e}")

# ============================================================
# CÉLULA 10 — ORGANIZAR OS RESULTADOS EM DATAFRAME
# ============================================================

df = pd.DataFrame(dados)

if df.empty:

    raise RuntimeError(
        "Nenhuma imagem foi processada. "
        "Verifique a estrutura das pastas."
    )

print("=" * 60)
print("DATAFRAME CRIADO")
print("=" * 60)

print(f"\nNúmero total de imagens processadas: {len(df)}")

print("\nImagens por grupo:")
print(df["grupo"].value_counts().sort_index())

print("\nPrimeiras linhas:")
display(df.head())

# ============================================================
# CÉLULA 11 — DIAGNÓSTICO DA ESCALA DE INTENSIDADE
# ============================================================

print("=" * 80)
print("DIAGNÓSTICO DA ESCALA DE INTENSIDADE")
print("=" * 80)

colunas_diagnostico = [
    "grupo",
    "filename",
    "n_voxels",
    "n_unicos",
    "min",
    "median",
    "max",
    "mean",
    "std",
    "imagem_constante",
    "scl_slope",
    "scl_inter"
]

display(
    df[colunas_diagnostico]
    .sort_values(["grupo", "filename"])
    .reset_index(drop=True)
)

# ============================================================
# CÉLULA 11A — INVESTIGAÇÃO DOS ARQUIVOS 7T
# ============================================================
#
# Esta célula é exclusivamente diagnóstica.
# Ela compara os valores armazenados no arquivo NIfTI
# com os valores após a aplicação da escala do header.
#
# Não há exclusão de zeros, cálculo de percentis ou
# normalização das intensidades nesta etapa.
# ============================================================

print("=" * 80)
print("INVESTIGAÇÃO DOS ARQUIVOS 7T")
print("=" * 80)

arquivos_7T = sorted((IMAGENS_DIR / "7T").glob("*.nii*"))

for caminho in arquivos_7T:

    print("\n" + "-" * 80)
    print(f"Arquivo: {caminho.name}")

    img = nib.load(str(caminho))

    # --------------------------------------------------------
    # Informações do header
    # --------------------------------------------------------
    print("\n[HEADER]")
    print("Shape:", img.shape)
    print("Datatype:", img.header.get_data_dtype())
    print("Bitpix:", img.header["bitpix"])

    # --------------------------------------------------------
    # Escala efetivamente usada pelo nibabel
    # --------------------------------------------------------
    print("\n[ESCALA]")
    print("Proxy slope:", img.dataobj.slope)
    print("Proxy intercept:", img.dataobj.inter)

    # --------------------------------------------------------
    # Dados crus, antes da aplicação de escala
    # --------------------------------------------------------
    dados_crus = np.asanyarray(img.dataobj.get_unscaled())

    valores_crus = dados_crus.ravel()

    valores_crus = valores_crus[np.isfinite(valores_crus)]

    print("\n[DADOS CRUDOS]")
    print("dtype:", dados_crus.dtype)
    print("mínimo:", valores_crus.min())
    print("máximo:", valores_crus.max())
    print("média:", valores_crus.mean())
    print("nº valores únicos:", len(np.unique(valores_crus)))

    # --------------------------------------------------------
    # Dados escalados
    # --------------------------------------------------------
    dados_escalados = img.get_fdata(dtype=np.float32)

    valores_escalados = dados_escalados.ravel()

    valores_escalados = valores_escalados[np.isfinite(valores_escalados)]

    print("\n[DADOS ESCALADOS — get_fdata()]")
    print("dtype:", dados_escalados.dtype)
    print("mínimo:", valores_escalados.min())
    print("máximo:", valores_escalados.max())
    print("média:", valores_escalados.mean())
    print("nº valores únicos:", len(np.unique(valores_escalados)))

    # --------------------------------------------------------
    # Primeiros valores únicos
    # --------------------------------------------------------
    unicos = np.unique(valores_crus)

    print("\n[VALORES ÚNICOS — primeiros 20]")
    print(unicos[:20])

    if len(unicos) > 20:
        print("...")

print("\n" + "=" * 80)
print("FIM DA INVESTIGAÇÃO")
print("=" * 80)

# ============================================================
# CÉLULA 12 — IDENTIFICAR IMAGENS CONSTANTES
# ============================================================

# Seleciona as imagens que possuem apenas um único valor
# de intensidade em todos os voxels válidos.
#
# Como a Célula 7 mantém os valores iguais a zero, uma imagem
# contendo apenas zeros também será identificada como constante.
constantes = df[df["imagem_constante"]].copy()

print("=" * 60)
print("IMAGENS CONSTANTES")
print("=" * 60)

if constantes.empty:

    print("\nNenhuma imagem constante foi encontrada.")

else:

    print(
        f"\nForam encontradas "
        f"{len(constantes)} imagens constantes:\n"
    )

    display(
        constantes[
            [
                "grupo",
                "filename",
                "n_unicos",
                "min",
                "median",
                "max",
                "scl_slope",
                "scl_inter"
            ]
        ]
    )

# ============================================================
# CÉLULA 13 — RESUMO ESTATÍSTICO POR GRUPO
# ============================================================

# Métricas utilizadas no resumo estatístico.
#
# Não são incluídos percentis (P1, P5, ..., P99),
# pois a nova análise não utiliza processamento baseado
# em percentis.
#
# A mediana é mantida como estatística descritiva básica.
metricas = [

    "n_voxels",

    "dim_x",
    "dim_y",
    "dim_z",

    "pixel_area_mm2",
    "voxel_volume_mm3",

    "min",
    "max",

    "mean",
    "median",
    "std",
    "var",

    "skewness",
    "kurtosis"
]

# Calcula média e desvio-padrão de cada métrica
# dentro de cada grupo.
resumo_grupos = (
    df
    .groupby("grupo")[metricas]
    .agg(["mean", "std"])
)

print("=" * 60)
print("RESUMO POR GRUPO")
print("=" * 60)

display(resumo_grupos)

# ============================================================
# CÉLULA 14 — SALVAR RESUMOS EM CSV
# ============================================================

# ------------------------------------------------------------
# Resumo individual de todas as imagens
# ------------------------------------------------------------
#
# Contém as estatísticas calculadas para cada imagem,
# incluindo as estatísticas de intensidade sem exclusão
# dos voxels de intensidade zero.
#
# Não contém mais as colunas de percentis que foram removidas.
# ------------------------------------------------------------

resumo_path = OUTPUT_DIR / "resumo_imagens.csv"

df.to_csv(
    resumo_path,
    index=False
)

# ------------------------------------------------------------
# Resumo estatístico por grupo
# ------------------------------------------------------------
#
# Contém a média e o desvio-padrão das métricas calculadas
# para cada grupo (HC, 7T e BD).
# ------------------------------------------------------------

resumo_grupos_path = OUTPUT_DIR / "resumo_por_grupo.csv"

resumo_grupos.to_csv(
    resumo_grupos_path
)

print("Arquivos salvos:")

print("\n→", resumo_path)

print("→", resumo_grupos_path)

# ============================================================
# CÉLULA 15 — RESOLUÇÃO ESPACIAL POR GRUPO
# ============================================================

resolucao = (
    df
    .groupby("grupo")[
        [
            "dim_x",
            "dim_y",
            "dim_z",
            "pixel_area_mm2",
            "voxel_volume_mm3"
        ]
    ]
    .agg(["mean", "std"])
)

print("=" * 60)
print("RESOLUÇÃO ESPACIAL")
print("=" * 60)

display(resolucao)

# ------------------------------------------------------------
# Salvar em CSV
# ------------------------------------------------------------

resolucao_path = OUTPUT_DIR / "resolucao_por_grupo.csv"

resolucao.to_csv(resolucao_path)

print("\nSalvo em:")
print(resolucao_path)

# ============================================================
# CÉLULA 16 — SELECIONAR IMAGENS PARA OS HISTOGRAMAS
# ============================================================

# ------------------------------------------------------------
# Seleção das imagens
# ------------------------------------------------------------
#
# Imagens constantes possuem apenas um valor de intensidade
# em todos os voxels válidos.
#
# Elas podem ser retiradas dos histogramas comparativos para
# evitar que uma distribuição degenerada (um único valor)
# interfira na análise.
#
# IMPORTANTE:
# A seleção não remove voxels de intensidade zero.
# Os zeros das imagens selecionadas continuarão presentes
# nos histogramas.
# ------------------------------------------------------------

if EXCLUIR_CONSTANTES_DOS_HISTOGRAMAS:

    df_hist = df[
        ~df["imagem_constante"]
    ].copy()

else:

    df_hist = df.copy()

print("=" * 60)
print("IMAGENS UTILIZADAS NOS HISTOGRAMAS")
print("=" * 60)

print(
    f"\nTotal de imagens processadas: {len(df)}"
)

print(
    f"Imagens utilizadas nos histogramas: {len(df_hist)}"
)

print(
    f"Imagens excluídas por serem constantes: "
    f"{len(df) - len(df_hist)}"
)

print("\nPor grupo:")

print(
    df_hist["grupo"]
    .value_counts()
    .sort_index()
)

# ============================================================
# CÉLULA 17 — HISTOGRAMAS DE INTENSIDADE
# ============================================================

# Número de intervalos utilizados no histograma.
N_BINS = 256

histogramas = []

for grupo in GRUPOS:

    # Selecionar apenas as imagens que pertencem ao grupo.
    arquivos = sorted(
        (IMAGENS_DIR / grupo).glob("*.nii*")
    )

    for arquivo in arquivos:

        # ----------------------------------------------------
        # Carregar a imagem
        # ----------------------------------------------------
        img, data = carregar_imagem(arquivo)

        # ----------------------------------------------------
        # Extrair todos os voxels válidos
        # ----------------------------------------------------
        #
        # Valores iguais a zero são mantidos.
        # Apenas NaN e infinito são removidos.
        # ----------------------------------------------------
        valores = obter_valores(data)

        if valores.size == 0:
            continue

        # ----------------------------------------------------
        # Verificar se a imagem é constante
        # ----------------------------------------------------
        if (
            EXCLUIR_CONSTANTES_DOS_HISTOGRAMAS
            and np.unique(valores).size < MIN_VALORES_UNICOS
        ):
            continue

        # ----------------------------------------------------
        # Definir os limites do histograma
        # ----------------------------------------------------
        #
        # Os limites são definidos diretamente a partir dos
        # valores mínimo e máximo da própria imagem.
        #
        # Não são utilizados percentis.
        # ----------------------------------------------------
        valor_min = np.min(valores)
        valor_max = np.max(valores)

        if valor_max <= valor_min:
            continue

        bins = np.linspace(
            valor_min,
            valor_max,
            N_BINS + 1
        )

        centros = (
            bins[:-1] + bins[1:]
        ) / 2

        # ----------------------------------------------------
        # Calcular o histograma
        # ----------------------------------------------------
        hist, _ = np.histogram(
            valores,
            bins=bins,
            density=False
        )

        # ----------------------------------------------------
        # Frequência relativa
        # ----------------------------------------------------
        #
        # A intensidade NÃO é normalizada.
        #
        # Apenas a frequência pode ser convertida em
        # proporção do número total de voxels.
        # ----------------------------------------------------
        if NORMALIZAR_HISTOGRAMA:

            hist = hist / hist.sum()

        # ----------------------------------------------------
        # Armazenar resultado
        # ----------------------------------------------------
        histogramas.append({

            "grupo": grupo,

            "arquivo": arquivo.name,

            "histograma": hist,

            "bins": bins,

            "centros": centros,

            "min_original": valor_min,

            "max_original": valor_max,

            "n_voxels": valores.size
        })


print(
    f"Histogramas calculados: {len(histogramas)}"
)

# ============================================================
# CÉLULA 18 — ORGANIZAR HISTOGRAMAS POR GRUPO
# ============================================================

# Dicionário para armazenar os histogramas individuais
# separados por grupo.
histogramas_grupos = {}

for grupo in GRUPOS:

    # --------------------------------------------------------
    # Selecionar os histogramas pertencentes ao grupo.
    # --------------------------------------------------------
    hists_grupo = [
        item
        for item in histogramas
        if (
            item["grupo"] == grupo
            and not (
                grupo == "7T"
                and item["arquivo"].lower() == "test_swi.nii"
            )
        )
    ]

    if len(hists_grupo) == 0:
        continue

    histogramas_grupos[grupo] = hists_grupo

print("=" * 60)
print("HISTOGRAMAS ORGANIZADOS POR GRUPO")
print("=" * 60)

for grupo, dados in histogramas_grupos.items():

    print(
        f"{grupo}: n = {len(dados)}"
    )

# ============================================================
# CÉLULA 19 — HISTOGRAMAS POR GRUPO
# ============================================================

# Nesta etapa, HC, 7T e BD serão apresentados em gráficos
# separados para preservar a escala original de intensidade
# de cada grupo.
#
# Não há normalização de intensidade.
# Valores iguais a zero são mantidos.
#
# A frequência pode ser:
#   - absoluta, se NORMALIZAR_HISTOGRAMA = False
#   - relativa, se NORMALIZAR_HISTOGRAMA = True


for grupo in GRUPOS:

    if grupo not in histogramas_grupos:
        continue

    dados_grupo = histogramas_grupos[grupo]

    # --------------------------------------------------------
    # Coletar os valores mínimo e máximo das imagens do grupo
    # --------------------------------------------------------

    minimo_grupo = min(
        item["min_original"]
        for item in dados_grupo
    )

    maximo_grupo = max(
        item["max_original"]
        for item in dados_grupo
    )

    if maximo_grupo <= minimo_grupo:
        continue

    # --------------------------------------------------------
    # Criar bins comuns para todas as imagens do grupo
    # --------------------------------------------------------

    bins = np.linspace(
        minimo_grupo,
        maximo_grupo,
        N_BINS + 1
    )

    centros = (
        bins[:-1] + bins[1:]
    ) / 2

    # --------------------------------------------------------
    # Calcular histogramas individuais
    # --------------------------------------------------------

    hists = []

    for item in dados_grupo:

        # Recarregar a imagem
        arquivo = (
            IMAGENS_DIR
            / grupo
            / item["arquivo"]
        )

        img, data = carregar_imagem(arquivo)

        valores = obter_valores(data)

        if valores.size == 0:
            continue

        hist, _ = np.histogram(
            valores,
            bins=bins,
            density=False
        )

        # Frequência relativa
        if NORMALIZAR_HISTOGRAMA:
            hist = hist / hist.sum()

        hists.append(hist)

    if len(hists) == 0:
        continue

    hists = np.asarray(hists)

    # --------------------------------------------------------
    # Média e desvio-padrão dos histogramas
    # --------------------------------------------------------

    hist_media = np.mean(
        hists,
        axis=0
    )

    hist_std = np.std(
        hists,
        axis=0
    )

    # --------------------------------------------------------
    # Plot
    # --------------------------------------------------------

    plt.figure(figsize=(12, 7))

    plt.plot(
        centros,
        hist_media,
        linewidth=2,
        label=f"{grupo} (n={len(hists)})"
    )

    # Faixa de ±1 desvio-padrão
    plt.fill_between(
        centros,
        hist_media - hist_std,
        hist_media + hist_std,
        alpha=0.20
    )

    plt.xlabel("Intensidade")

    if NORMALIZAR_HISTOGRAMA:

        plt.ylabel(
            "Frequência relativa média"
        )

    else:

        plt.ylabel(
            "Frequência média"
        )

    plt.title(
        f"Distribuição das intensidades — {grupo}"
    )

    plt.legend()
    plt.grid(alpha=0.3)

    plt.tight_layout()

    # --------------------------------------------------------
    # Salvar
    # --------------------------------------------------------

    nome_saida = (
        f"histograma_{grupo.lower()}.png"
    )

    plt.savefig(
        OUTPUT_DIR / nome_saida,
        dpi=300,
        bbox_inches="tight"
    )

    plt.show()

# ============================================================
# CÉLULA 20 — PREPARAÇÃO PARA A ANÁLISE NORMALIZADA
# ============================================================

# A análise normalizada será realizada separadamente da análise
# com intensidades originais.
#
# Nesta etapa:
#
# - os valores originais das imagens serão preservados;
# - os zeros serão mantidos;
# - não serão utilizados percentis;
# - a normalização será feita posteriormente;
# - as estatísticas da normalização serão calculadas somente
#   depois que o novo método de normalização for aplicado.

print("=" * 60)
print("ANÁLISE NORMALIZADA")
print("=" * 60)

print(
    "\nPreparação concluída."
)

print(
    "As estatísticas da normalização serão calculadas "
    "na etapa correspondente."
)

# ============================================================
# CÉLULA 21 — PREPARAÇÃO DA NORMALIZAÇÃO INDIVIDUAL
# ============================================================

# Grupos analisados
GRUPOS = ["HC", "7T", "BD"]

# Nesta etapa NÃO vamos guardar todos os voxels normalizados
# na memória.
#
# Isso é importante porque as imagens possuem milhões de voxels
# e armazenar os arrays normalizados das 99 imagens
# simultaneamente pode provocar estouro de RAM.
#
# A normalização será:
#
# I_norm = (I - I_min) / (I_max - I_min)
#
# Cada imagem será processada individualmente posteriormente.

imagens_normalizadas = []

for grupo in GRUPOS:

    arquivos = sorted(
        (IMAGENS_DIR / grupo).glob("*.nii*")
    )

    for arquivo in arquivos:

        # Excluir test_swi.nii do grupo 7T
        if (
            grupo == "7T"
            and arquivo.name.lower() == "test_swi.nii"
        ):
            continue

        try:

            img, data = carregar_imagem(arquivo)

            valores = obter_valores(data)

            if valores.size == 0:
                continue

            # Excluir imagens constantes
            if (
                EXCLUIR_CONSTANTES_DOS_HISTOGRAMAS
                and np.unique(valores).size < MIN_VALORES_UNICOS
            ):
                continue

            intensidade_min = float(np.min(valores))
            intensidade_max = float(np.max(valores))

            if intensidade_max <= intensidade_min:
                continue

            # ------------------------------------------------
            # NÃO armazenar valores_norm.
            # Guardamos somente os parâmetros necessários
            # para realizar a normalização posteriormente.
            # ------------------------------------------------

            imagens_normalizadas.append({
                "grupo": grupo,
                "arquivo": arquivo.name,
                "min_original": intensidade_min,
                "max_original": intensidade_max,
                "n_voxels": int(valores.size)
            })

            # Liberar memória antes de passar para a próxima imagem
            del img
            del data
            del valores

        except Exception as e:

            print(
                f"⚠️ Erro em {grupo}/{arquivo.name}: {e}"
            )


# ============================================================
# RESUMO
# ============================================================

print("=" * 60)
print("PREPARAÇÃO DA NORMALIZAÇÃO")
print("=" * 60)

print(
    f"\nImagens preparadas: "
    f"{len(imagens_normalizadas)}"
)

print("\nImagens por grupo:")

for grupo in GRUPOS:

    n = sum(
        item["grupo"] == grupo
        for item in imagens_normalizadas
    )

    print(f"{grupo}: n = {n}")

# ============================================================
# CÉLULA 22 — HISTOGRAMAS DAS INTENSIDADES NORMALIZADAS
# ============================================================

# Os histogramas normalizados terão todos a mesma escala:
#
# X = intensidade normalizada [0, 1]
# Y = frequência relativa
#
# Como a normalização é feita individualmente para cada imagem,
# todas as imagens poderão ser comparadas no mesmo eixo X.
#
# IMPORTANTE:
# Os voxels NÃO serão armazenados.
# Cada imagem é processada individualmente para reduzir o uso
# de memória RAM.

N_BINS_NORMALIZADO = 256

# Limites comuns para todas as imagens
bins_norm = np.linspace(
    0,
    1,
    N_BINS_NORMALIZADO + 1
)

centros_norm = (
    bins_norm[:-1] + bins_norm[1:]
) / 2

histogramas_normalizados = []

print("=" * 60)
print("CALCULANDO HISTOGRAMAS NORMALIZADOS")
print("=" * 60)

for item in imagens_normalizadas:

    grupo = item["grupo"]
    arquivo = item["arquivo"]

    caminho = IMAGENS_DIR / grupo / arquivo

    try:

        # ----------------------------------------------------
        # Carregar uma única imagem
        # ----------------------------------------------------

        img, data = carregar_imagem(caminho)

        valores = obter_valores(data)

        if valores.size == 0:
            continue

        # ----------------------------------------------------
        # Recuperar os limites originais
        # ----------------------------------------------------

        intensidade_min = item["min_original"]
        intensidade_max = item["max_original"]

        # ----------------------------------------------------
        # Normalização min-max
        # ----------------------------------------------------

        valores_norm = (
            valores - intensidade_min
        ) / (
            intensidade_max - intensidade_min
        )

        # ----------------------------------------------------
        # Histograma
        # ----------------------------------------------------

        hist, _ = np.histogram(
            valores_norm,
            bins=bins_norm,
            density=False
        )

        # ----------------------------------------------------
        # Frequência relativa
        # ----------------------------------------------------

        if NORMALIZAR_HISTOGRAMA:

            hist = hist / hist.sum()

        # ----------------------------------------------------
        # Guardar SOMENTE o histograma
        # ----------------------------------------------------

        histogramas_normalizados.append({
            "grupo": grupo,
            "arquivo": arquivo,
            "histograma": hist
        })

        # ----------------------------------------------------
        # Liberar memória
        # ----------------------------------------------------

        del img
        del data
        del valores
        del valores_norm
        del hist

    except Exception as e:

        print(
            f"⚠️ Erro em {grupo}/{arquivo}: {e}"
        )


# ============================================================
# RESUMO
# ============================================================

print("\n" + "=" * 60)
print("RESULTADO")
print("=" * 60)

print(
    f"\nHistogramas calculados: "
    f"{len(histogramas_normalizados)}"
)

print("\nPor grupo:")

for grupo in GRUPOS:

    n = sum(
        item["grupo"] == grupo
        for item in histogramas_normalizados
    )

    print(f"{grupo}: n = {n}")

# ============================================================
# CÉLULA 23 — MÉDIA E DESVIO-PADRÃO DOS HISTOGRAMAS
# NORMALIZADOS POR GRUPO
# ============================================================

hist_medios_normalizados = {}

print("=" * 60)
print("RESUMO DOS HISTOGRAMAS NORMALIZADOS")
print("=" * 60)

for grupo in GRUPOS:

    # --------------------------------------------------------
    # Selecionar os histogramas do grupo
    # --------------------------------------------------------

    hists_grupo = [
        item["histograma"]
        for item in histogramas_normalizados
        if item["grupo"] == grupo
    ]

    if len(hists_grupo) == 0:
        print(f"\n⚠️ Nenhum histograma encontrado para {grupo}.")
        continue

    # --------------------------------------------------------
    # Converter para array
    # --------------------------------------------------------

    hists_grupo = np.asarray(
        hists_grupo,
        dtype=np.float64
    )

    # --------------------------------------------------------
    # Média e desvio-padrão entre as imagens
    # --------------------------------------------------------

    hist_media = np.mean(
        hists_grupo,
        axis=0
    )

    hist_std = np.std(
        hists_grupo,
        axis=0
    )

    # --------------------------------------------------------
    # Armazenar resultados
    # --------------------------------------------------------

    hist_medios_normalizados[grupo] = {
        "media": hist_media,
        "std": hist_std,
        "n": len(hists_grupo)
    }

    print(
        f"\n{grupo}: "
        f"{len(hists_grupo)} imagens"
    )

print("\nCálculo concluído.")

# ============================================================
# CÉLULA 24 — HISTOGRAMAS NORMALIZADOS:
# HC × 7T × BD
# ============================================================

plt.figure(figsize=(12, 7))

# ------------------------------------------------------------
# Excluir o primeiro bin, correspondente ao pico em zero
# ------------------------------------------------------------

inicio = 1

centros_plot = centros_norm[inicio:]

for grupo in GRUPOS:

    if grupo not in hist_medios_normalizados:
        continue

    media = hist_medios_normalizados[grupo]["media"][inicio:]
    std = hist_medios_normalizados[grupo]["std"][inicio:]
    n = hist_medios_normalizados[grupo]["n"]

    # --------------------------------------------------------
    # Histograma médio
    # --------------------------------------------------------

    plt.plot(
        centros_plot,
        media,
        linewidth=2,
        label=f"{grupo} (n={n})"
    )

    # --------------------------------------------------------
    # Faixa de ±1 desvio-padrão
    # --------------------------------------------------------

    plt.fill_between(
        centros_plot,
        np.maximum(media - std, 0),
        media + std,
        alpha=0.15
    )


# ============================================================
# CONFIGURAÇÃO DO GRÁFICO
# ============================================================

plt.xlabel(
    "Intensidade normalizada"
)

plt.ylabel(
    "Frequência relativa média"
)

plt.title(
    "Distribuição média das intensidades normalizadas por grupo"
)

# Começa após o primeiro bin
plt.xlim(centros_plot[0], 1)

# Eixo Y de 0 a 0,1
plt.ylim(0, 0.1)

plt.legend()

plt.grid(
    alpha=0.3
)

plt.tight_layout()


# ============================================================
# SALVAR
# ============================================================

saida = (
    OUTPUT_DIR /
    "histograma_normalizado_HC_7T_BD_media_std_sem_pico_zero.png"
)

plt.savefig(
    saida,
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("\nGráfico salvo em:")
print(saida)

# ============================================================
# CÉLULA 25 — PREPARAÇÃO DA ANÁLISE LOGARÍTMICA
# ============================================================

# Transformação utilizada:
#
# I_log = log10(I + 1)
#
# O +1 permite manter os voxels de intensidade zero:
#
# I = 0  →  log10(1) = 0
#
# Nenhum voxel será removido por intensidade.
# Também não serão utilizados percentis.

GRUPOS = ["HC", "7T", "BD"]

imagens_log = []

print("=" * 60)
print("PREPARAÇÃO DA ANÁLISE LOGARÍTMICA")
print("=" * 60)

for grupo in GRUPOS:

    arquivos = sorted(
        (IMAGENS_DIR / grupo).glob("*.nii*")
    )

    for arquivo in arquivos:

        # Excluir test_swi.nii do grupo 7T
        if (
            grupo == "7T"
            and arquivo.name.lower() == "test_swi.nii"
        ):
            continue

        try:

            img, data = carregar_imagem(arquivo)

            valores = obter_valores(data)

            if valores.size == 0:
                continue

            # Verificar imagens constantes
            n_unicos = np.unique(valores).size

            if (
                EXCLUIR_CONSTANTES_DOS_HISTOGRAMAS
                and n_unicos < MIN_VALORES_UNICOS
            ):
                continue

            intensidade_min = float(np.min(valores))
            intensidade_max = float(np.max(valores))

            # Limite superior após transformação logarítmica
            max_log = np.log10(
                intensidade_max + 1
            )

            imagens_log.append({
                "grupo": grupo,
                "arquivo": arquivo.name,
                "min_original": intensidade_min,
                "max_original": intensidade_max,
                "max_log": max_log,
                "n_voxels": int(valores.size)
            })

            # Liberar memória
            del img
            del data
            del valores

        except Exception as e:

            print(
                f"⚠️ Erro em {grupo}/{arquivo.name}: {e}"
            )


# ============================================================
# DEFINIR LIMITE COMUM DO EIXO X
# ============================================================

if len(imagens_log) == 0:
    raise RuntimeError(
        "Nenhuma imagem foi preparada para a análise logarítmica."
    )

max_log_global = max(
    item["max_log"]
    for item in imagens_log
)

print("\n" + "=" * 60)
print("RESULTADO DA PREPARAÇÃO")
print("=" * 60)

print(
    f"\nImagens preparadas: "
    f"{len(imagens_log)}"
)

print("\nImagens por grupo:")

for grupo in GRUPOS:

    n = sum(
        item["grupo"] == grupo
        for item in imagens_log
    )

    print(f"{grupo}: n = {n}")

print(
    f"\nMaior intensidade logarítmica observada: "
    f"{max_log_global:.4f}"
)

# ============================================================
# CÉLULA 26 — HISTOGRAMAS DAS INTENSIDADES EM ESCALA LOGARÍTMICA
# ============================================================

# Transformação:
#
# I_log = log10(I + 1)
#
# Todos os voxels são mantidos, inclusive aqueles com I = 0.
#
# Os histogramas terão uma escala X comum para HC, 7T e BD.
#
# Eixo X:
#     intensidade após transformação logarítmica
#
# Eixo Y:
#     frequência relativa
#
# As imagens são processadas individualmente para evitar
# armazenamento desnecessário de milhões de voxels na RAM.

N_BINS_LOG = 256

# Limites comuns do eixo X
bins_log = np.linspace(
    0,
    max_log_global,
    N_BINS_LOG + 1
)

centros_log = (
    bins_log[:-1] + bins_log[1:]
) / 2

histogramas_log = []

print("=" * 60)
print("CALCULANDO HISTOGRAMAS LOGARÍTMICOS")
print("=" * 60)

for item in imagens_log:

    grupo = item["grupo"]
    arquivo = item["arquivo"]

    caminho = IMAGENS_DIR / grupo / arquivo

    try:

        # Carregar uma única imagem
        img, data = carregar_imagem(caminho)

        valores = obter_valores(data)

        if valores.size == 0:
            continue

        # ----------------------------------------------------
        # TRANSFORMAÇÃO LOGARÍTMICA
        # ----------------------------------------------------

        valores_log = np.log10(
            valores + 1
        )

        # ----------------------------------------------------
        # HISTOGRAMA
        # ----------------------------------------------------

        hist, _ = np.histogram(
            valores_log,
            bins=bins_log,
            density=False
        )

        # ----------------------------------------------------
        # FREQUÊNCIA RELATIVA
        # ----------------------------------------------------

        if NORMALIZAR_HISTOGRAMA:
            hist = hist / hist.sum()

        # Guardar somente o histograma
        histogramas_log.append({
            "grupo": grupo,
            "arquivo": arquivo,
            "histograma": hist
        })

        # Liberar memória
        del img
        del data
        del valores
        del valores_log
        del hist

    except Exception as e:

        print(
            f"⚠️ Erro em {grupo}/{arquivo}: {e}"
        )


# ============================================================
# RESUMO
# ============================================================

print("\n" + "=" * 60)
print("RESULTADO")
print("=" * 60)

print(
    f"\nHistogramas calculados: "
    f"{len(histogramas_log)}"
)

print("\nPor grupo:")

for grupo in GRUPOS:

    n = sum(
        item["grupo"] == grupo
        for item in histogramas_log
    )

    print(f"{grupo}: n = {n}")

# ============================================================
# CÉLULA 27 — MÉDIA E DESVIO-PADRÃO DOS HISTOGRAMAS
# LOGARÍTMICOS POR GRUPO
# ============================================================

hist_medios_log = {}

print("=" * 60)
print("RESUMO DOS HISTOGRAMAS LOGARÍTMICOS")
print("=" * 60)

for grupo in GRUPOS:

    hists_grupo = [
        item["histograma"]
        for item in histogramas_log
        if item["grupo"] == grupo
    ]

    if len(hists_grupo) == 0:
        print(
            f"\n⚠️ Nenhum histograma encontrado para {grupo}."
        )
        continue

    hists_grupo = np.asarray(
        hists_grupo,
        dtype=np.float64
    )

    # Média da frequência relativa em cada bin
    hist_media = np.mean(
        hists_grupo,
        axis=0
    )

    # Desvio-padrão entre as imagens em cada bin
    hist_std = np.std(
        hists_grupo,
        axis=0
    )

    hist_medios_log[grupo] = {
        "media": hist_media,
        "std": hist_std,
        "n": len(hists_grupo)
    }

    print(
        f"\n{grupo}: "
        f"{len(hists_grupo)} imagens"
    )

print("\nCálculo concluído.")

# ============================================================
# CÉLULA 28 — HISTOGRAMAS LOGARÍTMICOS:
# HC × 7T × BD
# ============================================================

plt.figure(figsize=(12, 7))

for grupo in GRUPOS:

    if grupo not in hist_medios_log:
        continue

    media = hist_medios_log[grupo]["media"]
    std = hist_medios_log[grupo]["std"]
    n = hist_medios_log[grupo]["n"]

    # Média do histograma
    plt.plot(
        centros_log,
        media,
        linewidth=2,
        label=f"{grupo} (n={n})"
    )

    # ±1 desvio-padrão
    plt.fill_between(
        centros_log,
        np.maximum(media - std, 0),
        media + std,
        alpha=0.15
    )

# ============================================================
# CONFIGURAÇÃO DO GRÁFICO
# ============================================================

plt.xlabel(
    r"Intensidade logarítmica ($\log_{10}(I+1)$)"
)

plt.ylabel(
    "Frequência relativa média"
)

plt.title(
    "Distribuição média das intensidades "
    "em escala logarítmica por grupo"
)

plt.xlim(
    0,
    max_log_global
)

plt.legend()

plt.grid(
    alpha=0.3
)

plt.tight_layout()

# ============================================================
# SALVAR
# ============================================================

saida = (
    OUTPUT_DIR /
    "histograma_logaritmico_HC_7T_BD_media_std.png"
)

plt.savefig(
    saida,
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("\nGráfico salvo em:")
print(saida)

# ============================================================
# CÉLULA 29 — HISTOGRAMAS LOGARÍTMICOS
# Gráfico Dilog
# ============================================================

plt.figure(figsize=(12, 7))

for grupo in GRUPOS:

    if grupo not in hist_medios_log:
        continue

    media = hist_medios_log[grupo]["media"]
    std = hist_medios_log[grupo]["std"]
    n = hist_medios_log[grupo]["n"]

    # Média do histograma
    plt.plot(
        centros_log,
        media,
        linewidth=2,
        label=f"{grupo} (n={n})"
    )

    # Desvio-padrão
    limite_inferior = np.maximum(
        media - std,
        1e-8
    )

    limite_superior = np.maximum(
        media + std,
        1e-8
    )

    plt.fill_between(
        centros_log,
        limite_inferior,
        limite_superior,
        alpha=0.15
    )

# ============================================================
# ESCALA LOGARÍTMICA NO EIXO Y
# ============================================================

plt.yscale("log")

# Limite inferior para permitir visualizar
# as regiões de baixa frequência
plt.ylim(1e-5, 1)

# ============================================================
# RÓTULOS
# ============================================================

plt.xlabel(
    r"Intensidade logarítmica ($\log_{10}(I+1)$)"
)

plt.ylabel(
    "Frequência relativa média (escala log)"
)

plt.title(
    "Distribuição média das intensidades "
    "em escala logarítmica por grupo"
)

plt.xlim(
    0,
    max_log_global
)

plt.legend()

plt.grid(
    alpha=0.3,
    which="both"
)

plt.tight_layout()

# ============================================================
# SALVAR
# ============================================================

saida = (
    OUTPUT_DIR /
    "histograma_logaritmico_HC_7T_BD_eixoY_log.png"
)

plt.savefig(
    saida,
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("\nGráfico salvo em:")
print(saida)

# ============================================================
# CÉLULA 30 — HISTOGRAMAS LOGARÍTMICOS
# SEM SOMBREAMENTO DO DESVIO-PADRÃO
# ============================================================

from matplotlib.ticker import LogLocator, LogFormatterMathtext

plt.figure(figsize=(12, 7))

for grupo in GRUPOS:

    if grupo not in hist_medios_log:
        continue

    media = hist_medios_log[grupo]["media"]
    n = hist_medios_log[grupo]["n"]

    # --------------------------------------------------------
    # MÉDIA DO HISTOGRAMA
    # --------------------------------------------------------

    # Frequências iguais a zero não podem ser representadas
    # em escala logarítmica.
    media_plot = np.where(
        media > 0,
        media,
        np.nan
    )

    plt.plot(
        centros_log,
        media_plot,
        linewidth=2,
        label=f"{grupo} (n={n})"
    )


# ============================================================
# ESCALA DO EIXO Y
# ============================================================

plt.yscale("log")

plt.ylim(
    1e-4,
    1
)

# Marcadores principais em 10^n
plt.gca().yaxis.set_major_locator(
    LogLocator(
        base=10,
        numticks=6
    )
)

plt.gca().yaxis.set_major_formatter(
    LogFormatterMathtext(base=10)
)


# ============================================================
# RÓTULOS
# ============================================================

plt.xlabel(
    r"Intensidade logarítmica ($\log_{10}(I+1)$)"
)

plt.ylabel(
    "Frequência relativa média"
)

plt.title(
    "Distribuição média das intensidades "
    "em escala logarítmica por grupo"
)

plt.xlim(
    0,
    max_log_global
)

plt.legend()

plt.grid(
    alpha=0.3,
    which="both"
)

plt.tight_layout()


# ============================================================
# SALVAR
# ============================================================

saida = (
    OUTPUT_DIR /
    "histograma_logaritmico_HC_7T_BD_media.png"
)

plt.savefig(
    saida,
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("\nGráfico salvo em:")
print(saida)

# ============================================================
# CÉLULA 31 — ESTATÍSTICAS DE INTENSIDADE POR GRUPO
# ============================================================

metricas_intensidade = [
    "min",
    "max",
    "mean",
    "median",
    "std",
    "var",
    "skewness",
    "kurtosis"
]

resumo_intensidade = (
    df
    .groupby("grupo")[metricas_intensidade]
    .agg(["mean", "std"])
)

print("=" * 60)
print("ESTATÍSTICAS DE INTENSIDADE POR GRUPO")
print("=" * 60)

display(resumo_intensidade)

# ============================================================
# CÉLULA 32 — RESUMO LIMPO DAS ESTATÍSTICAS DE INTENSIDADE
# ============================================================

metricas_principais = [
    "max",
    "mean",
    "median",
    "std",
    "skewness",
    "kurtosis"
]

resumo_intensidade_limpo = (
    df
    .groupby("grupo")[metricas_principais]
    .agg(["mean", "std"])
)

# ------------------------------------------------------------
# Organizar os nomes das colunas
# ------------------------------------------------------------

resumo_intensidade_limpo.columns = [
    f"{metrica}_{estatistica}"
    for metrica, estatistica
    in resumo_intensidade_limpo.columns
]

# ------------------------------------------------------------
# Exibir
# ------------------------------------------------------------

print("=" * 60)
print("RESUMO DAS ESTATÍSTICAS DE INTENSIDADE")
print("=" * 60)

display(
    resumo_intensidade_limpo
)

# ============================================================
# CÉLULA 33 — CARACTERIZAÇÃO DOS GRUPOS
# Intensidade + resolução espacial
# ============================================================

# ------------------------------------------------------------
# 1. Estatísticas de intensidade
# ------------------------------------------------------------

intensidade = (
    df
    .groupby("grupo")
    [
        [
            "max",
            "mean",
            "median",
            "std",
            "skewness",
            "kurtosis"
        ]
    ]
    .agg(["mean", "std"])
)

# ------------------------------------------------------------
# 2. Resolução espacial
# ------------------------------------------------------------

espacial = (
    df
    .groupby("grupo")
    [
        [
            "dim_x",
            "dim_y",
            "dim_z",
            "pixel_area_mm2",
            "voxel_volume_mm3"
        ]
    ]
    .agg(["mean", "std"])
)

# ------------------------------------------------------------
# 3. Selecionar as métricas principais
# ------------------------------------------------------------

caracterizacao = pd.DataFrame(index=intensidade.index)

# Intensidade
caracterizacao["Intensidade máxima"] = (
    intensidade[("max", "mean")]
)

caracterizacao["Intensidade média"] = (
    intensidade[("mean", "mean")]
)

caracterizacao["Mediana"] = (
    intensidade[("median", "mean")]
)

caracterizacao["Desvio-padrão"] = (
    intensidade[("std", "mean")]
)

caracterizacao["Assimetria"] = (
    intensidade[("skewness", "mean")]
)

caracterizacao["Curtose"] = (
    intensidade[("kurtosis", "mean")]
)

# Resolução
caracterizacao["Dimensão X (mm)"] = (
    espacial[("dim_x", "mean")]
)

caracterizacao["Dimensão Y (mm)"] = (
    espacial[("dim_y", "mean")]
)

caracterizacao["Dimensão Z (mm)"] = (
    espacial[("dim_z", "mean")]
)

caracterizacao["Área do pixel (mm²)"] = (
    espacial[("pixel_area_mm2", "mean")]
)

caracterizacao["Volume do voxel (mm³)"] = (
    espacial[("voxel_volume_mm3", "mean")]
)

# ------------------------------------------------------------
# 4. Exibir
# ------------------------------------------------------------

print("=" * 60)
print("CARACTERIZAÇÃO DOS GRUPOS")
print("=" * 60)

display(caracterizacao)

# ============================================================
# CÉLULA 34 — PROPORÇÃO DE VOXELS COM INTENSIDADE ZERO
# ============================================================

def calcular_proporcao_zeros(valores):

    if valores.size == 0:
        return np.nan

    n_zeros = np.sum(valores == 0)

    return n_zeros / valores.size


zeros_dados = []

for grupo in GRUPOS:

    arquivos = sorted((IMAGENS_DIR / grupo).glob("*.nii*"))

    for caminho in arquivos:

        # Excluir o arquivo de teste do 7T
        if grupo == "7T" and caminho.name == "test_swi.nii":
            continue

        try:
            img, data = carregar_imagem(caminho)

            valores = obter_valores(data)

            if valores.size == 0:
                continue

            proporcao_zero = calcular_proporcao_zeros(valores)

            zeros_dados.append({
                "grupo": grupo,
                "filename": caminho.name,
                "n_voxels": valores.size,
                "n_zeros": int(np.sum(valores == 0)),
                "proporcao_zeros": proporcao_zero
            })

        except Exception as e:
            print(f"❌ Erro em {caminho.name}: {e}")


df_zeros = pd.DataFrame(zeros_dados)


# ------------------------------------------------------------
# Resumo por grupo
# ------------------------------------------------------------

resumo_zeros = (
    df_zeros
    .groupby("grupo")["proporcao_zeros"]
    .agg(["mean", "std", "min", "max"])
)


print("=" * 60)
print("PROPORÇÃO DE VOXELS COM INTENSIDADE ZERO")
print("=" * 60)

display(resumo_zeros)

# ============================================================
# CÉLULA 35 — ESTATÍSTICAS DOS VOXELS NÃO-ZERO
# ============================================================

dados_nao_zero = []

for grupo in GRUPOS:

    arquivos = sorted((IMAGENS_DIR / grupo).glob("*.nii*"))

    for caminho in arquivos:

        # Excluir o arquivo de teste do 7T
        if grupo == "7T" and caminho.name == "test_swi.nii":
            continue

        try:
            img, data = carregar_imagem(caminho)

            valores = obter_valores(data)

            if valores.size == 0:
                continue

            # Manter somente intensidades > 0
            valores_nz = valores[valores > 0]

            if valores_nz.size == 0:
                continue

            dados_nao_zero.append({
                "grupo": grupo,
                "filename": caminho.name,

                "n_voxels_nao_zero": valores_nz.size,

                "media_nao_zero": np.mean(valores_nz),

                "mediana_nao_zero": np.median(valores_nz),

                "std_nao_zero": np.std(valores_nz),

                "max_nao_zero": np.max(valores_nz),

                "min_nao_zero": np.min(valores_nz)
            })

        except Exception as e:
            print(f"❌ Erro em {caminho.name}: {e}")


df_nao_zero = pd.DataFrame(dados_nao_zero)


# ------------------------------------------------------------
# Resumo por grupo
# ------------------------------------------------------------

resumo_nao_zero = (
    df_nao_zero
    .groupby("grupo")
    [
        [
            "n_voxels_nao_zero",
            "min_nao_zero",
            "max_nao_zero",
            "media_nao_zero",
            "mediana_nao_zero",
            "std_nao_zero"
        ]
    ]
    .agg(["mean", "std"])
)


print("=" * 60)
print("ESTATÍSTICAS DOS VOXELS NÃO-ZERO")
print("=" * 60)

display(resumo_nao_zero)

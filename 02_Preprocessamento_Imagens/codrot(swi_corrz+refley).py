
import zipfile
from pathlib import Path

arquivo_zip = Path("/content/Imagens_root(acaled+)v5Final.zip")

print("Arquivo encontrado:", arquivo_zip.exists())

if arquivo_zip.exists():
    print("Tamanho:", round(arquivo_zip.stat().st_size / (1024**2), 2), "MB")
    print("ZIP válido:", zipfile.is_zipfile(arquivo_zip))

import zipfile
from pathlib import Path

pasta_trabalho = Path("/content/imagens_originais")
pasta_trabalho.mkdir(exist_ok=True)

with zipfile.ZipFile(arquivo_zip, "r") as zip_ref:
    zip_ref.extractall(pasta_trabalho)

print("Extração concluída!")
print("Pasta de destino:", pasta_trabalho)

arquivos_nii = [
    p for p in pasta_trabalho.rglob("*")
    if p.is_file() and (
        p.name.lower().endswith(".nii") or
        p.name.lower().endswith(".nii.gz")
    )
]

print("Total de imagens NIfTI encontradas:", len(arquivos_nii))

# Identificar imagens SWI scaled
imagens_scaled = [
    p for p in arquivos_nii
    if "scaled" in p.name.lower()
    and "cmbseg" not in p.name.lower()
]

# Identificar máscaras de CMBs
mascaras_cmb = [
    p for p in arquivos_nii
    if "cmbseg" in p.name.lower()
]

print("Total de imagens SWI scaled:", len(imagens_scaled))
print("Total de máscaras CMB:", len(mascaras_cmb))

print("\n--- IMAGENS SCALED ---")
for p in imagens_scaled:
    print(p.relative_to(pasta_trabalho))

print("\n--- MÁSCARAS CMB ---")
for p in mascaras_cmb:
    print(p.relative_to(pasta_trabalho))

from pathlib import Path

# Criar um dicionário para armazenar os pares
pares = {}

# Identificar as imagens scaled
for imagem in imagens_scaled:

    # Remover o prefixo "scaled_"
    identificador = imagem.name.replace("scaled_", "", 1)

    # Usar também o nome da pasta para evitar associações erradas
    chave = (str(imagem.parent), identificador)

    pares[chave] = {
        "scaled": imagem,
        "mascara": None
    }


# Associar as máscaras correspondentes
prefixo_mascara = "nonproj_cmbseg_v5_threshdeg2x5final"

for mascara in mascaras_cmb:

    nome = mascara.name

    if not nome.startswith(prefixo_mascara):
        continue

    # Retirar o prefixo específico da máscara
    identificador = nome[len(prefixo_mascara):]

    # Retirar "scaled_" para comparar com a imagem
    identificador = identificador.replace("scaled_", "", 1)

    chave = (str(mascara.parent), identificador)

    if chave in pares:
        pares[chave]["mascara"] = mascara


# Mostrar resultado
print("TOTAL DE PARES:", len(pares))

print("\nVERIFICAÇÃO DOS PARES:\n")

for chave, arquivos in sorted(pares.items()):

    scaled = arquivos["scaled"]
    mascara = arquivos["mascara"]

    if mascara is not None:
        print("[OK]", scaled.parent.name, scaled.name)
    else:
        print("[SEM MÁSCARA]", scaled)

import nibabel as nib
import numpy as np

print("VERIFICAÇÃO DA GEOMETRIA DOS PARES")
print("=" * 65)

for chave, arquivos in sorted(pares.items()):

    scaled = arquivos["scaled"]
    mascara = arquivos["mascara"]

    if mascara is None:
        continue

    # Carregar os cabeçalhos
    img_s = nib.load(str(scaled))
    img_m = nib.load(str(mascara))

    # Comparar dimensões
    mesmas_dimensoes = img_s.shape == img_m.shape

    # Comparar espaçamento
    mesmo_espacamento = np.allclose(
        img_s.header.get_zooms()[:3],
        img_m.header.get_zooms()[:3],
        atol=1e-5
    )

    # Comparar matrizes affine
    mesma_affine = np.allclose(
        img_s.affine,
        img_m.affine,
        atol=1e-5
    )

    print(f"\nExame: {scaled.parent.name}")
    print("Dimensões iguais:", mesmas_dimensoes)
    print("Espaçamento igual:", mesmo_espacamento)
    print("Affine igual:", mesma_affine)
    print("Orientação scaled:", nib.aff2axcodes(img_s.affine))
    print("Orientação máscara:", nib.aff2axcodes(img_m.affine))

    if not (mesmas_dimensoes and mesmo_espacamento and mesma_affine):
        print("ATENÇÃO: PAR DE ARQUIVOS COM INCONSISTÊNCIA GEOMÉTRICA")

from pathlib import Path

# Procurar arquivos NIfTI diretamente em /content
originais_encontradas = [
    p for p in Path("/content").glob("*.nii*")
    if "20201015" in p.name
    and "scaled" not in p.name.lower()
]

print("Arquivos encontrados:")

for p in originais_encontradas:
    print(p)

caminho_original = str(originais_encontradas[0])

print("SWI original localizada:", caminho_original)

from pathlib import Path

pasta_p4pre = Path(
    "/content/imagens_originais/Imagens_root(acaled+)v5Final/P4pre"
)

arquivos_scaled_p4pre = [
    p for p in pasta_p4pre.glob("*.nii*")
    if p.name.startswith("scaled_")
]

print("Imagens SWI scaled encontradas:")
for p in arquivos_scaled_p4pre:
    print(p)

assert len(arquivos_scaled_p4pre) == 1, "Quantidade inesperada de imagens SWI scaled."

caminho_scaled = str(arquivos_scaled_p4pre[0])
print("\nImagem SWI scaled selecionada:", caminho_scaled)

import nibabel as nib
import numpy as np

img_original = nib.load(caminho_original)
img_scaled = nib.load(caminho_scaled)

print("===== SWI ORIGINAL =====")
print("Dimensões:", img_original.shape)
print("Espaçamento:", img_original.header.get_zooms()[:3])
print("Orientação:", nib.aff2axcodes(img_original.affine))
print("Affine:\n", np.round(img_original.affine, 3))

print("\n===== SWI SCALED =====")
print("Dimensões:", img_scaled.shape)
print("Espaçamento:", img_scaled.header.get_zooms()[:3])
print("Orientação:", nib.aff2axcodes(img_scaled.affine))
print("Affine:\n", np.round(img_scaled.affine, 3))

print("\n===== COMPARAÇÃO =====")
print("Mesmas dimensões:", img_original.shape == img_scaled.shape)
print("Mesmo espaçamento:",
      np.allclose(img_original.header.get_zooms()[:3],
                  img_scaled.header.get_zooms()[:3]))
print("Mesma affine:",
      np.allclose(img_original.affine, img_scaled.affine, atol=1e-5))

import matplotlib.pyplot as plt
import numpy as np
import nibabel as nib

dados_original = img_original.get_fdata()
dados_scaled = img_scaled.get_fdata()

# Corte axial central
corte = dados_original.shape[2] // 2

fig, ax = plt.subplots(1, 2, figsize=(12, 6))

ax[0].imshow(dados_original[:, :, corte].T, cmap="gray", origin="lower")
ax[0].set_title("SWI original")

ax[1].imshow(dados_scaled[:, :, corte].T, cmap="gray", origin="lower")
ax[1].set_title("SWI scaled")

for a in ax:
    a.axis("off")

plt.tight_layout()
plt.show()

dados_scaled_corrigidos = np.flip(dados_scaled, axis=(0, 1))

import matplotlib.pyplot as plt
import numpy as np

# Rotação de 180° no plano axial
dados_scaled_corrigidos = np.flip(dados_scaled, axis=(0, 1))

corte = dados_original.shape[2] // 2

fig, ax = plt.subplots(1, 3, figsize=(16, 6))

ax[0].imshow(
    dados_original[:, :, corte].T,
    cmap="gray",
    origin="lower"
)
ax[0].set_title("SWI original")

ax[1].imshow(
    dados_scaled[:, :, corte].T,
    cmap="gray",
    origin="lower"
)
ax[1].set_title("SWI scaled — antes")

ax[2].imshow(
    dados_scaled_corrigidos[:, :, corte].T,
    cmap="gray",
    origin="lower"
)
ax[2].set_title("SWI scaled — após rotação de 180°")

for a in ax:
    a.axis("off")

plt.tight_layout()
plt.show()

import matplotlib.pyplot as plt
import numpy as np

# Selecionar cinco cortes distribuídos ao longo do volume
indices = np.linspace(20, 140, 5, dtype=int)

fig, ax = plt.subplots(2, 5, figsize=(18, 8))

for i, corte in enumerate(indices):

    ax[0, i].imshow(
        dados_original[:, :, corte].T,
        cmap="gray",
        origin="lower"
    )
    ax[0, i].set_title(f"Original - corte {corte}")

    ax[1, i].imshow(
        dados_scaled[:, :, corte].T,
        cmap="gray",
        origin="lower"
    )
    ax[1, i].set_title(f"Scaled - corte {corte}")

    ax[0, i].axis("off")
    ax[1, i].axis("off")

plt.tight_layout()
plt.show()

import numpy as np
import matplotlib.pyplot as plt

# Inverter somente a ordem dos cortes no eixo Z
dados_scaled_corrigidos = np.flip(dados_scaled, axis=2)

indices = [20, 50, 80, 110, 140]

fig, ax = plt.subplots(2, 5, figsize=(18, 8))

for i, corte in enumerate(indices):

    ax[0, i].imshow(
        dados_original[:, :, corte].T,
        cmap="gray",
        origin="lower"
    )
    ax[0, i].set_title(f"Original - corte {corte}")

    ax[1, i].imshow(
        dados_scaled_corrigidos[:, :, corte].T,
        cmap="gray",
        origin="lower"
    )
    ax[1, i].set_title(f"Scaled corrigida - corte {corte}")

    ax[0, i].axis("off")
    ax[1, i].axis("off")

plt.tight_layout()
plt.show()

import nibabel as nib
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# Localizar a máscara correspondente ao P4pre
arquivos_mascara = [
    p for p in pasta_p4pre.glob("*.nii*")
    if p.name.startswith("nonproj_cmbseg")
]

assert len(arquivos_mascara) == 1

caminho_mascara = str(arquivos_mascara[0])
img_mascara = nib.load(caminho_mascara)
dados_mascara = img_mascara.get_fdata()

print("Dimensões da máscara:", dados_mascara.shape)
print("Orientação:", nib.aff2axcodes(img_mascara.affine))
print("Affine igual à SWI scaled:",
      np.allclose(img_mascara.affine, img_scaled.affine))

# Inverter a ordem dos cortes da máscara
dados_mascara_corrigidos = np.flip(dados_mascara, axis=2)

# Visualizar a máscara sobre a SWI corrigida
corte = 80

fig, ax = plt.subplots(1, 2, figsize=(12, 6))

ax[0].imshow(
    dados_scaled_corrigidos[:, :, corte].T,
    cmap="gray",
    origin="lower"
)
ax[0].set_title("SWI corrigida")

ax[1].imshow(
    dados_scaled_corrigidos[:, :, corte].T,
    cmap="gray",
    origin="lower"
)

mascara_corte = dados_mascara_corrigidos[:, :, corte].T

ax[1].imshow(
    np.ma.masked_where(mascara_corte == 0, mascara_corte),
    cmap="autumn",
    alpha=0.8,
    origin="lower"
)
ax[1].set_title("SWI corrigida + máscara de CMBs")

for a in ax:
    a.axis("off")

plt.tight_layout()
plt.show()

# Identificar os cortes que possuem marcações na máscara
cortes_com_mascara = np.where(
    np.sum(dados_mascara_corrigidos > 0, axis=(0, 1)) > 0
)[0]

print("Quantidade de cortes com marcações:", len(cortes_com_mascara))

# Selecionar até 5 cortes distribuídos entre eles
indices = np.linspace(
    0,
    len(cortes_com_mascara) - 1,
    min(5, len(cortes_com_mascara)),
    dtype=int
)

cortes_selecionados = cortes_com_mascara[indices]

fig, ax = plt.subplots(1, len(cortes_selecionados),
                       figsize=(5 * len(cortes_selecionados), 5))

if len(cortes_selecionados) == 1:
    ax = [ax]

for eixo, corte in zip(ax, cortes_selecionados):

    eixo.imshow(
        dados_scaled_corrigidos[:, :, corte].T,
        cmap="gray",
        origin="lower"
    )

    mascara = dados_mascara_corrigidos[:, :, corte].T

    eixo.imshow(
        np.ma.masked_where(mascara == 0, mascara),
        cmap="autumn",
        alpha=0.8,
        origin="lower"
    )

    eixo.set_title(f"Corte {corte}")
    eixo.axis("off")

plt.tight_layout()
plt.show()

from pathlib import Path
import nibabel as nib
import numpy as np
import os

# Pasta de origem
pasta_origem = Path(
    "/content/imagens_originais/Imagens_root(acaled+)v5Final"
)

# Pasta de destino
pasta_destino = Path("/content/imagens_corrigidas")

# Localizar arquivos
arquivos_swi = list(pasta_origem.rglob("scaled_*.nii*"))

prefixo_mascara = "nonproj_cmbseg_v5_threshdeg2x5final"

arquivos_mascara = [
    p for p in pasta_origem.rglob("*.nii*")
    if p.name.startswith(prefixo_mascara)
]

# Organizar máscaras por nome correspondente
mascaras_por_nome = {
    p.name[len(prefixo_mascara):]: p
    for p in arquivos_mascara
}

print("SWIs encontradas:", len(arquivos_swi))
print("Máscaras encontradas:", len(arquivos_mascara))

# Verificar correspondência
pares = []

for swi in arquivos_swi:
    nome_mascara = swi.name

    if nome_mascara not in mascaras_por_nome:
        print("Máscara não encontrada para:", swi.name)
        continue

    pares.append((swi, mascaras_por_nome[nome_mascara]))

assert len(pares) == 33, (
    f"Esperados 33 pares, mas foram encontrados {len(pares)}."
)

assert len(arquivos_swi) == 33
assert len(arquivos_mascara) == 33

print("\nTodos os 33 pares foram identificados.")

# Função para inverter o eixo Z e salvar
def corrigir_e_salvar(arquivo_entrada, arquivo_saida):

    img = nib.load(str(arquivo_entrada))

    dados = img.get_fdata(dtype=np.float32)

    # Inversão da ordem dos cortes no eixo Z
    dados_corrigidos = np.flip(dados, axis=2).copy()

    # Preservar cabeçalho e geometria espacial
    header = img.header.copy()

    imagem_corrigida = nib.Nifti1Image(
        dados_corrigidos,
        img.affine,
        header
    )

    # Preservar os códigos das matrizes qform e sform
    imagem_corrigida.set_qform(
        img.affine,
        code=int(img.header["qform_code"])
    )

    imagem_corrigida.set_sform(
        img.affine,
        code=int(img.header["sform_code"])
    )

    arquivo_saida.parent.mkdir(parents=True, exist_ok=True)

    nib.save(imagem_corrigida, str(arquivo_saida))


# Processar os pares
for swi, mascara in pares:

    subpasta = swi.parent.relative_to(pasta_origem)
    destino = pasta_destino / subpasta

    nome_swi = swi.name.replace("scaled_", "scaled_corrigida_")
    nome_mascara = mascara.name.replace(
        prefixo_mascara,
        "mascara_corrigida_"
    )

    corrigir_e_salvar(swi, destino / nome_swi)
    corrigir_e_salvar(mascara, destino / nome_mascara)

print("\nProcessamento concluído!")
print("Arquivos salvos em:", pasta_destino)
print("Pares processados:", len(pares))

arquivos_corrigidos = list(pasta_destino.rglob("*.nii*"))

print("Total de arquivos corrigidos:", len(arquivos_corrigidos))
print("SWIs:", len(list(pasta_destino.rglob("scaled_corrigida_*.nii*"))))
print("Máscaras:", len(list(pasta_destino.rglob("mascara_corrigida_*.nii*"))))

import shutil

arquivo_zip = shutil.make_archive(
    "/content/imagens_corrigidas",
    "zip",
    "/content/imagens_corrigidas"
)

print("Arquivo compactado:", arquivo_zip)

from google.colab import files

files.download("/content/imagens_corrigidas.zip")

# Inverter os cortes no eixo Z e refletir horizontalmente
dados_scaled_final_teste = np.flip(
    dados_scaled,
    axis=(0, 2)
)

corte = 80

fig, ax = plt.subplots(1, 2, figsize=(12, 6))

ax[0].imshow(
    dados_original[:, :, corte].T,
    cmap="gray",
    origin="lower"
)
ax[0].set_title("SWI original")

ax[1].imshow(
    dados_scaled_final_teste[:, :, corte].T,
    cmap="gray",
    origin="lower"
)
ax[1].set_title("SWI scaled — Z corrigido + reflexão")

for a in ax:
    a.axis("off")

plt.tight_layout()
plt.show()

import numpy as np
import matplotlib.pyplot as plt

# Opção 1: somente inversão de Z
opcao_1 = np.flip(dados_scaled, axis=2)

# Opção 2: inversão de Z + reflexão no eixo X
opcao_2 = np.flip(dados_scaled, axis=(0, 2))

# Opção 3: inversão de Z + reflexão no eixo Y
opcao_3 = np.flip(dados_scaled, axis=(1, 2))

corte = 80

fig, ax = plt.subplots(1, 4, figsize=(20, 6))

imagens = [
    (dados_original, "SWI original"),
    (opcao_1, "Somente Z"),
    (opcao_2, "Z + reflexão X"),
    (opcao_3, "Z + reflexão Y")
]

for eixo, (dados, titulo) in zip(ax, imagens):
    eixo.imshow(
        dados[:, :, corte].T,
        cmap="gray",
        origin="lower"
    )
    eixo.set_title(titulo)
    eixo.axis("off")

plt.tight_layout()
plt.show()

from pathlib import Path
import nibabel as nib
import numpy as np

pasta_origem = Path(
    "/content/imagens_originais/Imagens_root(acaled+)v5Final"
)

pasta_destino = Path(
    "/content/imagens_corrigidas_Z_reflexaoY"
)

prefixo_mascara = "nonproj_cmbseg_v5_threshdeg2x5final"

# Localizar SWIs e máscaras originais
arquivos_swi = list(pasta_origem.rglob("scaled_*.nii*"))

arquivos_mascara = [
    p for p in pasta_origem.rglob("*.nii*")
    if p.name.startswith(prefixo_mascara)
]

mascaras_por_nome = {
    p.name[len(prefixo_mascara):]: p
    for p in arquivos_mascara
}

pares = []

for swi in arquivos_swi:
    mascara = mascaras_por_nome.get(swi.name)

    if mascara is not None:
        pares.append((swi, mascara))

assert len(pares) == 33, f"Foram encontrados {len(pares)} pares."

def corrigir_arquivo(entrada, saida):

    img = nib.load(str(entrada))

    # Preservar o tipo de dado original
    dados = np.asanyarray(img.dataobj)

    # Inverter os eixos Y e Z
    dados_corrigidos = np.flip(dados, axis=(1, 2)).copy()

    header = img.header.copy()

    img_corrigida = nib.Nifti1Image(
        dados_corrigidos,
        img.affine,
        header
    )

    img_corrigida.set_qform(
        img.affine,
        code=int(img.header["qform_code"])
    )

    img_corrigida.set_sform(
        img.affine,
        code=int(img.header["sform_code"])
    )

    saida.parent.mkdir(parents=True, exist_ok=True)
    nib.save(img_corrigida, str(saida))


for swi, mascara in pares:

    subpasta = swi.parent.relative_to(pasta_origem)
    destino = pasta_destino / subpasta

    nome_swi = swi.name.replace(
        "scaled_",
        "scaled_corrigida_Z_reflexaoY_"
    )

    nome_mascara = mascara.name.replace(
        prefixo_mascara,
        "mascara_corrigida_Z_reflexaoY_"
    )

    corrigir_arquivo(swi, destino / nome_swi)
    corrigir_arquivo(mascara, destino / nome_mascara)

print("Processamento concluído!")
print("Pares processados:", len(pares))
print("Arquivos gerados:", len(list(pasta_destino.rglob("*.nii*"))))

import shutil
from pathlib import Path

pasta = Path("/content/imagens_corrigidas_Z_reflexaoY")

# Conferir quantidade de arquivos
arquivos = list(pasta.rglob("*.nii*"))

print("Arquivos encontrados:", len(arquivos))

assert len(arquivos) == 66, "A quantidade de arquivos está incorreta!"

# Criar arquivo ZIP
arquivo_zip = shutil.make_archive(
    "/content/imagens_corrigidas_Z_reflexaoY",
    "zip",
    root_dir=pasta
)

print("Arquivo ZIP criado:", arquivo_zip)

from google.colab import files

files.download(
    "/content/imagens_corrigidas_Z_reflexaoY.zip"
)

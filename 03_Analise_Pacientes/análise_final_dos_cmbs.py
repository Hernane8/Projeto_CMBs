
from pathlib import Path

pasta_documentos = Path("/content/drive/MyDrive/Documentos ICs_(Hernane)")

print("Pasta encontrada:", pasta_documentos.exists())

if pasta_documentos.exists():
    for item in sorted(pasta_documentos.iterdir()):
        print(item.name, "|", "Pasta" if item.is_dir() else "Arquivo")

# Manipulação de caminhos e arquivos
from pathlib import Path

# Extração de arquivos ZIP
import zipfile

# Manipulação de dados numéricos
import numpy as np

# Leitura de imagens médicas no formato NIfTI
import nibabel as nib

# Organização de tabelas
import pandas as pd

!pip install nibabel

from google.colab import drive

drive.mount('/content/drive')

# Caminho do arquivo ZIP no Google Drive
arquivo_zip = Path(
    "/content/drive/MyDrive/Documentos ICs_(Hernane)/Imagens corregistradas.zip"
)

# Diretório de destino no ambiente do Colab
pasta_trabalho = Path("/content/Projeto_CMBs")

# Verificar se o arquivo ZIP existe
print("Arquivo ZIP encontrado:", arquivo_zip.exists())

# Verificar o tamanho do arquivo
if arquivo_zip.exists():
    tamanho_gb = arquivo_zip.stat().st_size / (1024**3)
    print(f"Tamanho do arquivo: {tamanho_gb:.2f} GB")

import zipfile
import shutil
from pathlib import Path

# Caminho do ZIP atualizado no Google Drive
arquivo_zip = Path(
    "/content/drive/MyDrive/Documentos ICs_(Hernane)/Imagens corregistradas.zip"
)

# Pasta de extração
pasta_trabalho = Path("/content/Projeto_CMBs_v2")

# Verificar se o ZIP existe
if not arquivo_zip.exists():
    raise FileNotFoundError(
        f"Arquivo ZIP não encontrado: {arquivo_zip}"
    )

# Remover a extração anterior
if pasta_trabalho.exists():
    shutil.rmtree(pasta_trabalho)

# Testar a integridade e extrair novamente
with zipfile.ZipFile(arquivo_zip, "r") as zip_ref:

    arquivo_com_erro = zip_ref.testzip()

    if arquivo_com_erro is not None:
        raise RuntimeError(
            f"Erro no arquivo ZIP: {arquivo_com_erro}"
        )

    print("ZIP íntegro. Extraindo a versão atualizada...")
    zip_ref.extractall(pasta_trabalho)

print("Extração concluída!")

pasta_pacientes = pasta_trabalho / "Imagens corregistradas"

pacientes = sorted([
    pasta for pasta in pasta_pacientes.iterdir()
    if pasta.is_dir() and pasta.name.startswith("IC_p")
])

print("Total de pacientes:", len(pacientes))

for paciente in pacientes:

    arquivos = sorted(paciente.glob("*.nii"))

    print(f"\nPaciente: {paciente.name}")
    print(f"Quantidade de arquivos: {len(arquivos)}")

    for arquivo in arquivos:
        print(" -", arquivo.name)

!pip install nibabel

import nibabel as nib
import numpy as np
import pandas as pd
from pathlib import Path

def inspecionar_nifti(caminho):

    imagem = nib.load(str(caminho))

    return {
        "shape": imagem.shape[:3],
        "espacamento_mm": imagem.header.get_zooms()[:3],
        "orientacao": nib.aff2axcodes(imagem.affine),
        "volume_voxel_mm3": abs(
            np.linalg.det(imagem.affine[:3, :3])
        ),
        "affine": imagem.affine
    }

resultados = []

for paciente in pacientes:

    for arquivo in sorted(paciente.glob("*.nii")):

        dados = inspecionar_nifti(arquivo)

        resultados.append({
            "Paciente": paciente.name,
            "Arquivo": arquivo.name,
            "Shape": dados["shape"],
            "Espaçamento (mm)": dados["espacamento_mm"],
            "Orientação": dados["orientacao"],
            "Volume voxel (mm³)": dados["volume_voxel_mm3"]
        })

df_geometria = pd.DataFrame(resultados)

display(df_geometria)

resultados_affine = []

for paciente in pacientes:

    arquivos = list(paciente.glob("*.nii"))

    # Identificar a SWI pós-RT
    swi = [
        arq for arq in arquivos
        if arq.name.startswith("scaledSWI")
    ]

    if len(swi) != 1:
        print(f"ERRO: SWI não identificada unicamente em {paciente.name}")
        continue

    img_ref = nib.load(str(swi[0]))
    affine_ref = img_ref.affine
    shape_ref = img_ref.shape[:3]

    for arquivo in arquivos:

        img = nib.load(str(arquivo))

        diferenca = np.max(
            np.abs(img.affine - affine_ref)
        )

        mesma_shape = img.shape[:3] == shape_ref

        mesmo_affine = np.allclose(
            img.affine,
            affine_ref,
            atol=1e-4,
            rtol=0
        )

        resultados_affine.append({
            "Paciente": paciente.name,
            "Arquivo": arquivo.name,
            "Shape compatível": mesma_shape,
            "Affine compatível": mesmo_affine,
            "Diferença máxima affine": diferenca
        })

df_affine = pd.DataFrame(resultados_affine)

display(df_affine)

import numpy as np
import nibabel as nib
import pandas as pd

resultados_conteudo = []

for paciente in pacientes:

    arquivos = list(paciente.glob("*.nii"))

    # Identificar os arquivos de cada paciente
    arquivo_pos = [
        a for a in arquivos
        if a.name.startswith(("CMBmask", "CMBscaled"))
    ]

    arquivo_pre = [
        a for a in arquivos
        if a.name == "Volume_CMBpre-to-SWIpos.nii"
    ]

    arquivo_dose = [
        a for a in arquivos
        if a.name == "Volume_DoseMap-to-SWIpos.nii"
    ]

    arquivo_ptv = [
        a for a in arquivos
        if a.name == "Volume_PTV-to-SWIpos.nii"
    ]

    # Conferir se cada arquivo foi identificado unicamente
    grupos = {
        "CMB_pos": arquivo_pos,
        "CMB_pre": arquivo_pre,
        "Dose": arquivo_dose,
        "PTV": arquivo_ptv
    }

    for nome, grupo in grupos.items():
        if len(grupo) != 1:
            raise ValueError(
                f"{paciente.name}: {nome} possui "
                f"{len(grupo)} arquivos identificados."
            )

    # Inspecionar cada volume
    for tipo, grupo in grupos.items():

        caminho = grupo[0]
        imagem = nib.load(str(caminho))
        dados = np.asarray(imagem.dataobj)

        finitos = dados[np.isfinite(dados)]

        if finitos.size == 0:
            raise ValueError(
                f"{paciente.name}: {tipo} não possui valores finitos."
            )

        resultado = {
            "Paciente": paciente.name,
            "Tipo": tipo,
            "Arquivo": caminho.name,
            "Mínimo": float(finitos.min()),
            "Máximo": float(finitos.max()),
            "Média": float(finitos.mean()),
            "Voxels não nulos": int(np.count_nonzero(dados)),
            "Valores únicos": None
        }

        # Para as máscaras, verificar os valores distintos
        if tipo in ["CMB_pos", "CMB_pre", "PTV"]:

            valores, contagens = np.unique(
                dados,
                return_counts=True
            )

            resultado["Valores únicos"] = valores[:20].tolist()

            resultado["Quantidade de valores distintos"] = len(valores)

            resultado["Máscara binária"] = bool(
                np.all(np.isin(valores, [0, 1]))
            )

        # Para o mapa de dose, calcular estatísticas adicionais
        if tipo == "Dose":

            dose_positiva = finitos[finitos > 0]

            if dose_positiva.size > 0:

                resultado["Dose P50 (Gy)"] = float(
                    np.percentile(dose_positiva, 50)
                )

                resultado["Dose P95 (Gy)"] = float(
                    np.percentile(dose_positiva, 95)
                )

                resultado["Dose P99 (Gy)"] = float(
                    np.percentile(dose_positiva, 99)
                )

        resultados_conteudo.append(resultado)

df_conteudo = pd.DataFrame(resultados_conteudo)

display(df_conteudo)

diagnostico_pos = []

for paciente in pacientes:

    arquivos = [
        a for a in paciente.glob("*.nii")
        if a.name.startswith(("CMBmask", "CMBscaled"))
    ]

    if len(arquivos) != 1:
        raise ValueError(
            f"Máscara pós-RT não identificada em {paciente.name}"
        )

    imagem = nib.load(str(arquivos[0]))
    dados = np.asarray(imagem.dataobj)

    positivos = dados[dados > 0]

    valores_positivos = np.unique(positivos)

    diagnostico_pos.append({
        "Paciente": paciente.name,
        "Arquivo": arquivos[0].name,
        "Tipo de dado": str(imagem.get_data_dtype()),
        "Slope": imagem.dataobj.slope,
        "Intercept": imagem.dataobj.inter,
        "Voxels positivos": int(positivos.size),
        "Quantidade de valores positivos distintos": len(valores_positivos),
        "Menor valor positivo": (
            float(positivos.min()) if positivos.size else np.nan
        ),
        "Maior valor positivo": (
            float(positivos.max()) if positivos.size else np.nan
        ),
        "Valores positivos (até 10)": valores_positivos[:10].tolist()
    })

df_diagnostico_pos = pd.DataFrame(diagnostico_pos)

display(df_diagnostico_pos)

from scipy import ndimage
import numpy as np
import nibabel as nib
import pandas as pd

# Conectividade 26: vizinhança 3 x 3 x 3
estrutura = np.ones((3, 3, 3), dtype=bool)

volume_voxel_mm3 = 0.156936  # valor aproximado

resultados_contagem = []

for paciente in pacientes:

    arquivos = list(paciente.glob("*.nii"))

    arquivo_pos = [
        a for a in arquivos
        if a.name.startswith(("CMBmask", "CMBscaled"))
    ][0]

    arquivo_pre = [
        a for a in arquivos
        if a.name == "Volume_CMBpre-to-SWIpos.nii"
    ][0]

    for periodo, caminho in [
        ("Pré-RT", arquivo_pre),
        ("Pós-RT", arquivo_pos)
    ]:

        imagem = nib.load(str(caminho))
        dados = np.asarray(imagem.dataobj)

        # Converter em máscara binária
        mascara = dados > 0

        # Identificar componentes conectados
        rotulos, numero_candidatos = ndimage.label(
            mascara,
            structure=estrutura
        )

        # Número de voxels de cada candidato
        tamanhos = np.bincount(
            rotulos.ravel()
        )[1:]

        resultados_contagem.append({
            "Paciente": paciente.name,
            "Período": periodo,
            "Número de candidatos": int(numero_candidatos),
            "Voxels positivos": int(mascara.sum()),
            "Volume total (mm³)": float(
                mascara.sum() * volume_voxel_mm3
            ),
            "Menor candidato (voxels)": (
                int(tamanhos.min()) if tamanhos.size else 0
            ),
            "Maior candidato (voxels)": (
                int(tamanhos.max()) if tamanhos.size else 0
            )
        })

df_contagem = pd.DataFrame(resultados_contagem)

display(df_contagem)

from scipy import ndimage
import numpy as np
import pandas as pd
import nibabel as nib

# Estruturas de conectividade
estruturas = {
    6: ndimage.generate_binary_structure(3, 1),
    18: ndimage.generate_binary_structure(3, 2),
    26: ndimage.generate_binary_structure(3, 3)
}

resultados_conectividade = []

for paciente in pacientes:

    arquivos = list(paciente.glob("*.nii"))

    arquivo_pos = [
        a for a in arquivos
        if a.name.startswith(("CMBmask", "CMBscaled"))
    ][0]

    arquivo_pre = [
        a for a in arquivos
        if a.name == "Volume_CMBpre-to-SWIpos.nii"
    ][0]

    for periodo, caminho in [
        ("Pré-RT", arquivo_pre),
        ("Pós-RT", arquivo_pos)
    ]:

        imagem = nib.load(str(caminho))
        dados = np.asarray(imagem.dataobj)

        mascara = dados > 0

        for conectividade, estrutura in estruturas.items():

            rotulos, numero = ndimage.label(
                mascara,
                structure=estrutura
            )

            resultados_conectividade.append({
                "Paciente": paciente.name,
                "Período": periodo,
                "Conectividade": conectividade,
                "Número de componentes": int(numero)
            })

df_conectividade = pd.DataFrame(
    resultados_conectividade
)

tabela_conectividade = df_conectividade.pivot(
    index=["Paciente", "Período"],
    columns="Conectividade",
    values="Número de componentes"
).reset_index()

tabela_conectividade.columns.name = None

display(tabela_conectividade)

import numpy as np
import pandas as pd
import nibabel as nib
from scipy import ndimage

estrutura = ndimage.generate_binary_structure(3, 3)

resultados_tamanho = []

for paciente in pacientes:

    arquivos = list(paciente.glob("*.nii"))

    arquivo_pos = [
        a for a in arquivos
        if a.name.startswith(("CMBmask", "CMBscaled"))
    ][0]

    arquivo_pre = [
        a for a in arquivos
        if a.name == "Volume_CMBpre-to-SWIpos.nii"
    ][0]

    for periodo, caminho in [
        ("Pré-RT", arquivo_pre),
        ("Pós-RT", arquivo_pos)
    ]:

        imagem = nib.load(str(caminho))
        dados = np.asarray(imagem.dataobj)
        mascara = dados > 0

        rotulos, numero = ndimage.label(
            mascara,
            structure=estrutura
        )

        tamanhos = np.bincount(rotulos.ravel())[1:]

        if numero > 0:
            resultados_tamanho.append({
                "Paciente": paciente.name,
                "Período": periodo,
                "Número de componentes": numero,
                "Menor componente (voxels)": int(np.min(tamanhos)),
                "Mediana (voxels)": float(np.median(tamanhos)),
                "Maior componente (voxels)": int(np.max(tamanhos)),
                "Total de voxels": int(np.sum(tamanhos))
            })

df_tamanho_componentes = pd.DataFrame(resultados_tamanho)

display(
    df_tamanho_componentes.sort_values(
        ["Paciente", "Período"]
    ).reset_index(drop=True)
)

import numpy as np
import nibabel as nib
import zipfile
from pathlib import Path
from scipy import ndimage

# Pasta de saída
pasta_labels = Path("/content/Projeto_CMBs_v2/Mapas_rotulos")
pasta_labels.mkdir(parents=True, exist_ok=True)

# Conectividade 26
estrutura = ndimage.generate_binary_structure(3, 3)

arquivos_gerados = []

for paciente in pacientes:

    arquivos = list(paciente.glob("*.nii"))

    arquivo_pos = [
        a for a in arquivos
        if a.name.startswith(("CMBmask", "CMBscaled"))
    ][0]

    arquivo_pre = [
        a for a in arquivos
        if a.name == "Volume_CMBpre-to-SWIpos.nii"
    ][0]

    for periodo, caminho in [
        ("Pre", arquivo_pre),
        ("Pos", arquivo_pos)
    ]:

        imagem = nib.load(str(caminho))
        dados = np.asarray(imagem.dataobj)

        # Transformar a máscara em binária
        mascara = dados > 0

        # Identificar componentes conectados
        rotulos, numero = ndimage.label(
            mascara,
            structure=estrutura
        )

        # Criar imagem preservando affine e geometria
        cabecalho = imagem.header.copy()
        cabecalho.set_data_dtype(np.uint16)
        cabecalho.set_slope_inter(None, None)

        imagem_labels = nib.Nifti1Image(
            rotulos.astype(np.uint16),
            imagem.affine,
            header=cabecalho
        )

        # Nome do arquivo
        nome_saida = (
            f"{paciente.name}_CMBlabels_{periodo}.nii.gz"
        )

        caminho_saida = pasta_labels / nome_saida

        nib.save(imagem_labels, str(caminho_saida))

        arquivos_gerados.append(caminho_saida)

        print(
            f"{paciente.name} | {periodo} | "
            f"{numero} componentes"
        )

# Compactar todos os mapas em um ZIP
arquivo_zip_labels = Path(
    "/content/Projeto_CMBs_v2/Mapas_rotulos.zip"
)

with zipfile.ZipFile(
    arquivo_zip_labels,
    "w",
    compression=zipfile.ZIP_DEFLATED
) as zip_ref:

    for arquivo in arquivos_gerados:
        zip_ref.write(
            arquivo,
            arcname=arquivo.name
        )

print("\nProcessamento concluído!")
print(f"Mapas gerados: {len(arquivos_gerados)}")
print(f"Arquivo ZIP: {arquivo_zip_labels}")

import shutil

destino = Path(
    "/content/drive/MyDrive/Documentos ICs_(Hernane)/Mapas_rotulos.zip"
)

shutil.copy2(arquivo_zip_labels, destino)

print("Arquivo salvo no Google Drive:")
print(destino)

import numpy as np
import pandas as pd
import nibabel as nib
from scipy import ndimage
from pathlib import Path

estrutura = ndimage.generate_binary_structure(3, 3)

resultados_candidatos = []

for paciente in pacientes:

    arquivos = list(paciente.glob("*.nii"))

    arquivo_pos = [
        a for a in arquivos
        if a.name.startswith(("CMBmask", "CMBscaled"))
    ][0]

    arquivo_pre = [
        a for a in arquivos
        if a.name == "Volume_CMBpre-to-SWIpos.nii"
    ][0]

    arquivo_dose = [
        a for a in arquivos
        if a.name == "Volume_DoseMap-to-SWIpos.nii"
    ][0]

    arquivo_ptv = [
        a for a in arquivos
        if a.name == "Volume_PTV-to-SWIpos.nii"
    ][0]

    # Carregar dose e PTV
    img_dose = nib.load(str(arquivo_dose))
    dose = np.asarray(img_dose.dataobj, dtype=np.float64)

    img_ptv = nib.load(str(arquivo_ptv))
    ptv = np.asarray(img_ptv.dataobj) > 0

    # Validar geometria
    if dose.shape != ptv.shape:
        raise ValueError(f"Dimensões incompatíveis em {paciente.name}")

    if not np.allclose(img_dose.affine, img_ptv.affine, atol=1e-5):
        raise ValueError(f"Affines incompatíveis em {paciente.name}")

    if not np.all(np.isfinite(dose)):
        raise ValueError(f"Dose contém valores inválidos em {paciente.name}")

    # Volume físico do voxel
    volume_voxel = abs(np.linalg.det(img_dose.affine[:3, :3]))

    for periodo, caminho_cmb in [
        ("Pré-RT", arquivo_pre),
        ("Pós-RT", arquivo_pos)
    ]:

        img_cmb = nib.load(str(caminho_cmb))
        cmb = np.asarray(img_cmb.dataobj) > 0

        # Validar geometria da máscara
        if cmb.shape != dose.shape:
            raise ValueError(
                f"Dimensões incompatíveis: {paciente.name} - {periodo}"
            )

        if not np.allclose(img_cmb.affine, img_dose.affine, atol=1e-5):
            raise ValueError(
                f"Affines incompatíveis: {paciente.name} - {periodo}"
            )

        # Identificar componentes
        rotulos, numero = ndimage.label(
            cmb,
            structure=estrutura
        )

        for identificador in range(1, numero + 1):

            componente = rotulos == identificador

            n_voxels = int(np.count_nonzero(componente))

            # Sobreposição com PTV
            voxels_ptv = int(np.count_nonzero(componente & ptv))
            sobreposicao = 100 * voxels_ptv / n_voxels

            classificacao = (
                "Dentro do PTV"
                if sobreposicao >= 50
                else "Fora do PTV"
            )

            # Dose nos voxels do candidato
            doses_candidato = dose[componente]

            resultados_candidatos.append({
                "Paciente": paciente.name,
                "Período": periodo,
                "Candidato": identificador,
                "Voxels": n_voxels,
                "Volume (mm³)": n_voxels * volume_voxel,
                "Voxels no PTV": voxels_ptv,
                "Sobreposição com PTV (%)": sobreposicao,
                "Classificação PTV": classificacao,
                "Dose média (Gy)": np.mean(doses_candidato),
                "Dose mínima (Gy)": np.min(doses_candidato),
                "Dose máxima (Gy)": np.max(doses_candidato)
            })

# Criar tabela
df_candidatos = pd.DataFrame(resultados_candidatos)

df_candidatos = df_candidatos.sort_values(
    ["Paciente", "Período", "Candidato"]
).reset_index(drop=True)

print("Total de candidatos:", len(df_candidatos))

display(df_candidatos)

# Contagem de candidatos na tabela detalhada

conferencia = (
    df_candidatos
    .groupby(["Paciente", "Período"])
    .size()
    .unstack(fill_value=0)
    .reset_index()
)

conferencia["Total"] = (
    conferencia["Pré-RT"] + conferencia["Pós-RT"]
)

display(conferencia)

print("\nTotais:")
print("Pré-RT:", conferencia["Pré-RT"].sum())
print("Pós-RT:", conferencia["Pós-RT"].sum())
print("Total:", conferencia["Total"].sum())

import nibabel as nib
import numpy as np
import pandas as pd
from scipy import ndimage

estrutura = ndimage.generate_binary_structure(3, 3)

auditoria = []

for paciente in pacientes:

    arquivos = list(paciente.glob("*.nii*"))

    arquivos_cmb = [
        a for a in arquivos
        if "CMB" in a.name.upper()
    ]

    print(f"\n{paciente.name}")

    for arquivo in arquivos_cmb:

        imagem = nib.load(str(arquivo))
        dados = np.asarray(imagem.dataobj)
        mascara = dados > 0

        _, numero = ndimage.label(
            mascara,
            structure=estrutura
        )

        auditoria.append({
            "Paciente": paciente.name,
            "Arquivo": arquivo.name,
            "Dimensões": str(imagem.shape),
            "Número de componentes": int(numero),
            "Total de voxels": int(mascara.sum())
        })

        print(
            f"  {arquivo.name} | "
            f"Dimensões: {imagem.shape} | "
            f"Componentes: {numero}"
        )

df_auditoria = pd.DataFrame(auditoria)

display(df_auditoria)

import pandas as pd

# Criar uma cópia para preservar a tabela original
df_aux = df_candidatos.copy()

# Garantir que as variáveis numéricas estejam no formato correto
colunas_numericas = [
    "Volume (mm³)",
    "Dose média (Gy)",
    "Dose mínima (Gy)",
    "Dose máxima (Gy)"
]

for coluna in colunas_numericas:
    df_aux[coluna] = pd.to_numeric(
        df_aux[coluna],
        errors="coerce"
    )

# Agrupar por paciente, período e localização em relação ao PTV
df_resumo_dosimetrico = (
    df_aux
    .groupby(
        ["Paciente", "Período", "Classificação PTV"],
        observed=True
    )
    .agg(
        Número_de_candidatos=("Candidato", "count"),
        Volume_médio_mm3=("Volume (mm³)", "mean"),
        Dose_média_Gy=("Dose média (Gy)", "mean"),
        Mediana_dose_Gy=("Dose média (Gy)", "median"),
        Dose_mínima_Gy=("Dose mínima (Gy)", "min"),
        Dose_máxima_Gy=("Dose máxima (Gy)", "max")
    )
    .reset_index()
)

# Ordenar a tabela
df_resumo_dosimetrico = df_resumo_dosimetrico.sort_values(
    ["Paciente", "Período", "Classificação PTV"]
).reset_index(drop=True)

# Exibir resultados
display(df_resumo_dosimetrico)

print("Total de grupos:", len(df_resumo_dosimetrico))
print("Total de candidatos contabilizados:",
      df_resumo_dosimetrico["Número_de_candidatos"].sum())

# Criar todas as combinações possíveis
pacientes_lista = sorted(df_candidatos["Paciente"].unique())

periodos = ["Pré-RT", "Pós-RT"]

classificacoes = ["Dentro do PTV", "Fora do PTV"]

indice_completo = pd.MultiIndex.from_product(
    [pacientes_lista, periodos, classificacoes],
    names=["Paciente", "Período", "Classificação PTV"]
)

# Completar os grupos ausentes
df_resumo_completo = (
    df_resumo_dosimetrico
    .set_index(["Paciente", "Período", "Classificação PTV"])
    .reindex(indice_completo)
    .reset_index()
)

# Grupos sem candidatos recebem contagem zero
df_resumo_completo["Número_de_candidatos"] = (
    df_resumo_completo["Número_de_candidatos"]
    .fillna(0)
    .astype(int)
)

# Conferência
display(df_resumo_completo)

print("Total de combinações:", len(df_resumo_completo))
print(
    "Total de candidatos:",
    df_resumo_completo["Número_de_candidatos"].sum()
)
print(
    "Grupos sem candidatos:",
    (df_resumo_completo["Número_de_candidatos"] == 0).sum()
)

# Criar uma nova tabela comparativa, preservando as tabelas anteriores

metricas = [
    "Número_de_candidatos",
    "Volume_médio_mm3",
    "Dose_média_Gy",
    "Mediana_dose_Gy"
]

# Organizar os dados em colunas Pré-RT e Pós-RT
df_comparativo = (
    df_resumo_completo
    .pivot(
        index=["Paciente", "Classificação PTV"],
        columns="Período",
        values=metricas
    )
)

# Renomear as colunas
df_comparativo.columns = [
    f"{metrica}_{periodo}"
    for metrica, periodo in df_comparativo.columns
]

df_comparativo = df_comparativo.reset_index()

# Calcular diferenças: Pós-RT menos Pré-RT
df_comparativo["Diferença_número_candidatos"] = (
    df_comparativo["Número_de_candidatos_Pós-RT"]
    - df_comparativo["Número_de_candidatos_Pré-RT"]
)

df_comparativo["Diferença_volume_médio_mm3"] = (
    df_comparativo["Volume_médio_mm3_Pós-RT"]
    - df_comparativo["Volume_médio_mm3_Pré-RT"]
)

df_comparativo["Diferença_dose_média_Gy"] = (
    df_comparativo["Dose_média_Gy_Pós-RT"]
    - df_comparativo["Dose_média_Gy_Pré-RT"]
)

df_comparativo["Diferença_mediana_dose_Gy"] = (
    df_comparativo["Mediana_dose_Gy_Pós-RT"]
    - df_comparativo["Mediana_dose_Gy_Pré-RT"]
)

# Exibir a tabela
display(df_comparativo)

print("Dimensões da tabela:", df_comparativo.shape)
print("Total de pacientes:", df_comparativo["Paciente"].nunique())
print("Total de registros:", len(df_comparativo))

# Conferir os totais de candidatos na tabela comparativa

print("TOTAL DE CANDIDATOS POR PERÍODO")

print(
    "Pré-RT:",
    df_comparativo["Número_de_candidatos_Pré-RT"].sum()
)

print(
    "Pós-RT:",
    df_comparativo["Número_de_candidatos_Pós-RT"].sum()
)

print("\nTOTAL POR CLASSIFICAÇÃO")

display(
    df_comparativo.groupby("Classificação PTV")[
        [
            "Número_de_candidatos_Pré-RT",
            "Número_de_candidatos_Pós-RT"
        ]
    ].sum()
)

# Conferir a distribuição dos candidatos nas três tabelas

print("1. TABELA ORIGINAL: df_candidatos")

display(
    df_candidatos.groupby(
        ["Período", "Classificação PTV"],
        observed=True
    ).size().unstack(fill_value=0)
)

print("\n2. RESUMO DOSIMÉTRICO: df_resumo_completo")

display(
    df_resumo_completo.pivot_table(
        index="Classificação PTV",
        columns="Período",
        values="Número_de_candidatos",
        aggfunc="sum",
        fill_value=0
    )
)

print("\n3. TABELA COMPARATIVA: df_comparativo")

display(
    df_comparativo.groupby("Classificação PTV")[
        [
            "Número_de_candidatos_Pré-RT",
            "Número_de_candidatos_Pós-RT"
        ]
    ].sum()
)

# Criar uma nova tabela para classificar a variação
# sem modificar df_comparativo

df_variacao = df_comparativo.copy()

def classificar_variacao(valor):
    if valor > 0:
        return "Aumento"
    elif valor < 0:
        return "Redução"
    else:
        return "Estabilidade"

df_variacao["Variação"] = (
    df_variacao["Diferença_número_candidatos"]
    .apply(classificar_variacao)
)

# Exibir os resultados por paciente
display(
    df_variacao[
        [
            "Paciente",
            "Classificação PTV",
            "Número_de_candidatos_Pré-RT",
            "Número_de_candidatos_Pós-RT",
            "Diferença_número_candidatos",
            "Variação"
        ]
    ].sort_values(
        ["Classificação PTV", "Paciente"]
    )
)

# Resumir a frequência das variações por classificação PTV

df_frequencia_variacao = (
    df_variacao
    .groupby(
        ["Classificação PTV", "Variação"],
        observed=True
    )
    .size()
    .unstack(fill_value=0)
)

# Garantir a presença das três categorias
df_frequencia_variacao = df_frequencia_variacao.reindex(
    columns=["Aumento", "Redução", "Estabilidade"],
    fill_value=0
)

# Calcular os percentuais por classificação
df_percentual_variacao = (
    df_frequencia_variacao
    .div(df_frequencia_variacao.sum(axis=1), axis=0)
    * 100
).round(2)

print("Frequência absoluta:")
display(df_frequencia_variacao)

print("Frequência percentual (%):")
display(df_percentual_variacao)

# Análise da magnitude das variações por paciente

df_magnitude_variacao = (
    df_variacao
    .groupby("Classificação PTV")
    ["Diferença_número_candidatos"]
    .agg(
        Número_de_pacientes="count",
        Média="mean",
        Mediana="median",
        Desvio_padrão="std",
        Mínimo="min",
        Máximo="max"
    )
    .round(2)
    .reset_index()
)

display(df_magnitude_variacao)

from scipy.stats import wilcoxon, ttest_rel, shapiro
import pandas as pd

# Criar uma lista para armazenar os resultados
resultados = []

# Analisar separadamente as duas classificações do PTV
for classificacao in ["Dentro do PTV", "Fora do PTV"]:

    # Selecionar os 16 pacientes da classificação analisada
    dados = df_variacao[
        df_variacao["Classificação PTV"] == classificacao
    ].copy()

    # Valores de candidatos antes e depois da radioterapia
    pre = dados["Número_de_candidatos_Pré-RT"]
    pos = dados["Número_de_candidatos_Pós-RT"]

    # Calcular as diferenças individuais: Pós-RT menos Pré-RT
    diferencas = pos - pre

    # --------------------------------------------------
    # 1. TESTE DE NORMALIDADE: SHAPIRO-WILK
    # --------------------------------------------------
    # Avalia se as diferenças apresentam distribuição
    # compatível com uma distribuição normal.
    estatistica_shapiro, p_shapiro = shapiro(diferencas)

    # --------------------------------------------------
    # 2. TESTE DE WILCOXON: AMOSTRAS PAREADAS
    # --------------------------------------------------
    # Compara os postos sinalizados das diferenças.
    # Diferenças iguais a zero são excluídas do cálculo
    # pelo método zero_method="wilcox".
    estatistica_w, p_wilcoxon = wilcoxon(
        diferencas,
        alternative="two-sided",
        zero_method="wilcox",
        method="auto"
    )

    # --------------------------------------------------
    # 3. TESTE T: AMOSTRAS PAREADAS
    # --------------------------------------------------
    # Compara a média das diferenças individuais
    # entre os períodos pré e pós-radioterapia.
    estatistica_t, p_t = ttest_rel(
        pos,
        pre,
        alternative="two-sided"
    )

    # --------------------------------------------------
    # 4. ARMAZENAR OS RESULTADOS
    # --------------------------------------------------
    resultados.append({
        "Classificação PTV": classificacao,
        "Número de pacientes": len(dados),

        "Média das diferenças": diferencas.mean(),
        "Desvio-padrão das diferenças": diferencas.std(),
        "Mediana das diferenças": diferencas.median(),

        "Shapiro-W": estatistica_shapiro,
        "Shapiro-p": p_shapiro,

        "Wilcoxon-W": estatistica_w,
        "Wilcoxon-p": p_wilcoxon,

        "Teste-t": estatistica_t,
        "Teste-t-p": p_t
    })

# Construir a tabela final
df_testes_estatisticos = pd.DataFrame(resultados)

# Arredondar os resultados para facilitar a leitura
display(df_testes_estatisticos.round(4))

from scipy.stats import t
import pandas as pd
import numpy as np

resultados_ic = []

for classificacao in ["Dentro do PTV", "Fora do PTV"]:

    dados = df_variacao[
        df_variacao["Classificação PTV"] == classificacao
    ].copy()

    # Diferença entre pós-RT e pré-RT para cada paciente
    diferencas = (
        dados["Número_de_candidatos_Pós-RT"]
        - dados["Número_de_candidatos_Pré-RT"]
    ).dropna()

    n = len(diferencas)
    media = diferencas.mean()
    desvio_padrao = diferencas.std(ddof=1)

    # Erro-padrão da média das diferenças
    erro_padrao = desvio_padrao / np.sqrt(n)

    # Valor crítico da distribuição t para IC95%
    t_critico = t.ppf(0.975, df=n - 1)

    # Limites do intervalo de confiança
    margem_erro = t_critico * erro_padrao

    limite_inferior = media - margem_erro
    limite_superior = media + margem_erro

    resultados_ic.append({
        "Classificação PTV": classificacao,
        "Número de pacientes": n,
        "Diferença média": media,
        "Desvio-padrão": desvio_padrao,
        "IC95% inferior": limite_inferior,
        "IC95% superior": limite_superior
    })

df_intervalos_confianca = pd.DataFrame(resultados_ic)

display(df_intervalos_confianca.round(4))

# Exibir todas as colunas de df_variacao
for coluna in df_variacao.columns:
    print(coluna)

from scipy.stats import ttest_rel, wilcoxon, shapiro
import pandas as pd

# Separar as variações dentro e fora do PTV
variacao_dentro = (
    df_variacao[
        df_variacao["Classificação PTV"] == "Dentro do PTV"
    ]
    .set_index("Paciente")["Diferença_número_candidatos"]
)

variacao_fora = (
    df_variacao[
        df_variacao["Classificação PTV"] == "Fora do PTV"
    ]
    .set_index("Paciente")["Diferença_número_candidatos"]
)

# Organizar os dados por paciente
comparacao = pd.concat(
    [variacao_dentro, variacao_fora],
    axis=1,
    keys=["Dentro", "Fora"]
).dropna()

# Calcular a diferença entre as variações
diferenca_variacoes = (
    comparacao["Dentro"] - comparacao["Fora"]
)

# Testes estatísticos
shapiro_resultado = shapiro(diferenca_variacoes)

teste_t = ttest_rel(
    comparacao["Dentro"],
    comparacao["Fora"],
    alternative="two-sided"
)

teste_w = wilcoxon(
    comparacao["Dentro"],
    comparacao["Fora"],
    alternative="two-sided",
    zero_method="wilcox",
    method="auto"
)

# Organizar os resultados
df_comparacao_variacoes = pd.DataFrame([{
    "Número de pacientes": len(comparacao),
    "Média da variação dentro": comparacao["Dentro"].mean(),
    "Média da variação fora": comparacao["Fora"].mean(),
    "Diferença média entre variações": diferenca_variacoes.mean(),
    "Shapiro-W": shapiro_resultado.statistic,
    "Shapiro-p": shapiro_resultado.pvalue,
    "Teste-t": teste_t.statistic,
    "Teste-t-p": teste_t.pvalue,
    "Wilcoxon-W": teste_w.statistic,
    "Wilcoxon-p": teste_w.pvalue
}])

display(df_comparacao_variacoes.round(4))

import numpy as np
from scipy.stats import t

# Diferenças entre as variações dentro e fora do PTV
diferencas = diferenca_variacoes.dropna()

# Estatísticas
n = len(diferencas)
media = diferencas.mean()
dp = diferencas.std(ddof=1)

# Erro-padrão
erro_padrao = dp / np.sqrt(n)

# Valor crítico da distribuição t
valor_critico = t.ppf(0.975, df=n-1)

# Intervalo de confiança de 95%
ic_inferior = media - valor_critico * erro_padrao
ic_superior = media + valor_critico * erro_padrao

print(f"Número de pacientes: {n}")
print(f"Diferença média: {media:.4f}")
print(f"Desvio-padrão: {dp:.4f}")
print(f"IC95%: [{ic_inferior:.4f}; {ic_superior:.4f}]")

from pathlib import Path

# Procurar a pasta de trabalho do projeto
base = Path("/content/Projeto_CMBs_v2")

print("Pastas encontradas:")

for item in base.iterdir():
    if item.is_dir():
        print(item)

from pathlib import Path

# Definir diretório principal
pasta_raiz = Path(
    "/content/Projeto_CMBs_v2/Imagens corregistradas"
)

# Verificar máscaras pré e pós-radioterapia
for paciente in sorted(pasta_raiz.iterdir()):

    if not paciente.is_dir():
        continue

    arquivos = sorted(paciente.glob("*.nii"))

    print(f"\n{paciente.name}")

    for arquivo in arquivos:

        if (
            arquivo.name == "Volume_CMBpre-to-SWIpos.nii"
            or arquivo.name.startswith("CMBmask")
        ):
            print(" -", arquivo.name)

import nibabel as nib
import numpy as np
import pandas as pd
from scipy import ndimage

resultados_geometria = []

for paciente in sorted(pasta_raiz.iterdir()):

    if not paciente.is_dir():
        continue

    # Localizar máscara pré e pós
    arquivo_pre = paciente / "Volume_CMBpre-to-SWIpos.nii"

    arquivos_pos = list(paciente.glob("CMBmask*.nii"))

    if not arquivo_pre.exists() or len(arquivos_pos) != 1:
        print(f"Problema na seleção dos arquivos: {paciente.name}")
        continue

    arquivo_pos = arquivos_pos[0]

    # Carregar imagens
    img_pre = nib.load(str(arquivo_pre))
    img_pos = nib.load(str(arquivo_pos))

    # Verificar dimensões e matrizes affine
    mesma_dimensao = img_pre.shape == img_pos.shape

    mesma_affine = np.allclose(
        img_pre.affine,
        img_pos.affine,
        atol=1e-4
    )

    # Verificar espaçamento
    espacamento_pre = nib.affines.voxel_sizes(img_pre.affine)
    espacamento_pos = nib.affines.voxel_sizes(img_pos.affine)

    mesmo_espacamento = np.allclose(
        espacamento_pre,
        espacamento_pos,
        atol=1e-4
    )

    resultados_geometria.append({
        "Paciente": paciente.name,
        "Dimensões iguais": mesma_dimensao,
        "Affine igual": mesma_affine,
        "Espaçamento igual": mesmo_espacamento,
        "Dimensões pré": img_pre.shape,
        "Dimensões pós": img_pos.shape,
        "Espaçamento pré (mm)": np.round(espacamento_pre, 4),
        "Espaçamento pós (mm)": np.round(espacamento_pos, 4)
    })

df_geometria = pd.DataFrame(resultados_geometria)

display(df_geometria)

import nibabel as nib
import numpy as np
import pandas as pd
from scipy import ndimage

# Conectividade 26
estrutura = np.ones((3, 3, 3), dtype=bool)

resultados_correspondencia = []

for paciente in sorted(pasta_raiz.iterdir()):

    if not paciente.is_dir():
        continue

    # Localizar arquivos
    arquivo_pre = paciente / "Volume_CMBpre-to-SWIpos.nii"
    arquivos_pos = list(paciente.glob("CMBmask*.nii"))

    if not arquivo_pre.exists() or len(arquivos_pos) != 1:
        continue

    arquivo_pos = arquivos_pos[0]

    # Carregar e binarizar máscaras
    img_pre = nib.load(str(arquivo_pre))
    img_pos = nib.load(str(arquivo_pos))

    mascara_pre = np.asarray(img_pre.dataobj) > 0
    mascara_pos = np.asarray(img_pos.dataobj) > 0

    # Identificar componentes conectados
    rotulos_pre, n_pre = ndimage.label(
        mascara_pre, structure=estrutura
    )

    rotulos_pos, n_pos = ndimage.label(
        mascara_pos, structure=estrutura
    )

    # Matriz de sobreposição entre componentes
    sobreposicoes = np.zeros((n_pre + 1, n_pos + 1), dtype=np.int32)

    indices_validos = (
        (rotulos_pre > 0) &
        (rotulos_pos > 0)
    )

    pares, contagens = np.unique(
        np.column_stack((
            rotulos_pre[indices_validos],
            rotulos_pos[indices_validos]
        )),
        axis=0,
        return_counts=True
    )

    for (id_pre, id_pos), quantidade in zip(pares, contagens):
        sobreposicoes[id_pre, id_pos] = quantidade

    # Componentes com alguma sobreposição
    pre_com_correspondencia = np.any(
        sobreposicoes[1:, 1:] > 0, axis=1
    )

    pos_com_correspondencia = np.any(
        sobreposicoes[1:, 1:] > 0, axis=0
    )

    # Classificação
    persistentes = int(np.sum(pos_com_correspondencia))
    novos = int(n_pos - persistentes)
    nao_identificados = int(n_pre - np.sum(pre_com_correspondencia))

    resultados_correspondencia.append({
        "Paciente": paciente.name,
        "Candidatos pré": n_pre,
        "Candidatos pós": n_pos,
        "Persistentes": persistentes,
        "Novos": novos,
        "Não identificados no pós": nao_identificados
    })

df_correspondencia = pd.DataFrame(resultados_correspondencia)

display(df_correspondencia)

from scipy.spatial.distance import cdist
import nibabel as nib
import numpy as np
import pandas as pd
from scipy import ndimage

resultados_distancias = []
detalhes_distancias = []

estrutura = np.ones((3, 3, 3), dtype=bool)

for paciente in sorted(pasta_raiz.iterdir()):

    if not paciente.is_dir():
        continue

    arquivo_pre = paciente / "Volume_CMBpre-to-SWIpos.nii"
    arquivos_pos = list(paciente.glob("CMBmask*.nii"))

    if not arquivo_pre.exists() or len(arquivos_pos) != 1:
        continue

    arquivo_pos = arquivos_pos[0]

    img_pre = nib.load(str(arquivo_pre))
    img_pos = nib.load(str(arquivo_pos))

    mascara_pre = np.asarray(img_pre.dataobj) > 0
    mascara_pos = np.asarray(img_pos.dataobj) > 0

    rotulos_pre, n_pre = ndimage.label(
        mascara_pre, structure=estrutura
    )

    rotulos_pos, n_pos = ndimage.label(
        mascara_pos, structure=estrutura
    )

    # Centroides dos componentes em coordenadas de voxel
    centros_pre = np.array(
        ndimage.center_of_mass(
            mascara_pre.astype(np.uint8),
            rotulos_pre,
            range(1, n_pre + 1)
        )
    ).reshape(-1, 3)

    centros_pos = np.array(
        ndimage.center_of_mass(
            mascara_pos.astype(np.uint8),
            rotulos_pos,
            range(1, n_pos + 1)
        )
    ).reshape(-1, 3)

    # Converter centroides para coordenadas físicas (mm)
    centros_pre_mm = nib.affines.apply_affine(
        img_pre.affine, centros_pre
    )

    centros_pos_mm = nib.affines.apply_affine(
        img_pos.affine, centros_pos
    )

    # Matriz de distâncias entre todos os pares
    matriz_distancias = cdist(
        centros_pre_mm,
        centros_pos_mm
    )

    # Menor distância de cada componente pré ao pós
    menor_pre = matriz_distancias.min(axis=1)

    # Menor distância de cada componente pós ao pré
    menor_pos = matriz_distancias.min(axis=0)

    # Registrar resultados individuais
    for i, distancia in enumerate(menor_pre, start=1):
        detalhes_distancias.append({
            "Paciente": paciente.name,
            "Período de referência": "Pré-RT",
            "Candidato": i,
            "Distância ao mais próximo (mm)": distancia
        })

    for i, distancia in enumerate(menor_pos, start=1):
        detalhes_distancias.append({
            "Paciente": paciente.name,
            "Período de referência": "Pós-RT",
            "Candidato": i,
            "Distância ao mais próximo (mm)": distancia
        })

    # Resumo por paciente
    resultados_distancias.append({
        "Paciente": paciente.name,
        "Candidatos pré": n_pre,
        "Candidatos pós": n_pos,
        "Mediana distância pré (mm)": np.median(menor_pre),
        "Mediana distância pós (mm)": np.median(menor_pos),
        "Mínima distância pré (mm)": menor_pre.min(),
        "Mínima distância pós (mm)": menor_pos.min(),
        "Pré até 1 mm": np.sum(menor_pre <= 1),
        "Pós até 1 mm": np.sum(menor_pos <= 1),
        "Pré até 2 mm": np.sum(menor_pre <= 2),
        "Pós até 2 mm": np.sum(menor_pos <= 2),
        "Pré até 3 mm": np.sum(menor_pre <= 3),
        "Pós até 3 mm": np.sum(menor_pos <= 3)
    })

df_distancias_centroides = pd.DataFrame(
    detalhes_distancias
)

df_resumo_distancias = pd.DataFrame(
    resultados_distancias
)

display(df_resumo_distancias.round(3))

from scipy import ndimage
from scipy.spatial import cKDTree
import nibabel as nib
import numpy as np
import pandas as pd

resultados_superficie = []
detalhes_superficie = []

estrutura = np.ones((3, 3, 3), dtype=bool)

for paciente in sorted(pasta_raiz.iterdir()):

    if not paciente.is_dir():
        continue

    arquivo_pre = paciente / "Volume_CMBpre-to-SWIpos.nii"
    arquivos_pos = list(paciente.glob("CMBmask*.nii"))

    if not arquivo_pre.exists() or len(arquivos_pos) != 1:
        continue

    arquivo_pos = arquivos_pos[0]

    img_pre = nib.load(str(arquivo_pre))
    img_pos = nib.load(str(arquivo_pos))

    mascara_pre = np.asarray(img_pre.dataobj) > 0
    mascara_pos = np.asarray(img_pos.dataobj) > 0

    rotulos_pre, n_pre = ndimage.label(
        mascara_pre, structure=estrutura
    )

    rotulos_pos, n_pos = ndimage.label(
        mascara_pos, structure=estrutura
    )

    # Coordenadas dos voxels de cada componente, em milímetros
    componentes_pre = []
    componentes_pos = []

    for i in range(1, n_pre + 1):
        coords = np.argwhere(rotulos_pre == i)
        coords_mm = nib.affines.apply_affine(
            img_pre.affine, coords
        )
        componentes_pre.append(coords_mm)

    for j in range(1, n_pos + 1):
        coords = np.argwhere(rotulos_pos == j)
        coords_mm = nib.affines.apply_affine(
            img_pos.affine, coords
        )
        componentes_pos.append(coords_mm)

    # Matriz: menor distância entre as superfícies
    matriz_distancias = np.zeros((n_pre, n_pos))

    for i, coords_pre in enumerate(componentes_pre):

        arvore_pre = cKDTree(coords_pre)

        for j, coords_pos in enumerate(componentes_pos):

            arvore_pos = cKDTree(coords_pos)

            distancias, _ = arvore_pre.query(
                coords_pos, k=1
            )

            matriz_distancias[i, j] = distancias.min()

    # Menor distância de cada candidato ao período oposto
    menor_pre = matriz_distancias.min(axis=1)
    menor_pos = matriz_distancias.min(axis=0)

    # Guardar distâncias individuais
    for i, distancia in enumerate(menor_pre, start=1):
        detalhes_superficie.append({
            "Paciente": paciente.name,
            "Período": "Pré-RT",
            "Candidato": i,
            "Menor distância à superfície oposta (mm)": distancia
        })

    for j, distancia in enumerate(menor_pos, start=1):
        detalhes_superficie.append({
            "Paciente": paciente.name,
            "Período": "Pós-RT",
            "Candidato": j,
            "Menor distância à superfície oposta (mm)": distancia
        })

    resultados_superficie.append({
        "Paciente": paciente.name,
        "Candidatos pré": n_pre,
        "Candidatos pós": n_pos,
        "Mediana pré (mm)": np.median(menor_pre),
        "Mediana pós (mm)": np.median(menor_pos),
        "Mínima distância (mm)": matriz_distancias.min(),
        "Pré até 1 mm": np.sum(menor_pre <= 1),
        "Pós até 1 mm": np.sum(menor_pos <= 1),
        "Pré até 2 mm": np.sum(menor_pre <= 2),
        "Pós até 2 mm": np.sum(menor_pos <= 2),
        "Pré até 3 mm": np.sum(menor_pre <= 3),
        "Pós até 3 mm": np.sum(menor_pos <= 3)
    })

df_distancias_superficie = pd.DataFrame(
    detalhes_superficie
)

df_resumo_superficie = pd.DataFrame(
    resultados_superficie
)

display(df_resumo_superficie.round(3))

from scipy import ndimage
from scipy.spatial import cKDTree
import nibabel as nib
import numpy as np
import pandas as pd

pares_proximos = []

estrutura = np.ones((3, 3, 3), dtype=bool)
limite_mm = 3.0

for paciente in sorted(pasta_raiz.iterdir()):

    if not paciente.is_dir():
        continue

    arquivo_pre = paciente / "Volume_CMBpre-to-SWIpos.nii"
    arquivos_pos = list(paciente.glob("CMBmask*.nii"))

    if not arquivo_pre.exists() or len(arquivos_pos) != 1:
        continue

    arquivo_pos = arquivos_pos[0]

    img_pre = nib.load(str(arquivo_pre))
    img_pos = nib.load(str(arquivo_pos))

    mascara_pre = np.asarray(img_pre.dataobj) > 0
    mascara_pos = np.asarray(img_pos.dataobj) > 0

    rotulos_pre, n_pre = ndimage.label(
        mascara_pre, structure=estrutura
    )

    rotulos_pos, n_pos = ndimage.label(
        mascara_pos, structure=estrutura
    )

    componentes_pre = []
    componentes_pos = []

    for i in range(1, n_pre + 1):
        coords = np.argwhere(rotulos_pre == i)
        coords_mm = nib.affines.apply_affine(
            img_pre.affine, coords
        )
        componentes_pre.append((coords, coords_mm))

    for j in range(1, n_pos + 1):
        coords = np.argwhere(rotulos_pos == j)
        coords_mm = nib.affines.apply_affine(
            img_pos.affine, coords
        )
        componentes_pos.append((coords, coords_mm))

    for i, (coords_pre, coords_pre_mm) in enumerate(
        componentes_pre, start=1
    ):

        arvore_pre = cKDTree(coords_pre_mm)

        for j, (coords_pos, coords_pos_mm) in enumerate(
            componentes_pos, start=1
        ):

            arvore_pos = cKDTree(coords_pos_mm)

            distancias, _ = arvore_pre.query(
                coords_pos_mm, k=1
            )

            distancia_minima = float(distancias.min())

            if distancia_minima <= limite_mm:

                # Contar voxels compartilhados
                voxels_pre = set(map(tuple, coords_pre))
                voxels_pos = set(map(tuple, coords_pos))

                sobreposicao = len(
                    voxels_pre.intersection(voxels_pos)
                )

                pares_proximos.append({
                    "Paciente": paciente.name,
                    "Candidato pré": i,
                    "Candidato pós": j,
                    "Distância mínima (mm)": distancia_minima,
                    "Voxels compartilhados": sobreposicao
                })

df_pares_proximos = pd.DataFrame(pares_proximos)

if not df_pares_proximos.empty:
    df_pares_proximos = df_pares_proximos.sort_values(
        ["Paciente", "Distância mínima (mm)"]
    ).reset_index(drop=True)

display(df_pares_proximos.round(3))

print(
    "\nTotal de pares com distância de até 3 mm:",
    len(df_pares_proximos)
)

# Separar relações com sobreposição e relações apenas por proximidade
df_relacoes = df_pares_proximos.copy()

df_relacoes["Tipo de relação"] = np.where(
    df_relacoes["Voxels compartilhados"] > 0,
    "Sobreposição",
    "Proximidade"
)

resumo_relacoes = []

for paciente, grupo in df_relacoes.groupby("Paciente"):

    # Número de relações de cada candidato pré
    relacoes_pre = grupo.groupby("Candidato pré").size()

    # Número de relações de cada candidato pós
    relacoes_pos = grupo.groupby("Candidato pós").size()

    resumo_relacoes.append({
        "Paciente": paciente,

        "Candidatos pré relacionados":
            grupo["Candidato pré"].nunique(),

        "Candidatos pós relacionados":
            grupo["Candidato pós"].nunique(),

        "Pré com múltiplas relações":
            (relacoes_pre > 1).sum(),

        "Pós com múltiplas relações":
            (relacoes_pos > 1).sum(),

        "Pares com sobreposição":
            (grupo["Voxels compartilhados"] > 0).sum(),

        "Pares apenas próximos":
            (grupo["Voxels compartilhados"] == 0).sum()
    })

df_resumo_relacoes = pd.DataFrame(resumo_relacoes)

display(df_resumo_relacoes)

from collections import defaultdict
import pandas as pd
import numpy as np
import nibabel as nib
from scipy import ndimage

estrutura = np.ones((3, 3, 3), dtype=bool)

grupos_detalhados = []
resumo_grupos = []

for paciente in sorted(pasta_raiz.iterdir()):

    if not paciente.is_dir():
        continue

    arquivo_pre = paciente / "Volume_CMBpre-to-SWIpos.nii"
    arquivos_pos = list(paciente.glob("CMBmask*.nii"))

    if not arquivo_pre.exists() or len(arquivos_pos) != 1:
        continue

    # Identificar componentes das máscaras
    img_pre = nib.load(str(arquivo_pre))
    img_pos = nib.load(str(arquivos_pos[0]))

    mascara_pre = np.asarray(img_pre.dataobj) > 0
    mascara_pos = np.asarray(img_pos.dataobj) > 0

    _, n_pre = ndimage.label(mascara_pre, structure=estrutura)
    _, n_pos = ndimage.label(mascara_pos, structure=estrutura)

    # Criar todos os nós, inclusive candidatos isolados
    nos = (
        [("Pré", i) for i in range(1, n_pre + 1)] +
        [("Pós", j) for j in range(1, n_pos + 1)]
    )

    pai = {no: no for no in nos}

    def encontrar(no):
        while pai[no] != no:
            pai[no] = pai[pai[no]]
            no = pai[no]
        return no

    def unir(a, b):
        raiz_a = encontrar(a)
        raiz_b = encontrar(b)

        if raiz_a != raiz_b:
            pai[raiz_b] = raiz_a

    # Recuperar relações do paciente
    relacoes = df_pares_proximos[
        df_pares_proximos["Paciente"] == paciente.name
    ]

    # Conectar candidatos relacionados
    for _, linha in relacoes.iterrows():

        no_pre = ("Pré", int(linha["Candidato pré"]))
        no_pos = ("Pós", int(linha["Candidato pós"]))

        unir(no_pre, no_pos)

    # Organizar nós por grupo conectado
    componentes = defaultdict(list)

    for no in nos:
        componentes[encontrar(no)].append(no)

    grupos_paciente = []

    for numero_grupo, membros in enumerate(
        componentes.values(), start=1
    ):

        candidatos_pre = sorted(
            [n for periodo, n in membros if periodo == "Pré"]
        )

        candidatos_pos = sorted(
            [n for periodo, n in membros if periodo == "Pós"]
        )

        # Relações que pertencem a este grupo
        membros_pre = set(candidatos_pre)
        membros_pos = set(candidatos_pos)

        relacoes_grupo = relacoes[
            relacoes["Candidato pré"].isin(membros_pre) &
            relacoes["Candidato pós"].isin(membros_pos)
        ]

        n_sobreposicoes = (
            relacoes_grupo["Voxels compartilhados"] > 0
        ).sum()

        n_proximidades = (
            relacoes_grupo["Voxels compartilhados"] == 0
        ).sum()

        if candidatos_pre and candidatos_pos:
            tipo_grupo = "Pré e pós relacionados"
        elif candidatos_pre:
            tipo_grupo = "Somente pré"
        else:
            tipo_grupo = "Somente pós"

        registro = {
            "Paciente": paciente.name,
            "Grupo": numero_grupo,
            "Candidatos pré": candidatos_pre,
            "Candidatos pós": candidatos_pos,
            "Número pré": len(candidatos_pre),
            "Número pós": len(candidatos_pos),
            "Tipo de grupo": tipo_grupo,
            "Pares com sobreposição": int(n_sobreposicoes),
            "Pares apenas próximos": int(n_proximidades)
        }

        grupos_detalhados.append(registro)
        grupos_paciente.append(registro)

    # Resumo por paciente
    resumo_grupos.append({
        "Paciente": paciente.name,
        "Total de grupos": len(grupos_paciente),
        "Grupos pré e pós relacionados": sum(
            g["Tipo de grupo"] == "Pré e pós relacionados"
            for g in grupos_paciente
        ),
        "Grupos somente pré": sum(
            g["Tipo de grupo"] == "Somente pré"
            for g in grupos_paciente
        ),
        "Grupos somente pós": sum(
            g["Tipo de grupo"] == "Somente pós"
            for g in grupos_paciente
        ),
        "Grupos com múltiplos candidatos": sum(
            g["Número pré"] + g["Número pós"] > 2
            for g in grupos_paciente
        )
    })

df_grupos_espaciais = pd.DataFrame(grupos_detalhados)
df_resumo_grupos_espaciais = pd.DataFrame(resumo_grupos)

print("DETALHAMENTO DOS GRUPOS")
display(df_grupos_espaciais)

print("\nRESUMO POR PACIENTE")
display(df_resumo_grupos_espaciais)

#==============================================================================================
#Identificação e verificação dos DataFrames disponíveis para a consolidação da planilha Excel.
# =============================================================================================
import pandas as pd

nomes = [
    "df_candidatos",
    "df_resumo_dosimetrico",
    "df_resumo_completo",
    "df_comparativo",
    "df_variacao",
    "df_distancias_centroides",
    "df_resumo_distancias",
    "df_distancias_superficie",
    "df_resumo_superficie",
    "df_pares_proximos",
    "df_resumo_relacoes",
    "df_grupos_espaciais",
    "df_resumo_grupos_espaciais",
    "df_correspondencia"
]

print("DATAFRAMES PRINCIPAIS\n")

for nome in nomes:
    if nome in globals() and isinstance(globals()[nome], pd.DataFrame):
        df = globals()[nome]
        print(f"{nome}: {df.shape[0]} linhas × {df.shape[1]} colunas")
    else:
        print(f"{nome}: não encontrado")

print("\nPOSSÍVEIS TABELAS ESTATÍSTICAS\n")

for nome, objeto in globals().copy().items():
    if (
        isinstance(objeto, pd.DataFrame)
        and any(p in nome.lower() for p in [
            "estat", "teste", "shapiro", "wilcoxon",
            "compar", "intervalo", "ic"
        ])
    ):
        print(f"{nome}: {objeto.shape[0]} linhas × {objeto.shape[1]} colunas")

# ============================================================
# OBJETIVO: Verificar dimensões, valores ausentes e duplicatas
# dos DataFrames, incluindo tabelas com colunas contendo listas.
# ============================================================

import pandas as pd
import numpy as np

dataframes = [
    "df_candidatos",
    "df_resumo_dosimetrico",
    "df_resumo_completo",
    "df_comparativo",
    "df_variacao",
    "df_distancias_centroides",
    "df_resumo_distancias",
    "df_distancias_superficie",
    "df_resumo_superficie",
    "df_pares_proximos",
    "df_resumo_relacoes",
    "df_grupos_espaciais",
    "df_resumo_grupos_espaciais",
    "df_correspondencia",
    "df_diagnostico_pos",
    "df_testes_estatisticos",
    "df_intervalos_confianca",
    "df_comparacao_variacoes"
]

def converter_valor(valor):
    if isinstance(valor, (list, dict, set, np.ndarray)):
        return repr(valor.tolist() if isinstance(valor, np.ndarray) else valor)
    return valor

print("=" * 70)
print("1. DIMENSÕES, VALORES AUSENTES E DUPLICATAS")
print("=" * 70)

for nome in dataframes:
    if nome in globals() and isinstance(globals()[nome], pd.DataFrame):
        df = globals()[nome]

        df_verificacao = df.map(converter_valor)

        print(f"\n{nome}")
        print(f"  Dimensões: {df.shape[0]} × {df.shape[1]}")
        print(f"  Valores ausentes: {df.isna().sum().sum()}")
        print(f"  Linhas duplicadas: {df_verificacao.duplicated().sum()}")

print("\n" + "=" * 70)
print("2. COLUNAS DAS TABELAS")
print("=" * 70)

for nome in dataframes:
    if nome in globals() and isinstance(globals()[nome], pd.DataFrame):
        print(f"\n{nome}:")
        print(list(globals()[nome].columns))

print("\n" + "=" * 70)
print("3. CONFERÊNCIA DOS DADOS PRINCIPAIS")
print("=" * 70)

print("\nNúmero de pacientes:", df_candidatos["Paciente"].nunique())

print("\nCandidatos por período:")
print(df_candidatos["Período"].value_counts(dropna=False))

print("\nCandidatos por classificação PTV:")
print(df_candidatos["Classificação PTV"].value_counts(dropna=False))

print("\nTotal de candidatos:", len(df_candidatos))

print("\nCandidatos por paciente e período:")
print(
    df_candidatos
    .groupby(["Paciente", "Período"])
    .size()
    .unstack(fill_value=0)
)

# ============================================================
# OBJETIVO: Conferir os resultados estatísticos, os intervalos
# de confiança e as tabelas de correspondência espacial antes
# da consolidação do Excel.
# ============================================================

print("=" * 70)
print("1. TESTES ESTATÍSTICOS")
print("=" * 70)

display(df_testes_estatisticos)

print("\n" + "=" * 70)
print("2. INTERVALOS DE CONFIANÇA")
print("=" * 70)

display(df_intervalos_confianca)

print("\n" + "=" * 70)
print("3. COMPARAÇÃO ENTRE VARIAÇÕES")
print("=" * 70)

display(df_comparacao_variacoes)

print("\n" + "=" * 70)
print("4. RESUMO DAS DISTÂNCIAS MÍNIMAS")
print("=" * 70)

display(df_resumo_superficie)

print("\n" + "=" * 70)
print("5. RESUMO DOS GRUPOS ESPACIAIS")
print("=" * 70)

display(df_resumo_grupos_espaciais)

print("\n" + "=" * 70)
print("6. CLASSIFICAÇÃO EXPLORATÓRIA")
print("=" * 70)

display(df_correspondencia)

print("\n" + "=" * 70)
print("7. RESUMO DAS RELAÇÕES ESPACIAIS")
print("=" * 70)

display(df_resumo_relacoes)

# ============================================================
# OBJETIVO:
# Construir e exportar uma planilha Excel consolidada com os
# resultados das análises dos candidatos a CMB, incluindo
# dados individuais, resumos, estatística e correspondência
# espacial exploratória.
# ============================================================

import pandas as pd
import numpy as np
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

# ------------------------------------------------------------
# 1. ORGANIZAÇÃO DAS TABELAS
# ------------------------------------------------------------

abas = {
    "Dados individuais": "df_candidatos",
    "Resumo dosimetrico": "df_resumo_dosimetrico",
    "Resumo completo": "df_resumo_completo",
    "Comparacao pre-pos": "df_comparativo",
    "Variacao candidatos": "df_variacao",
    "Testes estatisticos": "df_testes_estatisticos",
    "Intervalos confianca": "df_intervalos_confianca",
    "Distancias centroides": "df_distancias_centroides",
    "Distancias superficie": "df_distancias_superficie",
    "Pares proximos": "df_pares_proximos",
    "Grupos espaciais": "df_grupos_espaciais",
    "Correspondencia exploratoria": "df_correspondencia",
    "Resumo relacoes": "df_resumo_relacoes",
    "Resumo grupos espaciais": "df_resumo_grupos_espaciais",
    "Diagnostico pos": "df_diagnostico_pos",
    "Comparacao variacoes": "df_comparacao_variacoes"
}

# Criar cópias para exportação, preservando os DataFrames originais.
tabelas_exportacao = {}

for nome_aba, nome_df in abas.items():

    if nome_df not in globals():
        print(f"Aviso: {nome_df} não encontrado. Aba não será criada.")
        continue

    df = globals()[nome_df].copy()

    # Converter listas, dicionários e arrays em texto
    # para permitir a exportação adequada ao Excel.
    for coluna in df.columns:
        df[coluna] = df[coluna].apply(
            lambda x: repr(
                x.tolist() if isinstance(x, np.ndarray) else x
            ) if isinstance(x, (list, dict, set, np.ndarray)) else x
        )

    tabelas_exportacao[nome_aba] = df


# ------------------------------------------------------------
# 2. CRIAÇÃO DA ABA DE NOTAS METODOLÓGICAS
# ------------------------------------------------------------

notas = pd.DataFrame({
    "Item": [
        "Amostra",
        "Total de candidatos",
        "Candidatos pré-RT",
        "Candidatos pós-RT",
        "Classificação PTV",
        "Conectividade",
        "Volume dos candidatos",
        "Dose",
        "Correspondência espacial",
        "Interpretação estatística",
        "Valores ausentes",
        "Análise complementar futura"
    ],
    "Descrição": [
        "16 pacientes.",
        "508 candidatos identificados pelo algoritmo.",
        "236 candidatos.",
        "272 candidatos.",
        "Dentro ou fora do PTV, conforme sobreposição de pelo menos 50% dos voxels.",
        "Componentes conectados por conectividade 26.",
        "Calculado a partir do número de voxels e do volume do voxel.",
        "Dose acumulada de radioterapia, expressa em Gy.",
        "Classificação de candidatos novos, persistentes ou não identificados permanece inconclusiva.",
        "Ausência de significância estatística não demonstra equivalência entre os períodos.",
        "Valores de dose e volume permanecem indefinidos quando não há candidatos no grupo.",
        "Investigar candidatos por faixas de dose considerando também o volume de tecido cerebral exposto."
    ]
})

tabelas_exportacao["Notas metodologicas"] = notas


# ------------------------------------------------------------
# 3. EXPORTAÇÃO INICIAL
# ------------------------------------------------------------

arquivo_excel = "/content/Resultados_analise_CMBs.xlsx"

with pd.ExcelWriter(arquivo_excel, engine="openpyxl") as writer:

    for nome_aba, df in tabelas_exportacao.items():
        df.to_excel(
            writer,
            sheet_name=nome_aba,
            index=False
        )

print("Arquivo Excel criado. Iniciando formatação...")


# ------------------------------------------------------------
# 4. FORMATAÇÃO DAS ABAS
# ------------------------------------------------------------

wb = load_workbook(arquivo_excel)

cor_cabecalho = "1F4E78"
cor_fonte = "FFFFFF"
cor_borda = "D9E2F3"

for ws in wb.worksheets:

    # Congelar a primeira linha
    ws.freeze_panes = "A2"

    # Ativar filtros
    ws.auto_filter.ref = ws.dimensions

    # Formatar cabeçalho
    for celula in ws[1]:
        celula.fill = PatternFill(
            fill_type="solid",
            fgColor=cor_cabecalho
        )

        celula.font = Font(
            bold=True,
            color=cor_fonte
        )

        celula.alignment = Alignment(
            horizontal="center",
            vertical="center",
            wrap_text=True
        )

    ws.row_dimensions[1].height = 32

    # Ajustar largura das colunas
    for coluna in ws.columns:

        letra = get_column_letter(coluna[0].column)

        maior = 0

        for celula in coluna:

            if celula.value is not None:
                tamanho = len(str(celula.value))
                maior = max(maior, tamanho)

        ws.column_dimensions[letra].width = min(
            max(maior + 2, 14),
            40
        )

    # Alinhamento vertical do conteúdo
    for linha in ws.iter_rows(min_row=2):

        for celula in linha:
            celula.alignment = Alignment(
                vertical="center",
                wrap_text=False
            )

    # Adicionar estilo de tabela quando houver dados
    if ws.max_row >= 2 and ws.max_column >= 1:

        referencia = ws.dimensions

        tabela = Table(
            displayName=f"Tabela_{wb.sheetnames.index(ws.title) + 1}",
            ref=referencia
        )

        estilo = TableStyleInfo(
            name="TableStyleMedium2",
            showFirstColumn=False,
            showLastColumn=False,
            showRowStripes=True,
            showColumnStripes=False
        )

        tabela.tableStyleInfo = estilo
        ws.add_table(tabela)


# ------------------------------------------------------------
# 5. SALVAR ARQUIVO FORMATADO
# ------------------------------------------------------------

wb.save(arquivo_excel)

print("\n" + "=" * 65)
print("EXPORTAÇÃO CONCLUÍDA")
print("=" * 65)

print(f"\nArquivo: {arquivo_excel}")
print(f"Abas criadas: {len(wb.sheetnames)}")

for nome in wb.sheetnames:
    print(" -", nome)


# ------------------------------------------------------------
# 6. DISPONIBILIZAR DOWNLOAD
# ------------------------------------------------------------

from google.colab import files

files.download(arquivo_excel)

# OBJETIVO: Verificar a integridade do arquivo Excel e conferir as abas exportadas.

from openpyxl import load_workbook

arquivo_excel = "/content/Resultados_analise_CMBs.xlsx"

wb = load_workbook(arquivo_excel, read_only=True)

print("=" * 65)
print("CONFERÊNCIA DO ARQUIVO EXCEL")
print("=" * 65)

print(f"\nTotal de abas: {len(wb.sheetnames)}")

for ws in wb.worksheets:
    print(
        f"{ws.title:<35} | "
        f"Linhas: {ws.max_row - 1:<5} | "
        f"Colunas: {ws.max_column}"
    )

print("\n" + "=" * 65)
print("VERIFICAÇÃO DO RESUMO DE DISTÂNCIAS")
print("=" * 65)

if "df_resumo_distancias" in globals():
    print("DataFrame df_resumo_distancias disponível.")
    print(f"Dimensões: {df_resumo_distancias.shape}")
else:
    print("DataFrame df_resumo_distancias não encontrado.")

wb.close()

# OBJETIVO: Acrescentar ao Excel o resumo das distâncias entre centroides.

import pandas as pd
from openpyxl import load_workbook
from openpyxl.worksheet.table import Table, TableStyleInfo

arquivo_excel = "/content/Resultados_analise_CMBs.xlsx"

with pd.ExcelWriter(
    arquivo_excel,
    engine="openpyxl",
    mode="a",
    if_sheet_exists="replace"
) as writer:
    df_resumo_distancias.to_excel(
        writer,
        sheet_name="Resumo distancias centroides",
        index=False
    )

# Aplicar formatação à nova aba
wb = load_workbook(arquivo_excel)
ws = wb["Resumo distancias centroides"]

ws.freeze_panes = "A2"
ws.auto_filter.ref = ws.dimensions

for coluna in ws.columns:
    largura = max(
        len(str(celula.value)) if celula.value is not None else 0
        for celula in coluna
    )
    ws.column_dimensions[coluna[0].column_letter].width = min(largura + 3, 35)

tabela = Table(
    displayName="Tabela_Resumo_Distancias_Centroides",
    ref=ws.dimensions
)

estilo = TableStyleInfo(
    name="TableStyleMedium2",
    showFirstColumn=False,
    showLastColumn=False,
    showRowStripes=True,
    showColumnStripes=False
)

tabela.tableStyleInfo = estilo
ws.add_table(tabela)

wb.save(arquivo_excel)
wb.close()

print("Resumo de distâncias entre centroides acrescentado.")
print("Total esperado: 18 abas.")

# ============================================================
# ETAPA 1 — CONFERÊNCIA DA ESTRUTURA DOS ARQUIVOS NIfTI
# ============================================================
#
# Objetivo:
# Identificar os arquivos disponíveis para as novas análises
# de correspondência espacial e distribuição dos candidatos
# em função da dose de radioterapia.
#
# Esta etapa é exclusivamente de inspeção:
# - Não altera imagens;
# - Não modifica máscaras;
# - Não realiza reamostragem;
# - Não exclui ou sobrescreve arquivos.
# ============================================================

from pathlib import Path

# ------------------------------------------------------------
# 1. Definir o diretório principal do projeto
# ------------------------------------------------------------

PASTA_PROJETO = Path("/content/Projeto_CMBs_v2")

# Conferir se o diretório existe
if not PASTA_PROJETO.exists():
    raise FileNotFoundError(
        f"A pasta do projeto não foi encontrada: {PASTA_PROJETO}"
    )

print("=" * 70)
print("ESTRUTURA DO PROJETO")
print("=" * 70)

print(f"\nDiretório principal: {PASTA_PROJETO}")

# ------------------------------------------------------------
# 2. Identificar as pastas existentes
# ------------------------------------------------------------

pastas = sorted(
    [p for p in PASTA_PROJETO.iterdir() if p.is_dir()]
)

print("\nPastas identificadas:")

for pasta in pastas:
    print(f" - {pasta.name}")

# ------------------------------------------------------------
# 3. Localizar todos os arquivos NIfTI
# ------------------------------------------------------------

arquivos_nii = sorted(
    list(PASTA_PROJETO.rglob("*.nii")) +
    list(PASTA_PROJETO.rglob("*.nii.gz"))
)

print("\n" + "=" * 70)
print("ARQUIVOS NIfTI ENCONTRADOS")
print("=" * 70)

print(f"\nQuantidade total: {len(arquivos_nii)}")

for arquivo in arquivos_nii:
    print(f"\nPaciente/pasta: {arquivo.parent.name}")
    print(f"Arquivo: {arquivo.name}")

# ------------------------------------------------------------
# 4. Resumo da quantidade de arquivos por pasta
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("QUANTIDADE DE ARQUIVOS POR PASTA")
print("=" * 70)

for pasta in pastas:
    quantidade = sum(
        1 for arquivo in pasta.rglob("*")
        if arquivo.is_file()
        and (
            arquivo.name.endswith(".nii")
            or arquivo.name.endswith(".nii.gz")
        )
    )

    print(f"{pasta.name}: {quantidade} arquivo(s) NIfTI")

print("\nConferência concluída.")

# ============================================================
# ETAPA 2 — CONFERÊNCIA GEOMÉTRICA E DOS MAPAS DE RÓTULOS
# ============================================================
#
# Objetivo:
# Verificar a consistência espacial dos arquivos NIfTI dos
# 16 pacientes antes de realizar a correspondência entre
# candidatos a CMBs pré e pós-radioterapia.
#
# Verificações:
# 1. Dimensões das imagens;
# 2. Matrizes affine;
# 3. Espaçamento dos voxels;
# 4. Unidade espacial;
# 5. Quantidade de voxels não nulos;
# 6. Quantidade de componentes nos mapas de rótulos;
# 7. Concordância espacial entre máscaras e mapas de rótulos.
#
# IMPORTANTE:
# Esta etapa é exclusivamente de conferência.
# Nenhum arquivo será modificado.
# ============================================================

import nibabel as nib
import numpy as np
import pandas as pd
from pathlib import Path

# ------------------------------------------------------------
# 1. Definir os diretórios do projeto
# ------------------------------------------------------------

PASTA_PROJETO = Path("/content/Projeto_CMBs_v2")
PASTA_IMAGENS = PASTA_PROJETO / "Imagens corregistradas"
PASTA_ROTULOS = PASTA_PROJETO / "Mapas_rotulos"

PACIENTES = [
    "IC_p16", "IC_p18", "IC_p22", "IC_p24",
    "IC_p30", "IC_p33", "IC_p38", "IC_p4",
    "IC_p41", "IC_p42", "IC_p45", "IC_p47",
    "IC_p6", "IC_p7", "IC_p8", "IC_p9"
]

# ------------------------------------------------------------
# 2. Funções auxiliares para localizar os arquivos
# ------------------------------------------------------------

def localizar_arquivo(pasta, termo, excluir=None):
    """
    Localiza um arquivo NIfTI pelo termo presente no nome.
    Permite excluir um segundo termo para evitar ambiguidades.
    """

    arquivos = list(pasta.glob("*.nii")) + list(pasta.glob("*.nii.gz"))

    encontrados = [
        arq for arq in arquivos
        if termo.lower() in arq.name.lower()
        and (excluir is None or excluir.lower() not in arq.name.lower())
    ]

    if len(encontrados) != 1:
        raise ValueError(
            f"Esperado 1 arquivo contendo '{termo}' em {pasta}, "
            f"mas foram encontrados {len(encontrados)}: "
            f"{[x.name for x in encontrados]}"
        )

    return encontrados[0]


def carregar_nifti(caminho):
    """Carrega um NIfTI e retorna imagem, dados e geometria."""

    imagem = nib.load(str(caminho))
    dados = np.asanyarray(imagem.dataobj)

    return imagem, dados


def contar_rotulos_positivos(dados):
    """
    Conta os valores positivos distintos de um mapa de rótulos.
    Cada valor positivo representa um rótulo distinto.
    """

    valores = np.unique(dados)
    valores_positivos = valores[valores > 0]

    return len(valores_positivos)


def comparar_suporte(mascara, rotulos):
    """
    Compara os voxels não nulos da máscara binária com os
    voxels positivos do mapa de rótulos.

    Retorna:
    - igualdade entre os suportes;
    - quantidade de voxels exclusivos da máscara;
    - quantidade de voxels exclusivos dos rótulos.
    """

    suporte_mascara = mascara > 0
    suporte_rotulos = rotulos > 0

    if suporte_mascara.shape != suporte_rotulos.shape:
        return False, np.nan, np.nan

    iguais = np.array_equal(suporte_mascara, suporte_rotulos)

    exclusivos_mascara = np.count_nonzero(
        suporte_mascara & ~suporte_rotulos
    )

    exclusivos_rotulos = np.count_nonzero(
        suporte_rotulos & ~suporte_mascara
    )

    return iguais, exclusivos_mascara, exclusivos_rotulos


# ------------------------------------------------------------
# 3. Percorrer os pacientes e conferir os arquivos
# ------------------------------------------------------------

resultados = []

print("=" * 75)
print("CONFERÊNCIA GEOMÉTRICA POR PACIENTE")
print("=" * 75)

for paciente in PACIENTES:

    pasta_paciente = PASTA_IMAGENS / paciente

    if not pasta_paciente.exists():
        raise FileNotFoundError(
            f"Pasta não encontrada para {paciente}: {pasta_paciente}"
        )

    # Localizar arquivos de imagens corregistradas
    arquivo_pos = localizar_arquivo(
        pasta_paciente, "CMBmask", excluir="pre"
    )

    arquivo_pre = localizar_arquivo(
        pasta_paciente, "Volume_CMBpre"
    )

    arquivo_dose = localizar_arquivo(
        pasta_paciente, "Volume_DoseMap"
    )

    arquivo_ptv = localizar_arquivo(
        pasta_paciente, "Volume_PTV"
    )

    arquivo_swi = localizar_arquivo(
        pasta_paciente, "scaledSWI"
    )

    # Localizar mapas de rótulos
    arquivo_rotulo_pos = localizar_arquivo(
        PASTA_ROTULOS, f"{paciente}_CMBlabels_Pos"
    )

    arquivo_rotulo_pre = localizar_arquivo(
        PASTA_ROTULOS, f"{paciente}_CMBlabels_Pre"
    )

    arquivos = {
        "SWIpos": arquivo_swi,
        "Máscara pós-RT": arquivo_pos,
        "Máscara pré-RT": arquivo_pre,
        "Dose": arquivo_dose,
        "PTV": arquivo_ptv,
        "Rótulos pós-RT": arquivo_rotulo_pos,
        "Rótulos pré-RT": arquivo_rotulo_pre
    }

    dados_carregados = {}
    imagens_carregadas = {}

    for nome, caminho in arquivos.items():
        imagem, dados = carregar_nifti(caminho)

        imagens_carregadas[nome] = imagem
        dados_carregados[nome] = dados

    # --------------------------------------------------------
    # 4. Conferir dimensões e matrizes affine
    # --------------------------------------------------------

    referencia = imagens_carregadas["SWIpos"]

    shape_ref = referencia.shape
    affine_ref = referencia.affine
    zooms_ref = referencia.header.get_zooms()[:3]
    unidade_espacial = referencia.header.get_xyzt_units()[0]

    geometrias_compativeis = {}

    for nome, imagem in imagens_carregadas.items():

        mesma_dimensao = imagem.shape == shape_ref

        mesma_affine = (
            mesma_dimensao
            and np.allclose(imagem.affine, affine_ref, atol=1e-5)
        )

        geometrias_compativeis[nome] = (
            mesma_dimensao and mesma_affine
        )

    # --------------------------------------------------------
    # 5. Conferir máscaras e mapas de rótulos
    # --------------------------------------------------------

    mascara_pre = dados_carregados["Máscara pré-RT"]
    mascara_pos = dados_carregados["Máscara pós-RT"]

    rotulos_pre = dados_carregados["Rótulos pré-RT"]
    rotulos_pos = dados_carregados["Rótulos pós-RT"]

    pre_igual, pre_exclusivos, rot_pre_exclusivos = (
        comparar_suporte(mascara_pre, rotulos_pre)
    )

    pos_igual, pos_exclusivos, rot_pos_exclusivos = (
        comparar_suporte(mascara_pos, rotulos_pos)
    )

    # --------------------------------------------------------
    # 6. Registrar os resultados
    # --------------------------------------------------------

    registro = {
        "Paciente": paciente,
        "Dimensões SWIpos": str(shape_ref),
        "Espaçamento X (mm)": zooms_ref[0],
        "Espaçamento Y (mm)": zooms_ref[1],
        "Espaçamento Z (mm)": zooms_ref[2],
        "Unidade espacial": unidade_espacial,
        "Geometria compatível": all(
            geometrias_compativeis.values()
        ),

        "Voxels máscara pré": int(np.count_nonzero(mascara_pre)),
        "Voxels máscara pós": int(np.count_nonzero(mascara_pos)),

        "Rótulos pré": contar_rotulos_positivos(rotulos_pre),
        "Rótulos pós": contar_rotulos_positivos(rotulos_pos),

        "Suporte pré idêntico": pre_igual,
        "Voxels exclusivos máscara pré": pre_exclusivos,
        "Voxels exclusivos rótulos pré": rot_pre_exclusivos,

        "Suporte pós idêntico": pos_igual,
        "Voxels exclusivos máscara pós": pos_exclusivos,
        "Voxels exclusivos rótulos pós": rot_pos_exclusivos
    }

    registro.update({
        f"Geometria {nome}": valor
        for nome, valor in geometrias_compativeis.items()
    })

    resultados.append(registro)

    print(f"\n{paciente}")
    print("-" * 50)
    print(f"Dimensões: {shape_ref}")
    print(f"Espaçamento: {zooms_ref} ({unidade_espacial})")
    print(
        "Geometria de todos os arquivos compatível:",
        all(geometrias_compativeis.values())
    )
    print(
        f"Componentes nos rótulos — pré: "
        f"{registro['Rótulos pré']} | pós: {registro['Rótulos pós']}"
    )
    print(f"Suporte pré idêntico: {pre_igual}")
    print(f"Suporte pós idêntico: {pos_igual}")

# ------------------------------------------------------------
# 7. Criar tabela consolidada
# ------------------------------------------------------------

df_conferencia = pd.DataFrame(resultados)

print("\n" + "=" * 75)
print("RESUMO CONSOLIDADO")
print("=" * 75)

colunas_resumo = [
    "Paciente",
    "Dimensões SWIpos",
    "Espaçamento X (mm)",
    "Espaçamento Y (mm)",
    "Espaçamento Z (mm)",
    "Unidade espacial",
    "Geometria compatível",
    "Rótulos pré",
    "Rótulos pós",
    "Suporte pré idêntico",
    "Suporte pós idêntico"
]

display(df_conferencia[colunas_resumo])

# ------------------------------------------------------------
# 8. Conferência geral
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("DIAGNÓSTICO FINAL")
print("=" * 75)

print(
    "Pacientes avaliados:",
    df_conferencia["Paciente"].nunique()
)

print(
    "Pacientes com geometria integralmente compatível:",
    df_conferencia["Geometria compatível"].sum()
)

print(
    "Pacientes com suporte pré idêntico:",
    df_conferencia["Suporte pré idêntico"].sum()
)

print(
    "Pacientes com suporte pós idêntico:",
    df_conferencia["Suporte pós idêntico"].sum()
)

print("\nConferência concluída. Nenhum arquivo foi modificado.")

# ============================================================
# ETAPA 3 — CORRESPONDÊNCIA ESPACIAL ENTRE CANDIDATOS PRÉ E PÓS-RT
# ============================================================
#
# Objetivo:
# Identificar relações espaciais entre os componentes das
# máscaras pré e pós-radioterapia, utilizando a sobreposição
# de voxels como critério primário de correspondência.
#
# Critério:
# Um componente pós-RT será considerado relacionado a um
# componente pré-RT quando houver pelo menos um voxel
# compartilhado entre os dois componentes.
#
# IMPORTANTE:
# - Não exige correspondência exclusiva um-para-um.
# - Preserva relações múltiplas.
# - Não interpreta ausência de sobreposição como surgimento
#   biológico de um novo CMB.
# - Não modifica os arquivos originais.
#
# Saídas:
# 1. df_relacoes: pares pré/pós com sobreposição;
# 2. df_exclusivos_pos: componentes pós sem sobreposição;
# 3. df_resumo_correspondencia: resumo por paciente.
# ============================================================

import nibabel as nib
import numpy as np
import pandas as pd
from pathlib import Path

# ------------------------------------------------------------
# 1. Definir diretórios e pacientes
# ------------------------------------------------------------

PASTA_PROJETO = Path("/content/Projeto_CMBs_v2")
PASTA_IMAGENS = PASTA_PROJETO / "Imagens corregistradas"
PASTA_ROTULOS = PASTA_PROJETO / "Mapas_rotulos"

PACIENTES = [
    "IC_p16", "IC_p18", "IC_p22", "IC_p24",
    "IC_p30", "IC_p33", "IC_p38", "IC_p4",
    "IC_p41", "IC_p42", "IC_p45", "IC_p47",
    "IC_p6", "IC_p7", "IC_p8", "IC_p9"
]

# ------------------------------------------------------------
# 2. Funções auxiliares
# ------------------------------------------------------------

def localizar_arquivo(pasta, termo):
    """Localiza exatamente um arquivo pelo termo no nome."""

    arquivos = list(pasta.glob("*.nii")) + list(pasta.glob("*.nii.gz"))

    encontrados = [
        arquivo for arquivo in arquivos
        if termo.lower() in arquivo.name.lower()
    ]

    if len(encontrados) != 1:
        raise ValueError(
            f"Esperado um arquivo contendo '{termo}' em {pasta}. "
            f"Encontrados: {[x.name for x in encontrados]}"
        )

    return encontrados[0]


def carregar_rotulos(caminho):
    """
    Carrega um mapa de rótulos.
    Os valores positivos identificam componentes individuais.
    """

    imagem = nib.load(str(caminho))
    dados = np.asanyarray(imagem.dataobj)

    return imagem, dados


def calcular_centroide_mm(mascara, affine):
    """
    Calcula o centroide geométrico de um componente e converte
    suas coordenadas de voxel para coordenadas físicas (mm).

    O centroide é calculado pela média das coordenadas dos
    voxels pertencentes ao componente.
    """

    coordenadas_voxel = np.argwhere(mascara)

    if len(coordenadas_voxel) == 0:
        return np.array([np.nan, np.nan, np.nan])

    centroide_voxel = coordenadas_voxel.mean(axis=0)

    centroide_homogeneo = np.append(centroide_voxel, 1)

    centroide_mm = affine @ centroide_homogeneo

    return centroide_mm[:3]


# ------------------------------------------------------------
# 3. Preparar as tabelas de resultados
# ------------------------------------------------------------

registros_relacoes = []
registros_exclusivos_pos = []
registros_resumo = []

# ------------------------------------------------------------
# 4. Percorrer os 16 pacientes
# ------------------------------------------------------------

print("=" * 75)
print("ANÁLISE DE CORRESPONDÊNCIA ESPACIAL PRÉ × PÓS-RT")
print("=" * 75)

for paciente in PACIENTES:

    print(f"\nProcessando {paciente}...")

    # Localizar os mapas de rótulos
    arquivo_pre = localizar_arquivo(
        PASTA_ROTULOS,
        f"{paciente}_CMBlabels_Pre"
    )

    arquivo_pos = localizar_arquivo(
        PASTA_ROTULOS,
        f"{paciente}_CMBlabels_Pos"
    )

    # Carregar os mapas
    imagem_pre, rotulos_pre = carregar_rotulos(arquivo_pre)
    imagem_pos, rotulos_pos = carregar_rotulos(arquivo_pos)

    # Conferir dimensões e geometria
    if rotulos_pre.shape != rotulos_pos.shape:
        raise ValueError(
            f"Dimensões diferentes em {paciente}."
        )

    if not np.allclose(
        imagem_pre.affine,
        imagem_pos.affine,
        atol=1e-5
    ):
        raise ValueError(
            f"Affine incompatível em {paciente}."
        )

    affine = imagem_pos.affine

    # Identificar os rótulos positivos
    ids_pre = np.unique(rotulos_pre)
    ids_pre = ids_pre[ids_pre > 0]

    ids_pos = np.unique(rotulos_pos)
    ids_pos = ids_pos[ids_pos > 0]

    # Dicionário para armazenar as relações
    componentes_pre = {}

    for id_pre in ids_pre:
        componentes_pre[int(id_pre)] = (
            rotulos_pre == id_pre
        )

    # Registrar os candidatos pós que possuem correspondência
    # e quantas relações cada um apresenta
    componentes_pos_relacionados = set()

    relacoes_por_pos = {}

    # --------------------------------------------------------
    # 5. Comparar cada componente pós com os componentes pré
    # --------------------------------------------------------

    for id_pos in ids_pos:

        mascara_pos = rotulos_pos == id_pos

        # Número de voxels do componente pós
        n_voxels_pos = int(np.count_nonzero(mascara_pos))

        # Centroide do componente pós
        centroide_pos = calcular_centroide_mm(
            mascara_pos,
            affine
        )

        relacoes_encontradas = []

        for id_pre, mascara_pre in componentes_pre.items():

            # Calcular interseção dos voxels
            intersecao = mascara_pos & mascara_pre

            n_intersecao = int(np.count_nonzero(intersecao))

            # Registrar somente relações com sobreposição
            if n_intersecao > 0:

                componentes_pos_relacionados.add(int(id_pos))

                n_voxels_pre = int(
                    np.count_nonzero(mascara_pre)
                )

                centroide_pre = calcular_centroide_mm(
                    mascara_pre,
                    affine
                )

                # Distância euclidiana entre centroides (mm)
                distancia_centroides = float(
                    np.linalg.norm(
                        centroide_pos - centroide_pre
                    )
                )

                # Fração de cada componente envolvida na interseção
                fracao_pre = n_intersecao / n_voxels_pre
                fracao_pos = n_intersecao / n_voxels_pos

                # Dice entre os componentes
                dice = (
                    2 * n_intersecao /
                    (n_voxels_pre + n_voxels_pos)
                )

                registro = {
                    "Paciente": paciente,
                    "ID pré": int(id_pre),
                    "ID pós": int(id_pos),
                    "Voxels pré": n_voxels_pre,
                    "Voxels pós": n_voxels_pos,
                    "Voxels sobrepostos": n_intersecao,
                    "Fração pré sobreposta": fracao_pre,
                    "Fração pós sobreposta": fracao_pos,
                    "Dice": dice,
                    "Centroide pré X (mm)": centroide_pre[0],
                    "Centroide pré Y (mm)": centroide_pre[1],
                    "Centroide pré Z (mm)": centroide_pre[2],
                    "Centroide pós X (mm)": centroide_pos[0],
                    "Centroide pós Y (mm)": centroide_pos[1],
                    "Centroide pós Z (mm)": centroide_pos[2],
                    "Distância centroides (mm)": distancia_centroides
                }

                registros_relacoes.append(registro)

                relacoes_encontradas.append(int(id_pre))

        relacoes_por_pos[int(id_pos)] = relacoes_encontradas

        # ----------------------------------------------------
        # 6. Identificar candidatos pós sem sobreposição
        # ----------------------------------------------------

        if len(relacoes_encontradas) == 0:

            registros_exclusivos_pos.append({
                "Paciente": paciente,
                "ID pós": int(id_pos),
                "Voxels": n_voxels_pos,
                "Centroide X (mm)": centroide_pos[0],
                "Centroide Y (mm)": centroide_pos[1],
                "Centroide Z (mm)": centroide_pos[2]
            })

    # --------------------------------------------------------
    # 7. Resumir correspondências por paciente
    # --------------------------------------------------------

    n_pre = len(ids_pre)
    n_pos = len(ids_pos)

    n_pos_relacionados = len(componentes_pos_relacionados)

    n_pos_exclusivos = n_pos - n_pos_relacionados

    n_pre_relacionados = len({
        registro["ID pré"]
        for registro in registros_relacoes
        if registro["Paciente"] == paciente
    })

    n_pre_sem_relacao = n_pre - n_pre_relacionados

    # Contar componentes pós relacionados a mais de um pré
    n_pos_multiplas = sum(
        len(relacoes) > 1
        for relacoes in relacoes_por_pos.values()
    )

    registros_resumo.append({
        "Paciente": paciente,
        "Total pré": n_pre,
        "Total pós": n_pos,
        "Pré com sobreposição": n_pre_relacionados,
        "Pré sem sobreposição": n_pre_sem_relacao,
        "Pós com sobreposição": n_pos_relacionados,
        "Pós sem sobreposição": n_pos_exclusivos,
        "Pós relacionados a múltiplos pré": n_pos_multiplas
    })

    print(
        f"Pré: {n_pre} | Pós: {n_pos} | "
        f"Pós relacionados: {n_pos_relacionados} | "
        f"Pós sem sobreposição: {n_pos_exclusivos}"
    )

# ------------------------------------------------------------
# 8. Converter resultados em DataFrames
# ------------------------------------------------------------

df_relacoes = pd.DataFrame(registros_relacoes)

df_exclusivos_pos = pd.DataFrame(registros_exclusivos_pos)

df_resumo_correspondencia = pd.DataFrame(registros_resumo)

# ------------------------------------------------------------
# 9. Apresentar os resultados
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("TABELA 1 — RELAÇÕES ESPACIAIS PRÉ × PÓS-RT")
print("=" * 75)

display(df_relacoes)

print("\n" + "=" * 75)
print("TABELA 2 — CANDIDATOS EXCLUSIVOS DO PÓS-RT")
print("=" * 75)

display(df_exclusivos_pos)

print("\n" + "=" * 75)
print("TABELA 3 — RESUMO POR PACIENTE")
print("=" * 75)

display(df_resumo_correspondencia)

# ------------------------------------------------------------
# 10. Resumo geral
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("RESUMO GERAL DA CORRESPONDÊNCIA")
print("=" * 75)

print(
    "Total de relações pré/pós com sobreposição:",
    len(df_relacoes)
)

print(
    "Total de candidatos exclusivos do pós-RT:",
    len(df_exclusivos_pos)
)

print(
    "Total de candidatos pré-RT com alguma sobreposição:",
    df_resumo_correspondencia["Pré com sobreposição"].sum()
)

print(
    "Total de candidatos pós-RT com alguma sobreposição:",
    df_resumo_correspondencia["Pós com sobreposição"].sum()
)

print(
    "Total de relações envolvendo múltiplos componentes pré:",
    df_resumo_correspondencia[
        "Pós relacionados a múltiplos pré"
    ].sum()
)

print("\nEtapa 3 concluída.")

# ============================================================================
# ETAPA 4 — ASSOCIAÇÃO DOS CANDIDATOS EXCLUSIVOS DO PÓS-RT AO MAPA DE DOSE
# ============================================================================
#
# OBJETIVO:
# Calcular a dose de radioterapia associada a cada candidato pós-RT que não
# apresentou sobreposição espacial com nenhum candidato pré-RT.
#
# METODOLOGIA:
# 1. Recuperar os candidatos exclusivos do pós-RT identificados na Etapa 3.
# 2. Carregar o mapa de rótulos pós-RT e o mapa de dose de cada paciente.
# 3. Identificar os voxels pertencentes a cada candidato.
# 4. Extrair os valores de dose nesses voxels.
# 5. Calcular dose média, mínima, máxima e desvio-padrão.
# 6. Calcular o volume físico de cada componente.
#
# CONTROLE DE QUALIDADE:
# - Conferir dimensões e matrizes afins dos arquivos.
# - Verificar se todos os voxels dos candidatos possuem dose válida.
# - Não descartar silenciosamente valores inválidos.
#
# OBSERVAÇÃO:
# A dose associada aos candidatos corresponde à dose acumulada de RT
# registrada na localização espacial do candidato no espaço da SWI pós-RT.
# ============================================================================

from pathlib import Path
import nibabel as nib
import numpy as np
import pandas as pd

# --------------------------------------------------------------------------
# 1. Definição dos diretórios e verificação das variáveis
# --------------------------------------------------------------------------

BASE_DIR = Path("/content/Projeto_CMBs_v2")

DIR_IMAGENS = BASE_DIR / "Imagens corregistradas"
DIR_ROTULOS = BASE_DIR / "Mapas_rotulos"

if "df_exclusivos_pos" not in globals():
    raise NameError(
        "O DataFrame df_exclusivos_pos não foi encontrado. "
        "Execute primeiro a Etapa 3."
    )

if df_exclusivos_pos.empty:
    raise ValueError("Não existem candidatos exclusivos do pós-RT para analisar.")

# --------------------------------------------------------------------------
# 2. Funções auxiliares
# --------------------------------------------------------------------------

def localizar_arquivo(diretorio, padrao):
    arquivos = sorted(diretorio.glob(padrao))

    if len(arquivos) == 0:
        raise FileNotFoundError(
            f"Nenhum arquivo encontrado em {diretorio} "
            f"com o padrão {padrao}"
        )

    if len(arquivos) > 1:
        raise RuntimeError(
            f"Mais de um arquivo encontrado para {padrao} em {diretorio}: "
            f"{arquivos}"
        )

    return arquivos[0]


def geometria_compativel(img_referencia, img_comparacao):
    mesma_forma = img_referencia.shape[:3] == img_comparacao.shape[:3]

    mesma_afim = np.allclose(
        img_referencia.affine,
        img_comparacao.affine,
        atol=1e-4,
        rtol=0
    )

    return mesma_forma and mesma_afim


# --------------------------------------------------------------------------
# 3. Processamento dos candidatos exclusivos do pós-RT
# --------------------------------------------------------------------------

resultados_dose = []
diagnostico_dose = []

for paciente in sorted(df_exclusivos_pos["Paciente"].unique()):

    print(f"Processando {paciente}...")

    pasta_paciente = DIR_IMAGENS / paciente

    if not pasta_paciente.exists():
        raise FileNotFoundError(
            f"Pasta não encontrada para o paciente {paciente}: "
            f"{pasta_paciente}"
        )

    # Localizar os arquivos necessários
    arquivo_rotulos = DIR_ROTULOS / f"{paciente}_CMBlabels_Pos.nii.gz"

    if not arquivo_rotulos.exists():
        raise FileNotFoundError(
            f"Mapa de rótulos pós-RT não encontrado: {arquivo_rotulos}"
        )

    arquivo_dose = localizar_arquivo(
        pasta_paciente,
        "Volume_DoseMap-to-SWIpos.nii*"
    )

    # Carregar imagens
    img_rotulos = nib.load(str(arquivo_rotulos))
    img_dose = nib.load(str(arquivo_dose))

    rotulos = np.asarray(img_rotulos.dataobj)
    dose = np.asarray(img_dose.dataobj, dtype=np.float64)

    # Conferir geometria
    if not geometria_compativel(img_rotulos, img_dose):
        raise ValueError(
            f"Incompatibilidade geométrica em {paciente}: "
            "o mapa de dose não corresponde ao mapa de rótulos pós-RT."
        )

    # Volume físico de um voxel, em mm³
    volume_voxel_mm3 = abs(np.linalg.det(img_rotulos.affine[:3, :3]))

    # Recuperar somente os candidatos deste paciente
    candidatos_paciente = df_exclusivos_pos[
        df_exclusivos_pos["Paciente"] == paciente
    ]

    n_processados = 0

    for _, candidato in candidatos_paciente.iterrows():

        id_pos = int(candidato["ID pós"])

        # Máscara do componente correspondente ao candidato
        mascara = rotulos == id_pos

        n_voxels = int(np.count_nonzero(mascara))

        if n_voxels == 0:
            raise ValueError(
                f"{paciente}: ID pós {id_pos} não foi encontrado "
                "no mapa de rótulos."
            )

        # Extrair valores de dose nos voxels do candidato
        valores_dose = dose[mascara]

        # Verificar valores inválidos
        valores_validos = np.isfinite(valores_dose)

        if not np.all(valores_validos):
            n_invalidos = int(np.count_nonzero(~valores_validos))

            raise ValueError(
                f"{paciente}, ID pós {id_pos}: foram encontrados "
                f"{n_invalidos} valores de dose não finitos. "
                "É necessário investigar antes de prosseguir."
            )

        # Estatísticas dosimétricas
        resultados_dose.append({
            "Paciente": paciente,
            "ID pós": id_pos,
            "Voxels": n_voxels,
            "Volume (mm³)": n_voxels * volume_voxel_mm3,
            "Dose média (Gy)": float(np.mean(valores_dose)),
            "Dose mínima (Gy)": float(np.min(valores_dose)),
            "Dose máxima (Gy)": float(np.max(valores_dose)),
            "Desvio-padrão dose (Gy)": float(np.std(valores_dose, ddof=0))
        })

        n_processados += 1

    diagnostico_dose.append({
        "Paciente": paciente,
        "Candidatos exclusivos": len(candidatos_paciente),
        "Candidatos processados": n_processados,
        "Geometria compatível": True,
        "Valores inválidos": 0
    })

    print(
        f"  Candidatos processados: {n_processados} | "
        f"Volume do voxel: {volume_voxel_mm3:.6f} mm³"
    )


# --------------------------------------------------------------------------
# 4. Construção das tabelas
# --------------------------------------------------------------------------

df_dose_exclusivos_pos = pd.DataFrame(resultados_dose)

df_diagnostico_dose = pd.DataFrame(diagnostico_dose)

# Ordenar por paciente e identificação do componente
df_dose_exclusivos_pos = (
    df_dose_exclusivos_pos
    .sort_values(["Paciente", "ID pós"])
    .reset_index(drop=True)
)

# --------------------------------------------------------------------------
# 5. Conferência dos resultados
# --------------------------------------------------------------------------

print("\n" + "=" * 75)
print("CONFERÊNCIA DO CÁLCULO DOSIMÉTRICO")
print("=" * 75)

print(f"Total de candidatos exclusivos na Etapa 3: {len(df_exclusivos_pos)}")
print(f"Total de candidatos processados: {len(df_dose_exclusivos_pos)}")

print(
    "Correspondência entre os totais:",
    len(df_exclusivos_pos) == len(df_dose_exclusivos_pos)
)

print("\nDiagnóstico por paciente:")
display(df_diagnostico_dose)

print("\nTabela dosimétrica dos candidatos:")
display(df_dose_exclusivos_pos)

# --------------------------------------------------------------------------
# 6. Resumo descritivo geral
# --------------------------------------------------------------------------

print("\n" + "=" * 75)
print("RESUMO DESCRITIVO — DOSE DOS CANDIDATOS EXCLUSIVOS DO PÓS-RT")
print("=" * 75)

display(
    df_dose_exclusivos_pos[
        [
            "Dose média (Gy)",
            "Dose mínima (Gy)",
            "Dose máxima (Gy)",
            "Volume (mm³)"
        ]
    ].describe().round(3)
)

print("\nEtapa 4 concluída.")

# ============================================================================
# ETAPA 5 — DISTRIBUIÇÃO DOS CANDIDATOS EXCLUSIVOS DO PÓS-RT POR DOSE
# ============================================================================

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# --------------------------------------------------------------------------
# 1. Verificação dos dados de entrada
# --------------------------------------------------------------------------

if "df_dose_exclusivos_pos" not in globals():
    raise NameError("Execute primeiro a Etapa 4.")

df_distribuicao = df_dose_exclusivos_pos.copy()

coluna_dose = "Dose média (Gy)"

if coluna_dose not in df_distribuicao.columns:
    raise KeyError(f"Coluna não encontrada: {coluna_dose}")

if df_distribuicao[coluna_dose].isna().any():
    raise ValueError("Existem doses médias ausentes.")

if not np.isfinite(df_distribuicao[coluna_dose]).all():
    raise ValueError("Existem doses médias não finitas.")

if (df_distribuicao[coluna_dose] < 0).any():
    raise ValueError("Existem doses negativas.")

print("Total de candidatos:", len(df_distribuicao))
print("Total de pacientes:", df_distribuicao["Paciente"].nunique())
print(
    "Dose média mínima e máxima:",
    df_distribuicao[coluna_dose].min(),
    "a",
    df_distribuicao[coluna_dose].max(),
    "Gy"
)

# --------------------------------------------------------------------------
# 2. Classificação dos candidatos por intervalo de dose
# --------------------------------------------------------------------------

limites_dose = [0, 10, 20, 30, 40, 50, 60, 70]

rotulos_dose = [
    "0–9 Gy",
    "10–19 Gy",
    "20–29 Gy",
    "30–39 Gy",
    "40–49 Gy",
    "50–59 Gy",
    "60–69 Gy"
]

df_distribuicao["Intervalo de dose"] = pd.cut(
    df_distribuicao[coluna_dose],
    bins=limites_dose,
    labels=rotulos_dose,
    right=False,
    include_lowest=True
)

if df_distribuicao["Intervalo de dose"].isna().any():
    display(
        df_distribuicao[
            df_distribuicao["Intervalo de dose"].isna()
        ]
    )
    raise ValueError("Existem candidatos não classificados.")

print("\nClassificação dos intervalos concluída.")

# --------------------------------------------------------------------------
# 3. Distribuição geral dos candidatos por intervalo
# --------------------------------------------------------------------------

resumo_intervalos = (
    df_distribuicao
    .groupby("Intervalo de dose", observed=False)
    .agg({
        "ID pós": "count",
        coluna_dose: "mean"
    })
    .rename(columns={
        "ID pós": "Número de candidatos",
        coluna_dose: "Dose média do intervalo"
    })
    .reset_index()
)

resumo_intervalos["Percentual (%)"] = (
    resumo_intervalos["Número de candidatos"]
    / len(df_distribuicao) * 100
)

resumo_intervalos["Percentual acumulado (%)"] = (
    resumo_intervalos["Percentual (%)"].cumsum()
)

# --------------------------------------------------------------------------
# 4. Distribuição por paciente e intervalo
# --------------------------------------------------------------------------

df_distribuicao_paciente = (
    df_distribuicao
    .groupby(
        ["Paciente", "Intervalo de dose"],
        observed=False
    )
    .size()
    .unstack(fill_value=0)
    .reindex(columns=rotulos_dose, fill_value=0)
)

df_distribuicao_paciente["Total"] = (
    df_distribuicao_paciente.sum(axis=1)
)

df_distribuicao_paciente = (
    df_distribuicao_paciente.reset_index()
)

# --------------------------------------------------------------------------
# 5. Conferência dos totais
# --------------------------------------------------------------------------

total_intervalos = resumo_intervalos[
    "Número de candidatos"
].sum()

total_pacientes = df_distribuicao_paciente["Total"].sum()

print("\n" + "=" * 75)
print("CONFERÊNCIA DA DISTRIBUIÇÃO POR DOSE")
print("=" * 75)

print("Total original:", len(df_distribuicao))
print("Total nos intervalos:", total_intervalos)
print("Total na tabela por paciente:", total_pacientes)

if not (
    len(df_distribuicao) == total_intervalos == total_pacientes
):
    raise ValueError("Os totais não coincidem.")

print("\nConferência aprovada: todos os candidatos foram contabilizados.")

# --------------------------------------------------------------------------
# 6. Exibição das tabelas
# --------------------------------------------------------------------------

print("\nTABELA 1 — DISTRIBUIÇÃO GERAL POR INTERVALO DE DOSE")

display(resumo_intervalos.round(3))

print("\nTABELA 2 — DISTRIBUIÇÃO POR PACIENTE E INTERVALO DE DOSE")

display(df_distribuicao_paciente)


# --------------------------------------------------------------------------
# 7. Gráfico de dispersão com ampliação da região de baixa contagem
# --------------------------------------------------------------------------
#
# Painel superior: distribuição completa.
# Painel inferior: ampliação da faixa de 0 a 5 candidatos.
#
# Cada paciente mantém a mesma cor e símbolo nos dois painéis.
# O deslocamento horizontal serve apenas para reduzir a sobreposição.
# --------------------------------------------------------------------------

pacientes = sorted(df_distribuicao["Paciente"].unique())

# --------------------------------------------------------------------------
# PALETA DE CORES E MARCADORES DOS PACIENTES
# --------------------------------------------------------------------------

marcadores = [
    "o", "s", "^", "D", "v", "P", "X", "*",
    "<", ">", "h", "p", "8", "d", "H", "+"
]

cores = [
    "#1f77b4",  # IC_p16
    "#ff7f0e",  # IC_p18
    "#2ca02c",  # IC_p22
    "#d62728",  # IC_p24
    "#9467bd",  # IC_p30
    "#8c564b",  # IC_p33
    "#e377c2",  # IC_p38
    "#7f7f7f",  # IC_p4
    "#bcbd22",  # IC_p41
    "#17becf",  # IC_p42
    "#393b79",  # IC_p45
    "#637939",  # IC_p47
    "#843c39",  # IC_p6
    "#7b4173",  # IC_p7
    "#3182bd",  # IC_p8
    "#C000A0"   # IC_p9 — magenta escuro
]

# --------------------------------------------------------------------------
# CONSTRUÇÃO DOS GRÁFICOS
# --------------------------------------------------------------------------

fig, (ax1, ax2) = plt.subplots(
    2, 1,
    figsize=(13, 9),
    sharex=True,
    gridspec_kw={"height_ratios": [1, 1], "hspace": 0.16}
)

posicoes_x = np.arange(len(rotulos_dose))
deslocamentos = np.linspace(-0.22, 0.22, len(pacientes))

for i, paciente in enumerate(pacientes):

    linha = df_distribuicao_paciente[
        df_distribuicao_paciente["Paciente"] == paciente
    ]

    valores = linha[rotulos_dose].iloc[0].to_numpy()

    for ax in (ax1, ax2):

        ax.scatter(
            posicoes_x + deslocamentos[i],
            valores,
            label=paciente if ax is ax1 else None,
            marker=marcadores[i],
            color=cores[i],
            s=65,
            alpha=1.0,
            linewidths=0.8,
            zorder=3
        )

# --------------------------------------------------------------------------
# CONFIGURAÇÃO DO PAINEL SUPERIOR
# --------------------------------------------------------------------------

ax1.set_ylim(-0.5, 16)
ax1.set_yticks(np.arange(0, 17, 2))
ax1.set_ylabel("Número de candidatos")
ax1.grid(axis="y", linestyle="--", alpha=0.35, zorder=0)

# --------------------------------------------------------------------------
# CONFIGURAÇÃO DO PAINEL INFERIOR
# --------------------------------------------------------------------------

ax2.set_ylim(-0.3, 5.5)
ax2.set_yticks(np.arange(0, 6, 1))
ax2.set_title("Ampliação da região de baixa contagem (0–5 candidatos)")
ax2.set_ylabel("Número de candidatos")
ax2.set_xlabel("Intervalo de dose média do candidato")
ax2.set_xticks(posicoes_x)
ax2.set_xticklabels(rotulos_dose)
ax2.grid(axis="y", linestyle="--", alpha=0.35, zorder=0)

# --------------------------------------------------------------------------
# LEGENDA E AJUSTES FINAIS
# --------------------------------------------------------------------------

ax1.legend(
    title="Paciente",
    bbox_to_anchor=(1.02, 1),
    loc="upper left",
    fontsize=8
)

fig.suptitle(
    "Distribuição dos candidatos exclusivos do pós-RT por intervalo de dose",
    fontsize=14
)

fig.subplots_adjust(
    left=0.08,
    right=0.84,
    top=0.94,
    bottom=0.09,
    hspace=0.28
)

plt.show()
# --------------------------------------------------------------------------
# 8. Gráfico complementar — total por intervalo
# --------------------------------------------------------------------------

fig, ax = plt.subplots(figsize=(10, 5))

ax.bar(
    resumo_intervalos["Intervalo de dose"].astype(str),
    resumo_intervalos["Número de candidatos"]
)

ax.set_title(
    "Número total de candidatos exclusivos do pós-RT por intervalo de dose"
)

ax.set_xlabel("Intervalo de dose média (Gy)")
ax.set_ylabel("Número de candidatos")

ax.grid(axis="y", linestyle="--", alpha=0.4)

plt.xticks(rotation=30, ha="right")
plt.tight_layout()
plt.show()

# --------------------------------------------------------------------------
# 9. Candidatos com dose média igual a zero
# --------------------------------------------------------------------------

df_dose_zero = df_distribuicao[
    df_distribuicao[coluna_dose] == 0
]

print("\nCANDIDATOS COM DOSE MÉDIA IGUAL A ZERO")
print("Quantidade:", len(df_dose_zero))

display(
    df_dose_zero[
        [
            "Paciente",
            "ID pós",
            "Voxels",
            "Volume (mm³)",
            coluna_dose
        ]
    ]
)

print("\nEtapa 5 concluída.")

import pandas as pd
import numpy as np

# ============================================================
# 1. SELECIONAR OS CANDIDATOS PÓS-RT
# ============================================================

df_ptv_pos = df_candidatos[
    df_candidatos["Período"] == "Pós-RT"
].copy()

# Renomear o identificador para permitir o cruzamento
df_ptv_pos = df_ptv_pos.rename(
    columns={"Candidato": "ID pós"}
)

# Selecionar as informações necessárias
df_ptv_pos = df_ptv_pos[
    [
        "Paciente",
        "ID pós",
        "Voxels no PTV",
        "Sobreposição com PTV (%)",
        "Classificação PTV",
        "Dose média (Gy)",
        "Dose mínima (Gy)",
        "Dose máxima (Gy)"
    ]
]


# ============================================================
# 2. CRUZAR COM OS 243 CANDIDATOS EXCLUSIVOS
# ============================================================

df_analise_ptv_dose = df_exclusivos_pos.merge(
    df_ptv_pos,
    on=["Paciente", "ID pós"],
    how="left",
    validate="one_to_one",
    indicator=True
)

# Conferir correspondências
print("RESULTADO DO CRUZAMENTO")
print(df_analise_ptv_dose["_merge"].value_counts())

if (df_analise_ptv_dose["_merge"] != "both").any():
    raise ValueError(
        "Existem candidatos sem correspondência em df_candidatos."
    )

df_analise_ptv_dose.drop(columns="_merge", inplace=True)


# ============================================================
# 3. CONFERÊNCIA DOS RESULTADOS
# ============================================================

print("\nTotal de candidatos:", len(df_analise_ptv_dose))

print("\nDistribuição por classificação PTV:")
display(
    df_analise_ptv_dose["Classificação PTV"]
    .value_counts(dropna=False)
)

print("\nAmostra dos dados cruzados:")
display(
    df_analise_ptv_dose[
        [
            "Paciente",
            "ID pós",
            "Dose média (Gy)",
            "Sobreposição com PTV (%)",
            "Classificação PTV"
        ]
    ].head(10)
)

# Verificação de doses ausentes
print(
    "\nDoses médias ausentes:",
    df_analise_ptv_dose["Dose média (Gy)"].isna().sum()
)

# ============================================================
# 1. DEFINIR AS FAIXAS DE DOSE
# ============================================================

limites = [0, 10, 20, 30, 40, 50, 60, 70]

rotulos = [
    "0–9 Gy",
    "10–19 Gy",
    "20–29 Gy",
    "30–39 Gy",
    "40–49 Gy",
    "50–59 Gy",
    "60–69 Gy"
]

df_analise_ptv_dose["Faixa de dose"] = pd.cut(
    df_analise_ptv_dose["Dose média (Gy)"],
    bins=limites,
    labels=rotulos,
    right=False,
    include_lowest=True
)

# Conferir se todos os candidatos foram classificados
if df_analise_ptv_dose["Faixa de dose"].isna().any():
    raise ValueError("Existem candidatos sem classificação de faixa de dose.")


# ============================================================
# 2. TABELA GERAL: QUANTIDADE POR FAIXA E LOCALIZAÇÃO NO PTV
# ============================================================

ordem_ptv = ["Dentro do PTV", "Fora do PTV"]

tabela_contagem = pd.crosstab(
    df_analise_ptv_dose["Faixa de dose"],
    df_analise_ptv_dose["Classificação PTV"]
).reindex(
    index=rotulos,
    columns=ordem_ptv,
    fill_value=0
)

tabela_contagem["Total"] = tabela_contagem.sum(axis=1)

# Adicionar total geral
tabela_contagem.loc["Total geral"] = tabela_contagem.sum(axis=0)

print("=" * 75)
print("QUANTIDADE DE CANDIDATOS POR FAIXA DE DOSE E CLASSIFICAÇÃO PTV")
print("=" * 75)

display(tabela_contagem)


# ============================================================
# 3. PERCENTUAL DENTRO E FORA DO PTV EM CADA FAIXA
# ============================================================

tabela_percentual = (
    tabela_contagem.loc[rotulos, ordem_ptv]
    .div(
        tabela_contagem.loc[rotulos, "Total"].replace(0, np.nan),
        axis=0
    ) * 100
)

print("\n" + "=" * 75)
print("PERCENTUAL DENTRO E FORA DO PTV EM CADA FAIXA DE DOSE")
print("=" * 75)

display(tabela_percentual.round(2))


# ============================================================
# 4. DISTRIBUIÇÃO POR PACIENTE
# ============================================================

tabela_pacientes = pd.crosstab(
    [
        df_analise_ptv_dose["Paciente"],
        df_analise_ptv_dose["Faixa de dose"]
    ],
    df_analise_ptv_dose["Classificação PTV"]
).reindex(
    columns=ordem_ptv,
    fill_value=0
)

print("\n" + "=" * 75)
print("DISTRIBUIÇÃO POR PACIENTE, FAIXA DE DOSE E CLASSIFICAÇÃO PTV")
print("=" * 75)

display(tabela_pacientes)


# ============================================================
# 5. VALIDAÇÃO FINAL
# ============================================================

total_dentro = (
    df_analise_ptv_dose["Classificação PTV"] == "Dentro do PTV"
).sum()

total_fora = (
    df_analise_ptv_dose["Classificação PTV"] == "Fora do PTV"
).sum()

print("\n" + "=" * 75)
print("CONFERÊNCIA DOS RESULTADOS")
print("=" * 75)

print("Total de candidatos:", len(df_analise_ptv_dose))
print("Total dentro do PTV:", total_dentro)
print("Total fora do PTV:", total_fora)
print("Total na tabela por dose:", tabela_contagem.loc[rotulos, "Total"].sum())

assert len(df_analise_ptv_dose) == 243
assert total_dentro == 40
assert total_fora == 203
assert tabela_contagem.loc[rotulos, "Total"].sum() == 243

print("\nConferência aprovada!")

# ============================================================
# ESTATÍSTICA DESCRITIVA DAS DOSES
# CANDIDATOS EXCLUSIVOS DO PÓS-RT
# ============================================================

ordem_grupos = ["Dentro do PTV", "Fora do PTV"]

estatisticas_dose_ptv = (
    df_analise_ptv_dose
    .groupby("Classificação PTV")["Dose média (Gy)"]
    .agg(
        N="count",
        Média="mean",
        Desvio_padrão="std",
        Mediana="median",
        Mínimo="min",
        Q1=lambda x: x.quantile(0.25),
        Q3=lambda x: x.quantile(0.75),
        Máximo="max"
    )
    .reindex(ordem_grupos)
)

# Calcular intervalo interquartil
estatisticas_dose_ptv["IIQ"] = (
    estatisticas_dose_ptv["Q3"] -
    estatisticas_dose_ptv["Q1"]
)

print("=" * 75)
print("ESTATÍSTICA DESCRITIVA DAS DOSES POR CLASSIFICAÇÃO PTV")
print("=" * 75)

display(estatisticas_dose_ptv.round(3))


# ============================================================
# CONFERÊNCIA DOS GRUPOS
# ============================================================

print("\nTotal de candidatos:")
print(estatisticas_dose_ptv["N"].sum())

print("\nDistribuição:")
print(
    df_analise_ptv_dose["Classificação PTV"]
    .value_counts()
)

# ============================================================
# DISTRIBUIÇÃO DAS FAIXAS DE DOSE DENTRO DE CADA GRUPO
# ============================================================

tabela_dose_grupos = pd.crosstab(
    df_analise_ptv_dose["Classificação PTV"],
    df_analise_ptv_dose["Faixa de dose"]
).reindex(
    index=ordem_grupos,
    columns=rotulos,
    fill_value=0
)

# Percentual calculado dentro de cada grupo
tabela_dose_grupos_pct = (
    tabela_dose_grupos
    .div(tabela_dose_grupos.sum(axis=1), axis=0)
    * 100
)

print("=" * 75)
print("QUANTIDADE DE CANDIDATOS POR FAIXA DE DOSE")
print("=" * 75)

display(tabela_dose_grupos)

print("\n" + "=" * 75)
print("PERCENTUAL DE CANDIDATOS POR FAIXA DE DOSE EM CADA GRUPO")
print("=" * 75)

display(tabela_dose_grupos_pct.round(2))

import matplotlib.pyplot as plt
import seaborn as sns

# ============================================================
# BOXPLOT DAS DOSES POR CLASSIFICAÇÃO PTV
# ============================================================

plt.figure(figsize=(9, 6))

sns.boxplot(
    data=df_analise_ptv_dose,
    x="Classificação PTV",
    y="Dose média (Gy)",
    order=ordem_grupos,
    showfliers=True
)

plt.ylabel("Dose média do candidato (Gy)", fontsize=12)
plt.xlabel("Classificação em relação ao PTV", fontsize=12)

plt.title(
    "Distribuição das doses dos candidatos exclusivos do pós-RT",
    fontsize=13,
    pad=15
)

plt.grid(axis="y", linestyle="--", alpha=0.35)
plt.tight_layout()
plt.show()

# ============================================================
# GRÁFICO DE BARRAS EMPILHADAS
# DISTRIBUIÇÃO PERCENTUAL DAS FAIXAS DE DOSE
# ============================================================

ax = tabela_dose_grupos_pct.T.plot(
    kind="bar",
    stacked=True,
    figsize=(11, 6)
)

plt.ylabel("Distribuição dos candidatos (%)")
plt.xlabel("Faixa de dose")
plt.title(
    "Distribuição percentual das faixas de dose\n"
    "segundo a classificação em relação ao PTV"
)

plt.xticks(rotation=0)
plt.legend(title="Classificação PTV")
plt.grid(axis="y", linestyle="--", alpha=0.3)
plt.tight_layout()
plt.show()

import pandas as pd
import numpy as np

# ============================================================
# 1. DEFINIR OS 16 PACIENTES
# ============================================================

pacientes_esperados = [
    "IC_p16", "IC_p18", "IC_p22", "IC_p24",
    "IC_p30", "IC_p33", "IC_p38", "IC_p4",
    "IC_p41", "IC_p42", "IC_p45", "IC_p47",
    "IC_p6", "IC_p7", "IC_p8", "IC_p9"
]

# ============================================================
# 2. CONFERIR OS DADOS DE ENTRADA
# ============================================================

colunas_necessarias = [
    "Paciente",
    "Classificação PTV",
    "Dose média (Gy)"
]

ausentes = [
    coluna for coluna in colunas_necessarias
    if coluna not in df_analise_ptv_dose.columns
]

if ausentes:
    raise ValueError(
        f"Colunas ausentes no DataFrame: {ausentes}"
    )

df_comparacao = df_analise_ptv_dose[
    colunas_necessarias
].copy()

# Garantir que a dose seja numérica
df_comparacao["Dose média (Gy)"] = pd.to_numeric(
    df_comparacao["Dose média (Gy)"],
    errors="coerce"
)

# Conferir valores ausentes
print("Valores ausentes:")
print(df_comparacao.isna().sum())

# ============================================================
# 3. CALCULAR A DOSE MÉDIA POR PACIENTE E CLASSIFICAÇÃO
# ============================================================

resumo = (
    df_comparacao
    .groupby(
        ["Paciente", "Classificação PTV"]
    )
    .agg(
        Número_candidatos=("Dose média (Gy)", "count"),
        Dose_media=("Dose média (Gy)", "mean"),
        Dose_mediana=("Dose média (Gy)", "median"),
        Desvio_padrao=("Dose média (Gy)", "std")
    )
    .reset_index()
)

# ============================================================
# 4. ORGANIZAR OS RESULTADOS EM FORMATO PAREADO
# ============================================================

tabela_pacientes = resumo.pivot(
    index="Paciente",
    columns="Classificação PTV",
    values=[
        "Número_candidatos",
        "Dose_media",
        "Dose_mediana",
        "Desvio_padrao"
    ]
)

# Garantir que todos os pacientes apareçam
tabela_pacientes = tabela_pacientes.reindex(
    pacientes_esperados
)

# Achatar os nomes das colunas
tabela_pacientes.columns = [
    f"{estatistica}_{classificacao}"
    for estatistica, classificacao
    in tabela_pacientes.columns
]

tabela_pacientes = tabela_pacientes.reset_index()

# ============================================================
# 5. CALCULAR A DIFERENÇA ENTRE AS DOSES MÉDIAS
# ============================================================

col_dentro = "Dose_media_Dentro do PTV"
col_fora = "Dose_media_Fora do PTV"

tabela_pacientes["Diferença (Dentro - Fora) (Gy)"] = (
    tabela_pacientes[col_dentro]
    - tabela_pacientes[col_fora]
)

# ============================================================
# 6. IDENTIFICAR PACIENTES COM OS DOIS GRUPOS
# ============================================================

tabela_pacientes["Possui ambos os grupos"] = (
    tabela_pacientes[col_dentro].notna()
    & tabela_pacientes[col_fora].notna()
)

tabela_pacientes["Situação"] = np.where(
    tabela_pacientes["Possui ambos os grupos"],
    "Ambos os grupos",
    np.where(
        tabela_pacientes[col_dentro].notna(),
        "Somente dentro do PTV",
        np.where(
            tabela_pacientes[col_fora].notna(),
            "Somente fora do PTV",
            "Sem candidatos"
        )
    )
)

# ============================================================
# 7. APRESENTAR A TABELA INDIVIDUAL
# ============================================================

colunas_exibicao = [
    "Paciente",
    "Número_candidatos_Dentro do PTV",
    col_dentro,
    "Número_candidatos_Fora do PTV",
    col_fora,
    "Diferença (Dentro - Fora) (Gy)",
    "Situação"
]

print("\n" + "=" * 90)
print("COMPARAÇÃO DAS DOSES MÉDIAS POR PACIENTE")
print("=" * 90)

display(
    tabela_pacientes[colunas_exibicao].round(3)
)

# ============================================================
# 8. RESUMO DA DISPONIBILIDADE DE DADOS
# ============================================================

n_ambos = tabela_pacientes[
    "Possui ambos os grupos"
].sum()

n_somente_dentro = (
    tabela_pacientes["Situação"]
    == "Somente dentro do PTV"
).sum()

n_somente_fora = (
    tabela_pacientes["Situação"]
    == "Somente fora do PTV"
).sum()

n_sem_candidatos = (
    tabela_pacientes["Situação"]
    == "Sem candidatos"
).sum()

print("\n" + "=" * 90)
print("DISPONIBILIDADE PARA A COMPARAÇÃO PAREADA")
print("=" * 90)

print(f"Total de pacientes: {len(tabela_pacientes)}")
print(f"Com ambos os grupos: {n_ambos}")
print(f"Somente dentro do PTV: {n_somente_dentro}")
print(f"Somente fora do PTV: {n_somente_fora}")
print(f"Sem candidatos: {n_sem_candidatos}")

# ============================================================
# 9. RESUMO DESCRITIVO DAS DIFERENÇAS PAREADAS
# ============================================================

pares = tabela_pacientes[
    tabela_pacientes["Possui ambos os grupos"]
].copy()

diferencas = pares[
    "Diferença (Dentro - Fora) (Gy)"
].dropna()

print("\n" + "=" * 90)
print("RESUMO DAS DIFERENÇAS ENTRE OS GRUPOS")
print("=" * 90)

if len(diferencas) > 0:

    print(f"Número de pares: {len(diferencas)}")
    print(f"Média: {diferencas.mean():.3f} Gy")
    print(f"Desvio-padrão: {diferencas.std():.3f} Gy")
    print(f"Mediana: {diferencas.median():.3f} Gy")
    print(f"Mínimo: {diferencas.min():.3f} Gy")
    print(f"Máximo: {diferencas.max():.3f} Gy")

    print(
        f"Q1: {diferencas.quantile(0.25):.3f} Gy"
    )
    print(
        f"Q3: {diferencas.quantile(0.75):.3f} Gy"
    )

    print(
        "\nDiferenças positivas:",
        (diferencas > 0).sum()
    )
    print(
        "Diferenças negativas:",
        (diferencas < 0).sum()
    )
    print(
        "Diferenças iguais a zero:",
        (diferencas == 0).sum()
    )

else:
    print(
        "Não há pacientes com os dois grupos disponíveis."
    )

from scipy.stats import shapiro, ttest_rel, wilcoxon
import numpy as np
import pandas as pd

# ============================================================
# 1. SELECIONAR SOMENTE OS 12 PACIENTES COM AMBOS OS GRUPOS
# ============================================================

pares = tabela_pacientes[
    tabela_pacientes["Possui ambos os grupos"]
].copy()

dose_dentro = pares["Dose_media_Dentro do PTV"].to_numpy()
dose_fora = pares["Dose_media_Fora do PTV"].to_numpy()

diferencas = dose_dentro - dose_fora

n = len(diferencas)

if n < 2:
    raise ValueError("Número insuficiente de pares para a análise.")

# ============================================================
# 2. TESTE DE NORMALIDADE DAS DIFERENÇAS
# ============================================================

resultado_shapiro = shapiro(diferencas)

# ============================================================
# 3. TESTE T PAREADO
# ============================================================

resultado_t = ttest_rel(
    dose_dentro,
    dose_fora,
    alternative="two-sided"
)

# ============================================================
# 4. TESTE DE WILCOXON PAREADO
# ============================================================

resultado_wilcoxon = wilcoxon(
    dose_dentro,
    dose_fora,
    alternative="two-sided",
    method="exact"
)

# ============================================================
# 5. INTERVALO DE CONFIANÇA DE 95% DA DIFERENÇA MÉDIA
# ============================================================

media_diferencas = np.mean(diferencas)
dp_diferencas = np.std(diferencas, ddof=1)
erro_padrao = dp_diferencas / np.sqrt(n)

from scipy.stats import t

valor_critico = t.ppf(0.975, df=n-1)

ic_inferior = media_diferencas - valor_critico * erro_padrao
ic_superior = media_diferencas + valor_critico * erro_padrao

# ============================================================
# 6. APRESENTAR OS RESULTADOS
# ============================================================

print("=" * 75)
print("ANÁLISE ESTATÍSTICA PAREADA — DENTRO VS. FORA DO PTV")
print("=" * 75)

print(f"\nNúmero de pacientes: {n}")

print("\n--- Normalidade das diferenças ---")
print(f"Shapiro-Wilk: W = {resultado_shapiro.statistic:.4f}")
print(f"Valor de p = {resultado_shapiro.pvalue:.6f}")

print("\n--- Teste t pareado ---")
print(f"Estatística t = {resultado_t.statistic:.4f}")
print(f"Graus de liberdade = {n-1}")
print(f"Valor de p = {resultado_t.pvalue:.8f}")

print("\n--- Teste de Wilcoxon pareado ---")
print(f"Estatística W = {resultado_wilcoxon.statistic:.4f}")
print(f"Valor de p = {resultado_wilcoxon.pvalue:.8f}")

print("\n--- Diferença média e intervalo de confiança ---")
print(f"Diferença média = {media_diferencas:.3f} Gy")
print(
    f"IC 95% = [{ic_inferior:.3f}; {ic_superior:.3f}] Gy"
)

print("\n--- Critério de significância ---")
alpha = 0.05

print(
    "Teste t:",
    "Significativo" if resultado_t.pvalue < alpha
    else "Não significativo"
)

print(
    "Wilcoxon:",
    "Significativo" if resultado_wilcoxon.pvalue < alpha
    else "Não significativo"
)

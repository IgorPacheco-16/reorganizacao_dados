import pandas as pd
import matplotlib.pyplot as plt
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from datetime import datetime


# ==============================
# GERAR PDF
# ==============================
def gerar_pdf_dashboard(erros):
    caminho_pdf = 'outputs/dashboard.pdf'

    doc = SimpleDocTemplate(caminho_pdf)
    estilos = getSampleStyleSheet()

    conteudo = []

    # TÍTULO
    conteudo.append(Paragraph("Relatório de Reconciliação de Dados", estilos['Title']))
    conteudo.append(Spacer(1, 20))

    # DATA
    data_atual = datetime.now().strftime("%d/%m/%Y %H:%M")
    conteudo.append(Paragraph(f"Gerado em: {data_atual}", estilos['Normal']))
    conteudo.append(Spacer(1, 20))

    # RESUMO
    conteudo.append(Paragraph("Resumo Executivo", estilos['Heading2']))
    conteudo.append(Spacer(1, 10))
    conteudo.append(Paragraph(f"Total de divergências encontradas: {len(erros)}", estilos['Normal']))
    conteudo.append(Spacer(1, 20))

    # ERROS
    conteudo.append(Paragraph("Detalhamento dos Erros", estilos['Heading2']))
    conteudo.append(Spacer(1, 10))

    if erros:
        tabela_dados = [["Erro"]]
        for erro in erros:
            tabela_dados.append([erro])

        tabela = Table(tabela_dados)
        tabela.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke)
        ]))

        conteudo.append(tabela)
    else:
        conteudo.append(Paragraph("Nenhuma divergência encontrada.", estilos['Normal']))

    conteudo.append(Spacer(1, 30))

    # GRÁFICOS
    conteudo.append(Paragraph("Visualização dos Dados", estilos['Heading2']))
    conteudo.append(Spacer(1, 10))

    conteudo.append(Image('grafico_status.png', width=400, height=200))
    conteudo.append(Spacer(1, 20))

    conteudo.append(Image('grafico_erros.png', width=400, height=200))

    doc.build(conteudo)

    return caminho_pdf

# PROCESSAMENTO PRINCIPAL
def processar_arquivos(caminho_sistema, caminho_mercado):
    sistema = pd.read_excel(caminho_sistema)
    mercado = pd.read_excel(caminho_mercado)

    df = pd.merge(sistema, mercado, on='ID', suffixes=('_sistema', '_mercado'))

    erros = []

    # COMPARAÇÃO
    for i in range(len(df)):
        id_op = df.loc[i, 'ID']

        if df.loc[i, 'Quantidade_sistema'] != df.loc[i, 'Quantidade_mercado']:
            erros.append(f"ID {id_op} - Quantidade divergente")

        if df.loc[i, 'Valor_sistema'] != df.loc[i, 'Valor_mercado']:
            erros.append(f"ID {id_op} - Valor divergente")

    # RELATÓRIO
    relatorio = pd.DataFrame({'Erros': erros})
    caminho_relatorio = 'outputs/relatorio_erros.xlsx'
    relatorio.to_excel(caminho_relatorio, index=False)

    # CORREÇÃO
    df['Quantidade_corrigida'] = df['Quantidade_sistema']
    df['Valor_corrigido'] = df['Valor_sistema']

    for i in range(len(df)):
        if df.loc[i, 'Quantidade_sistema'] != df.loc[i, 'Quantidade_mercado']:
            df.loc[i, 'Quantidade_corrigida'] = df.loc[i, 'Quantidade_mercado']

        if df.loc[i, 'Valor_sistema'] != df.loc[i, 'Valor_mercado']:
            df.loc[i, 'Valor_corrigido'] = df.loc[i, 'Valor_mercado']

    caminho_corrigido = 'outputs/resultado_corrigido.xlsx'
    df.to_excel(caminho_corrigido, index=False)

    # GRÁFICOS
    status = ['OK'] * len(df)

    for i in range(len(df)):
        if df.loc[i, 'Quantidade_sistema'] != df.loc[i, 'Quantidade_mercado'] or \
           df.loc[i, 'Valor_sistema'] != df.loc[i, 'Valor_mercado']:
            status[i] = 'ERRO'

    plt.figure()
    pd.Series(status).value_counts().plot(kind='bar')
    plt.title('Status das Operações')
    plt.savefig('grafico_status.png')

    plt.figure()
    plt.bar(['Erros'], [len(erros)])
    plt.title('Total de Divergências')
    plt.savefig('grafico_erros.png')

    # PDF
    caminho_pdf = gerar_pdf_dashboard(erros)

    return caminho_relatorio, caminho_corrigido, erros, caminho_pdf
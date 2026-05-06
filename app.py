from flask import Flask, render_template, request, send_file
import os
import time
from reorganizacao import processar_arquivos

app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/processar', methods=['POST'])
def processar():
    arquivo_sistema = request.files['sistema']
    arquivo_mercado = request.files['mercado']

    caminho_sistema = os.path.join(UPLOAD_FOLDER, arquivo_sistema.filename)
    caminho_mercado = os.path.join(UPLOAD_FOLDER, arquivo_mercado.filename)

    arquivo_sistema.save(caminho_sistema)
    arquivo_mercado.save(caminho_mercado)

    inicio = time.time()

    # agora recebendo o PDF também
    relatorio, corrigido, erros, pdf = processar_arquivos(
        caminho_sistema,
        caminho_mercado
    )

    fim = time.time()
    tempo_execucao = round(fim - inicio, 2)

    return render_template(
        'index.html',
        erros=erros,
        tempo=tempo_execucao
    )


@app.route('/download/<tipo>')
def download(tipo):
    if tipo == 'relatorio':
        return send_file('outputs/relatorio_erros.xlsx', as_attachment=True)

    elif tipo == 'corrigido':
        return send_file('outputs/resultado_corrigido.xlsx', as_attachment=True)

    elif tipo == 'dashboard':
        return send_file('outputs/dashboard.pdf', as_attachment=True)


if __name__ == '__main__':
    app.run(debug=True)
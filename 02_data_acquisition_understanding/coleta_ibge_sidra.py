"""Reproduz o CSV do painel com a tabela 9584 (Censo 2022)."""
import argparse
import json
import math
import os
from pathlib import Path
import tempfile
import unicodedata
import pandas as pd
import requests

PASTA = Path(__file__).resolve().parent
DESTINO = PASTA / 'ufs_streamlit_resumo.csv'
CATEGORIAS = ['200','72254','72258','72262','72266','72271','72274','72279','72280','72281']
ESPECIES = ['59993','9697','2504','59998','60001','60002','60003','2505','103995','10004','10005']
REGIOES = {'1':'Norte','2':'Nordeste','3':'Sudeste','4':'Sul','5':'Centro-Oeste'}
UFS = dict(zip('11 12 13 14 15 16 17 21 22 23 24 25 26 27 28 29 31 32 33 35 41 42 43 50 51 52 53'.split(), 'Rondônia|Acre|Amazonas|Roraima|Pará|Amapá|Tocantins|Maranhão|Piauí|Ceará|Rio Grande do Norte|Paraíba|Pernambuco|Alagoas|Sergipe|Bahia|Minas Gerais|Espírito Santo|Rio de Janeiro|São Paulo|Paraná|Santa Catarina|Rio Grande do Sul|Mato Grosso do Sul|Mato Grosso|Goiás|Distrito Federal'.split('|')))
URL = ('https://apisidra.ibge.gov.br/values/t/9584/n3/all/v/9611/p/2022/c3/' + ','.join(ESPECIES) + '/c14/' + ','.join(CATEGORIAS))
CAMPOS = {'Iluminacao_publica_pct':'72254','Ponto_onibus_van_pct':'72258','Via_bicicleta_pct':'72262','Calcada_passeio_pct':'72266','Calcadas_sem_obstaculos_pct':'72271','Rampas_pct':'72274'}
COLUNAS = ['Estado','Regiao','Domicilios_base',*CAMPOS,'Arborizacao_com_arvores_pct']

def normalizar(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', str(s).casefold()) if not unicodedata.combining(c))

def ler_resposta(payload):
    if not isinstance(payload,list) or len(payload)<2 or not isinstance(payload[0],dict):
        raise ValueError('Resposta SIDRA inválida ou vazia.')
    cab=payload[0]
    def chave(termo):
        op=[k for k,v in cab.items() if termo in normalizar(v) and 'codigo' in normalizar(v)]
        if len(op)!=1: raise ValueError(f'Coluna inesperada: {termo}; cabeçalho: {cab}')
        return op[0]
    uf,esp,car=map(chave,['unidade da federacao','especie','caracteristicas do entorno'])
    dados={}
    for linha in payload[1:]:
        k=(str(linha[uf]),str(linha[esp]),str(linha[car]))
        if k[0] not in UFS or k[1] not in ESPECIES or k[2] not in CATEGORIAS: continue
        if k in dados: raise ValueError(f'Registro duplicado: {k}')
        v=str(linha['V']).strip()
        # SIDRA: '-' indica zero absoluto; outros símbolos não são zero.
        if v=='-': v='0'
        if not v.isdigit():
            dados[k]=None
        else: dados[k]=int(v)
    return dados

def gerar(dados, especie):
    linhas=[]
    for uf,nome in UFS.items():
        def n(c):
            v=dados.get((uf,especie,c))
            if v is None: raise ValueError(f'Dado ausente ou não numérico: {nome}, {especie}, {c}')
            return v
        base,calcada=n('200'),n('72266')
        if not 0<calcada<=base: raise ValueError(f'Denominador inválido: {nome}')
        def pct(a,b):
            if not 0<=a<=b: raise ValueError(f'Numerador inválido: {nome}, {a}/{b}')
            return round(100*a/b,1)
        linha={'Estado':nome,'Regiao':REGIOES[uf[0]],'Domicilios_base':base}
        for campo,cod in CAMPOS.items():
            linha[campo]=pct(n(cod),calcada if cod in ('72271','72274') else base)
        linha['Arborizacao_com_arvores_pct']=pct(sum(n(c) for c in ('72279','72280','72281')),base)
        linhas.append(linha)
    return pd.DataFrame(linhas,columns=COLUNAS)

def comparar(novo, antigo):
    if list(antigo.columns)!=COLUNAS or len(antigo)!=27 or antigo.Estado.duplicated().any() or set(antigo.Estado)!=set(UFS.values()):
        raise ValueError('CSV existente não corresponde ao esquema esperado.')
    a,b=antigo.set_index('Estado'),novo.set_index('Estado')
    dif=[]
    for estado in a.index:
        for campo in COLUNAS[1:]:
            x,y=a.at[estado,campo],b.at[estado,campo]
            igual=x==y if campo in ('Regiao','Domicilios_base') else math.isclose(float(x),float(y),abs_tol=0.00001)
            if not igual: dif.append({'Estado':estado,'Campo':campo,'Anterior':x,'Novo':y})
    return pd.DataFrame(dif,columns=['Estado','Campo','Anterior','Novo'])

def escolher_especie(dados, antigo):
    base=antigo.set_index('Estado')['Domicilios_base'].to_dict()
    candidatas=[e for e in ESPECIES if all(dados.get((u,e,'200'))==base.get(n) for u,n in UFS.items())]
    if len(candidatas)!=1:
        raise ValueError(f'Espécie não identificada univocamente pelos 27 totais anteriores: {candidatas}. Confira no SIDRA e use --especie CODIGO para gerar prévia.')
    return candidatas[0]

def gravar(df,caminho):
    caminho.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=caminho.parent,delete=False,suffix='.tmp') as f: temp=Path(f.name)
    try:
        df.to_csv(temp,index=False,encoding='utf-8-sig')
        os.replace(temp,caminho)
    finally: temp.unlink(missing_ok=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--especie',choices=ESPECIES,default=None)
    p.add_argument('--aplicar',action='store_true',help='Substitui a base somente se a reprodução for idêntica.')
    p.add_argument('--json-local',type=Path,help='Reprocessa resposta bruta anteriormente salva.')
    args=p.parse_args()
    try:
        antigo=pd.read_csv(DESTINO)
        if args.json_local: payload=json.loads(args.json_local.read_text(encoding='utf-8'))
        else:
            r=requests.get(URL,timeout=(15,120));r.raise_for_status();payload=r.json()
        dados=ler_resposta(payload)
        especie=args.especie or escolher_especie(dados,antigo)
        novo=gerar(dados,especie); dif=comparar(novo,antigo)
        pasta=PASTA/'auditoria_sidra'; pasta.mkdir(exist_ok=True)
        (pasta/'resposta_sidra.json').write_text(json.dumps(payload,ensure_ascii=False),encoding='utf-8')
        gravar(novo,pasta/'ufs_streamlit_resumo_reproduzido.csv'); gravar(dif,pasta/'diferencas.csv')
        (pasta/'metadados.json').write_text(json.dumps({'url':URL,'especie':especie,'ano':2022,'ufs':len(novo),'diferencas':len(dif),'origem':'json local' if args.json_local else 'API'},ensure_ascii=False,indent=2),encoding='utf-8')
        print(f'Espécie {especie}; {len(novo)} UFs; {len(dif)} diferenças. Arquivos em {pasta}')
        if not dif.empty:
            print(dif.head(20).to_string(index=False));print('Base original preservada. Investigue denominadores/espécie antes de substituir.'); return 2
        if args.aplicar: gravar(novo,DESTINO);print('CSV reproduzido e atualizado.')
        else: print('Prévia idêntica. Use --aplicar para atualizar.')
        return 0
    except (OSError,ValueError,KeyError,TypeError,requests.RequestException) as e:
        print(f'Falha na coleta: {e}. CSV original preservado.');return 1

if __name__=='__main__': raise SystemExit(main())

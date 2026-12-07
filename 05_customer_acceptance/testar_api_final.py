"""Teste HTTP real. Inicie a FastAPI antes de executar na raiz do projeto."""
import json
import sys
from datetime import datetime
from pathlib import Path
from time import perf_counter
import requests

RAIZ=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(RAIZ))
from sumarizacao import preparar_candidatos, METODO_LLM, METODO_CORRIGIDO, METODO_FALLBACK

BASE='http://127.0.0.1:8000'
MODELO='Qwen/Qwen2.5-0.5B-Instruct'

def main():
    resultados=[]
    def testar(nome,metodo,rota,esperado,dados=None,verificar=None):
        inicio=perf_counter();reg={'teste':nome,'esperado':esperado}
        try:
            r=requests.request(metodo,BASE+rota,json=dados,timeout=240)
            reg['status']=r.status_code
            reg['resposta']=r.json()
            reg['ok']=r.status_code==esperado and (verificar is None or bool(verificar(reg['resposta'])))
        except (requests.RequestException,ValueError,KeyError,TypeError) as e:
            reg.update(ok=False,erro=str(e))
        reg['segundos']=round(perf_counter()-inicio,2);resultados.append(reg)
        print(('OK' if reg['ok'] else 'FALHA'),nome,reg.get('status'),reg['segundos'],'s',flush=True)
    def selecao(b,cat):
        if b['categoria']!=cat or b['modelo']!=MODELO or b['quantidade_trechos']!=len(b['trechos']):return False
        if b['metodo_resumo']==METODO_FALLBACK:return b['resumo']=='\n\n'.join(b['trechos'])
        if b['metodo_resumo'] not in (METODO_LLM,METODO_CORRIGIDO):return False
        unidades=b['resumo'].split('\n\n');candidatos=preparar_candidatos(b['trechos'])
        return 1<=len(unidades)<=2 and len(set(unidades))==len(unidades) and all(u in candidatos for u in unidades)
    testar('status','GET','/ia/status',200,verificar=lambda b:b['modelo']==MODELO and b['arquivos_locais'])
    testar('UFs','GET','/ufs',200,verificar=lambda b:len(b)==27 and len({x['Estado'] for x in b})==27)
    for cat in ('Rampas','Iluminação','Obstáculos','Largura'):
        testar('Mobilize '+cat,'POST','/ia/resumo-mobilize',200,{'categoria':cat},lambda b,c=cat:selecao(b,c))
    testar('resumo SC','POST','/ia/resumo-uf',200,{'estado':'Santa Catarina'},lambda b:b['estado']=='Santa Catarina' and b['modelo']==MODELO and bool(b['resumo'].strip()))
    testar('categoria inexistente','POST','/ia/resumo-mobilize',404,{'categoria':'Categoria inexistente XYZ'})
    testar('entrada inválida','POST','/ia/resumo-mobilize',422,{'categoria':''})
    pasta=RAIZ/'05_customer_acceptance'/'evidencias';pasta.mkdir(parents=True,exist_ok=True)
    caminho=pasta/('teste_api_'+datetime.now().strftime('%Y%m%d_%H%M%S')+'.json')
    caminho.write_text(json.dumps(resultados,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'{sum(x["ok"] for x in resultados)}/{len(resultados)} verificações técnicas; {caminho}')
    print('Revise a relevância das seleções e a fidelidade do resumo estadual manualmente. Contingência não é síntese LLM.')
    return 0 if all(x['ok'] for x in resultados) else 1

if __name__=='__main__':raise SystemExit(main())

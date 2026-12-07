import importlib.util
from pathlib import Path
import unittest

p=Path(__file__).resolve().parents[1]/'02_data_acquisition_understanding/coleta_ibge_sidra.py'
spec=importlib.util.spec_from_file_location('sidra',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class TestColeta(unittest.TestCase):
    def setUp(self):
        valores=dict(zip(m.CATEGORIAS,[1000,980,100,20,800,200,240,300,200,100]))
        self.dados={(u,'59998',c):v for u in m.UFS for c,v in valores.items()}
    def test_27_ufs_e_sete_indicadores(self):
        df=m.gerar(self.dados,'59998');self.assertEqual(df.shape,(27,10));self.assertEqual(len(df.Estado.unique()),27)
    def test_denominadores(self):
        linha=m.gerar(self.dados,'59998').iloc[0];self.assertEqual(linha.Rampas_pct,30);self.assertEqual(linha.Calcadas_sem_obstaculos_pct,25);self.assertEqual(linha.Calcada_passeio_pct,80);self.assertEqual(linha.Arborizacao_com_arvores_pct,60)
    def test_dado_ausente(self):
        del self.dados['11','59998','72274']
        with self.assertRaises(ValueError):m.gerar(self.dados,'59998')
    def test_denominador_zero(self):
        self.dados['11','59998','72266']=0
        with self.assertRaises(ValueError):m.gerar(self.dados,'59998')
    def test_especie_e_comparacao(self):
        df=m.gerar(self.dados,'59998');self.assertEqual(m.escolher_especie(self.dados,df),'59998');self.assertTrue(m.comparar(df,df).empty);outro=df.copy();outro.loc[0,'Rampas_pct']=31;self.assertEqual(len(m.comparar(outro,df)),1)
    def test_parse_resposta(self):
        cab={'D1C':'Unidade da Federação (Código)','D2C':'Espécie (Código)','D3C':'Características do entorno (Código)','V':'Valor'}
        row={'D1C':'11','D2C':'59998','D3C':'72274','V':'-'}
        self.assertEqual(m.ler_resposta([cab,row])['11','59998','72274'],0)
        with self.assertRaises(ValueError):m.ler_resposta([cab,row,row])
    def test_nao_numerico(self):
        cab={'D1C':'Unidade da Federação (Código)','D2C':'Espécie (Código)','D3C':'Características do entorno (Código)','V':'Valor'}
        row={'D1C':'11','D2C':'59998','D3C':'72274','V':'...'}
        self.assertIsNone(m.ler_resposta([cab,row])['11','59998','72274'])

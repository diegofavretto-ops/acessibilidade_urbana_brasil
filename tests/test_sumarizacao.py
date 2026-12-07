import unittest
from unittest.mock import Mock

from sumarizacao import (
    METODO_CORRIGIDO, METODO_FALLBACK, METODO_LLM,
    gerar_sintese_extrativa, preparar_candidatos, validar_selecao,
)


class TestSumarizacao(unittest.TestCase):
    def setUp(self):
        self.trechos = [
            'A equipe avaliou as calçadas. A existência de rampas foi um critério.',
            'Foram atribuídas notas de zero a dez.',
        ]

    def test_selecao_valida(self):
        self.assertEqual(validar_selecao('3, 1', 3), [1, 3])
        self.assertEqual(validar_selecao('2', 3), [2])

    def test_rejeita_respostas_invalidas(self):
        for resposta in ['', '0', '-1', '4', '1,1', '1,2,3', '1.0', '1, texto', 'As rampas estão ausentes.']:
            with self.subTest(resposta=resposta):
                self.assertIsNone(validar_selecao(resposta, 3))

    def test_preserva_frases_originais(self):
        gerador = Mock(return_value='2,3')
        resumo, metodo = gerar_sintese_extrativa('Rampas', self.trechos, gerador)
        self.assertEqual(resumo, 'A existência de rampas foi um critério.\n\nForam atribuídas notas de zero a dez.')
        self.assertEqual(metodo, METODO_LLM)
        self.assertEqual(gerador.call_count, 1)

    def test_segunda_tentativa(self):
        gerador = Mock(side_effect=['rampas inadequadas', '2'])
        resumo, metodo = gerar_sintese_extrativa('Rampas', self.trechos, gerador)
        self.assertEqual(resumo, 'A existência de rampas foi um critério.')
        self.assertEqual(metodo, METODO_CORRIGIDO)
        self.assertEqual(gerador.call_count, 2)

    def test_fallback_sem_texto_inventado(self):
        gerador = Mock(side_effect=['99', 'resposta inventada'])
        resumo, metodo = gerar_sintese_extrativa('Qualquer categoria', self.trechos, gerador)
        self.assertEqual(resumo, '\n\n'.join(self.trechos))
        self.assertEqual(metodo, METODO_FALLBACK)
        self.assertEqual(gerador.call_count, 2)

    def test_atualizacao_da_fonte(self):
        gerador = Mock(return_value='1')
        novos = ['A nova pesquisa avaliou iluminação.']
        resumo, _ = gerar_sintese_extrativa('Iluminação', novos, gerador)
        self.assertEqual(resumo, novos[0])

    def test_preserva_decimal_e_abreviatura(self):
        texto = 'A largura foi de 1,20 m na av. Brasil. O critério foi avaliado.'
        self.assertEqual(preparar_candidatos([texto]), ['A largura foi de 1,20 m na av. Brasil.', 'O critério foi avaliado.'])

    def test_lista_de_criterios(self):
        texto = 'Foram avaliados os critérios: - Rampas - Iluminação - Obstáculos.'
        self.assertEqual(preparar_candidatos([texto]), [texto])

    def test_indisponibilidade_modelo(self):
        gerador = Mock(side_effect=FileNotFoundError('Modelo ausente'))
        with self.assertRaises(FileNotFoundError):
            gerar_sintese_extrativa('Rampas', self.trechos, gerador)


if __name__ == '__main__':
    unittest.main()

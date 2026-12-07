"""Compara modelos locais com as mesmas evidências, sem alterar a aplicação."""
import argparse
import hashlib
import json
import platform
import sys
from datetime import datetime
from pathlib import Path
from time import perf_counter

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
CSV = BASE / "data" / "mobilize_panorama_calcadas.csv"
MODELOS = {
    "0.5b": ("Qwen/Qwen2.5-0.5B-Instruct", "qwen2.5-0.5b-instruct"),
    "1.5b": ("Qwen/Qwen2.5-1.5B-Instruct", "qwen2.5-1.5b-instruct"),
}
CATEGORIAS = ["Rampas", "Iluminação", "Obstáculos", "Largura"]
LIMITE = 120


def recuperar_trechos(df, categoria):
    """Mesma correspondência exata por categoria usada na API."""
    filtro = df["Categorias"].fillna("").map(
        lambda valor: any(
            parte.strip().casefold() == categoria.strip().casefold()
            for parte in str(valor).split(";")
        )
    )
    textos = df.loc[filtro, "Texto"].dropna().astype(str).str.strip()
    trechos = list(dict.fromkeys(t for t in textos if t))
    if not trechos:
        raise ValueError(f"Nenhum trecho encontrado: {categoria}")
    return trechos


def montar_prompt(categoria, trechos, versao):
    evidencias = "\n\n".join(
        f"Trecho {i}: {texto}" for i, texto in enumerate(trechos, 1)
    )
    if versao == "curto":
        return f"""Resuma o que os textos dizem sobre {categoria} em uma ou duas frases curtas, em português.
Use apenas os textos. Diferencie critérios avaliados de resultados constatados.
Não acrescente informações, recomendações ou conclusões externas.

TEXTOS:
{evidencias}

RESUMO:"""
    # Primeira tentativa da API 3.2.1, sem correção nem fallback.
    return f'''TAREFA:
Produza uma síntese fiel aos textos fornecidos.

CATEGORIA:
{categoria}

EVIDÊNCIAS:
{evidencias}

REGRAS OBRIGATÓRIAS:
- Utilize somente informações presentes nas evidências.
- Não transforme critérios avaliados em problemas constatados.
- Não transforme existência de rampas em falta de rampas.
- Não invente ausências, deficiências ou conclusões.
- Não acrescente fatos externos.
- Não faça recomendações.
- Não diga que os textos representam todo o Brasil.
- Não use título ou lista.
- Escreva exatamente duas frases.
- Use no máximo 70 palavras.
- Escreva em português do Brasil.

A primeira frase deve começar:
"Os textos destacam"

A segunda frase deve começar:
"O levantamento também considera critérios como"

RESPOSTA:'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modelo", choices=MODELOS, required=True)
    parser.add_argument("--prompt", choices=["original", "curto"], default="original")
    args = parser.parse_args()

    import torch
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer

    nome, pasta = MODELOS[args.modelo]
    caminho = BASE / "models" / pasta
    if not caminho.is_dir():
        raise SystemExit(f"Modelo local não encontrado: {caminho}")
    df = pd.read_csv(CSV)
    casos = [(c, recuperar_trechos(df, c)) for c in CATEGORIAS]
    sha_csv = hashlib.sha256(CSV.read_bytes()).hexdigest()
    destino = BASE / "03_modeling" / "resultados_comparacao"
    destino.mkdir(parents=True, exist_ok=True)
    arquivo = destino / f"{args.modelo}_{args.prompt}_{datetime.now():%Y%m%d_%H%M%S}.csv"

    print(f"Carregando {nome} na CPU...", flush=True)
    inicio = perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(caminho, local_files_only=True)
    modelo = AutoModelForCausalLM.from_pretrained(
        caminho, local_files_only=True, torch_dtype=torch.float32
    ).to("cpu").eval()
    tempo_carga = perf_counter() - inicio
    print(f"Carregamento: {tempo_carga:.2f} s", flush=True)
    resultados = []
    for categoria, trechos in casos:
        prompt = montar_prompt(categoria, trechos, args.prompt)
        mensagens = [
            {"role": "system", "content": (
                "Você é um assistente de análise de dados. "
                "Responda em português do Brasil, de forma clara, curta e objetiva. "
                "Não invente dados que não foram fornecidos."
            )},
            {"role": "user", "content": prompt},
        ]
        texto = tokenizer.apply_chat_template(
            mensagens, tokenize=False, add_generation_prompt=True
        )
        entradas = tokenizer(texto, return_tensors="pt")
        n_entrada = entradas["input_ids"].shape[1]
        print(f"\n--- {categoria} ({len(trechos)} trechos) ---", flush=True)
        inicio = perf_counter()
        with torch.no_grad():
            saida = modelo.generate(
                **entradas, max_new_tokens=LIMITE, do_sample=False,
                pad_token_id=tokenizer.eos_token_id,
            )
        tempo = perf_counter() - inicio
        tokens = saida[0][n_entrada:]
        resumo = tokenizer.decode(tokens, skip_special_tokens=True).strip()
        print(resumo, flush=True)
        print(f"Geração: {tempo:.2f} s | Tokens novos: {len(tokens)}", flush=True)
        resultados.append({
            "modelo": nome, "versao_prompt": args.prompt,
            "categoria": categoria, "quantidade_trechos": len(trechos),
            "trechos_json": json.dumps(trechos, ensure_ascii=False),
            "prompt": prompt, "prompt_sistema": mensagens[0]["content"],
            "resposta_llm": resumo, "tempo_carga_s": round(tempo_carga, 3),
            "tempo_geracao_s": round(tempo, 3), "tokens_entrada": n_entrada,
            "tokens_saida": len(tokens), "atingiu_limite": len(tokens) >= LIMITE,
            "max_new_tokens": LIMITE, "do_sample": False, "dtype": "float32",
            "dispositivo": "cpu", "threads_torch": torch.get_num_threads(),
            "python": platform.python_version(), "torch": torch.__version__,
            "transformers": transformers.__version__, "sha256_csv": sha_csv,
            "fidelidade_0_ou_1": "", "relevancia_0_ou_1": "",
            "texto_completo_0_ou_1": "", "observacoes_revisor": "",
        })
        # Salva a cada categoria para conservar resultados se houver interrupção.
        pd.DataFrame(resultados).to_csv(arquivo, index=False, encoding="utf-8-sig")
    print(f"\nResultados salvos em: {arquivo}")
    print("Revise as respostas em comparação com trechos_json; não há aprovação automática.")


if __name__ == "__main__":
    main()

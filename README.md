# Correção residual híbrida do SGP4

Base de pesquisa para a dissertação de Luiz Fernando da Cunha Silva. Este repositório é um ponto de partida: não contém dados reais, resultados experimentais nem implementação científica validada.

## Comece aqui
1. Extraia a pasta no Windows e abra-a no Codex. Leia `docs/GUIA_INICIAL.md`.
2. No terminal, execute `python -m unittest discover -s tests -v` para verificar a infraestrutura.
3. Use os prompts de `docs/PROMPTS_INICIAIS.md`, em ordem, revisando cada entrega.
4. Configure GitHub, Drive e Colab conforme o guia. O notebook 00 é uma verificação de ambiente; ainda não executa experimentos orbitais.

## Organização
- `src/sgp4_hybrid/`: código reutilizável; `tests/`: testes; `notebooks/`: execução e análise.
- `configs/`: parâmetros propostos; `docs/`: protocolo, decisões e prompts.
- `data/`, `models/`, `outputs/`: dados e artefatos locais, não versionados.

## Princípios
A referência construída com registro GP posterior mede consistência entre registros GP, não erro absoluto frente à verdade orbital. Seleção de modelos e limiares usa treino/validação, jamais teste; entradas e decisões devem estar disponíveis no instante de previsão. Resultados só serão relatados após implementação e verificação.

## Dados GP e início do zero
O estudo começa do zero: não reutilizar notebooks, dados processados, modelos, resultados ou métricas anteriores do pesquisador. Os PDFs anexados são referências para o escopo. Entrada padrão proposta: GP CSV com nomes de campos OMM, mantendo a opção de adaptar JSON/OMM mediante implementação futura. GP descreve os elementos orbitais; CSV/JSON/OMM são formatos de intercâmbio, e o SGP4 permanece o propagador. Não converter a entrada para TLE.

Consulte `docs/DADOS_GP.md` antes de implementar coleta e leitura. A coleta histórica ainda não está implementada.

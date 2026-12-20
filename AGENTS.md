# Orientações para o Codex

Projeto de mestrado: correção residual SGP4 com ML e guardrails para CubeSats brasileiros. Leia README e docs/PROTOCOLO_CIENTIFICO.md antes de alterar o projeto.

- Preserve integridade científica; não invente dados, resultados, citações ou validações. Registre hipóteses e incertezas.
- Referência de registro GP posterior é proxy, não verdade orbital; defina referenciais, unidades, sinal, época e propagação explicitamente. Nunca misture referenciais sem transformação fundamentada.
- Evite vazamento temporal, entre objetos ou por pares e pré-processamento; defina disponibilidade de dados no instante de inferência, incluindo publicação de registros GP. Separe treino, validação/calibração e teste antes de ajustar qualquer transformação, modelo ou guardrail.
- Decisão de guardrail usa somente informação disponível na previsão, nunca resíduos ou registro GP futuro. Rejeição volta exatamente à posição SGP4. Não afirme garantia de não piora.
- Prefira funções reutilizáveis, configurações, testes relevantes, execução reproduzível e notebooks leves. Não implemente seu próprio SGP4; use biblioteca estabelecida. Trate falhas do propagador explicitamente.
- Dados brutos, pesos, saídas, credenciais e informação privada não entram no Git. Respeite licenças e termos das fontes. Nunca inclua tokens em notebooks, logs ou commits.
- Execute verificações proporcionais, documente limitações, comandos e arquivos modificados. Pergunte quando uma decisão científica essencial não estiver especificada; não apresente placeholders como resultados.

- Começar a pesquisa do zero. Não solicitar ou reutilizar notebooks, dados processados, modelos, métricas ou resultados de experimentos anteriores. Os documentos de proposta e literatura continuam referências de contexto.
- Priorizar GP em CSV com campos OMM; não exigir conversão para TLE. Suportar IDs de catálogo com mais de cinco dígitos. Validar campos, unidades, precisão, convenções e omissões de metadados por fonte e usar um leitor SGP4/OMM estabelecido. Fontes históricas e permissões devem ser verificadas; documente tudo em docs/DADOS_GP.md.

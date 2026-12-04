# Guia do Membro: Diogo — Validacao, Documentacao PDF & Video

## Escopo
Responsavel pelos testes sistematicos na bancada, elaboracao da documentacao tecnica obrigatoria em PDF e producao do video de demonstracao para a entrega final (`teamX_project_name_part2.zip`).

## O que Reaproveitar de `refs_labs/`
- `refs_labs/pdf_compiler/compile_pdf.py`: script em Python (Markdown + WeasyPrint) que gera PDFs A4 formatados com rodape e suporte a imagens/tabelas.
- `refs_labs/lab13_dual_brain/arquitetura_dual_brain_rpc.svg`: diagrama de arquitetura Dual-Brain que pode ser adaptado para o projeto atual.

## Tarefas
1. **Plano de Testes na Bancada:**
   - Validar e registrar ao menos 4 cenarios: (a) condicao normal, (b) gas elevado sem operador proximo, (c) operador proximo sem gas, (d) risco critico combinado (gas + operador proximo).
   - Coletar logs gerados em `data/` (latencia do SLM, taxa de acerto do JSON/Function Calling, uso de memoria).
2. **Documentacao Tecnica (2 PDFs obrigatorios do edital):**
   - `Team_X_Final_Report.pdf`: introducao/motivacao, revisao breve, design do sistema, implementacao (prompt, otimizacoes), avaliacao/metricas, casos de falha, licoes aprendidas e conclusao.
   - `Technical_Specifications.pdf`: lista completa de pecas, tabela de pinagem (com o Igor), instrucoes de instalacao, documentacao das funcoes/API e parametros de `config.yaml`.
3. **Video de Demonstracao (10 a 15 minutos sugeridos):**
   - Apresentacao da equipe e visao geral da arquitetura.
   - Demonstracao ao vivo na bancada (close-up dos sensores/LEDs/buzzer reagindo + tela do terminal/dashboard com metricas em tempo real).
   - Explicacao tecnica rapida do codigo, Function Calling e resultados.
4. **Empacotamento Final:**
   - Conferir estrutura do ZIP exigida pelo edital (`Report/`, `Code/`, `Video/`, `README.md`) antes do envio no Moodle.

## Entregaveis
1. **Registro dos Cenarios de Teste:** Resultados documentados dos 4 cenarios na bancada (normal, gas isolado, presenca isolada, risco critico combinado) com logs extraidos de `data/`.
2. **Relatorios em PDF (`Report/`):**
   - `Team_X_Final_Report.pdf` (introducao, revisao, arquitetura, implementacao, avaliacao/metricas, casos de falha e conclusoes).
   - `Technical_Specifications.pdf` (lista de pecas, tabela de pinagem, guia de instalacao, API/funcoes e `config.yaml`).
3. **Video de Demonstracao (`Video/`):** Arquivo `Team_X_Demo_Video.mp4` (10–15 min) com audio limpo, sistema real em execucao (sem simulacoes), close-up do hardware e metricas visiveis.
4. **Pacote Final de Submissao:** Arquivo `teamX_project_name_part2.zip` testado e validado com todas as pastas obrigatorias (`Report/`, `Code/`, `Video/`, `README.md`) pronto para upload no Moodle.

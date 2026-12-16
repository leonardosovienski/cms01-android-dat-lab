# CMS-01 — Compilado multiplataforma de repositórios, modelos e dispositivos

**Conferido em:** 16/12/2026. **Escopo:** Meta Ray-Ban Display + Neural Band, Rokid e hardware próprio para estudos, acessibilidade e simulados autorizados.

[Inventário de 30 fontes, filtrável (.csv)](CATALOGO_ECOSSISTEMA_CMS01_2026-12-16.csv) · [Pesquisa anterior no GitHub](REFERENCIAS_GITHUB_2026-12-16.md).

## 1. Resultado executivo

- Encontramos códigos de captura, visor, controle e transmissão que servem de **referência reutilizável**. Nenhum recurso isolado comprova a cadeia CMS-01 completa em hardware Meta físico.
- **Hugging Face e ModelScope** são catálogos de pesos de modelos, datasets e demonstrações. **Não fornecem firmware da Neural Band nem contornam o DAT**.
- **Hardware DIY:** lstk-eye oferece protótipo com câmera, visor, botão, servidor e simulador; LILYGO T-Glass V3 oferece placa com câmera/visor e exemplos oficiais; OpenSQZ oferece captura, IA local e arquivos CAD. Todos ainda exigem medição própria.
- **Benchmark novo:** SUPERGLASSES reúne 2.422 pares de perguntas e fotos egocêntricas de óculos reais, complementando as nossas 200 questões históricas do ENEM.
- **Não comprar** mais equipamentos nem ativar uso pago de inferência sem avaliar compatibilidade e autorização específica.

## 2. O que significa cada tipo de repositório

| Tipo | Reutilização legítima | Não comprova |
|---|---|---|
| SDK, firmware, driver | Câmera, display, rádio, sensores, permissões | Disponibilidade regional, estabilidade da cadeia física |
| App de terceiros | Fluxos, telas, contratos, tratamento de erros | Funcionamento nos nossos óculos/firmware |
| Modelo de IA | OCR, reconhecimento, interpretação e raciocínio | Precisão em fotos reais ou velocidade no POCO F6 |
| Dataset | Testes com resposta de referência | Qualidade da câmera e do visor |
| Space (demo) | Triagem manual, comparação rápida | Serviço disponível para produção e privacidade |
| CAD/BOM/PCB | Bancada DIY e peças reproduzíveis | Ergonomia, autonomia ou testes ópticos físicos |

## 3. SDKs, óculos e hardware aberto

| Repositório | Plataforma | Reaproveitamento e risco | Evidência |
|---|---|---|---|
| [Meta DAT oficial](https://github.com/meta/meta-wearables-dat-android) | Meta | Permissões, RegistrationState, câmera, visor, MockDeviceKit. **Prioridade P0**. | E2 |
| [BirdSpotter oficial](https://github.com/meta/meta-wearables-dat-android/tree/main/samples/BirdSpotter) | Meta | Melhor exemplo integrado de sessão, câmera, visor, inputs e simulação. A identificação de aves é **mock**, não IA real. | E2 |
| [CameraAccess](https://github.com/meta/meta-wearables-dat-android/tree/main/samples/CameraAccess) e [DisplayAccess](https://github.com/meta/meta-wearables-dat-android/tree/main/samples/DisplayAccess) | Meta | Estado do stream, foto, visor, callbacks e recuperação de erros. **P0**. | E2 |
| [Hoonlabs Agent Bridge](https://github.com/hoonsubin/meta-rayban-display-litellm) | Meta | Botões do visor e gestos da Neural Band para navegar sem voz. Não demonstra LiteLLM completo. | E2 |
| [Meta Web App Toolkit](https://github.com/meta/meta-wearables-webapp) | Meta | UI, testes visuais, simulador 600×600 e navegação; não substitui o SDK nativo. | E2 |
| [RokidGlassAI](https://github.com/Spphire/RokidGlassAI) | Rokid | Captura, transferência para celular, IA e resposta paginada; referência de fluxo ponta a ponta. | E2 |
| [lstk-eye](https://github.com/Artod/lstk-eye) | DIY | **Candidato forte:** ESP32-S3, câmera OV5640 autofocus específica, botão, HUD óptico OLED, Python e simulador. Protótipo do autor, não nosso. | E3 autor |
| [LILYGO T-Glass V3](https://github.com/Xinyuan-LilyGO/T-Glass-V3) | DIY | Firmware, display, câmera OV2640 e exemplos oficiais. **Risco:** PSRAM 2 MB; visor 294×126 com área útil indicada de 126×126, avaliar legibilidade. | E2 |
| [OpenSQZ OpenGlass](https://github.com/OpenSQZ/OpenGlass) | DIY + Rokid | ESP32, ponte para modelo multimodal local, CAD STEP/3MF, avaliação e adaptador Rokid. Captura/áudio **não** provam HUD DIY. | E2/E3 autor |
| [Brilliant SDK](https://github.com/brilliantlabsAR/brilliant_sdk), [Frame](https://github.com/brilliantlabsAR/frame-codebase) e [Halo](https://github.com/brilliantlabsAR/halo-firmware) | Referência | Projetos maduros de SDK, BLE e firmware, mas hardware e API diferentes de Meta. | E2 |
| [MentraOS](https://github.com/Mentra-Community/MentraOS) | Outros fabricantes | Abstração de dispositivos e miniprogramas; compatibilidade depende do modelo listado, **não inclui automaticamente Meta Display**. | E2 |
| [BasedHardware OpenGlass](https://github.com/BasedHardware/OpenGlass) | DIY histórico | Clipe com câmera ESP32 e software, mas linha antiga descontinuada e sem visor. | E2 |
| [DIY AR Glasses](https://github.com/HenryAgentTeam/diy-ar-glasses) | DIY | Conceito de óptica/armação 3D; autores relatam distorção/ergonomia não resolvidas. | E2 |
| [Seeed XIAO ESP32-S3 Sense](https://wiki.seeedstudio.com/pt-br/xiao_esp32s3_getting_started/) | DIY | Datasheets, KiCad, CAD e câmera. Revisões usam OV3660/OV5640; OV5640 da expansão pode ser **foco fixo**, não presumir autofocus. | E2 |

**Decisão:** para Meta, reutilizar SDK oficial e BirdSpotter; para Rokid, estudar RokidGlassAI; para DIY, investigar primeiro LILYGO T-Glass V3, lstk-eye e OpenSQZ, **sem autorizar compras**.

## 4. Hugging Face: modelos de IA (não são firmware)

| Modelo | Papel no Core | Limite |
|---|---|---|
| [PaddleOCR-VL-1.8](https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.8) | Candidato **P1** para texto, gráficos, tabelas, fórmulas, layout, página deformada. Apache-2.0. | Pipeline e infraestrutura próprios; qualidade em fotos nossas ainda desconhecida. |
| [Qwen3-VL-4B-Instruct](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct) | **P1** modelo multimodal aberto de leitura/raciocínio visual. Apache-2.0. | GPU/RAM/latência/custo ainda não medidos. |
| [SmolVLM2-2.2B-Instruct](https://huggingface.co/HuggingFaceTB/SmolVLM2-2.2B-Instruct) | **P2** baseline compacto para comparar qualidade e custo. | Ser pequeno não comprova legibilidade de documentos finos. |
| [Granite Docling 258M](https://huggingface.co/ibm-granite/granite-docling-258M) | **P2** processamento de estrutura de documentos. | Testar formato e idioma. |
| [PaddleOCR-VL-1.8 Space](https://huggingface.co/spaces/PaddlePaddle/PaddleOCR-VL-1.8_Online_Demo) | Demo para triagem de imagens consentidas. | Não tratar como API de produção, nem enviar dados sensíveis sem revisar políticas. |

**Atenção às licenças:** versões derivadas/empacotadas podem impor restrições adicionais. Foram identificadas variantes Qualcomm de VLMs com termos que restringem certos usos educacionais; não assumir que são intercambiáveis com o peso original Apache-2.0.

### Datasets e benchmarks do Hub

| Fonte | Conteúdo | Uso correto |
|---|---|---|
| [SUPERGLASSES](https://huggingface.co/datasets/introvoyz043/SuperGlasses) | **2.422** pares VQA com fotos egocêntricas reais de óculos. CC BY 4.0. | Testar percepção realista e resposta multimodal. |
| [OHR-Bench](https://huggingface.co/datasets/opendatalab/OHR-Bench) | **8.500+** páginas e **8.498** Q&A de OCR/documentos. CC BY 4.0. | Mensurar perdas de OCR em texto, fórmula, tabela, gráfico e ordem. |
| [MathVista](https://huggingface.co/datasets/AI4Math/MathVista) | **6.141** exemplos de raciocínio visual matemático. CC BY-SA 4.0. | Erros de figuras, gráficos e cálculos visuais. |
| [ChartQA](https://huggingface.co/datasets/HuggingFaceM4/ChartQA) | Dataset sobre perguntas de gráficos, com 32.719 linhas listadas no Hub. | Avaliação específica de leitura de gráficos. |
| [AI Glasses Open Database](https://huggingface.co/datasets/ai-eyewear/ai-glasses) | Dados estruturados de dispositivos com links de proveniência. | Comparar hardware; a curadoria tem interesse comercial declarado. |

**ENEM permanece nosso benchmark principal:** 200 questões públicas anteriores (50 por área), nas condições: texto, imagem digital, fotografia de celular e foto real dos óculos. Não somar pontuações de bases distintas e **não converter acertos em TRI**.

## 5. Outros repositórios fora do GitHub

| Fonte | Projeto | Achado verificável | Decisão |
|---|---|---|---|
| [ModelScope](https://www.modelscope.cn/models/qwen/Qwen3-VL-4B-Instruct) | Qwen3-VL-4B | Repositório de pesos com instruções de inferência; **espelho do mesmo modelo** HF, não um segundo desempenho independente. | Alternativa de distribuição. E2. |
| [GitLab](https://gitlab.com/hsbxl/glasshole) | glasshole | Projeto ESP32 para pesquisar anúncios BLE de óculos e alertar sobre consentimento. | Auditoria defensiva; **nenhuma confiabilidade/taxa de acertos foi medida por nós**. E1. |
| [Hackaday.io](https://hackaday.io/project/202281/components) | TPGmini | Lista de peças XIAO ESP32-S3 Sense e óptica de HUD. | Ideias de bancada; teste físico/firmware insuficientemente verificados. E1. |
| [Roboflow Universe](https://universe.roboflow.com/browse/documents) | Documentos | Catálogo de conjuntos de imagens de documentos, páginas e tabelas. | Descoberta de datasets; validar licença/proveniência de cada item. |
| [Hugging Face Spaces](https://huggingface.co/spaces?category=ocr) | OCR demos | Interface para experimentação com OCR. | Comparação manual; estabilidade do serviço variável. |

**Fontes não promovidas a referência:** Codeberg bloqueou a consulta na pesquisa; OSHWLab não forneceu nesta rodada base técnica verificável melhor que as alternativas anteriores. Nenhum candidato foi inventado para preencher catálogo. Não confundir render 3D com hardware montado.

## 6. O que faremos com esse acervo

### P0: remover incertezas críticas
1. Monitorar o registro Meta AI pelo estado oficial e por erro; a inicialização DAT no POCO F6 **já ocorreu**, mas o registro ainda não foi demonstrado como REGIST​ERED.
2. Basear o adaptador Meta no ciclo de estados e na simulação oficial BirdSpotter/MockDeviceKit: permissão, câmera, visor, inputs, reconexão e encerramento.
3. Registrar transições e erros Bluetooth, incluindo 1004 e 1008. A [issue DAT #266](https://github.com/meta/meta-wearables-dat-android/issues/266) descreve **281 fotos** e **10/60 interrupções iniciais**, mas são medições **de outro desenvolvedor**. A [Meta respondeu em 14/12](https://github.com/meta/meta-wearables-dat-android/issues/266#issuecomment-7712081534) recomendando aguardar DisplayState.STARTED após reconexão.

### P1: IA independente de fabricante
4. Preservar o CMS-01 Core. Criar contratos distintos para provedor visual, OCR/documentos e avaliação de qualidade da captura.
5. Comparar provedor externo selecionado com OCR estrutural opcional; manter imagem para gráficos e figuras, que podem perder contexto ao virar texto.
6. Testar 20 operações simuladas consecutivas com IDs únicos e falhas injetadas; depois medir imagens reais: captura, OCR, inferência, visor, latência p50/p95, abstenção, custo e erros.

### P2: validação de dispositivo físico
7. Com os Meta reais, testar permissões Brasil, captura, envio ao Core, exibição no visor e controles sem voz, com indicadores de câmera e consentimento preservados.
8. Rokid e DIY devem executar os **mesmos contratos e benchmarks** antes de comparar. A T-Glass V3 precisa comprovar óptica legível e qualidade de fotos impressas antes de qualquer aquisição.

## 7. Evidência e honestidade experimental

**E0** hipótese; **E1** declaração ou anúncio; **E2** código/documentação; **E3** demonstração identificável; **E4** teste independente; **E5** reprodução documentada e mensurada do **CMS-01**.

- Ter código de terceiro ou demo no HF não significa que executamos seus testes.
- Compilação do APK e inicialização do DAT no celular são resultados nossos, mas não equivalem a integração câmera/visor em óculos físicos.
- Nenhum endpoint pago, compra, contratação, instalação de firmware ou envio de dados privados foi executado nesta pesquisa.
- Para o GitHub público, apenas documentação, código e logs sanitizados; tokens e fotos pessoais devem permanecer privados.

**Decisão:** parar de buscar soluções sem critério e integrar o que já foi identificado de P0 para P1. Reaproveitar antes de construir; verificar antes de comprar; testar antes de concluir.

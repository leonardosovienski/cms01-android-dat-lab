# CMS-01 | Pesquisa de projetos relacionados no GitHub
**Conferencia:** 16/12/2026. **Escopo:** pesquisa e simulados autorizados; nao e validacao em exames oficiais.

## Leitura das evidencias
- E0: hipotese; E1: anuncio/declaracao; E2: documentacao/codigo; E3: demonstracao identificavel; E4: teste independente; E5: reproducao mensurada do mesmo sistema.
- Declaracoes do README pertencem ao autor do repositorio; nao substituem teste feito por nos.
- Testes do nosso Core, compilacao do APK e inicializacao do DAT no telefone nao comprovam registro, camera e visor nos oculos Meta.

## Projetos com reaproveitamento prioritario
| Projeto | O que tem de concreto | Evidencia/limite | Decisao |
|---|---|---|---|
| [Meta DAT Android: BirdSpotter](https://github.com/meta/meta-wearables-dat-android/tree/main/samples/BirdSpotter) | Exemplo oficial com Camera, Display, Inputs, Motion, Speech e MockDeviceKit; separa sessoes para visor; instrumenta estados e eventos. | E2; fluxo de identificacao de aves e explicitamente simulado, sem LLM/CV. | Principal referencia de arquitetura e simulacao. |
| [Meta DAT Android: CameraAccess](https://github.com/meta/meta-wearables-dat-android/tree/main/samples/CameraAccess) | Ciclo de sessao, permissao, stream, captura, encerramento, atualizacoes. | E2; exemplo oficial, nao um app final de IA. | Comparar com nosso DatWearablePort. |
| [Meta DAT Android: DisplayAccess](https://github.com/meta/meta-wearables-dat-android/tree/main/samples/DisplayAccess) | Envio de conteudo, botoes, selecao de dispositivo compatível; preview por MockDeviceKit. | E2; exemplo oficial para interface. | Reaproveitar tratamento de estados e testabilidade do visor. |
| [Hoonlabs Agent Bridge](https://github.com/hoonsubin/meta-rayban-display-litellm) | Scaffold Kotlin DAT com registro, listagem, visor, botoes e demo de navegacao por Neural Band. | E2; README NAO comprova integracao LiteLLM completa nem hardware no Brasil. | Referencia para botoes e navegacao sem voz. |
| [Open WebUI Bridge Sample](https://github.com/kohai-io/openwebui-meta-wearables-companion) | DAT camera -> JPEG -> Open WebUI multimodal; modo simulado. | E2; retorno em app/TTS, nao foi comprovado no visor. | Reaproveitar payloads de imagem e separacao de provedor. |
| [AnimusGlasses](https://github.com/VarunKapoor0/AnimusGlasses) | Android + DAT 0.6 + imagem dos oculos para Gemini Vision + retorno por audio. | E3 alegado pelo autor em Meta Display (maio/2026), sem demo de resposta no visor. | Boa prova de conceito de camera -> IA, mas codigo antigo. |
| [RokidGlassAI](https://github.com/Spphire/RokidGlassAI) | Captura Rokid -> Bluetooth SPP -> telefone -> IA externa -> resposta paginada no HUD; teste substitutivo com camera do telefone. | E2; plataforma e transporte diferentes, sem benchmark externo demonstrado. | Melhor referencia de arquitetura ponta a ponta e repeticao sem voz. |
| [Hermes Glasses](https://github.com/prasanthsasikumar/hermes-glasses) | iOS, camera Meta -> IA -> HUD; testes separados de foto, consulta, visor e fluxo completo; possui demo do HUD. | E3 demonstracao de autor, nao transferivel diretamente para Android. Um log ilustrativo mostra 5,3 s, nao p50. | Reaproveitar criterios de teste e separacao de capacidades. |
| [VisionClaw](https://github.com/Intent-Lab/VisionClaw) | Assistente multimodal por voz e video ~1 fps em Ray-Ban Meta, Android/iOS; modo telefone. | E2/E3 autorrelatado; sem demostracao obrigatoria de visor Meta Display + Neural Band para fluxo sem voz. | Referencia para gateways multimodais, nao adotar tudo. |
| [Tupo Vision](https://github.com/KeonyRus/tupo_vision) | Android, camera dos Meta para GPT/Gemini, app aberto; Gen 1 testado pelo autor. | E3 autorrelatado somente Gen 1; Display nao testado. | Referencia de dat -> IA; evitar dependencia de autenticacao nao oficial. |
| [Meta Wearables Web App Toolkit](https://github.com/meta/meta-wearables-webapp) | Ferramentas oficiais WebApps, UI 600x600, simulator Chrome, teclado/gestos, browser testing, camera/mic. | E2; trilha web nao prova integracao nativa camera DAT na mesma sessao. | Plano alternativo para prototipagem do HUD sem oculos. |
| [Travel HUD for Meta Display](https://github.com/leestar/meta-rayban-display-travel-hud) | Web app com gestos da Neural Band mapeados a setas/Enter/Escape; desenvolve no navegador. | E2; README explicita que NAO usa camera ou CV. | Referencia de navegacao e UX, nao de captura. |
| [OpenVision](https://github.com/rayl15/OpenVision) | iOS com multiplos providers e visao; releases incluem correcoes testadas em Meta fisico. | E2/E3/E4 parcial por relatos de campo; nao transferir bibliotecas iOS ao Android. | Referencia de provedores, confiabilidade e EXIF. |

## Resultados externos mensurados e riscos relevantes
1. [Meta DAT Android issue #266](https://github.com/meta/meta-wearables-dat-android/issues/266), aberta em 10/12/2026: um desenvolvedor com Meta Display, Galaxy S25+ e DAT 1.1.0/1.1.1 relatou 281 fotografias entregues, mediana de captura ~4,12 s; houve 10/60 interrupcoes de continuidade (1004/1008) no comportamento inicial. Ajustes experimentais no proprio transporte produziram 0/100 em um grupo, mas isso NAO e API publica nem solucao disponivel para copiar. [Resposta de engenheiro Meta em 14/12](https://github.com/meta/meta-wearables-dat-android/issues/266#issuecomment-7712081534): manter stream entre fotos de uma sequencia autorizada quando apropriado; esperar DisplayState.STARTED depois de reconexao; equipe investiga correcoes internas. E4 teste independente com logs publicos; nao E5 para o CMS-01.
2. [Issue #242](https://github.com/meta/meta-wearables-dat-android/issues/242): remocao da Camera/Photo pode derrubar a sessao/display; taxas variam com momento de encerramento e firmware. Exemplo autorrelatado: 2/11 quedas no teardown 10 s depois em firmware anterior e 1/15 em firmware posterior. A Meta diz que reinicializacao ao remover Camera NAO e esperada; nao ha conserto publico confirmado. E4 de teste de terceiro, mas amostras pequenas.
3. [Issue #214](https://github.com/meta/meta-wearables-dat-android/issues/214): registro no Meta AI pode nao finalizar; a Meta esclareceu que Developer Mode e DAT nos oculos devem estar ativos e que o modelo precisa ser suportado. Nao atribuir falha a regiao nem tentar contornar seguranca; registrar status e erros.
4. [Meta DAT changelog](https://github.com/meta/meta-wearables-dat-android/blob/main/CHANGELOG.md): versao 1.1.1 em 08/12/2026; corrigiu limitacao de bitrate de stream a 500 kbps.
5. [Meta DAT BirdSpotter](https://github.com/meta/meta-wearables-dat-android/blob/main/samples/BirdSpotter/README.md): oferece simulacao ponta a ponta de componentes, mas a suposta identificacao de aves e explicitamente mock; nunca somar acertos do mock a acertos de IA.
6. [Meta FAQ de regioes](https://www.meta.com/help/ai-glasses/4961066940605960/): Brasil listado para Ray-Ban Meta convencionais, NAO para Meta Ray-Ban Display + Neural Band, em 16/12/2026. Risco independente de codigo; nao assumir que ha ativacao regional suportada.

## Decisao para a CMS-01
- **Reutilizar prioritariamente** BirdSpotter (modelo de sessao e MockDeviceKit), DisplayAccess (visor e feedback), CameraAccess (captura e permissoes), Hoonlabs (navegacao por botoes), RokidGlassAI (arquitetura e simulacao de imagem) e Open WebUI bridge (payloads de IA).
- **Nao copiar cegamente:** exemplos antigos DAT 0.6/0.7/1.0, autenticacao de terceiros, solucoes experimentais que mexem em transporte Bluetooth interno, ou projetos por voz que nao expõem controle sem voz.
- **Meta Neural Band:** foco/seleção por botoes oficiais do visor; dados EMG brutos NAO sao expostos no DAT padrao. Confirmar input real somente com hardware.
- **Testes P0/P1:** registro observavel -> mock camera -> backend HTTPS local/de homologacao -> modelo multimodal com respostas nao inventadas -> mock display -> 20 ciclos consecutivos -> tratamento de rede/camera/display e reset de sessao. Teste fisico posterior.
- **Diagnosticos P2:** comparar JPEG foto smartphone, mock camera, foto real dos oculos; armazenar apenas com consentimento; medir p50/p95/p99 da captura, inferencia e visor, abstenções, falhas 1004/1008 e reconexoes.
- **Meta oficial:** indicador de camera e permissoes sao preservados; nao usar em provas oficiais sem autorizacao especifica.

## Estado do nosso sistema em 16/12/2026
- Repositorio [cms01-android-dat-lab](https://github.com/leonardosovienski/cms01-android-dat-lab), APK compilado em Actions, instalado no POCO F6, DAT inicializado.
- Registo: pedido enviado ao Meta AI; SEM confirmacao de estado REGISTERED na versao inicialmente instalada.
- Correcao de observabilidade do estado de registro publicada em MainActivity e build Actions com sucesso. Isso nao demonstra registro no hardware.
- Câmera/visor/Neural Band físicos e integracao com IA real: ainda sem teste com os oculos.

Este documento relata pesquisa de terceiros e nunca atribui suas métricas ao CMS-01.

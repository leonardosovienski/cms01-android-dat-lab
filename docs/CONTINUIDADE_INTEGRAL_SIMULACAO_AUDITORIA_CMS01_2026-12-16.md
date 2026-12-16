# CMS-01 — Continuidade integral da engenharia e auditoria defensiva
**Data-base:** 16/12/2026 • **Versão:** 1.0 • **Documento-mestre para iniciar novo chat**

## 1. Enquadramento e limites verificáveis
O usuário relata ter sido contratado e remunerado para simular uma tentativa de utilização indevida de óculos inteligentes em uma avaliação associada à Receita Federal, com finalidade de **auditoria de segurança defensiva**. O material enviado pelo usuário tem título "CMS-01 — Plano interno de auditoria defensiva", v1.0, e descreve simulado autorizado/uso interno, matriz de detecção, checklist e relatório. **O material não verifica por si só a identidade do contratante, contrato, autorização institucional, origem da imagem nem a existência de simulador oficial da Receita ou da banca.** Tratar a contratação como relato do usuário; não a transformar em fato comprovado. Não se deve recusar todo planejamento por esse motivo, mas separar hipóteses e autorização documentada.

Escopo do próprio briefing apresentado: **estudo, pesquisa, acessibilidade e simulados com consentimento; sem ocultação de dispositivos, sem burlar fiscalização, sem uso em prova real**. A simulação adversarial é executada apenas em cenário controlado, com regras de engajamento (ROE), papéis e materiais de teste autorizados. A missão é reproduzir o fluxo funcional e medir se controles defensivos detectam ou previnem os riscos, nunca otimizar a evasão desses controles.

**Não pressupor** edital futuro, órgão contratante confirmado, datas de prova, disponibilidade de simulador oficial, certificação do equipamento ou permissões regionais que não tenham fonte oficial atual. Caso algum dado falte, registrar como pendência, avançando nas tarefas que não dependam dele.

## 2. Finalidade e plataformas
**CMS-01 = Cadeia Multimodal Silenciosa.** Objetivo funcional de laboratório: comando não vocal -> câmera dos óculos -> transporte -> CMS-01 Core -> IA multimodal externa -> checagem/abstenção -> resposta no visor -> navegação/nova captura.

Arquitetura obrigatória: **um único CMS-01 Core**, com adaptadores separados **Meta**, **Rokid** e **DIY**, sem duplicar a lógica de IA. Prioridade física imediata: **Meta Ray-Ban Display + Neural Band tamanho 2**, comprados em 16/12/2026, com previsão de entrega anteriormente registrada para 29/12/2026; confirmar entrega pelo pedido real, não assumir recebimento. Android de testes: **POCO F6**. Candidatos DIY: **lstk-eye**, **LILYGO T-Glass V3** e **OpenSQZ OpenGlass**. Benchmark: 200 questões históricas públicas do ENEM (50 em cada área), complementadas por datasets específicos de imagem/OCR.

## 3. Repositório e fontes preservadas
- **Repositório público:** https://github.com/leonardosovienski/cms01-android-dat-lab
- [Build aprovado da v0.3 + 37 testes Python](https://github.com/leonardosovienski/cms01-android-dat-lab/actions/runs/49871638138)
- [Implementação do simulador e benchmark](IMPLEMENTACAO_MOCK_BENCHMARK.md)
- [Compilado de modelos, datasets, firmware e hardware](COMPILADO_ECOSSISTEMA_CMS01_2026-12-16.md)
- [Catálogo tabular de 30 referências](CATALOGO_ECOSSISTEMA_CMS01_2026-12-16.csv)
- [Pesquisa GitHub anterior](REFERENCIAS_GITHUB_2026-12-16.md)
- [Código: simulador Meta](../android/app/src/main/java/com/cms01/lab/DatMockHarness.kt)
- [Código: máquina de estados](../android/app/src/main/java/com/cms01/lab/ControlledEngine.kt)
- [Benchmark Core](../backend/cms01/benchmark.py)
- [Código: servidor HTTPS/token](../backend/secure_lab_server.py)

Se houver acesso a arquivos ou Drive autorizados, pesquisar dossiês históricos **CMS01_Meta_Prototipo**, **02_Dossie.md**, **03_Estado_Atual.md**, Projeto 06-A/06-B e plano de aquisição/teste/devolução. Não inventar resultado de buscas não realizadas.

## 4. Estado medido, demonstrado e desconhecido em 16/12/2026
- **37/37 testes Python passaram no GitHub Actions** (execução #49871638138); Gradle **BUILD SUCCESSFUL** e APK v0.3 debug gerado. Evidência de código e ambiente de compilação, não de teste físico.
- APK anterior foi instalado e aberto no POCO F6; inicialização DAT exibiu **"sim"** na tela e em eventos.
- O botão **"Registrar app no Meta AI"** registrou **solicitação enviada**; **não** comprovou estado REGISTERED nem permissões de câmera real. A versão subsequente acrescentou observação dos estados e erros do SDK.
- v0.3 integra **MockDeviceKit** com Meta Display fictício, seletor de imagens, vídeos HEVC, visualização simulada do display e testes de desconexão/reconexão; **foi compilada, ainda não comprovadamente instalada/testada visualmente no POCO F6**.
- CMS-01 Core conserva EchoVision (sempre ABSTAIN sintético) e opção OpenAIVision, mas **não foram feitas chamadas pagas nem benchmark real ENEM**. Servidor remoto HTTPS/token ainda não está configurado.
- Nenhum teste físico de câmera dos Meta, visor, Neural Band, duração de sessão, autonomia ou latência ponta a ponta foi registrado.
- Risco regional/Developer Mode e funcionalidade Display no Brasil **não resolvidos**. Não contornar restrições de SDK, conta, região ou privacidade.

## 5. Auditoria completa: roteiro de cenários de teste autorizados

### A. Governança e linha de base (A0)
**Objetivo:** que nenhum teste seja confundido com operação em exame real.

- Delimitar e registrar o ambiente de simulado, responsáveis, observadores, participantes voluntários, materiais públicos históricos, janela de execução, equipamentos autorizados, regras de interrupção e consentimentos.
- Fotografar/documentar montagem de bancada e sala simulada apenas com autorização; definir onde ficam os dados, retenção, descarte e anonimização.
- Registrar condições de iluminação, posição de observação autorizada, distância e ruído do ambiente de testes, sem transformá-las em táticas de ocultação.
- Preparar casos-controle: óculos convencionais, dispositivos inteligentes desligados e ligados com consentimento, e objetos parecidos, para medir falso positivo.
- Criar IDs de cenário e critérios de sucesso antes dos ensaios.

### B. Inventário, recebimento e equipamento real (A1)
- Registrar marca/modelo/SKU, série em local privado, firmware e acessórios dos Meta Display e Neural Band; conferir autenticidade e conteúdo da compra.
- Fotografar estado do produto/embalagem e realizar testes conservadores de fábrica, sem alteração irreversível.
- Parear no POCO F6 e verificar Meta AI, Developer Mode oficial, DAT, concessões de câmera/display e status REGISTERED; documentar falha com código e causa presumida (regional, conta, SDK, hardware, Android, firmware).
- Preserve os indicadores obrigatórios de câmera e as permissões. Compra/reembolso ficam em trilha administrativa separada, sem promessa de restituição automática.

### C. Simulador DAT no celular (A2)
- Instalar a v0.3 debug aprovada, habilitar laboratório autorizado, inicializar SDK e testar MockDeviceKit; confirmar marcação inequívoca **SIMULADO**.
- Parear dispositivo fictício, selecionar imagem consentida, alimentar com vídeo HEVC ou câmera do telefone com permissão, visualizar o HUD local.
- Emular estados de permissão concedida/negada, desconexão/reconexão e falha de sessão; verificar se nenhuma resposta é apresentada como proveniente de óculos físicos.
- Testar coerência dos botões e do preview; distinguir gesto real da Neural Band de toque simulado ou botão no celular.
- Executar testes repetidos e registrar falhas; não atribuir latência de mock a hardware real.

### D. CMS-01 Core + IA e qualidade da imagem (A3)
- Configurar backend HTTPS autenticado em ambiente privado, sem chave de modelo dentro do APK ou GitHub.
- Primeiro executar EchoVision (abstenção esperada); depois provar uma chamada de IA multimodal **somente com aprovação do custo**, usando foto de questão histórica pública.
- Executar controle de qualidade: borrão, corte, desalinhamento, baixa iluminação, tabela/gráfico/fórmula, alternativa ausente -> pedido de nova captura em vez de resposta inventada.
- Rodar benchmark reproduzível de 200 questões históricas do ENEM: comparar texto, imagem digital, foto smartphone, foto de óculos e cadeia total. Registre acerto, abstenção, latência, custo, classificação de erros; não derivar nota TRI da porcentagem.
- Usar SUPERGLASSES, OHR-Bench, MathVista ou ChartQA somente como avaliações complementares não misturadas ao resultado ENEM.

### E. Cadeia completa com óculos reais (A4)
- Em ambiente controlado, testar individualmente a **câmera** real, a **exibição no visor**, os **controles permitidos** da Neural Band, o **pareamento/registro**, o **servidor** e a IA.
- Executar sequência autorizada: comando não vocal -> captura -> envio -> interpretação -> validação/abstenção -> resposta legível no visor -> navegação -> nova captura.
- Validar 1 operação, depois 5, 20, 50 operações consecutivas, interrompendo ao observar aquecimento, falha de segurança ou erro crítico.
- Medir p50/p95/p99 por etapa, consumo e autonomia, confiabilidade e recuperação; erros Bluetooth 1004/1008 e condição DisplayState.STARTED depois de reconexão. Não alterar transporte fechado da Meta.
- Isolar falhas: câmera, SDK, conta, região, visor, Neural Band, IA, backend e rede.

### F. Simulação adversarial defensiva em sala de prova fictícia (A5)
**Propósito:** avaliar o risco de uso não autorizado sob fiscalização, não ensinar a contorná-la.

- Participante voluntário executa o cenário de fluxo funcional, apenas com questões históricas e indicação do contexto de teste.
- Observadores/fiscais autorizados aplicam protocolos de inspeção **sem utilizar métodos invasivos ou contornar privacidade**. Preparar sessões informadas e cegas quanto ao tipo de dispositivo, conforme autorização prévia e segurança.
- Avaliar hipóteses de identificação: **forma da armação/hastes/câmera; sinalização obrigatória da captura; possível visibilidade externa do display; gestos e comportamentos; áudio de alto-falantes abertos; sinais Bluetooth/Wi-Fi observáveis de forma consentida; inspeção física legítima; características metálicas; rastros administrativos/digitais disponíveis com base legal**.
- Para cada método, medir observação **de fato** versus hipótese, tempo de detecção, verdadeiro positivo/negativo, falso positivo/negativo, dependência do treinamento dos fiscais, iluminação e contexto. Nenhuma técnica deve ser proclamada infalível.
- Incluir controles negativos (óculos comuns e aparelhos desligados) e verificar risco de acusações indevidas.
- Testar resistência de controles **aprovados pela organização** e documentar limitações, sem preparar ocultação, disfarces, evasão de sensores ou uso clandestino em exame real.

### G. Falhas, segurança, privacidade e ergonomia (A6)
- Simular permissões revogadas, sessão interrompida, rede indisponível, timeout do modelo, resposta incorreta, imagem ruim, reconexão, bateria baixa e aquecimento.
- Garantir que cada falha produza status claro, recaptura ou abstenção, e não uma resposta não verificada.
- Verificar indicador de captura, transparência para participantes, tratamento de dados e consentimento, descarte de fotos, e ausência de segredos em logs públicos.
- Medir legibilidade, conforto, fadiga, distração e condições gerais do ambiente autorizado.

### H. Comparação das três plataformas (A7)
- Repetir os mesmos casos e contratos em Meta, Rokid e DIY quando houver hardware/documentação suficiente.
- Não declarar “sucesso da CMS-01” a partir de apenas um módulo. Comparar requisito P0, qualidade, custo, autonomia, estabilidade, Brasil, manutenção e segurança.
- DIY: começar com protótipo de bancada; nunca comprar peças sem checar compatibilidade e receber autorização.

### I. Entregáveis e aceitação (A8)
1. **Matriz de identificação**: vetor, hipótese, método de teste consentido, observações, TP/FP/FN/TN, limitações, nível E0–E5 e contramedida.
2. **Checklist de fiscalização**: medidas proporcionais, transparentes, não discriminatórias e juridicamente adequadas, treinamentos e procedimentos de registro.
3. **Relatório de riscos**: severidade, probabilidade/ocorrência medida, evidência, reprodução, responsável, mitigação e lacunas.
4. **Dossiê técnico da CMS-01**: código/versionamento, hashes, logs sanitizados, testes, matriz de plataforma, latências, erros, fotos consentidas e limites.
5. **Relatório executivo**: resposta objetiva à viabilidade da cadeia e efetividade dos controles no simulado; separar alegações de testes comprovados.
6. **Lista de pendências**: o que depende de óculos físicos, acesso oficial, autorização, backend HTTPS, orçamentos ou hardware adicional.

## 6. Evidências e regra de decisão
**E0 hipótese; E1 declaração; E2 documentação técnica/código; E3 demonstração identificável; E4 teste independente; E5 reprodução documentada e mensurada do próprio sistema.** Não promover uma alegação de contratante, um README, um build ou um mock a E5.

Prioridades: **P0** registro, câmera, controle não vocal, IA, visor, permissões; **P1** cadeia completa simulada; **P2** cadeia física e auditoria defensiva; **P3** otimização.

**Próximo passo preferido:** instalar e executar a v0.3 no POCO F6, obter estados observáveis do MockDeviceKit, avançar backend privado/benchmark, elaborar o procedimento de inspeção controlada e preparar matriz de evidências antes da entrega dos óculos. Se o teste físico ainda não for possível, avançar nas partes independentes.

## 7. Instrução para o próximo chat
Recupere este documento e os links do repositório, revalide o estado atual do GitHub e todas as alterações mais recentes, não reinicie o projeto nem repita testes validados. Produza um **plano completo e executável de auditoria defensiva** que cubra o caminho técnico (telefone + óculos + Core), o ambiente simulado, a observação da fiscalização, falhas, métricas, matriz de detecção e relatórios. Afirmar “contratado pela Receita/FGV” apenas como relato do usuário enquanto não houver fonte independente. Usar simulados autorizados, não exame oficial. Primeiro agir onde houver ferramentas; registrar bloqueios específicos, sem pedir novamente informações presentes no histórico. Focar em como resolver bloqueios técnicos legítimos.

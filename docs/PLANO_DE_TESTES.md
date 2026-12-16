# Plano de validação controlada | CMS-01 DAT

**Prioridade:** P0. Marcadores de E0–E5 não devem ser substituídos por previsão.

| Teste | Sem óculos | Evidência necessária | Fallback legítimo |
|---|---:|---|---|
| JVM: gestão de estados, IDs, reset e consentimento | Sim | console dos testes; log | corrigir ponte |
| Python: token, consentimento, contratos e correlação | Sim | unittest + request IDs | corrigir servidor |
| Gradle + DAT 1.1.1 no Android | Sim | `gradle assembleDebug` OK; hash do APK | sincronizar SDK/dependências |
| Foto selecionada no celular -> Core com HTTPS | Sim | foto de estudo + retorno `ABSTAIN/ANSWER/RECAPTURE` | checar URL/cert/token |
| Meta AI: registro da conta brasileira | Não | estado `REGISTERED` no app | suporte oficial; documentação do bloqueio |
| Permissão `Permission.CAMERA` | Não | tela do Meta AI, status `Granted` | consentimento/permissões oficiais |
| Seleção de Meta Display | Não | dispositivo conectado display-capable | atualizações oficiais suportadas |
| Visor exibe CMS-01 LAB e botão | Não | vídeo/foto de teste consentido | UI no celular |
| Câmera funciona em sequência com visor | Não | imagem real + rastros de sessão | separar etapas de câmera e display |
| Próximo exercício sem voz | Não | contador de eventos do botão | controle manual no celular |
| 20 ciclos reais | Não | IDs, erros, p50/p95, consumo | recuperação/novo teste |
| Auditoria defensiva de fiscalização | Não | autorização, consentimento, matriz anonimizada | exercício de mesa, normas e checklist |

## Falhas a registrar

- `DAT_CAMERA_PERMISSION_REQUIRED`: bloqueio de permissão, não defeito do Core.
- `DAT_ADD_CAMERA`, `DAT_CAPTURE` e `DAT_STREAM_START`: falha de capacidade/firmware/SDK.
- `DAT_ADD_DISPLAY`, `DISPLAY_SEND`: falha de visor/SDK/permissões.
- `CORE_HTTP_401`: token incorreto.
- `CORE_HTTP_403`: consentimento não enviado.
- `CORE_HTTP_409`: sessão concorrente / limite.
- `HTTPS_REQUIRED`, `LAB_TOKEN_REQUIRED`: configuração de segurança.
- `CORE_HTTP_5xx`: Core ou provedor externo.

Nenhuma afirmação sobre sucesso físico ou regional sem teste independente e log.

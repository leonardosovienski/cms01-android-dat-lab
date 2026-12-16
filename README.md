# CMS-01 | LAB v0.3 | MockDeviceKit e Benchmark

**Release de laboratorio em 16/12/2026:** o APK Android com MockDeviceKit foi **compilado com sucesso** no [GitHub Actions #49871638138](https://github.com/leonardosovienski/cms01-android-dat-lab/actions/runs/49871638138). A suíte Python do projeto passou no Actions. A nova versão do APK **ainda nao foi instalada ou executada no POCO F6**, e nenhuma funcionalidade do Meta Display físico foi validada.

- [Manual do simulador e benchmark](docs/IMPLEMENTACAO_MOCK_BENCHMARK.md)
- [Benchmark do Core (Python)](backend/cms01/benchmark.py)
- [Testes de benchmark](backend/tests/test_benchmark.py)
- [Integração MockDeviceKit (Kotlin)](android/app/src/main/java/com/cms01/lab/DatMockHarness.kt)
- [Artifacts do build Android](https://github.com/leonardosovienski/cms01-android-dat-lab/actions/runs/49871638138)

**Limites:** a simulação e o backend não são um método de auxílio a provas reais. As permissões, indicadores de câmera e regras de exames oficiais permanecem obrigatórios. O servidor multimodal real e o benchmark de ENEM com imagens ainda exigem configuração, dados permitidos e validação.

---

# CMS-01 | Android DAT + Core | Estado em 16/12/2026

> **Atualizacao de evidencia:** APK Android compilado com sucesso no GitHub Actions e instalado no POCO F6; DAT inicializado no telefone e solicitação de registro enviada ao Meta AI. **Registro confirmado, camera dos oculos, visor e Neural Band reais ainda nao validados.** Codigo e testes de bancada nao comprovam integracao fisica.
>
> **Acervo de referencias:** [Compilado multiplataforma de hardware, SDKs, Hugging Face, ModelScope, GitLab e benchmarks](docs/COMPILADO_ECOSSISTEMA_CMS01_2026-12-16.md) · [Catalogo CSV de 30 fontes](docs/CATALOGO_ECOSSISTEMA_CMS01_2026-12-16.csv) · [Pesquisa GitHub](docs/REFERENCIAS_GITHUB_2026-12-16.md).
>
> **Build Android verificado:** [GitHub Actions #49853844365](https://github.com/leonardosovienski/cms01-android-dat-lab/actions/runs/49853844365). **Build com observabilidade de registro:** [#49859367647](https://github.com/leonardosovienski/cms01-android-dat-lab/actions/runs/49859367647).
>
> **Uso:** pesquisa, acessibilidade e simulados autorizados. Nenhum recurso para burlar fiscalização ou permissões.

## Historico da entrega de codigo-fonte inicial (antes do primeiro APK)

**Estado historico anterior a compilacao:** código-fonte DAT 1.1.1 preparado, testes do coordenador Kotlin/JVM e
servidor Python executados. **Não foi compilado APK Android**, pois este ambiente não dispõe
do Android SDK, Gradle ou acesso aos repositórios de dependências. **Não há testes físicos** nem
registro/ativação confirmados no Brasil. Não é uma versão de produção.

## O que já está dentro do pacote

- `android/`: projeto Gradle Kotlin/Jetpack Compose (SDK 36, DAT 1.1.1).
- `DatWearablePort.kt`: inicialização, registro, sessão DAT, exigência de câmera, captura de foto,
  operação sequencial câmera/display, cartão LAB no visor com botões e liberação das capacidades.
- `MainActivity.kt`: interface de estudo com consentimento explícito, seleção de foto existente,
  teste sem os óculos, configuração HTTPS do servidor e botões de teste físico.
- `ControlledEngine.kt`: estado e contratos independentes do fabricante, compilados/testados na JVM.
- `LabBackendClient.kt`: envia imagem pela rede TLS com token de laboratório, não inclui chaves OpenAI.
- `backend/`: Core Python recuperado do projeto anterior e servidor com token, consentimento e
  HTTPS obrigatório para exposição em rede.
- `evidence/`: resultados dos testes realmente executados neste ambiente.
- `docs/`: critérios E0–E5, plano de diagnóstico, contrato de rede e próxima execução.

## Construir o APK no Windows ou Linux com Android Studio

1. Instalar Android Studio Narwhal 2025.1.1 ou posterior, JDK 17 ou posterior e SDK API 36.
2. Abrir **somente** a pasta `android/` como projeto (File > Open).
3. Usar Gradle **8.14.1** e sincronizar. O projeto acompanha `gradle-wrapper.properties`,
   mas **não acompanha o binário `gradle-wrapper.jar`**. Instale Gradle 8.14.1 ou gere um
   wrapper genuíno (`gradle wrapper --gradle-version 8.14.1`) antes de `./gradlew`.
   Em Android Studio, configure o Gradle local instalado para a primeira sincronização.
4. Instalar/atualizar `com.meta.wearable:mwdat-core/camera/display:1.1.1` via Maven Central.
5. Opcional: configurar o `local.properties` conforme `local.properties.example`.
   **Nunca** colocar a chave da OpenAI aqui, nem no código Android.
6. Execute `gradle assembleDebug` na pasta `android/`.
7. O APK de depuração ficará em `android/app/build/outputs/apk/debug/app-debug.apk`,
   **somente depois de uma compilação bem-sucedida**.
8. Alternativa: a pasta `android/.github/workflows/build-apk.yml` fornece um workflow de
   compilação opcional, que só executará se você publicar o projeto em um repositório seu;
   **não foi executado neste trabalho**.

### Primeiro teste sem os óculos

O botão **Selecionar foto de questão histórica** usa uma imagem escolhida explicitamente pelo
usuário e chama o mesmo servidor CMS-01. O app exige token e endpoint HTTPS.

Para testar o Core **somente no próprio computador**, sem Android nem rede externa:

```sh
cd backend
export CMS_LAB_TOKEN="$(python3 -c 'import secrets;print(secrets.token_urlsafe(32))')"
python3 secure_lab_server.py
```

`http://127.0.0.1:8765/health` funciona apenas localmente. O app Android **não aceita HTTP**;
para testar pelo celular, publique o backend em um endpoint HTTPS próprio com certificado
válido e autenticação, ou use proxy HTTPS que preserve o token. Não exponha 8765 sem TLS.

Por padrão o Core usa `EchoVision`, que **não interpreta imagens**. Para habilitar IA real no
servidor, configure `CMS_PROVIDER=openai`, `OPENAI_API_KEY` e `OPENAI_MODEL` no computador/servidor,
nunca no APK. Chamadas externas podem gerar custos, apenas após autorização explícita do usuário.

### Teste futuro dos óculos

1. Instalar o app Meta AI e verificar acesso regular à conta/developer mode.
2. Habilitar o modo de desenvolvedor **conforme os procedimentos oficiais**.
3. Registrar o app, verificar autorização da câmera, iniciar sessão com dispositivo que tenha visor.
4. Executar uma foto de exercício de treinamento em ambiente autorizado.
5. Verificar se a sequência `display -> camera -> CMS01 Core -> display` funciona e se os botões
   são recebidos; registrar tipos de falhas e latências.
6. Se o acesso não for liberado no Brasil, registrar a restrição oficial e não contorná-la.

## Limites

- Nenhuma captura oculta, desativação de indicador, ação furtiva ou execução em provas oficiais.
- Uma sessão física e as permissões DAT só podem ser validadas com os óculos.
- SDK DAT, fotos HEIC, estado do stream e ciclo do display exigem compilação/instrumentação com
  hardware; seu código nesta entrega é uma primeira implementação fundamentada nos exemplos
  oficiais, **não um binário compilado e validado**.
- O MockDeviceKit oficial não reproduz as capacidades de um Meta Display real.
- A qualidade de fotografia/visão, autonomia, estabilidade e uso com Neural Band precisam
  de medições reais. A navegação no visor usa `button(... onClick=...)` da API oficial; não
  presume acesso a sinais EMG brutos.

## Referências

- Meta DAT Android: https://github.com/meta/meta-wearables-dat-android
- CameraAccess sample: https://github.com/meta/meta-wearables-dat-android/tree/main/samples/CameraAccess
- DisplayAccess sample: https://github.com/meta/meta-wearables-dat-android/tree/main/samples/DisplayAccess
- Meta instructions: https://github.com/meta/meta-wearables-dat-android/blob/main/AGENTS.md
- Developer docs: https://developers.meta.com/wearables/device-access-toolkit/

O Core Python incluído é o do projeto CMS-01 existente, reutilizado, não reimplementado.

## Continuação GitHub

Veja [INSTRUCOES_GITHUB.md](INSTRUCOES_GITHUB.md). O workflow do repositório completo fica em `.github/workflows/build-apk.yml` e executa primeiro os testes do Core Python, depois o build Android no GitHub Actions. Os arquivos `android/.github` de origem foram realocados à raiz.

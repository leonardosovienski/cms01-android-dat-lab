# CMS-01 | Executar benchmark e simular Meta Ray-Ban Display

**Escopo:** pesquisa, acessibilidade e simulados autorizados. **Estado de evidência:** Core validado por testes locais; MockDeviceKit oficial integrado em código Android, aguardando a compilação e teste de interface. Nada aqui comprova câmera, visor ou Neural Band físicos.

## 1. Nova opção no aplicativo Android (DEBUG)

1. Abra **CMS-01 LAB**, marque a confirmação de ambiente autorizado e toque **Conceder Bluetooth / iniciar DAT**.
2. Role para a seção **3A. Simulador oficial MockDeviceKit**, selecione **Ligar óculos simulados**. O sistema mostrará **SIMULADOR ATIVO: NÃO SÃO ÓCULOS REAIS**.
3. Se desejar capturas sintéticas, selecione **Foto mock**; alternativamente escolha um **Vídeo HEVC** para alimentar o fluxo ou conceda permissão explícita para usar a câmera do celular como feed. JPEG/PNG para a foto simulada. O fluxo de vídeo do DAT usa HEVC, e vídeo H.264 pode ser rejeitado.
4. Toque **Conectar visor do Meta Display**. O aplicativo usa o DAT real contra o dispositivo de teste, que é fictício. O painel **Preview local** exibe o conteúdo que seria enviado ao display. Os botões continuam na interface de laboratório. Se a câmera real do telefone for usada como feed, mantenha o indicador de gravação do Android.
5. Em **Simular desconexão** e **Simular reconexão**, confira os eventos de estado e aguarde que a sessão e o visor alcancem STARTED. A reconexão automática do hardware real **não está validada**; a UI pede reconexão manual para a sessão.
6. Use **Encerrar simulador** e reinicie o aplicativo antes de testar óculos reais. Não considere registro em MockDeviceKit como registro real no Meta AI.

O dispositivo simulado é explicitamente marcado e não deve ser confundido com os Meta Ray-Ban Display comprados.

**Limitações:** O código do app exige o backend HTTPS autenticado para respostas multimodais; ter foto e visor simulados **não** prova funcionamento da IA. O transporte é simulado, e testes físicos de autonomia, legibilidade, região e Bluetooth ficam pendentes.

### SDK / evidências
- [Meta Device Access Toolkit Android](https://github.com/meta/meta-wearables-dat-android).
- [MockDeviceKit official guidance](https://github.com/meta/meta-wearables-dat-android/blob/main/.cursor/rules/mockdevice-testing.mdc), modelos e permissões simuladas.
- [BirdSpotter oficial](https://github.com/meta/meta-wearables-dat-android/tree/main/samples/BirdSpotter), padrão de simulação de câmera, visor e estados.

## 2. Benchmark sem custo de API

Novo módulo: `backend/cms01/benchmark.py`, criado para manter o benchmark independente dos óculos.

Amostra `backend/examples/manifest_example.json`: **autorização false por padrão**, caminho de imagem fictício, nenhuma chamada de API. Ajuste a lista apenas para fotos consentidas sob sua posse, inclua o gabarito verdadeiro e marque `authorized_lab: true` após confirmar a autorização.

Comando na raiz do repositório:

```bash
PYTHONPATH=backend python3 -m unittest discover -s backend/tests -v
PYTHONPATH=backend python3 -m cms01.benchmark --manifest /seu/manifest.json --root /sua/pasta/imagens --output /seu/resultado.json
```

**Por padrão o provedor é EchoVision:** valida o transporte mas **se abstém**, não interpreta imagens nem resolve questões. Saída inclui identificador de operação, status, hash, acerto literal (somente se houver gabarito), cobertura de respostas, latências p50/p95 do Core, cortes por modalidade; não inclui fotos, respostas ou tokens. Não extrapolar para notas TRI nem para a latência dos óculos.

Para uma chamada paga intencional e aprovada, o programa exige `--provider openai --allow-paid-api`, e as credenciais são lidas **somente de variáveis do servidor**. Não copie chaves para o aplicativo Android ou para o GitHub público.

Manifesto mínimo:

```json
{
  "schema_version": 1,
  "authorized_lab": true,
  "cases": [{
    "case_id": "questao_historica_001",
    "area": "matematica",
    "modality": "phone_photo",
    "source": "phone",
    "image": "foto_autorizada.jpg",
    "expected_answer": "D"
  }]
}
```

`area`: `linguagens`, `humanas`, `natureza`, `matematica`, `geral`. `modality`: `digital_text`, `digital_image`, `phone_photo`, `glasses_photo`, `synthetic`. `source`: `simulator`, `phone`, `meta`, `rokid`, `diy`.

Fotos ficam na pasta root. Referências por caminho absoluto, viagens para fora da pasta e symlinks para fora são rejeitados. O relatório não guarda os bytes das fotos. Para benchmark de 200 questões, usar materiais públicos históricos do Inep, não provas oficiais em andamento.

## 3. Critérios para considerar integração completa

- E2: SDK, código do simulador e API documentados.
- E5 do Core local apenas após reprodução documentada de testes e métricas.
- **Sem E5 da cadeia física** até comprovar foto real dos óculos -> Core -> resposta no visor -> nova captura.
- Anotar registro REAL no Meta AI, permissões BR, reconexão, latência e falhas separadamente.

**Planejamento:** próximo marco físico somente após chegada dos Meta; a etapa atual é simulação controlada e servidor/IA separado.

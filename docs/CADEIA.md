# Contrato e estados da cadeia experimental

```
Consentimento e registro -> Session STARTED -> Display STARTED
  -> botão visível "Capturar exercício"
  -> detach display -> addCamera -> stream STREAMING -> capturePhoto
  -> stop/removeCamera -> Core HTTPS (Bearer de laboratório próprio)
  -> validação Core status ANSWER/ABSTAIN/RECAPTURE
  -> addDisplay -> Display STARTED -> cartão de estudo + botão "Próximo"
  -> IDLE -> nova captura
```

| Etapa | Fonte técnica | Implementado como | Evidência |
|---|---|---|---|
| Estado/consentimento/IDs | Core legado e novo coordenador | ControlledEngine.kt | JVM 20/20 |
| Requisição/visão | Core Python legado | secure_lab_server.py + OpenAIVision | Mocks/HTTP 29/29 |
| Registro e permissão | Meta DAT Android | MainActivity.kt | API documentada, não compilada |
| Session + captura | Meta CameraAccess | DatWearablePort.kt | API documentada, não compilada |
| Visor e botões | Meta DisplayAccess | DatWearablePort.kt | API documentada, não compilada |
| Gestos reais da Neural Band | Meta Display Input UI | Botões de UI registrados por callbacks DAT | Não testado |
| Região e ativação | Meta AI app e políticas | Logs e verificação oficial | Não testado |

Um `status=ANSWER` válido requer também `answer` não vazio. A foto invalida o ciclo caso
não corresponda a JPEG/PNG/WebP ou ultrapasse 8 MB; nenhum resultado atrasado é recolocado
após timeout do Core. A sessão física só será considerada aprovada após hardware real.

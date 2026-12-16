# CMS-01 | Pronto para GitHub privado

## Resultado preparado em 16/12/2026

Este pacote foi organizado em repositório único (Android + Core Python + documentação), com workflow de testes automáticos e compilação do APK em runner Ubuntu. **Ainda não foi publicado no GitHub, compilado com o SDK Android ou instalado no celular.**

### Por que precisa de uma ação sua?

A integração GitHub disponível ao assistente consegue **ler e escrever código em repositórios existentes**, mas não consegue **criar um repositório novo** nem executar `workflow_dispatch` pela conexão atual. A conta possui outros projetos privados, porém não seria apropriado misturar o CMS-01 com projetos não relacionados.

**Opção 1 (GitHub pelo navegador, menos trabalho do usuário):**

1. Abra https://github.com/new?name=cms01-android-dat-lab
2. Selecione **Private**, mantenha **sem README / sem .gitignore** e clique **Create repository**.
3. Volte à conversa com o link **https://github.com/leonardosovienski/cms01-android-dat-lab**; o assistente poderá usar a integração já conectada para gravar os arquivos e verificar a execução.

**Opção 2 (publicação em um único comando no Windows):**

1. Instale Git (`https://git-scm.com/downloads/win`) e GitHub CLI (`https://cli.github.com/`) caso não tenha.
2. Extraia este pacote; entre na pasta extraída; abra PowerShell nela.
3. Execute `gh auth login` uma vez, se necessário.
4. Execute `powershell -ExecutionPolicy Bypass -File .\PUBLICAR_NO_GITHUB.ps1`.
5. O script cria repositório **privado** e envia todos os arquivos. O workflow dispara no primeiro `push` para `main` (na conta, confirme que GitHub Actions está habilitado).

### CI

- `test-backend`: roda toda a suíte de testes Python.
- `android-apk`: somente após os testes Python, instala SDK API 36, Gradle 8.14.1, dependências Meta DAT 1.1.1 e executa `assembleDebug`.
- Resultado, **se o build passar**: em **Actions**, baixe o artifact `CMS01-DAT-debug-APK`, que conterá `app-debug.apk`.
- Caso falhe: não existe APK validado. Os logs de compilação mostram a linha e o erro para corrigirmos.

### Regras de segurança

- Não colocar `OPENAI_API_KEY`, tokens do CMS-01, senha de conta, `local.properties` nem dados pessoais no GitHub.
- O APK deverá usar URL HTTPS com token do próprio laboratório, configurados **no aparelho**, e nunca incluir chaves da IA no código.
- Este projeto destina-se a estudo, acessibilidade e testes expressamente autorizados. Não é permitido usar em provas oficiais sem autorização específica.

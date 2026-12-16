# Compilação no Windows | POCO F6

O ambiente em que este pacote foi criado **não consegue gerar APK** (sem Android SDK nem Gradle).

1. Instale **Android Studio Narwhal ou superior** no PC e marque Android SDK 36.
2. Instale Java 17+ (o Android Studio já pode incluir JDK compatível).
3. Instale Gradle 8.14.1 ou gere o wrapper do projeto com Gradle instalado. O ZIP contém
   `gradle-wrapper.properties`, mas **não** contém `gradle-wrapper.jar` ou `gradlew` oficiais.
4. Abra a subpasta `android` no Android Studio; sincronize e corrija eventuais incompatibilidades
   reais do SDK que este ambiente não pôde detectar.
5. No terminal da pasta `android`, execute `gradle assembleDebug`.
6. **Somente quando a compilação passar**, instale o APK gerado com Android Studio ou `adb install`.
7. Ative Developer Mode pelos caminhos oficiais, registre o aplicativo no Meta AI e solicite
   permissão para a câmera.

O Android aceita apenas servidor `https://` e token de laboratório. Nunca copie
`OPENAI_API_KEY` para o aplicativo; instale a chave apenas no backend.

Também é possível usar o workflow opcional de GitHub Actions incluído na pasta `android`.
Ele não foi publicado nem executado aqui e pode exigir ajustes de acordo com o SDK/AGP.

Sinal de êxito real: um `app-debug.apk` gerado pelo Gradle com log `BUILD SUCCESSFUL`.
Até isso acontecer, esta entrega é **código-fonte Android**, não um APK.

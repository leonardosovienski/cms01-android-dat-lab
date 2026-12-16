package com.cms01.lab

import android.Manifest
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.net.Uri
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.ui.viewinterop.AndroidView
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.lifecycle.lifecycleScope
import com.meta.wearable.dat.core.Wearables
import com.meta.wearable.dat.core.types.Permission
import com.meta.wearable.dat.core.types.PermissionStatus
import com.meta.wearable.dat.core.types.RegistrationState
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.ByteArrayOutputStream

/** Foreground-only authorized laboratory client. No exam/live-test stealth facilities. */
class MainActivity : ComponentActivity() {
    private var labAuthorized by mutableStateOf(false)
    private var datInitialized by mutableStateOf(false)
    private var mockMode by mutableStateOf(false)
    private var mockPreviewVersion by mutableIntStateOf(0)
    private var registrationStatus by mutableStateOf("Ainda nao consultado")
    private var status by mutableStateOf("Inicie o laboratório e confira os requisitos.")
    private var eventLog by mutableStateOf("")
    private var backendUrl by mutableStateOf("https://")
    private var backendToken by mutableStateOf("")
    private var currentPhotoUri: Uri? = null
    private var chosenPhoto by mutableStateOf("Nenhuma foto de treino selecionada.")
    private var localResult by mutableStateOf("")
    private val sessionId = newSessionId()

    private lateinit var wearable: DatWearablePort
    private lateinit var mockHarness: DatMockHarness
    private lateinit var wearableEngine: ControlledEngine
    private lateinit var phoneEngine: ControlledEngine

    private val androidPermissionLauncher =
        registerForActivityResult(ActivityResultContracts.RequestMultiplePermissions()) { grants ->
            if (grants[Manifest.permission.BLUETOOTH_CONNECT] == true) initializeDat()
            else record("Android: permissão Bluetooth Connect não concedida")
        }

    private val datCameraPermissionLauncher =
        registerForActivityResult(Wearables.RequestPermissionContract()) { result ->
            result.onSuccess { granted ->
                record("Meta AI: câmera = $granted")
                if (granted != PermissionStatus.Granted) record("Acesso à câmera não autorizado")
            }.onFailure { error, _ -> record("Meta AI: ${error.description}") }
        }

    private val mockPhotoPicker =
        registerForActivityResult(ActivityResultContracts.GetContent()) { uri ->
            if (uri != null && mockMode) runCatching { mockHarness.setCapturedImage(uri) }
                .onFailure { record("MOCK foto: " + it.javaClass.simpleName) }
        }

    private val mockVideoPicker =
        registerForActivityResult(ActivityResultContracts.GetContent()) { uri ->
            if (uri != null && mockMode) runCatching {
                mockHarness.setCameraVideo(uri)
            }.onFailure { record("MOCK video: " + it.javaClass.simpleName) }
        }

    private val phoneCameraPermission =
        registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
            if (granted && mockMode) runCatching { mockHarness.enablePhoneCameraFeed() }
                .onFailure { record("MOCK camera: " + it.javaClass.simpleName) }
            else record("MOCK: camera do telefone nao autorizada")
        }

    private val imagePicker =
        registerForActivityResult(ActivityResultContracts.GetContent()) { uri ->
            currentPhotoUri = uri
            chosenPhoto = if (uri != null) "Imagem de treino selecionada" else "Nenhuma foto de treino selecionada."
        }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val analyzer = LabBackendClient { BackendConfig(backendUrl.trim(), backendToken.trim()) }
        mockHarness = DatMockHarness(this) { record(it) }
        wearable = DatWearablePort(
            activity = this,
            authorized = { labAuthorized },
            event = { record(it) },
            onCapture = { lifecycleScope.launch { runWearableCapture() } },
            onNext = { lifecycleScope.launch { runWearableNext() } },
        )
        wearableEngine = ControlledEngine(
            camera = wearable, analyzer = analyzer, display = wearable,
            authorized = { labAuthorized }, sessionId = "${sessionId}_meta", event = { record(it) },
        )
        val phoneCamera = object : LabCamera {
            override suspend fun capture(): LabImage = withContext(Dispatchers.IO) {
                val uri = currentPhotoUri ?: error("SELECT_TRAINING_IMAGE_FIRST")
                val bitmap = contentResolver.openInputStream(uri)?.use {
                    BitmapFactory.decodeStream(it)
                } ?: error("IMAGE_DECODE_FAILED")
                ByteArrayOutputStream().use { out ->
                    check(bitmap.compress(Bitmap.CompressFormat.JPEG, 83, out))
                    LabImage(out.toByteArray(), "image/jpeg", "phone")
                }
            }
        }
        val phoneDisplay = object : LabDisplay {
            override suspend fun showResult(result: LabAnalysis) {
                localResult = "CMS-01 LAB (${result.status})\n${result.answer}\n${result.explanation}\nOperação: ${result.operationId.take(16)}"
            }
            override suspend fun showReady() { localResult = "Pronto para novo exercício" }
            override suspend fun showError(message: String) { localResult = "Falha: $message" }
        }
        phoneEngine = ControlledEngine(
            camera = phoneCamera, analyzer = analyzer, display = phoneDisplay,
            authorized = { labAuthorized }, sessionId = "${sessionId}_phone", event = { record("PHONE: $it") },
        )
        setContent { LabScreen() }
    }

    private fun record(message: String) {
        status = message
        eventLog = (message + "\n" + eventLog).take(2200)
    }

    private fun requestAndroidPermissions() {
        androidPermissionLauncher.launch(arrayOf(Manifest.permission.BLUETOOTH_CONNECT))
    }

    private fun initializeDat() {
        if (datInitialized) {
            record("DAT: ja inicializado; registro = ${Wearables.registrationState.value}")
            return
        }
        Wearables.initialize(this)
            .onSuccess {
                datInitialized = true
                record("DAT inicializado (não equivale a hardware conectado)")
                lifecycleScope.launch {
                    Wearables.registrationState.collect { state ->
                        registrationStatus = state.toString()
                        record("DAT registro: $state")
                    }
                }
                lifecycleScope.launch {
                    Wearables.registrationErrorStream.collect { error ->
                        record("DAT erro no registro: ${error.description}")
                    }
                }
            }
            .onFailure { error, _ -> record("Erro DAT initialize: ${error.description}") }
    }

    private fun enableMock() {
        if (!datInitialized) {
            record("MOCK: inicialize o DAT primeiro")
            return
        }
        if (!labAuthorized) {
            record("MOCK: consentimento obrigatorio")
            return
        }
        if (mockMode) return
        wearable.stop()
        runCatching {
            if (mockHarness.enable()) {
                mockMode = true
                mockPreviewVersion++
                record("MODO SIMULADO: dispositivo ficticio; nenhum hardware pareado")
            }
        }.onFailure { record("MOCK: erro: " + it.javaClass.simpleName + ": " + it.message.orEmpty().take(110)) }
    }

    private fun disableMock() {
        if (!mockMode) return
        wearable.stop()
        runCatching { mockHarness.disable() }
            .onFailure { record("MOCK desligar: " + it.javaClass.simpleName) }
        mockMode = false
        mockPreviewVersion++
    }

    private fun startRegistration() {
        if (mockMode) {
            record("MOCK: registro simulado; nao enviar ao Meta AI real")
            return
        }
        if (!datInitialized) { record("Inicialize DAT primeiro"); return }
        wearable.register()
    }

    private fun requestCameraPermission() {
        if (mockMode) {
            record("MOCK: permissao apenas simulada; nao equivale a autorizacao real")
            return
        }
        if (!datInitialized) { record("Inicialize DAT primeiro"); return }
        datCameraPermissionLauncher.launch(Permission.CAMERA)
    }

    private suspend fun runWearableCapture() {
        val outcome = wearableEngine.captureOnce()
        record("Óculos: ${outcome.code} / ${outcome.operationId.take(12)}")
    }

    private suspend fun runWearableNext() {
        val outcome = wearableEngine.next()
        record("Óculos: ${outcome.code}")
    }

    private suspend fun runPhoneAnalysis() {
        if (phoneEngine.state != LabState.IDLE) phoneEngine.next()
        val outcome = phoneEngine.captureOnce()
        record("Telefone: ${outcome.code}")
    }

    override fun onDestroy() {
        wearable.stop()
        if (mockMode) mockHarness.disable()
        super.onDestroy()
    }

    @Composable
    private fun LabScreen() {
        MaterialTheme {
            Column(
                modifier = Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(20.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                Text("CMS-01 | LAB", style = MaterialTheme.typography.headlineMedium)
                Text("Protótipo para pesquisa, acessibilidade e simulados consentidos. Sem uso em provas oficiais.")
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Checkbox(
                        checked = labAuthorized,
                        onCheckedChange = { newValue ->
                            labAuthorized = newValue
                            if (!newValue) wearable.stop()
                        },
                    )
                    Text("Confirmo ambiente de teste autorizado, participantes cientes e indicadores da câmera preservados.", modifier = Modifier.weight(1f))
                }
                HorizontalDivider()
                Text("1. CMS-01 Core (servidor separado)", style = MaterialTheme.typography.titleMedium)
                OutlinedTextField(
                    value = backendUrl,
                    onValueChange = { backendUrl = it },
                    label = { Text("URL HTTPS do Core") },
                    modifier = Modifier.fillMaxWidth(), singleLine = true,
                )
                OutlinedTextField(
                    value = backendToken,
                    onValueChange = { backendToken = it },
                    label = { Text("Token de laboratório (não é chave OpenAI)") },
                    modifier = Modifier.fillMaxWidth(),
                    visualTransformation = PasswordVisualTransformation(),
                    singleLine = true,
                )
                Text("As chaves de IA ficam somente no servidor, nunca no APK.")
                HorizontalDivider()
                Text("2. Teste com foto existente (sem óculos)", style = MaterialTheme.typography.titleMedium)
                Button(onClick = { imagePicker.launch("image/*") }, enabled = labAuthorized) {
                    Text("Selecionar foto de questão histórica")
                }
                Text(chosenPhoto)
                Button(
                    onClick = { lifecycleScope.launch { runPhoneAnalysis() } },
                    enabled = labAuthorized && currentPhotoUri != null,
                ) { Text("Analisar no CMS-01 Core") }
                if (localResult.isNotBlank()) Text(localResult)
                HorizontalDivider()
                Text("3. Meta DAT (simulacao ou Meta AI real)", style = MaterialTheme.typography.titleMedium)
                Button(onClick = ::requestAndroidPermissions) { Text("Conceder Bluetooth / iniciar DAT") }
                Text("DAT inicializado: ${if (datInitialized) "sim" else "não"}")
                Text("Registro SDK: $registrationStatus")
                Text(if (mockMode) "SIMULADOR ATIVO: NAO SAO OCULOS REAIS" else "Modo real: aguarda registro/hardware")
                HorizontalDivider()
                Text("3A. Simulador oficial MockDeviceKit", style = MaterialTheme.typography.titleMedium)
                Text("Pareia Meta Ray-Ban Display ficticio. Use foto autorizada, video HEVC e visualizacao do HUD neste telefone.")
                Button(onClick = ::enableMock, enabled = datInitialized && labAuthorized && !mockMode) {
                    Text("Ligar oculos simulados")
                }
                if (mockMode) {
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Button(onClick = { mockPhotoPicker.launch("image/*") }) { Text("Foto mock") }
                        Button(onClick = { mockVideoPicker.launch("video/*") }) { Text("Video HEVC") }
                    }
                    Button(onClick = {
                        phoneCameraPermission.launch(Manifest.permission.CAMERA)
                    }) { Text("Camera do celular como feed") }
                    Button(onClick = {
                        wearable.stop()
                        mockHarness.disconnect()
                    }) { Text("Simular desconexao") }
                    Button(onClick = {
                        mockHarness.reconnect()
                    }) { Text("Simular reconexao") }
                    Text("Preview local: pressione Conectar visor e aguarde STARTED.")
                    key(mockPreviewVersion) {
                        AndroidView(
                            factory = { context ->
                                mockHarness.previewView(context)
                                    ?: android.widget.TextView(context).apply {
                                        text = "Preview ainda indisponivel. Conecte o visor simulado."
                                    }
                            },
                            modifier = Modifier.fillMaxWidth().height(300.dp),
                        )
                    }
                    OutlinedButton(onClick = ::disableMock) { Text("Encerrar simulador") }
                }
                HorizontalDivider()
                Button(onClick = ::startRegistration, enabled = datInitialized && labAuthorized && !mockMode && registrationStatus != RegistrationState.REGISTERED.toString()) {
                    Text("Registrar app no Meta AI")
                }
                Button(onClick = ::requestCameraPermission, enabled = datInitialized && labAuthorized && !mockMode) {
                    Text("Solicitar câmera no Meta AI")
                }
                Button(onClick = wearable::startSession, enabled = datInitialized && labAuthorized) {
                    Text("Conectar visor do Meta Display")
                }
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(onClick = { lifecycleScope.launch { runWearableCapture() } }, enabled = datInitialized && labAuthorized) {
                        Text("Capturar exercício")
                    }
                    Button(onClick = { lifecycleScope.launch { runWearableNext() } }, enabled = datInitialized && labAuthorized) {
                        Text("Próximo")
                    }
                }
                OutlinedButton(onClick = wearable::stop, enabled = datInitialized) { Text("Encerrar sessão") }
                HorizontalDivider()
                Text("Status: $status")
                Text("Eventos (sem imagens ou tokens):", style = MaterialTheme.typography.titleSmall)
                Text(eventLog)
            }
        }
    }
}

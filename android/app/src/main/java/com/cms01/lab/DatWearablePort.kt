package com.cms01.lab

import android.graphics.Bitmap
import android.graphics.ImageDecoder
import android.util.Log
import androidx.activity.ComponentActivity
import androidx.lifecycle.lifecycleScope
import com.meta.wearable.dat.core.Wearables
import com.meta.wearable.dat.core.selectors.AutoDeviceSelector
import com.meta.wearable.dat.core.session.DeviceSession
import com.meta.wearable.dat.core.session.DeviceSessionState
import com.meta.wearable.dat.core.types.Permission
import com.meta.wearable.dat.core.types.PermissionStatus
import com.meta.wearable.dat.core.types.RegistrationState
import com.meta.wearable.dat.camera.Camera
import com.meta.wearable.dat.camera.addCamera
import com.meta.wearable.dat.camera.removeCamera
import com.meta.wearable.dat.camera.types.PhotoData
import com.meta.wearable.dat.camera.types.StreamConfiguration
import com.meta.wearable.dat.camera.types.StreamState
import com.meta.wearable.dat.camera.types.VideoQuality
import com.meta.wearable.dat.display.Display
import com.meta.wearable.dat.display.addDisplay
import com.meta.wearable.dat.display.removeDisplay
import com.meta.wearable.dat.display.types.DisplayState
import com.meta.wearable.dat.display.views.TextStyle
import kotlinx.coroutines.Job
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.coroutines.flow.collect
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch
import kotlinx.coroutines.withTimeout
import java.io.ByteArrayOutputStream

/** Meta DAT 1.1.1 adapter, modeled after official CameraAccess and DisplayAccess samples.
 *
 * Intentionally exposes a visible LAB screen. Display button callbacks invoke the
 * foreground app, never hidden background capture. Real hardware NOT yet verified.
 */
class DatWearablePort(
    private val activity: ComponentActivity,
    private val authorized: () -> Boolean,
    private val event: (String) -> Unit,
    private val onCapture: () -> Unit,
    private val onNext: () -> Unit,
) : LabCamera, LabDisplay {
    private var session: DeviceSession? = null
    private var display: Display? = null
    private var sessionStateJob: Job? = null
    private var sessionErrorJob: Job? = null
    private var showReadyJob: Job? = null
    private var displayAttachInProgress = false

    fun register() {
        Wearables.startRegistration(activity)
        event("DAT: solicitação de registro enviada ao Meta AI")
    }

    fun startSession() {
        if (!authorized()) {
            event("LAB: marque autorização de ambiente de testes antes da sessão")
            return
        }
        if (session != null) { event("DAT: sessão já existe"); return }
        if (Wearables.registrationState.value != RegistrationState.REGISTERED) {
            event("DAT: primeiro complete o registro no Meta AI")
            return
        }
        // A Display is required; never silently choose a displayless Ray-Ban Meta.
        Wearables.createSession(AutoDeviceSelector(filter = { device -> device.isDisplayCapable() }))
            .fold(
                onSuccess = { created ->
                    session = created
                    sessionErrorJob = activity.lifecycleScope.launch {
                        created.errors.collect { error ->
                            event("DAT session error: ${error.description}")
                        }
                    }
                    sessionStateJob = activity.lifecycleScope.launch {
                        created.state.collect { state ->
                            event("DAT session: $state")
                            when (state) {
                                DeviceSessionState.STARTED -> {
                                    if (display == null && !displayAttachInProgress) {
                                        try { showReady() } catch (e: Exception) {
                                            event("Display: ${e.message}")
                                        }
                                    }
                                }
                                DeviceSessionState.STOPPED -> {
                                    display = null
                                    displayAttachInProgress = false
                                    event("DAT: sessão encerrada; reconexão manual necessária")
                                }
                                else -> Unit
                            }
                        }
                    }
                    // Fire-and-forget. Observer is subscribed first.
                    created.start()
                },
                onFailure = { error, _ -> event("DAT createSession: ${error.description}") },
            )
    }

    /** Sequential display -> camera -> display, avoiding unsupported concurrency assumptions. */
    override suspend fun capture(): LabImage {
        val active = session ?: error("DAT_SESSION_MISSING")
        check(active.state.value == DeviceSessionState.STARTED) { "DAT_SESSION_NOT_STARTED" }
        var permissionGranted = false
        Wearables.checkPermissionStatus(Permission.CAMERA).fold(
            onSuccess = { status -> permissionGranted = status == PermissionStatus.Granted },
            onFailure = { error, _ -> throw IllegalStateException("DAT_PERMISSION: ${error.description}") },
        )
        check(permissionGranted) { "DAT_CAMERA_PERMISSION_REQUIRED" }

        if (display != null) {
            active.removeDisplay().fold(
                onSuccess = { display = null },
                onFailure = { error, _ -> throw IllegalStateException("DAT_REMOVE_DISPLAY: ${error.description}") },
            )
        }
        var attachedCamera: Camera? = null
        try {
            active.addCamera(StreamConfiguration(videoQuality = VideoQuality.MEDIUM, frameRate = 7))
                .fold(
                    onSuccess = { attachedCamera = it },
                    onFailure = { error, _ -> throw IllegalStateException("DAT_ADD_CAMERA: ${error.description}") },
                )
            val cam = requireNotNull(attachedCamera)
            cam.stream.start().fold(
                onSuccess = { event("DAT: transmissão iniciando") },
                onFailure = { error, _ -> throw IllegalStateException("DAT_STREAM_START: ${error.description}") },
            )
            withTimeout(25_000) { cam.stream.state.first { it == StreamState.STREAMING } }
            var photo: PhotoData? = null
            withTimeout(20_000) {
                cam.stream.capturePhoto().fold(
                    onSuccess = { photo = it },
                    onFailure = { error, _ -> throw IllegalStateException("DAT_CAPTURE: ${error.description}") },
                )
            }
            val jpeg = withContext(Dispatchers.Default) { photoToJpeg(requireNotNull(photo)) }
            require(jpeg.size in 32..(8 * 1024 * 1024)) { "DAT_PHOTO_INVALID" }
            return LabImage(jpeg, "image/jpeg", "meta")
        } finally {
            // No stealth recording, no persistent video stream or stored image.
            try { attachedCamera?.stop() } catch (ignored: Exception) { Log.w("CMS01Lab", "Camera stop", ignored) }
            if (attachedCamera != null) {
                active.removeCamera().onFailure { error, _ -> event("DAT removeCamera: ${error.description}") }
            }
            event("DAT: câmera liberada")
        }
    }

    private fun photoToJpeg(data: PhotoData): ByteArray {
        val bitmap: Bitmap = when (data) {
            is PhotoData.Bitmap -> data.bitmap
            is PhotoData.HEIC -> {
                val copy = data.data.asReadOnlyBuffer()
                copy.rewind()
                ImageDecoder.decodeBitmap(ImageDecoder.createSource(copy)) { decoder, _, _ ->
                    decoder.allocator = ImageDecoder.ALLOCATOR_SOFTWARE
                }
            }
        }
        return ByteArrayOutputStream().use { sink ->
            check(bitmap.compress(Bitmap.CompressFormat.JPEG, 87, sink)) { "JPEG_ENCODE_FAILED" }
            sink.toByteArray()
        }
    }

    private suspend fun ensureDisplay(): Display {
        val active = session ?: error("DAT_SESSION_MISSING")
        check(active.state.value == DeviceSessionState.STARTED) { "DAT_SESSION_NOT_STARTED" }
        display?.let { current ->
            withTimeout(20_000) { current.state.first { it == DisplayState.STARTED } }
            return current
        }
        check(!displayAttachInProgress) { "DISPLAY_ATTACH_IN_PROGRESS" }
        displayAttachInProgress = true
        try {
            active.addDisplay().fold(
                onSuccess = { display = it },
                onFailure = { error, _ -> throw IllegalStateException("DAT_ADD_DISPLAY: ${error.description}") },
            )
            val result = requireNotNull(display)
            withTimeout(20_000) { result.state.first { it == DisplayState.STARTED } }
            return result
        } finally { displayAttachInProgress = false }
    }

    override suspend fun showReady() {
        val d = ensureDisplay()
        d.sendContent {
            flexBox(gap = 12, padding = 24) {
                text("CMS-01 LAB", style = TextStyle.HEADING)
                text("Somente estudo e simulado autorizado", style = TextStyle.BODY)
                text("Câmera com indicador obrigatório preservado.", style = TextStyle.BODY)
                if (authorized()) {
                    button("Capturar exercício", onClick = { onCapture() })
                } else {
                    text("Autorize os testes no celular.", style = TextStyle.BODY)
                }
            }
        }.onFailure { error, _ -> throw IllegalStateException("DISPLAY_SEND: ${error.description}") }
        event("DAT: visor preparado")
    }

    override suspend fun showResult(result: LabAnalysis) {
        val d = ensureDisplay()
        val headline = when (result.status) {
            "ANSWER" -> "Estudo: resultado com explicação"
            "RECAPTURE" -> "Fotografia insuficiente"
            else -> "IA se absteve de responder"
        }
        val detail = (if (result.status == "ANSWER") {
            "${result.answer}\n${result.explanation}"
        } else { result.explanation }).take(850)
        d.sendContent {
            flexBox(gap = 12, padding = 24) {
                text("CMS-01 • LAB", style = TextStyle.HEADING)
                text(headline, style = TextStyle.BODY)
                text(detail.ifBlank { "Sem resposta validada." }, style = TextStyle.BODY)
                text("Operação ${result.operationId.take(12)}", style = TextStyle.META)
                button("Próximo exercício", onClick = { onNext() })
            }
        }.onFailure { error, _ -> throw IllegalStateException("DISPLAY_SEND: ${error.description}") }
        event("DAT: conteúdo entregue ao visor: ${result.operationId.take(12)}")
    }

    override suspend fun showError(message: String) {
        val d = ensureDisplay()
        d.sendContent {
            flexBox(gap = 12, padding = 24) {
                text("CMS-01 LAB • falha", style = TextStyle.HEADING)
                text(message.take(180), style = TextStyle.BODY)
                button("Reiniciar exercício", onClick = { onNext() })
            }
        }.onFailure { error, _ -> event("DAT error display: ${error.description}") }
    }

    fun stop() {
        showReadyJob?.cancel(); showReadyJob = null
        sessionStateJob?.cancel(); sessionStateJob = null
        sessionErrorJob?.cancel(); sessionErrorJob = null
        try { session?.stop() } catch (e: Exception) { event("DAT stop: ${e.message}") }
        session = null
        display = null
        displayAttachInProgress = false
        event("DAT: sessão liberada")
    }
}

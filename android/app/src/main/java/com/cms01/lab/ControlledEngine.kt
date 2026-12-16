package com.cms01.lab

import java.util.concurrent.atomic.AtomicBoolean

/** A strict, hardware-independent, explicitly authorized practice-lab state machine. */
data class LabImage(val bytes: ByteArray, val mime: String, val origin: String)
data class LabAnalysis(
    val operationId: String,
    val status: String,
    val answer: String,
    val explanation: String,
    val elapsedMs: Long,
    val imageSha256: String,
)
enum class LabState { IDLE, CAPTURING, PROCESSING, DISPLAYING, ERROR }
data class LabOutcome(val code: String, val state: LabState, val operationId: String = "")
interface LabCamera { suspend fun capture(): LabImage }
interface LabAnalyzer { suspend fun analyze(sessionId: String, image: LabImage): LabAnalysis }
interface LabDisplay {
    suspend fun showResult(result: LabAnalysis)
    suspend fun showReady()
    suspend fun showError(message: String)
}

class ControlledEngine(
    private val camera: LabCamera,
    private val analyzer: LabAnalyzer,
    private val display: LabDisplay,
    private val authorized: () -> Boolean,
    private val sessionId: String,
    private val event: (String) -> Unit = {},
) {
    private val busy = AtomicBoolean(false)
    @Volatile var state = LabState.IDLE
        private set
    @Volatile var lastOperationId: String = ""
        private set

    suspend fun captureOnce(): LabOutcome {
        if (!authorized()) return LabOutcome("LAB_AUTHORIZATION_REQUIRED", state)
        if (!busy.compareAndSet(false, true)) return LabOutcome("BUSY", state)
        try {
            if (state != LabState.IDLE) return LabOutcome("RESET_REQUIRED", state)
            state = LabState.CAPTURING
            event("CAPTURING")
            val photo = camera.capture()
            require(photo.mime in setOf("image/jpeg", "image/png", "image/webp")) { "MIME_INVALID" }
            require(photo.bytes.size in 32..(8 * 1024 * 1024)) { "IMAGE_SIZE_INVALID" }
            state = LabState.PROCESSING
            event("PROCESSING")
            val answer = analyzer.analyze(sessionId, photo)
            require(answer.operationId.isNotBlank()) { "OPERATION_ID_MISSING" }
            require(answer.status in setOf("ANSWER", "RECAPTURE", "ABSTAIN")) { "STATUS_INVALID" }
            if (answer.status == "ANSWER") require(answer.answer.isNotBlank()) { "ANSWER_INVALID" }
            state = LabState.DISPLAYING
            display.showResult(answer)
            lastOperationId = answer.operationId
            event("DISPLAYED ${answer.operationId}")
            return LabOutcome("DISPLAYED", LabState.DISPLAYING, answer.operationId)
        } catch (failure: Exception) {
            state = LabState.ERROR
            event("ERROR ${failure.javaClass.simpleName}: ${failure.message.orEmpty().take(100)}")
            try { display.showError("Falha no laboratório. Verifique o aplicativo.") } catch (_: Exception) { }
            return LabOutcome("ERROR", LabState.ERROR)
        } finally {
            busy.set(false)
        }
    }

    suspend fun next(): LabOutcome {
        if (!authorized()) return LabOutcome("LAB_AUTHORIZATION_REQUIRED", state)
        if (!busy.compareAndSet(false, true)) return LabOutcome("BUSY", state)
        return try {
            state = LabState.IDLE
            lastOperationId = ""
            display.showReady()
            event("READY")
            LabOutcome("READY", state)
        } catch (_: Exception) {
            state = LabState.ERROR
            LabOutcome("DISPLAY_ERROR", state)
        } finally { busy.set(false) }
    }
}

package com.cms01.lab

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.util.UUID

/** Analyzes practice materials through the existing CMS-01 Core, never with keys inside the APK. */
class LabBackendClient(private val config: () -> BackendConfig) : LabAnalyzer {
    override suspend fun analyze(sessionId: String, image: LabImage): LabAnalysis = withContext(Dispatchers.IO) {
        val cfg = config()
        require(cfg.baseUrl.startsWith("https://")) { "HTTPS_REQUIRED" }
        require(cfg.token.length >= 20) { "LAB_TOKEN_REQUIRED" }
        val url = URL(cfg.baseUrl.trimEnd('/') + "/api/analyze")
        require(url.protocol == "https")
        val connection = (url.openConnection() as HttpURLConnection).apply {
            requestMethod = "POST"
            doOutput = true
            connectTimeout = 10_000
            readTimeout = 40_000
            setRequestProperty("X-CMS-Lab-Token", cfg.token)
            setRequestProperty("X-CMS-Lab-Consent", "yes")
            setRequestProperty("X-CMS-Session", sessionId)
            setRequestProperty("X-CMS-Source", image.origin)
            setRequestProperty("Content-Type", image.mime)
            setRequestProperty("Cache-Control", "no-store")
            setFixedLengthStreamingMode(image.bytes.size)
        }
        try {
            connection.outputStream.use { it.write(image.bytes) }
            val code = connection.responseCode
            val raw = (if (code in 200..299) connection.inputStream else connection.errorStream)
                ?.bufferedReader()?.use { it.readText().take(24_000) }.orEmpty()
            if (code !in 200..299) throw IllegalStateException("CORE_HTTP_$code")
            val json = JSONObject(raw)
            require(json.optBoolean("lab_mode", false)) { "NOT_A_LAB_RESPONSE" }
            LabAnalysis(
                operationId = json.getString("operation_id"),
                status = json.getString("status"),
                answer = json.optString("answer", ""),
                explanation = json.optString("explanation", ""),
                elapsedMs = json.optLong("elapsed_ms", 0),
                imageSha256 = json.optString("image_sha256", ""),
            )
        } finally { connection.disconnect() }
    }
}

data class BackendConfig(val baseUrl: String, val token: String)

fun newSessionId(): String = "cms01_" + UUID.randomUUID().toString().replace("-", "")

package com.cms01.lab

import kotlin.coroutines.*

/** Pure JVM test, no Android, no SDK, no hardware, no model API. */
fun <T> sync(block: suspend () -> T): T {
    var completion: Result<T>? = null
    block.startCoroutine(object : Continuation<T> {
        override val context: CoroutineContext = EmptyCoroutineContext
        override fun resumeWith(result: Result<T>) { completion = result }
    })
    return checkNotNull(completion) { "Unexpected suspension in sync fake" }.getOrThrow()
}
fun main() {
    var count = 0
    var shown = 0
    var permission = true
    val camera = object : LabCamera {
        override suspend fun capture(): LabImage = LabImage(
            byteArrayOf(0xFF.toByte(), 0xD8.toByte()) + ByteArray(90) { it.toByte() },
            "image/jpeg", "simulator",
        )
    }
    val analyzer = object : LabAnalyzer {
        override suspend fun analyze(sessionId: String, image: LabImage): LabAnalysis {
            check(sessionId == "LAB_SESSION")
            count++
            return LabAnalysis("MOCK-$count", "ABSTAIN", "", "IA não executada", 1, "mock-hash")
        }
    }
    val display = object : LabDisplay {
        override suspend fun showResult(result: LabAnalysis) { shown++; check(result.status == "ABSTAIN") }
        override suspend fun showReady() {}
        override suspend fun showError(message: String) {}
    }
    val engine = ControlledEngine(camera, analyzer, display, { permission }, "LAB_SESSION")
    repeat(20) {
        check(sync { engine.captureOnce() }.code == "DISPLAYED")
        check(sync { engine.captureOnce() }.code == "RESET_REQUIRED")
        check(sync { engine.next() }.code == "READY")
    }
    check(count == 20 && shown == 20)
    permission = false
    check(sync { engine.captureOnce() }.code == "LAB_AUTHORIZATION_REQUIRED")
    check(count == 20)
    permission = true
    val badCamera = object : LabCamera { override suspend fun capture(): LabImage = LabImage(ByteArray(2), "image/jpeg", "simulator") }
    val negative = ControlledEngine(badCamera, analyzer, display, { true }, "LAB_SESSION")
    check(sync { negative.captureOnce() }.code == "ERROR")
    println("PASS: 20/20 complete mock cycles + no-authorization gate + invalid-image gate")
}

package com.cms01.lab

import android.content.Context
import android.net.Uri
import android.view.View
import com.meta.wearable.dat.mockdevice.MockDeviceKit
import com.meta.wearable.dat.mockdevice.api.GlassesModel
import com.meta.wearable.dat.mockdevice.api.MockGlasses
import com.meta.wearable.dat.mockdevice.api.camera.CameraFacing

/** Foreground, DEBUG-only simulated Meta Ray-Ban Display; never represents physical hardware. */
class DatMockHarness(
    context: Context,
    private val event: (String) -> Unit,
) {
    private val kit = MockDeviceKit.getInstance(context.applicationContext)
    private var glasses: MockGlasses? = null

    val isActive: Boolean get() = glasses != null

    fun enable(): Boolean {
        if (!BuildConfig.DEBUG) {
            event("MOCK: indisponivel em versoes de producao")
            return false
        }
        if (glasses != null) return true
        kit.enable(com.meta.wearable.dat.mockdevice.api.MockDeviceKitConfig(initiallyRegistered = true, initialPermissionsGranted = true))
        var success = false
        kit.pairGlasses(GlassesModel.META_RAYBAN_DISPLAY).fold(
            onSuccess = { device ->
                device.powerOn()
                device.unfold()
                device.don()
                glasses = device
                success = true
                event("MOCK: Meta Display simulado pareado; NAO e hardware real")
            },
            onFailure = { error, _ ->
                event("MOCK: pareamento falhou: " + error.description)
                kit.disable()
            },
        )
        return success
    }

    fun setCapturedImage(uri: Uri) {
        val device = glasses ?: error("MOCK_NOT_ACTIVE")
        device.services.camera.setCapturedImage(uri)
        event("MOCK: imagem de treino definida (sem guardar imagem no log)")
    }

    fun setCameraVideo(uri: Uri) {
        val device = glasses ?: error("MOCK_NOT_ACTIVE")
        device.services.camera.setCameraFeed(uri)
        event("MOCK: video HEVC de treino definido")
    }

    fun enablePhoneCameraFeed() {
        val device = glasses ?: error("MOCK_NOT_ACTIVE")
        device.services.camera.setCameraFeed(CameraFacing.BACK)
        event("MOCK: camera do telefone como fonte simulada; indicador Android preservado")
    }

    fun previewView(context: Context): View? = glasses?.services?.display?.createPreviewView(context)

    fun disconnect() {
        glasses?.powerOff()
        event("MOCK: desligamento simulado; nao afeta equipamento fisico")
    }

    fun reconnect() {
        glasses?.let {
            it.powerOn()
            it.unfold()
            it.don()
            event("MOCK: reconexao simulada; aguarde sessao e visor STARTED")
        }
    }

    fun disable() {
        glasses?.doff()
        glasses?.powerOff()
        glasses = null
        kit.disable()
        event("MOCK: encerrado; reinicie o app antes de testar hardware real")
    }
}

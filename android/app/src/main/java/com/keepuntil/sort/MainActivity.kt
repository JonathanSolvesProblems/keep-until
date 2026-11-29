package com.keepuntil.sort

import android.Manifest
import android.content.pm.PackageManager
import android.graphics.Bitmap
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.activity.viewModels
import androidx.camera.core.CameraSelector
import androidx.camera.core.ImageCapture
import androidx.camera.core.ImageCaptureException
import androidx.camera.core.ImageProxy
import androidx.camera.core.Preview
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.camera.view.PreviewView
import androidx.compose.runtime.getValue
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.content.ContextCompat
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.keepuntil.sort.ui.SortScreen
import com.keepuntil.sort.ui.SortViewModel

class MainActivity : ComponentActivity() {
    private val vm: SortViewModel by viewModels()

    // The preview and the still are separate use cases, bound to this activity once the shift
    // starts. The preview sits in a scrolling list: after an answer it scrolls out of view and its
    // PreviewView is torn down. With a CameraController on that view, the teardown unbound the
    // capture too, and the next Read item failed with "No camera picture" (code review,
    // 2026-11-28). Now only the preview's surface comes and goes; the capture stays bound.
    private val preview = Preview.Builder().build()
    private val still = ImageCapture.Builder().setCaptureMode(ImageCapture.CAPTURE_MODE_MINIMIZE_LATENCY).build()

    private val askCamera = registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        if (granted) startShift() else vm.cameraFailed()
    }

    private fun startShift() {
        bindCamera()
        vm.startShift()
    }

    private fun bindCamera() {
        val future = ProcessCameraProvider.getInstance(this)
        future.addListener({
            try {
                val provider = future.get()
                provider.unbindAll()
                provider.bindToLifecycle(this, CameraSelector.DEFAULT_BACK_CAMERA, preview, still)
            } catch (e: Exception) {
                android.util.Log.w("KeepUntil", "camera bind failed", e)
                vm.cameraFailed()
            }
        }, ContextCompat.getMainExecutor(this))
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        // The view model outlives a recreated activity (dark mode switching on a schedule, a font or
        // language change, split screen), so the shift is still started but this new activity has
        // nothing bound: bind it again, or the preview stays black and Read item finds no picture
        // (found by a code review, 2026-11-28).
        if (vm.state.value.started && ContextCompat.checkSelfPermission(this, Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED) bindCamera()
        setContent {
            val state by vm.state.collectAsStateWithLifecycle()
            SortScreen(
                state = state,
                camera = { modifier ->
                    AndroidView(
                        factory = { ctx -> PreviewView(ctx).apply { scaleType = PreviewView.ScaleType.FILL_CENTER } },
                        update = { view -> preview.surfaceProvider = view.surfaceProvider },
                        onRelease = { preview.surfaceProvider = null },
                        modifier = modifier,
                    )
                },
                onStart = {
                    if (ContextCompat.checkSelfPermission(this, Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED) startShift()
                    else askCamera.launch(Manifest.permission.CAMERA)
                },
                onRead = ::capture,
                onSample = vm::readSample,
            )
        }
    }

    /** One still from the camera, upright, at the sizes the loop wants. */
    private fun capture() {
        still.takePicture(
            ContextCompat.getMainExecutor(this),
            object : ImageCapture.OnImageCapturedCallback() {
                override fun onCaptureSuccess(image: ImageProxy) {
                    val upright = image.toBitmap().rotated(image.imageInfo.rotationDegrees)
                    image.close()
                    vm.readItem(upright.scaledTo(1024), upright.scaledTo(512))
                }

                override fun onError(exception: ImageCaptureException) = vm.cameraFailed()
            },
        )
    }
}

private fun Bitmap.rotated(degrees: Int): Bitmap {
    if (degrees == 0) return this
    val m = android.graphics.Matrix().apply { postRotate(degrees.toFloat()) }
    return Bitmap.createBitmap(this, 0, 0, width, height, m, true)
}

/** The longest side at most [maxSide] px: a sharp enough stamp, and small enough for the on-device model. */
fun Bitmap.scaledTo(maxSide: Int): Bitmap {
    val scale = minOf(1f, maxSide.toFloat() / maxOf(width, height))
    if (scale >= 1f) return this
    return Bitmap.createScaledBitmap(this, (width * scale).toInt(), (height * scale).toInt(), true)
}

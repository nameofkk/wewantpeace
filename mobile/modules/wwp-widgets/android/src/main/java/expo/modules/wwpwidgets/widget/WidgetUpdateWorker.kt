package expo.modules.wwpwidgets.widget

import android.content.Context
import androidx.work.Constraints
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.ExistingWorkPolicy
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequest
import androidx.work.PeriodicWorkRequest
import androidx.work.WorkManager
import androidx.work.Worker
import androidx.work.WorkerParameters
import java.util.concurrent.TimeUnit

/**
 * 30분마다 서버에서 새 소식을 받아 모든 위젯을 다시 그린다.
 * 지구본의 낮밤 경계도 이때 지금 시각으로 다시 계산된다.
 * (안드로이드는 15분보다 짧은 주기 작업을 허락하지 않고, 배터리를 위해 30분으로 둔다)
 */
class WidgetUpdateWorker(ctx: Context, params: WorkerParameters) : Worker(ctx, params) {
    override fun doWork(): Result {
        WidgetStore.refresh(applicationContext)
        WidgetRender.updateAll(applicationContext)
        return Result.success()
    }

    companion object {
        private const val PERIODIC = "wwp_widgets_periodic"
        private const val NOW = "wwp_widgets_now"
        const val PERIOD_MIN = 30L

        private val net = Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build()

        fun schedule(ctx: Context) {
            val req = PeriodicWorkRequest.Builder(WidgetUpdateWorker::class.java, PERIOD_MIN, TimeUnit.MINUTES)
                .setConstraints(net).build()
            WorkManager.getInstance(ctx).enqueueUniquePeriodicWork(PERIODIC, ExistingPeriodicWorkPolicy.KEEP, req)
        }

        fun refreshNow(ctx: Context) {
            val req = OneTimeWorkRequest.Builder(WidgetUpdateWorker::class.java).setConstraints(net).build()
            WorkManager.getInstance(ctx).enqueueUniqueWork(NOW, ExistingWorkPolicy.REPLACE, req)
        }

        fun cancel(ctx: Context) {
            WorkManager.getInstance(ctx).cancelUniqueWork(PERIODIC)
        }
    }
}

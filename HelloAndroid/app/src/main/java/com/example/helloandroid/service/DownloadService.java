package com.example.helloandroid.service;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.Service;
import android.content.Intent;
import android.os.Build;
import android.os.IBinder;
import android.util.Log;

import androidx.annotation.Nullable;
import androidx.core.app.NotificationCompat;

import com.example.helloandroid.R;

import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;

/**
 * 任务 8：后台文件下载的前台服务。
 * <p>
 * 为什么要用前台服务：Android 8.0 起后台服务会被系统限制，长耗时任务必须
 * startForeground 挂一个可见通知，系统才不会把它杀掉；Android 14（API 34）
 * 还要求在清单里声明 foregroundServiceType 并申请对应权限。
 * <p>
 * 这里下载的是本机 Spring 后端的 /api/users，保存到应用私有目录 files/users.json，
 * 边读边写边更新进度，避免把整个响应读进内存。
 */
public class DownloadService extends Service {

    private static final String TAG = "DownloadService";
    private static final String CHANNEL_ID = "download_channel";
    private static final int NOTIFY_ID = 1001;
    /** 完成后的独立通知：前台通知随 stopSelf 一起被撤掉，留不住，所以另投一条。 */
    private static final int NOTIFY_DONE_ID = 1002;
    /** 前端后端地址：模拟器访问宿主机固定用 10.0.2.2。 */
    private static final String TARGET_URL = "http://10.0.2.2:8080/api/users";

    private volatile boolean cancelled = false;
    private Thread worker;

    @Override
    public void onCreate() {
        super.onCreate();
        createChannel();
    }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        // 必须在 5 秒内进入前台，否则 ANR
        startForeground(NOTIFY_ID, buildNotification("准备下载…", 0, true));
        cancelled = false;
        worker = new Thread(this::doDownload, "download-worker");
        worker.start();
        return START_NOT_STICKY;
    }

    private void doDownload() {
        HttpURLConnection conn = null;
        InputStream is = null;
        FileOutputStream fos = null;
        try {
            conn = (HttpURLConnection) new URL(TARGET_URL).openConnection();
            conn.setConnectTimeout(8000);
            conn.setReadTimeout(15000);
            conn.connect();

            int total = conn.getContentLength();
            is = conn.getInputStream();
            File outFile = new File(getFilesDir(), "users.json");
            fos = new FileOutputStream(outFile);

            byte[] buf = new byte[1024];
            int read;
            int sum = 0;
            while ((read = is.read(buf)) != -1) {
                if (cancelled) {
                    break;
                }
                fos.write(buf, 0, read);
                sum += read;
                // 服务端没给 Content-Length 时按已下载字节数估算，避免进度条一直不动
                int pct = total > 0 ? (int) (sum * 100L / total)
                        : Math.min(95, sum / 8);
                updateNotification("正在下载… " + pct + "%（" + sum + " 字节）", pct, false);
            }
            fos.flush();
            Log.i(TAG, "下载结束，已写入 " + sum + " 字节 -> " + outFile.getAbsolutePath());

            if (cancelled) {
                updateNotification("下载已取消（已保存 " + sum + " 字节）", 0, false);
            } else {
                updateNotification("下载完成：" + outFile.getName() + "（" + sum + " 字节）", 100, false);
                postDoneNotification("下载完成：" + outFile.getName() + "（" + sum + " 字节）");
            }
        } catch (Exception e) {
            Log.e(TAG, "下载失败", e);
            updateNotification("下载失败：" + e.getClass().getSimpleName(), 0, false);
        } finally {
            closeQuietly(fos);
            closeQuietly(is);
            if (conn != null) {
                conn.disconnect();
            }
            // 任务结束撤掉前台态，但保留完成/失败通知供用户查看
            stopForeground(false);
            stopSelf();
        }
    }

    private void closeQuietly(java.io.Closeable c) {
        if (c != null) {
            try {
                c.close();
            } catch (Exception ignored) {
            }
        }
    }

    private void createChannel() {
        // 通知渠道从 8.0 起是必填项，重复创建不会报错
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            NotificationChannel channel = new NotificationChannel(
                    CHANNEL_ID, "文件下载", NotificationManager.IMPORTANCE_LOW);
            channel.setDescription("后台下载任务的进度通知");
            NotificationManager nm = getSystemService(NotificationManager.class);
            if (nm != null) {
                nm.createNotificationChannel(channel);
            }
        }
    }

    private Notification buildNotification(String text, int progress, boolean indeterminate) {
        return new NotificationCompat.Builder(this, CHANNEL_ID)
                .setContentTitle("后台下载")
                .setContentText(text)
                .setSmallIcon(android.R.drawable.stat_sys_download)
                .setProgress(100, progress, indeterminate)
                .setOngoing(true)
                .setOnlyAlertOnce(true)   // 进度更新不反复响铃
                .build();
    }

/** 投递一条不随服务销毁而消失的通知，便于在通知栏查看最终结果。 */
    private void postDoneNotification(String text) {
        NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
        if (nm != null) {
            Notification n = new NotificationCompat.Builder(this, CHANNEL_ID)
                    .setContentTitle("后台下载完成")
                    .setContentText(text)
                    .setSmallIcon(android.R.drawable.stat_sys_download_done)
                    .setAutoCancel(true)
                    .build();
            nm.notify(NOTIFY_DONE_ID, n);
        }
    }

    private void updateNotification(String text, int progress, boolean indeterminate) {
        NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
        if (nm != null) {
            nm.notify(NOTIFY_ID, buildNotification(text, progress, indeterminate));
        }
    }

    @Nullable
    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }

    @Override
    public void onDestroy() {
        cancelled = true;
        if (worker != null) {
            worker.interrupt();
        }
        super.onDestroy();
    }
}

package com.example.helloandroid.service;

import android.Manifest;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Bundle;
import android.widget.Button;
import android.widget.TextView;

import androidx.annotation.NonNull;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;

import com.example.helloandroid.R;

/**
 * 任务 8：后台下载演示页。
 * <p>
 * 流程：申请通知权限（Android 13+ 必需）→ 启动前台服务 → 通知栏显示进度 →
 * 完成后把文件写到应用私有目录并提示路径。
 */
public class DownloadActivity extends AppCompatActivity {

    private static final int REQ_NOTIFY = 11;

    private TextView tvStatus;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_download);
        tvStatus = findViewById(R.id.tv_download_status);

        Button btnStart = findViewById(R.id.btn_download_start);
        btnStart.setOnClickListener(v -> ensurePermissionThenStart());

        Button btnStop = findViewById(R.id.btn_download_stop);
        btnStop.setOnClickListener(v -> {
            stopService(new Intent(this, DownloadService.class));
            tvStatus.setText("已请求停止下载服务");
        });
    }

    /** Android 13（API 33）起发通知需要 POST_NOTIFICATIONS 运行时权限。 */
    private void ensurePermissionThenStart() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU
                && ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS)
                != PackageManager.PERMISSION_GRANTED) {
            ActivityCompat.requestPermissions(this,
                    new String[]{Manifest.permission.POST_NOTIFICATIONS}, REQ_NOTIFY);
            return;
        }
        startDownload();
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, @NonNull String[] permissions,
                                           @NonNull int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode == REQ_NOTIFY) {
            if (grantResults.length > 0 && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
                startDownload();
            } else {
                // 没给通知权限时前台服务仍可运行，但通知不可见，进度只能靠界面看
                tvStatus.setText("未授予通知权限：下载仍可进行，但通知栏看不到进度");
                startDownload();
            }
        }
    }

    private void startDownload() {
        Intent intent = new Intent(this, DownloadService.class);
        ContextCompat.startForegroundService(this, intent);
        String path = new java.io.File(getFilesDir(), "users.json").getAbsolutePath();
        tvStatus.setText("已启动前台服务\n目标：http://10.0.2.2:8080/api/users\n"
                + "保存路径：" + path + "\n\n下拉通知栏可以看到下载进度。");
    }
}

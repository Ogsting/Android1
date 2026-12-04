package com.example.providerclient;

import android.Manifest;
import android.content.ContentResolver;
import android.content.pm.PackageManager;
import android.database.Cursor;
import android.net.Uri;
import android.os.Bundle;
import android.widget.TextView;

import androidx.annotation.NonNull;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;

/**
 * 任务 6：跨 App 读取另一个应用 ContentProvider 的客户端。
 * <p>
 * 本应用不持有通讯录数据库，只通过 content:// URI 向 HelloAndroid 请求数据；
 * 对方 Provider 声明了 readPermission，所以这里必须先申请并拿到该自定义权限，
 * 否则 query 会直接抛 SecurityException——这正是"权限管控生效"的证明。
 */
public class MainActivity extends AppCompatActivity {

    private static final String READ_PERMISSION =
            "com.example.helloandroid.permission.READ_CONTACTS_PROVIDER";
    private static final Uri TARGET_URI =
            Uri.parse("content://com.example.helloandroid.provider/contact");
    private static final int REQ_READ = 21;

    private TextView tvResult;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);
        tvResult = findViewById(R.id.tv_result);
        findViewById(R.id.btn_read).setOnClickListener(v -> ensurePermissionThenRead());
    }

    private void ensurePermissionThenRead() {
        if (ContextCompat.checkSelfPermission(this, READ_PERMISSION)
                != PackageManager.PERMISSION_GRANTED) {
            ActivityCompat.requestPermissions(this, new String[]{READ_PERMISSION}, REQ_READ);
            return;
        }
        readOtherAppProvider();
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, @NonNull String[] permissions,
                                           @NonNull int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode == REQ_READ) {
            if (grantResults.length > 0 && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
                readOtherAppProvider();
            } else {
                tvResult.setText("权限被拒绝：无法访问 HelloAndroid 的通讯录 Provider。\n"
                        + "这正好说明 readPermission 的管控生效了。");
            }
        }
    }

    private void readOtherAppProvider() {
        StringBuilder sb = new StringBuilder("跨 App 读取到的数据：\n");
        ContentResolver resolver = getContentResolver();
        try (Cursor cursor = resolver.query(TARGET_URI, null, null, null, "id DESC")) {
            if (cursor == null || cursor.getCount() == 0) {
                sb.append("（对方 Provider 暂无数据，请先在 HelloAndroid 的通讯录里加几条）");
            } else {
                while (cursor.moveToNext()) {
                    sb.append(cursor.getString(cursor.getColumnIndexOrThrow("name")))
                            .append(" : ")
                            .append(cursor.getString(cursor.getColumnIndexOrThrow("phone")))
                            .append('\n');
                }
                sb.append("\n共 ").append(cursor.getCount()).append(" 条");
            }
        } catch (SecurityException e) {
            sb.append("SecurityException：").append(e.getMessage());
        } catch (Exception e) {
            sb.append("读取失败：").append(e.getMessage());
        }
        tvResult.setText(sb.toString());
    }
}

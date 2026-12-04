package com.example.helloandroid.task2;

import android.content.Intent;
import android.os.Bundle;

import androidx.appcompat.app.AppCompatActivity;

import com.example.helloandroid.R;

/**
 * 任务 2：四种启动模式的对比入口。
 * 四个目标 Activity 在清单里分别声明了不同的 launchMode，逐个进入观察 hashCode 变化即可。
 */
public class LaunchModeActivity extends AppCompatActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_launch_choose);

        findViewById(R.id.btn_mode_standard).setOnClickListener(
                v -> startActivity(new Intent(this, StandardActivity.class)));
        findViewById(R.id.btn_mode_singletop).setOnClickListener(
                v -> startActivity(new Intent(this, SingleTopActivity.class)));
        findViewById(R.id.btn_mode_singletask).setOnClickListener(
                v -> startActivity(new Intent(this, SingleTaskActivity.class)));
        findViewById(R.id.btn_mode_singleinstance).setOnClickListener(
                v -> startActivity(new Intent(this, SingleInstanceActivity.class)));
    }
}

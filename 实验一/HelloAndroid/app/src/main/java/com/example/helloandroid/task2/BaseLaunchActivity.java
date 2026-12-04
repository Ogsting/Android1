package com.example.helloandroid.task2;

import android.content.Intent;
import android.os.Bundle;
import android.util.Log;
import android.widget.TextView;

import androidx.appcompat.app.AppCompatActivity;

import com.example.helloandroid.R;

/**
 * 四种启动模式对比测试的公共父类。
 * <p>
 * 子类只负责在 AndroidManifest.xml 里声明不同的 android:launchMode，
 * 这样一次编译就能把四种模式都装上、逐个验证，不需要改一次清单重装一次。
 * <p>
 * 判断实例有没有被复用的依据：hashCode 是否变化。
 * 复用同一个实例时 hashCode 不变，onCreate 也不会再执行；新建实例则 hashCode 变化并重新走 onCreate。
 */
public abstract class BaseLaunchActivity extends AppCompatActivity {

    /** 当前子类对应的启动模式名，仅用于界面展示。 */
    protected abstract String modeName();

    /** 该模式的行为要点，写清楚便于答辩时讲解。 */
    protected abstract String modeDesc();

    private TextView tvInfo;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_launch_mode);
        Log.d(getClass().getSimpleName(), "onCreate  hash=" + hashCode()
                + "  taskId=" + getTaskId() + "  mode=" + modeName());

        tvInfo = findViewById(R.id.tv_lm_info);
        refresh();

        // 再次启动自己：standard 必然新建实例，其它三种按各自规则复用
        findViewById(R.id.btn_lm_self).setOnClickListener(v -> {
            Log.d(getClass().getSimpleName(), "再次 startActivity 自身，当前 hash=" + hashCode());
            startActivity(new Intent(this, getClass()));
        });
        findViewById(R.id.btn_lm_refresh).setOnClickListener(v -> refresh());
    }

    /** singleTop / singleTask 复用实例时会回调这里，不会再走 onCreate。 */
    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        Log.d(getClass().getSimpleName(), "onNewIntent  hash=" + hashCode()
                + "（说明复用了已有实例，没有重新创建）");
        refresh();
    }

    @Override
    protected void onDestroy() {
        super.onDestroy();
        Log.d(getClass().getSimpleName(), "onDestroy  hash=" + hashCode());
    }

    private void refresh() {
        String sb = "启动模式：" + modeName() + "\n" +
                "行为要点：" + modeDesc() + "\n" +
                "当前实例 hashCode：" + hashCode() + "\n" +
                "所在任务栈 taskId：" + getTaskId() + "\n\n" +
                "验证方法：点下面的“再次启动本页”，再回来看 hashCode。\n" +
                "· hashCode 变了 → 新建了实例（onCreate 重新执行）\n" +
                "· hashCode 没变 → 复用了实例（走 onNewIntent）";
        tvInfo.setText(sb);
    }
}

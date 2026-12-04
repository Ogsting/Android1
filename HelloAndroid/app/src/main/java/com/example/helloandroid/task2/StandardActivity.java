package com.example.helloandroid.task2;

/** standard：默认模式，每次启动都新建一个实例压入当前任务栈。 */
public class StandardActivity extends BaseLaunchActivity {
    @Override
    protected String modeName() {
        return "standard";
    }

    @Override
    protected String modeDesc() {
        return "每次都新建实例，同一页面可堆叠多个";
    }
}

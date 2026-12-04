package com.example.helloandroid.task2;

/** singleTask：整个任务栈中只保留一个实例，再次启动会清掉它上面的页面。 */
public class SingleTaskActivity extends BaseLaunchActivity {
    @Override
    protected String modeName() {
        return "singleTask";
    }

    @Override
    protected String modeDesc() {
        return "栈内唯一实例，复用时清空其上的页面";
    }
}

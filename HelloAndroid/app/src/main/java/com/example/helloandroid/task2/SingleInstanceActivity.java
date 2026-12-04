package com.example.helloandroid.task2;

/** singleInstance：独占一个任务栈，其他 Activity 不会进入该栈。 */
public class SingleInstanceActivity extends BaseLaunchActivity {
    @Override
    protected String modeName() {
        return "singleInstance";
    }

    @Override
    protected String modeDesc() {
        return "独占一个新任务栈，栈内只有它自己";
    }
}

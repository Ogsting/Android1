package com.example.helloandroid.task2;

/** singleTop：栈顶已是同类型实例时复用（走 onNewIntent），否则新建。 */
public class SingleTopActivity extends BaseLaunchActivity {
    @Override
    protected String modeName() {
        return "singleTop";
    }

    @Override
    protected String modeDesc() {
        return "栈顶已有同类型实例就复用，不新建";
    }
}

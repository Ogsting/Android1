plugins {
    alias(libs.plugins.android.library)
}

/**
 * 纯计算逻辑模块：不依赖任何 Android API，只包含计算引擎和数字格式化。
 *
 * 单独拆出来的好处：
 * 1. 逻辑与界面解耦，可以在 JVM 上用普通单元测试验证（app 模块的类路径太"重"，测试跑得慢）；
 * 2. 以后要做科学计算器、历史记录，直接复用一个引擎。
 */
android {
    namespace = "com.example.calculator.core"

    compileSdk {
        version = release(36) {
            minorApiLevel = 1
        }
    }

    defaultConfig {
        minSdk = 24
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_11
        targetCompatibility = JavaVersion.VERSION_11
    }
}

dependencies {
    testImplementation(libs.junit)
}

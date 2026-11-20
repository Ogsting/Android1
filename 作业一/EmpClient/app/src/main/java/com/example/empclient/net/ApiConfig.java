package com.example.empclient.net;

/**
 * 后端地址配置。
 * <p>
 * 10.0.2.2 是 Android 模拟器访问“宿主机 localhost”的固定地址；
 * 在模拟器里写 localhost 会指向模拟器自身，导致连接被拒绝。
 * <p>
 * 真机调试时改成电脑在局域网里的 IP，例如 http://192.168.1.10:8080，
 * 并确保手机与电脑在同一 WiFi、电脑防火墙放行 8080 端口。
 */
public final class ApiConfig {

    /** SpringMVC 服务端根地址（路径末尾不要加 /）。 */
    public static final String BASE_URL = "http://10.0.2.2:8080";

    /** 连接超时 / 读取超时（毫秒）。 */
    public static final int TIMEOUT_MS = 8000;

    private ApiConfig() {
    }
}

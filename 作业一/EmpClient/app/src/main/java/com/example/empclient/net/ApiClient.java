package com.example.empclient.net;

import android.os.Handler;
import android.os.Looper;
import android.util.Log;

import com.example.empclient.model.ApiResult;
import com.example.empclient.model.Emp;
import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;

import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.lang.reflect.Type;
import java.net.ConnectException;
import java.net.HttpURLConnection;
import java.net.SocketTimeoutException;
import java.net.URL;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.List;

/**
 * SpringMVC 接口访问封装（HttpURLConnection + Gson）。
 * <p>
 * 统一处理四件事：
 * 1) 在子线程发请求，结果用 Handler 切回主线程，回调里可以直接更新 UI；
 * 2) 用 Gson 把 JSON 反序列化成 {@link ApiResult} / {@link Emp}；
 * 3) 把后端的 Result.msg 作为错误提示，而不是把原始 JSON 丢给用户；
 * 4) 连接失败 / 超时给出可操作的中文提示。
 */
public class ApiClient {

    private static final String TAG = "ApiClient";
    private static final Gson GSON = new Gson();
    private static final Handler MAIN = new Handler(Looper.getMainLooper());

    /** ApiResult<List<Emp>> 的泛型类型，供 Gson 反序列化使用。 */
    private static final Type LIST_TYPE = new TypeToken<ApiResult<List<Emp>>>() {
    }.getType();
    private static final Type EMP_TYPE = new TypeToken<ApiResult<Emp>>() {
    }.getType();
    private static final Type VOID_TYPE = new TypeToken<ApiResult<Void>>() {
    }.getType();

    /** 网络回调，始终在主线程执行。 */
    public interface Callback<T> {
        void onSuccess(T data);

        void onError(String message);
    }

    /** GET /api/emps?keyword=xx 查询列表。 */
    public void list(String keyword, Callback<List<Emp>> callback) {
        String path = "/api/emps";
        if (keyword != null && !keyword.trim().isEmpty()) {
            path += "?keyword=" + encode(keyword.trim());
        }
        exec("GET", path, null, LIST_TYPE, callback);
    }

    /** POST /api/emps 新增。 */
    public void create(Emp emp, Callback<Emp> callback) {
        exec("POST", "/api/emps", GSON.toJson(emp), EMP_TYPE, callback);
    }

    /** PUT /api/emps/{empno} 修改，编号以路径为准。 */
    public void update(Emp emp, Callback<Emp> callback) {
        exec("PUT", "/api/emps/" + emp.getEmpno(), GSON.toJson(emp), EMP_TYPE, callback);
    }

    /** DELETE /api/emps/{empno} 删除。 */
    public void delete(int empno, Callback<Void> callback) {
        exec("DELETE", "/api/emps/" + empno, null, VOID_TYPE, callback);
    }

    /**
     * 执行一次 HTTP 请求并解析统一响应体。
     *
     * @param method   请求方法
     * @param path     相对路径，例如 /api/emps
     * @param jsonBody 请求体 JSON，GET / DELETE 传 null
     * @param type     Gson 反序列化目标类型
     * @param callback 主线程回调
     */
    @SuppressWarnings("unchecked")
    private <T> void exec(final String method, final String path, final String jsonBody,
                          final Type type, final Callback<T> callback) {
        new Thread(() -> {
            HttpURLConnection conn = null;
            try {
                URL url = new URL(ApiConfig.BASE_URL + path);
                conn = (HttpURLConnection) url.openConnection();
                conn.setRequestMethod(method);
                conn.setConnectTimeout(ApiConfig.TIMEOUT_MS);
                conn.setReadTimeout(ApiConfig.TIMEOUT_MS);
                conn.setRequestProperty("Accept", "application/json");

                if (jsonBody != null) {
                    conn.setDoOutput(true);
                    // 声明 UTF-8 JSON，否则中文姓名、职位在服务端会乱码
                    conn.setRequestProperty("Content-Type", "application/json; charset=UTF-8");
                    try (OutputStream os = conn.getOutputStream()) {
                        os.write(jsonBody.getBytes(StandardCharsets.UTF_8));
                    }
                }

                int status = conn.getResponseCode();
                InputStream is = (status >= 200 && status < 300)
                        ? conn.getInputStream() : conn.getErrorStream();
                String body = readAll(is);
                Log.i(TAG, method + " " + path + " -> " + status + " : " + body);

                ApiResult<T> result = GSON.fromJson(body, type);
                if (result == null) {
                    postError(callback, "服务器返回内容无法解析");
                    return;
                }
                if (status >= 200 && status < 300 && result.isOk()) {
                    T data = result.getData();
                    MAIN.post(() -> callback.onSuccess(data));
                } else {
                    String msg = result.getMsg();
                    postError(callback, (msg == null || msg.isEmpty())
                            ? "请求失败（HTTP " + status + "）" : msg);
                }
            } catch (SocketTimeoutException e) {
                postError(callback, "请求超时，请确认后端已启动：" + ApiConfig.BASE_URL);
            } catch (ConnectException e) {
                postError(callback, "连不上服务器，请确认后端已启动：" + ApiConfig.BASE_URL);
            } catch (Exception e) {
                Log.e(TAG, method + " " + path + " 失败", e);
                postError(callback, "网络异常：" + e.getClass().getSimpleName()
                        + (e.getMessage() == null ? "" : "（" + e.getMessage() + "）"));
            } finally {
                if (conn != null) {
                    conn.disconnect();
                }
            }
        }, "emp-api").start();
    }

    private <T> void postError(Callback<T> callback, String message) {
        MAIN.post(() -> callback.onError(message));
    }

    /** 关键字做 URL 编码，避免中文 / 空格导致 400。 */
    private String encode(String value) {
        try {
            return URLEncoder.encode(value, "UTF-8");
        } catch (Exception e) {
            return value;
        }
    }

    private String readAll(InputStream is) {
        if (is == null) {
            return "";
        }
        StringBuilder sb = new StringBuilder();
        try (BufferedReader reader = new BufferedReader(
                new InputStreamReader(is, StandardCharsets.UTF_8))) {
            String line;
            while ((line = reader.readLine()) != null) {
                sb.append(line);
            }
        } catch (Exception e) {
            Log.e(TAG, "读取响应失败", e);
        }
        return sb.toString();
    }
}

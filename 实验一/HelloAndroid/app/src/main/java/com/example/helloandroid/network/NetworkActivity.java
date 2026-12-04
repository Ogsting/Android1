package com.example.helloandroid.network;

import android.os.Bundle;
import android.util.Log;
import android.widget.Button;
import android.widget.TextView;

import androidx.appcompat.app.AppCompatActivity;

import com.example.helloandroid.R;
import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;

import org.json.JSONArray;
import org.xmlpull.v1.XmlPullParser;
import org.json.JSONObject;

import java.lang.reflect.Type;
import java.util.List;

/**
 * 任务 7：网络请求 + JSON 解析。
 * <p>
 * 分别用 org.json 与 Gson 解析同一份后端数据，对比两种方式的差异：
 * · org.json：Android 内置，逐字段手工取值，无需额外依赖，适合结构简单的场景；
 * · Gson：反射自动映射实体类，代码量少，适合结构复杂的场景，需要引入依赖。
 */
public class NetworkActivity extends AppCompatActivity {

    private static final String TAG = "NetworkActivity";

    private TextView tvResult;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_network);
        tvResult = findViewById(R.id.tv_network_result);

        // 1) GET + org.json 解析
        Button btnOrgJson = findViewById(R.id.btn_get_orgjson);
        btnOrgJson.setOnClickListener(v -> HttpUtil.get(ApiConfig.BASE_URL + "/api/users",
                new HttpUtil.Callback() {
                    @Override
                    public void onSuccess(String json) {
                        parseWithOrgJson(json);
                    }

                    @Override
                    public void onError(String message) {
                        tvResult.setText("请求失败：" + message
                                + "\n请确认后端已启动，且使用 10.0.2.2 访问宿主机。");
                    }
                }));

        // 2) GET + Gson 解析
        Button btnGson = findViewById(R.id.btn_get_gson);
        btnGson.setOnClickListener(v -> HttpUtil.get(ApiConfig.BASE_URL + "/api/users",
                new HttpUtil.Callback() {
                    @Override
                    public void onSuccess(String json) {
                        parseWithGson(json);
                    }

                    @Override
                    public void onError(String message) {
                        tvResult.setText("请求失败：" + message);
                    }
                }));

        // 3) XML / RSS 解析（XmlPullParser）
        Button btnXml = findViewById(R.id.btn_get_xml);
        btnXml.setOnClickListener(v -> parseRssWithXmlPullParser());

        // 4) POST 提交 JSON
        Button btnPost = findViewById(R.id.btn_post_user);
        btnPost.setOnClickListener(v -> {
            User u = new User();
            u.setUsername("lab" + System.currentTimeMillis() % 1000);
            u.setNickname("实验新增用户");
            u.setAge(22);
            u.setEmail("lab@example.com");
            String body = new Gson().toJson(u);
            HttpUtil.post(ApiConfig.BASE_URL + "/api/users", body, new HttpUtil.Callback() {
                @Override
                public void onSuccess(String json) {
                    tvResult.setText("POST 成功，服务端返回：\n" + json);
                }

                @Override
                public void onError(String message) {
                    tvResult.setText("POST 失败：" + message);
                }
            });
        });
    }

    /**
     * 用 XmlPullParser 解析 res/raw/sample_rss.xml 中的 RSS 片段。
     * 事件驱动、边读边取，不把整棵树读进内存，适合体量大的 XML。
     */
    private void parseRssWithXmlPullParser() {
        StringBuilder sb = new StringBuilder("XmlPullParser 解析 RSS 结果：\n");
        int count = 0;
        try {
            // 用 openRawResource + 显式指定编码，比 getXml() 更稳：
            // getXml() 走的是编译后的资源解析器，对 res/raw 里的纯文本 XML 容易报
            // "File res/raw/... from xml type xml resource ID"
            XmlPullParser parser = android.util.Xml.newPullParser();
            parser.setInput(getResources().openRawResource(R.raw.sample_rss), "UTF-8");
            int event = parser.getEventType();
            String title = null;
            while (event != XmlPullParser.END_DOCUMENT) {
                if (event == XmlPullParser.START_TAG && "item".equals(parser.getName())) {
                    title = null;
                } else if (event == XmlPullParser.START_TAG && "title".equals(parser.getName())) {
                    title = parser.nextText();      // 直接取该标签的文本内容
                } else if (event == XmlPullParser.END_TAG && "item".equals(parser.getName())) {
                    count++;
                    sb.append(count).append(". ").append(title).append((char) 10);
                }
                event = parser.next();
            }
            sb.append("\n共解析 ").append(count).append(" 条 item");
        } catch (Exception e) {
            sb.append("解析异常：").append(e.getMessage());
            Log.e(TAG, "parseRssWithXmlPullParser", e);
        }
        tvResult.setText(sb.toString());
    }

    /** 用 Android 内置的 org.json 逐字段解析。 */
    private void parseWithOrgJson(String json) {
        StringBuilder sb = new StringBuilder("org.json 解析结果：\n");
        try {
            JSONArray array = new JSONArray(json);
            for (int i = 0; i < array.length(); i++) {
                JSONObject o = array.getJSONObject(i);
                sb.append(o.getLong("id")).append(". ")
                        .append(o.optString("nickname"))
                        .append("（").append(o.optString("username")).append("）")
                        .append('\n');
            }
            sb.append("\n共 ").append(array.length()).append(" 条");
        } catch (Exception e) {
            sb.append("解析异常：").append(e.getMessage());
            Log.e(TAG, "parseWithOrgJson", e);
        }
        tvResult.setText(sb.toString());
    }

    /** 用 Gson 的 TypeToken 反序列化为 List<User>。 */
    private void parseWithGson(String json) {
        StringBuilder sb = new StringBuilder("Gson 解析结果：\n");
        try {
            Type type = new TypeToken<List<User>>() {
            }.getType();
            List<User> users = new Gson().fromJson(json, type);
            for (User u : users) {
                sb.append(u.toString()).append('\n');
            }
            sb.append("\n共 ").append(users.size()).append(" 条");
        } catch (Exception e) {
            sb.append("解析异常：").append(e.getMessage());
            Log.e(TAG, "parseWithGson", e);
        }
        tvResult.setText(sb.toString());
    }
}

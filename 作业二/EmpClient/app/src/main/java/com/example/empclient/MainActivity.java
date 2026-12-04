package com.example.empclient;

import android.content.Context;
import android.os.Bundle;
import android.view.KeyEvent;
import android.view.Menu;
import android.view.MenuItem;
import android.view.View;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputMethodManager;
import android.widget.ProgressBar;
import android.widget.TextView;
import android.widget.Toast;

import androidx.appcompat.app.AlertDialog;
import androidx.appcompat.app.AppCompatActivity;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;
import androidx.swiperefreshlayout.widget.SwipeRefreshLayout;

import com.example.empclient.model.Emp;
import com.example.empclient.net.ApiClient;
import com.example.empclient.ui.EmpAdapter;
import com.example.empclient.ui.EmpEditDialog;
import com.google.android.material.appbar.MaterialToolbar;
import com.google.android.material.snackbar.Snackbar;
import com.google.android.material.textfield.TextInputEditText;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * 员工管理首页：RecyclerView 展示 EMP 列表，支持新增、点按编辑、长按删除。
 * <p>
 * 所有数据都来自 SpringMVC 接口，每次增删改成功后都会重新拉取列表，
 * 因此界面与数据库（EMP 表）始终一致。
 */
public class MainActivity extends AppCompatActivity implements EmpAdapter.Listener {

    private final List<Emp> data = new ArrayList<>();
    private final ApiClient api = new ApiClient();

    private MaterialToolbar toolbar;
    private EmpAdapter adapter;
    private SwipeRefreshLayout swipe;
    private RecyclerView recyclerView;
    private View emptyView;
    private ProgressBar progress;
    private TextInputEditText etSearch;
    private TextView tvSummary;

    /** 当前搜索关键字，空串表示查询全部。 */
    private String keyword = "";

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        toolbar = findViewById(R.id.toolbar);
        setSupportActionBar(toolbar);
        toolbar.setSubtitle("SpringMVC + EMP 表");

        tvSummary = findViewById(R.id.tv_summary);
        emptyView = findViewById(R.id.layout_empty);
        progress = findViewById(R.id.progress);
        swipe = findViewById(R.id.swipe);
        etSearch = findViewById(R.id.et_search);
        recyclerView = findViewById(R.id.rv_emp);

        adapter = new EmpAdapter(data, this);
        recyclerView.setLayoutManager(new LinearLayoutManager(this));
        recyclerView.setAdapter(adapter);

        swipe.setColorSchemeResources(R.color.primary, R.color.accent);
        swipe.setOnRefreshListener(this::loadEmps);

        findViewById(R.id.fab_add).setOnClickListener(v -> showEditor(null));

        // 软键盘“搜索”键：按关键字重新查询
        etSearch.setOnEditorActionListener((v, actionId, event) -> {
            boolean search = actionId == EditorInfo.IME_ACTION_SEARCH
                    || (event != null && event.getKeyCode() == KeyEvent.KEYCODE_ENTER
                    && event.getAction() == KeyEvent.ACTION_DOWN);
            if (search) {
                keyword = etSearch.getText() == null ? "" : etSearch.getText().toString().trim();
                hideKeyboard();
                loadEmps();
                return true;
            }
            return false;
        });

        loadEmps();
    }

    /** 拉取列表（带当前关键字），并刷新统计 / 空状态。 */
    private void loadEmps() {
        if (!swipe.isRefreshing()) {
            progress.setVisibility(View.VISIBLE);
        }
        api.list(keyword, new ApiClient.Callback<List<Emp>>() {
            @Override
            public void onSuccess(List<Emp> list) {
                data.clear();
                if (list != null) {
                    data.addAll(list);
                }
                adapter.notifyDataSetChanged();
                progress.setVisibility(View.GONE);
                swipe.setRefreshing(false);
                updateSummary();
            }

            @Override
            public void onError(String message) {
                progress.setVisibility(View.GONE);
                swipe.setRefreshing(false);
                updateSummary();
                showError("加载失败：" + message);
            }
        });
    }

    /** 更新“共 N 名员工”提示与空列表占位。 */
    private void updateSummary() {
        String suffix = keyword.isEmpty() ? "" : "（关键字：" + keyword + "）";
        tvSummary.setText(String.format(Locale.CHINA,
                "共 %d 名员工%s · 点按卡片编辑 / 长按卡片删除", data.size(), suffix));
        emptyView.setVisibility(data.isEmpty() ? View.VISIBLE : View.GONE);
    }

    @Override
    public boolean onCreateOptionsMenu(Menu menu) {
        getMenuInflater().inflate(R.menu.menu_main, menu);
        return true;
    }

    @Override
    public boolean onOptionsItemSelected(MenuItem item) {
        if (item.getItemId() == R.id.action_refresh) {
            loadEmps();
            return true;
        }
        return super.onOptionsItemSelected(item);
    }

    // ================= EmpAdapter.Listener：点按编辑 / 长按删除 =================

    @Override
    public void onEdit(Emp emp) {
        showEditor(emp);
    }

    @Override
    public void onDelete(Emp emp) {
        new AlertDialog.Builder(this)
                .setTitle("删除确认")
                .setMessage(String.format(Locale.CHINA, "确定删除员工 %d - %s 吗？\n删除后服务端 EMP 表会真正删除这条记录。",
                        emp.getEmpno(), emp.getEname()))
                .setPositiveButton(R.string.delete, (dialog, which) -> deleteEmp(emp))
                .setNegativeButton(R.string.cancel, null)
                .show();
    }

    /** 打开新增（source=null）或编辑对话框。 */
    private void showEditor(Emp source) {
        EmpEditDialog.show(this, source, source == null, (emp, isNew) -> {
            if (isNew) {
                createEmp(emp);
            } else {
                updateEmp(emp);
            }
        });
    }

    /** 请求失败时用用户刚填的数据重新打开对话框，避免重新输入。 */
    private void reopenEditor(Emp emp, boolean isNew, String error) {
        showError(error);
        EmpEditDialog.show(this, emp, isNew, (edited, stillNew) -> {
            if (stillNew) {
                createEmp(edited);
            } else {
                updateEmp(edited);
            }
        });
    }

    // ================= 三个写操作：POST / PUT / DELETE =================

    private void createEmp(Emp emp) {
        tvSummary.setText("正在新增员工…");
        api.create(emp, new ApiClient.Callback<Emp>() {
            @Override
            public void onSuccess(Emp result) {
                Toast.makeText(MainActivity.this,
                        "新增成功：" + emp.getEmpno() + " - " + emp.getEname(),
                        Toast.LENGTH_SHORT).show();
                loadEmps();
            }

            @Override
            public void onError(String message) {
                updateSummary();
                reopenEditor(emp, true, "新增失败：" + message);
            }
        });
    }

    private void updateEmp(Emp emp) {
        tvSummary.setText("正在保存修改…");
        api.update(emp, new ApiClient.Callback<Emp>() {
            @Override
            public void onSuccess(Emp result) {
                Toast.makeText(MainActivity.this, "修改成功", Toast.LENGTH_SHORT).show();
                loadEmps();
            }

            @Override
            public void onError(String message) {
                updateSummary();
                reopenEditor(emp, false, "修改失败：" + message);
            }
        });
    }

    private void deleteEmp(Emp emp) {
        api.delete(emp.getEmpno(), new ApiClient.Callback<Void>() {
            @Override
            public void onSuccess(Void result) {
                Toast.makeText(MainActivity.this,
                        "已删除 " + emp.getEmpno() + " - " + emp.getEname(),
                        Toast.LENGTH_SHORT).show();
                loadEmps();
            }

            @Override
            public void onError(String message) {
                showError("删除失败：" + message);
            }
        });
    }

    // ================= 通用提示 =================

    private void showError(String message) {
        Snackbar.make(recyclerView, message, Snackbar.LENGTH_LONG)
                .setAction("重试", v -> loadEmps())
                .show();
    }

    private void hideKeyboard() {
        View focus = getCurrentFocus();
        if (focus == null) {
            return;
        }
        InputMethodManager imm = (InputMethodManager) getSystemService(Context.INPUT_METHOD_SERVICE);
        if (imm != null) {
            imm.hideSoftInputFromWindow(focus.getWindowToken(), 0);
        }
    }
}

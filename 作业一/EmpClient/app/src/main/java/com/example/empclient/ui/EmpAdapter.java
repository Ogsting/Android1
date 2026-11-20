package com.example.empclient.ui;

import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;

import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;

import com.example.empclient.R;
import com.example.empclient.model.Emp;

import java.util.List;
import java.util.Locale;

/**
 * 员工列表适配器：把 EMP 表的 7 个字段按紧凑卡片展示。
 * <p>
 * 交互：点按 = 编辑；长按 = 删除（长按由 Activity 弹确认框）。
 */
public class EmpAdapter extends RecyclerView.Adapter<EmpAdapter.EmpViewHolder> {

    /** 列表项交互回调。 */
    public interface Listener {
        void onEdit(Emp emp);

        void onDelete(Emp emp);
    }

    private final List<Emp> items;
    private final Listener listener;

    public EmpAdapter(List<Emp> items, Listener listener) {
        this.items = items;
        this.listener = listener;
    }

    @NonNull
    @Override
    public EmpViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
        View itemView = LayoutInflater.from(parent.getContext())
                .inflate(R.layout.item_emp, parent, false);
        return new EmpViewHolder(itemView);
    }

    @Override
    public void onBindViewHolder(@NonNull EmpViewHolder holder, int position) {
        Emp emp = items.get(position);
        holder.bind(emp, listener);
    }

    @Override
    public int getItemCount() {
        return items.size();
    }

    static class EmpViewHolder extends RecyclerView.ViewHolder {

        private final TextView tvEmpno;
        private final TextView tvEname;
        private final TextView tvJob;
        private final TextView tvDetail;
        private final TextView tvDeptno;

        EmpViewHolder(@NonNull View itemView) {
            super(itemView);
            tvEmpno = itemView.findViewById(R.id.tv_empno);
            tvEname = itemView.findViewById(R.id.tv_ename);
            tvJob = itemView.findViewById(R.id.tv_job);
            tvDetail = itemView.findViewById(R.id.tv_detail);
            tvDeptno = itemView.findViewById(R.id.tv_deptno);
        }

        void bind(Emp emp, Listener listener) {
            Integer no = emp.getEmpno();
            tvEmpno.setText(no == null ? "#-" : String.format(Locale.CHINA, "#%d", no));
            tvEname.setText(textOr(emp.getEname(), "未命名"));
            tvJob.setText(textOr(emp.getJob(), "职位未填写"));
            tvDeptno.setText(emp.getDeptno() == null ? "部门 -" : "部门 " + emp.getDeptno());
            tvDetail.setText(String.format(Locale.CHINA,
                    "入职 %s · 工资 %s · 奖金 %s",
                    textOr(emp.getHiredate(), "-"),
                    money(emp.getSal()),
                    money(emp.getComm())));

            itemView.setOnClickListener(v -> {
                if (listener != null) {
                    listener.onEdit(emp);
                }
            });
            itemView.setOnLongClickListener(v -> {
                if (listener != null) {
                    listener.onDelete(emp);
                }
                return true;
            });
        }

        private static String textOr(String value, String fallback) {
            return (value == null || value.trim().isEmpty()) ? fallback : value;
        }

        private static String money(Double value) {
            return value == null ? "-" : String.format(Locale.CHINA, "%.2f", value);
        }
    }
}

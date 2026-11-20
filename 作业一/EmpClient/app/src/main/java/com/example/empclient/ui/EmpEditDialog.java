package com.example.empclient.ui;

import android.app.DatePickerDialog;
import android.view.View;
import android.view.WindowManager;

import androidx.appcompat.app.AlertDialog;
import androidx.appcompat.app.AppCompatActivity;

import com.example.empclient.R;
import com.example.empclient.model.Emp;
import com.google.android.material.textfield.TextInputEditText;
import com.google.android.material.textfield.TextInputLayout;

import java.text.ParseException;
import java.text.SimpleDateFormat;
import java.util.Calendar;
import java.util.Date;
import java.util.Locale;

/**
 * 新增 / 编辑员工对话框。
 * <p>
 * isNew = true 走新增（POST，EMPNO 可填写）；
 * isNew = false 走修改（PUT，EMPNO 作为主键置灰不可改）。
 * 请求失败时 MainActivity 会用用户刚填的数据重新打开本对话框，避免重填。
 */
public final class EmpEditDialog {

    /** 提交回调，isNew 与对话框的编辑模式一致。 */
    public interface OnSubmit {
        void onSubmit(Emp emp, boolean isNew);
    }

    private EmpEditDialog() {
    }

    public static void show(AppCompatActivity activity, Emp source, boolean isNew, OnSubmit onSubmit) {
        View root = activity.getLayoutInflater().inflate(R.layout.dialog_emp, null);
        Fields fields = new Fields(root);

        if (source != null) {
            fields.etEmpno.setText(source.getEmpno() == null ? "" : String.valueOf(source.getEmpno()));
            fields.etEname.setText(source.getEname());
            fields.etJob.setText(source.getJob());
            fields.etHiredate.setText(source.getHiredate());
            fields.etSal.setText(source.getSal() == null ? "" : trimZero(source.getSal()));
            fields.etComm.setText(source.getComm() == null ? "" : trimZero(source.getComm()));
            fields.etDeptno.setText(source.getDeptno() == null ? "" : String.valueOf(source.getDeptno()));
        }

        if (isNew) {
            fields.tilEmpno.setHelperText("与数据库主键一致，例如 7369");
        } else {
            fields.etEmpno.setEnabled(false);
            fields.tilEmpno.setHelperText("主键不可修改");
        }

        fields.etHiredate.setOnClickListener(v -> pickDate(activity, fields.etHiredate));
        fields.tilHiredate.setEndIconOnClickListener(v -> pickDate(activity, fields.etHiredate));

        AlertDialog dialog = new AlertDialog.Builder(activity)
                .setTitle(isNew ? "新增员工" : "编辑员工 #" + source.getEmpno())
                .setView(root)
                .setPositiveButton(R.string.save, null)
                .setNegativeButton(R.string.cancel, null)
                .create();

        dialog.setOnShowListener(d -> dialog.getButton(AlertDialog.BUTTON_POSITIVE)
                .setOnClickListener(v -> {
                    Emp emp = fields.read(isNew, source);
                    if (emp == null) {
                        return; // 校验失败，错误提示已显示在对应输入框下方
                    }
                    dialog.dismiss();
                    onSubmit.onSubmit(emp, isNew);
                }));

        dialog.show();

        // 固定为屏幕宽度的 92%、高度的 78%，7 个字段超长时由 ScrollView 滚动
        if (dialog.getWindow() != null) {
            int width = (int) (activity.getResources().getDisplayMetrics().widthPixels * 0.92f);
            int height = (int) (activity.getResources().getDisplayMetrics().heightPixels * 0.78f);
            dialog.getWindow().setLayout(width, height);
            dialog.getWindow().setSoftInputMode(
                    WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
        }
    }

    /** 弹出日期选择器，结果写回 yyyy-MM-dd。 */
    private static void pickDate(AppCompatActivity activity, TextInputEditText target) {
        Calendar calendar = Calendar.getInstance();
        SimpleDateFormat format = new SimpleDateFormat("yyyy-MM-dd", Locale.CHINA);
        String current = target.getText() == null ? "" : target.getText().toString().trim();
        if (!current.isEmpty()) {
            try {
                Date date = format.parse(current);
                if (date != null) {
                    calendar.setTime(date);
                }
            } catch (ParseException ignored) {
                // 文本不合法时退回今天
            }
        }
        new DatePickerDialog(activity, (view, year, month, dayOfMonth) -> {
            Calendar picked = Calendar.getInstance();
            picked.set(year, month, dayOfMonth);
            target.setText(format.format(picked.getTime()));
        }, calendar.get(Calendar.YEAR), calendar.get(Calendar.MONTH),
                calendar.get(Calendar.DAY_OF_MONTH)).show();
    }

    /** Double 去掉多余的 .0，避免编辑时出现 800.0 这种不自然的显示。 */
    private static String trimZero(Double value) {
        if (value == null) {
            return "";
        }
        if (value == Math.floor(value) && !Double.isInfinite(value)) {
            return String.valueOf(value.longValue());
        }
        return String.valueOf(value);
    }

    /** 校验异常：携带出错的输入框，统一由 read() 设置错误提示。 */
    private static class InvalidField extends RuntimeException {
        private final TextInputLayout field;

        InvalidField(TextInputLayout field, String message) {
            super(message);
            this.field = field;
        }
    }

    /** 对话框中各输入框的引用与读取 / 校验逻辑。 */
    private static class Fields {

        final TextInputLayout tilEmpno;
        final TextInputLayout tilEname;
        final TextInputLayout tilJob;
        final TextInputLayout tilHiredate;
        final TextInputLayout tilSal;
        final TextInputLayout tilComm;
        final TextInputLayout tilDeptno;

        final TextInputEditText etEmpno;
        final TextInputEditText etEname;
        final TextInputEditText etJob;
        final TextInputEditText etHiredate;
        final TextInputEditText etSal;
        final TextInputEditText etComm;
        final TextInputEditText etDeptno;

        Fields(View root) {
            tilEmpno = root.findViewById(R.id.til_empno);
            tilEname = root.findViewById(R.id.til_ename);
            tilJob = root.findViewById(R.id.til_job);
            tilHiredate = root.findViewById(R.id.til_hiredate);
            tilSal = root.findViewById(R.id.til_sal);
            tilComm = root.findViewById(R.id.til_comm);
            tilDeptno = root.findViewById(R.id.til_deptno);

            etEmpno = root.findViewById(R.id.et_empno);
            etEname = root.findViewById(R.id.et_ename);
            etJob = root.findViewById(R.id.et_job);
            etHiredate = root.findViewById(R.id.et_hiredate);
            etSal = root.findViewById(R.id.et_sal);
            etComm = root.findViewById(R.id.et_comm);
            etDeptno = root.findViewById(R.id.et_deptno);
        }

        Emp read(boolean isNew, Emp source) {
            clearErrors();
            try {
                Emp emp = new Emp();

                if (isNew) {
                    emp.setEmpno(parseInt(etEmpno, tilEmpno, "员工编号", true));
                } else {
                    emp.setEmpno(source.getEmpno());
                }

                String ename = text(etEname);
                if (ename.isEmpty()) {
                    throw new InvalidField(tilEname, "员工姓名不能为空");
                }
                if (ename.length() > 20) {
                    throw new InvalidField(tilEname, "员工姓名不能超过 20 个字符");
                }
                emp.setEname(ename);

                String job = text(etJob);
                if (job.length() > 20) {
                    throw new InvalidField(tilJob, "职位不能超过 20 个字符");
                }
                emp.setJob(job.isEmpty() ? null : job);

                String hiredate = text(etHiredate);
                if (!hiredate.isEmpty() && !isValidDate(hiredate)) {
                    throw new InvalidField(tilHiredate, "日期格式应为 yyyy-MM-dd");
                }
                emp.setHiredate(hiredate.isEmpty() ? null : hiredate);

                emp.setSal(parseDecimal(etSal, tilSal, "工资"));
                emp.setComm(parseDecimal(etComm, tilComm, "奖金"));
                emp.setDeptno(parseInt(etDeptno, tilDeptno, "部门编号", false));
                return emp;
            } catch (InvalidField e) {
                e.field.setError(e.getMessage());
                if (e.field.getEditText() != null) {
                    e.field.getEditText().requestFocus();
                }
                return null;
            }
        }

        private void clearErrors() {
            tilEmpno.setError(null);
            tilEname.setError(null);
            tilJob.setError(null);
            tilHiredate.setError(null);
            tilSal.setError(null);
            tilComm.setError(null);
            tilDeptno.setError(null);
        }

        private static String text(TextInputEditText editText) {
            return editText.getText() == null ? "" : editText.getText().toString().trim();
        }

        /** 必填整数（required=true 时空值报错）；非必填时留空返回 null。 */
        private static Integer parseInt(TextInputEditText editText, TextInputLayout layout,
                                        String label, boolean required) {
            String raw = text(editText);
            if (raw.isEmpty()) {
                if (required) {
                    throw new InvalidField(layout, "请输入" + label);
                }
                return null;
            }
            int value;
            try {
                value = Integer.parseInt(raw);
            } catch (NumberFormatException e) {
                throw new InvalidField(layout, label + "必须是数字");
            }
            if (value <= 0) {
                throw new InvalidField(layout, label + "必须是正整数");
            }
            return value;
        }

        private static Double parseDecimal(TextInputEditText editText, TextInputLayout layout,
                                           String label) {
            String raw = text(editText);
            if (raw.isEmpty()) {
                return null;
            }
            double value;
            try {
                value = Double.parseDouble(raw);
            } catch (NumberFormatException e) {
                throw new InvalidField(layout, label + "必须是数字");
            }
            if (value < 0) {
                throw new InvalidField(layout, label + "不能为负数");
            }
            return value;
        }

        private static boolean isValidDate(String value) {
            SimpleDateFormat format = new SimpleDateFormat("yyyy-MM-dd", Locale.CHINA);
            format.setLenient(false);
            try {
                return format.parse(value) != null;
            } catch (ParseException e) {
                return false;
            }
        }
    }
}

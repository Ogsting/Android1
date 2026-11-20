package com.example.empserver.common;

import com.fasterxml.jackson.annotation.JsonInclude;

/**
 * 统一响应结构：{@code {"code":0,"msg":"success","data":...,"total":14}}。
 * <p>
 * code = 0 表示成功；非 0 表示失败（与 HTTP 状态码保持一致，便于客户端判断）。
 * 空字段不参与序列化，避免客户端解析到多余的 null。
 */
@JsonInclude(JsonInclude.Include.NON_NULL)
public class Result<T> {

    /** 业务状态码，0 表示成功。 */
    private int code;

    /** 提示信息。 */
    private String msg;

    /** 业务数据，可以是对象、数组或 null。 */
    private T data;

    /** 列表接口的总记录数（其它接口为 null，不输出）。 */
    private Integer total;

    public Result() {
    }

    public Result(int code, String msg, T data, Integer total) {
        this.code = code;
        this.msg = msg;
        this.data = data;
        this.total = total;
    }

    public static <T> Result<T> ok(T data) {
        return new Result<>(0, "success", data, null);
    }

    public static <T> Result<T> ok(T data, Integer total) {
        return new Result<>(0, "success", data, total);
    }

    public static <T> Result<T> fail(int code, String msg) {
        return new Result<>(code, msg, null, null);
    }

    public int getCode() {
        return code;
    }

    public void setCode(int code) {
        this.code = code;
    }

    public String getMsg() {
        return msg;
    }

    public void setMsg(String msg) {
        this.msg = msg;
    }

    public T getData() {
        return data;
    }

    public void setData(T data) {
        this.data = data;
    }

    public Integer getTotal() {
        return total;
    }

    public void setTotal(Integer total) {
        this.total = total;
    }
}

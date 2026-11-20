package com.example.empclient.model;

/**
 * 通用响应包装，对应后端 Result：
 * {"code":0,"msg":"success","data":...,"total":14}
 *
 * @param <T> data 的实际类型：列表接口是 List&lt;Emp&gt;，新增/修改是 Emp，删除是 Void
 */
public class ApiResult<T> {

    private int code;
    private String msg;
    private T data;
    private Integer total;

    public boolean isOk() {
        return code == 0;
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

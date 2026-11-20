package com.example.empserver.common;

/**
 * 业务异常：携带 HTTP 状态码与中文提示，由 {@link GlobalExceptionHandler} 统一转换成 JSON。
 */
public class BizException extends RuntimeException {

    private final int code;

    public BizException(int code, String message) {
        super(message);
        this.code = code;
    }

    public int getCode() {
        return code;
    }
}

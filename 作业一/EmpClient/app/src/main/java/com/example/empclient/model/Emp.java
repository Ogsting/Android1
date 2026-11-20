package com.example.empclient.model;

/**
 * 员工实体：字段与后端 EMP 表 / JSON 一一对应。
 * <p>
 * 后端返回的 JSON 形如：
 * {"empno":7369,"ename":"SMITH","job":"CLERK","hiredate":"1980-12-17",
 *  "sal":800.00,"comm":null,"deptno":20}
 * <p>
 * hiredate 用 String 接收（格式 yyyy-MM-dd），避免 Gson 反序列化 LocalDate 需要额外适配器。
 */
public class Emp {

    private Integer empno;
    private String ename;
    private String job;
    private String hiredate;
    private Double sal;
    private Double comm;
    private Integer deptno;

    public Integer getEmpno() {
        return empno;
    }

    public void setEmpno(Integer empno) {
        this.empno = empno;
    }

    public String getEname() {
        return ename;
    }

    public void setEname(String ename) {
        this.ename = ename;
    }

    public String getJob() {
        return job;
    }

    public void setJob(String job) {
        this.job = job;
    }

    public String getHiredate() {
        return hiredate;
    }

    public void setHiredate(String hiredate) {
        this.hiredate = hiredate;
    }

    public Double getSal() {
        return sal;
    }

    public void setSal(Double sal) {
        this.sal = sal;
    }

    public Double getComm() {
        return comm;
    }

    public void setComm(Double comm) {
        this.comm = comm;
    }

    public Integer getDeptno() {
        return deptno;
    }

    public void setDeptno(Integer deptno) {
        this.deptno = deptno;
    }
}

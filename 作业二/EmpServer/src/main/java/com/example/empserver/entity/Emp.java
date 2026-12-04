package com.example.empserver.entity;

import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Positive;
import jakarta.validation.constraints.Size;

import java.math.BigDecimal;
import java.time.LocalDate;

/**
 * EMP 表实体，字段与数据库列一一对应。
 * <p>
 * EMPNO、ENAME、JOB、HIREDATE、SAL、COMM、DEPTNO
 */
public class Emp {

    /** 员工编号，主键；由客户端输入（与 Oracle scott.emp 一致，不自增）。 */
    @Positive(message = "员工编号必须是正整数")
    private Integer empno;

    /** 员工姓名，必填。 */
    @NotBlank(message = "员工姓名不能为空")
    @Size(max = 20, message = "员工姓名不能超过 20 个字符")
    private String ename;

    /** 职位。 */
    @Size(max = 20, message = "职位不能超过 20 个字符")
    private String job;

    /** 入职日期，JSON 使用 yyyy-MM-dd。 */
    private LocalDate hiredate;

    /** 工资。 */
    @DecimalMin(value = "0", message = "工资不能为负数")
    private BigDecimal sal;

    /** 奖金，可为空。 */
    @DecimalMin(value = "0", message = "奖金不能为负数")
    private BigDecimal comm;

    /** 部门编号。 */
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

    public LocalDate getHiredate() {
        return hiredate;
    }

    public void setHiredate(LocalDate hiredate) {
        this.hiredate = hiredate;
    }

    public BigDecimal getSal() {
        return sal;
    }

    public void setSal(BigDecimal sal) {
        this.sal = sal;
    }

    public BigDecimal getComm() {
        return comm;
    }

    public void setComm(BigDecimal comm) {
        this.comm = comm;
    }

    public Integer getDeptno() {
        return deptno;
    }

    public void setDeptno(Integer deptno) {
        this.deptno = deptno;
    }

    @Override
    public String toString() {
        return "Emp{empno=" + empno + ", ename='" + ename + "', job='" + job
                + "', hiredate=" + hiredate + ", sal=" + sal + ", comm=" + comm
                + ", deptno=" + deptno + '}';
    }
}

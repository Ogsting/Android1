-- ============================================================
-- 课上练习：EMP 表建库建表脚本
-- 数据库：emp_lab（与其它课程库隔离，避免破坏已有数据）
-- 字段：EMPNO、ENAME、JOB、HIREDATE、SAL、COMM、DEPTNO
-- 字符集：utf8mb4
-- ============================================================

CREATE DATABASE IF NOT EXISTS emp_lab
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_0900_ai_ci;

USE emp_lab;

DROP TABLE IF EXISTS emp;

CREATE TABLE emp (
    EMPNO    INT          NOT NULL COMMENT '员工编号（主键）',
    ENAME    VARCHAR(20)  NOT NULL COMMENT '员工姓名',
    JOB      VARCHAR(20)  DEFAULT NULL COMMENT '职位',
    HIREDATE DATE         DEFAULT NULL COMMENT '入职日期',
    SAL      DECIMAL(7,2) DEFAULT NULL COMMENT '工资',
    COMM     DECIMAL(7,2) DEFAULT NULL COMMENT '奖金',
    DEPTNO   INT          DEFAULT NULL COMMENT '部门编号',
    PRIMARY KEY (EMPNO)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COMMENT = '员工表';

-- 与数据库课程经典 scott.emp 一致的 14 条数据，方便直接演示
INSERT INTO emp (EMPNO, ENAME, JOB, HIREDATE, SAL, COMM, DEPTNO) VALUES
(7369, 'SMITH',  'CLERK',      '1980-12-17',  800.00, NULL,    20),
(7499, 'ALLEN',  'SALESMAN',   '1981-02-20', 1600.00, 300.00,  30),
(7521, 'WARD',   'SALESMAN',   '1981-02-22', 1250.00, 500.00,  30),
(7566, 'JONES',  'MANAGER',    '1981-04-02', 2975.00, NULL,    20),
(7654, 'MARTIN', 'SALESMAN',   '1981-09-28', 1250.00, 1400.00, 30),
(7698, 'BLAKE',  'MANAGER',    '1981-05-01', 2850.00, NULL,    30),
(7782, 'CLARK',  'MANAGER',    '1981-06-09', 2450.00, NULL,    10),
(7788, 'SCOTT',  'ANALYST',    '1987-04-19', 3000.00, NULL,    20),
(7839, 'KING',   'PRESIDENT',  '1981-11-17', 5000.00, NULL,    10),
(7844, 'TURNER', 'SALESMAN',   '1981-09-08', 1500.00, 0.00,    30),
(7876, 'ADAMS',  'CLERK',      '1987-05-23', 1100.00, NULL,    20),
(7900, 'JAMES',  'CLERK',      '1981-12-03',  950.00, NULL,    30),
(7902, 'FORD',   'ANALYST',    '1981-12-03', 3000.00, NULL,    20),
(7934, 'MILLER', 'CLERK',      '1982-01-23', 1300.00, NULL,    10);

SELECT '初始化完成' AS result,
       (SELECT COUNT(*) FROM emp) AS emp_count;

package com.example.empserver;

import org.mybatis.spring.annotation.MapperScan;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * EMP 表 RESTful 服务端启动类。
 * <p>
 * 技术栈：Spring Boot 3.2.5（内嵌 Tomcat + SpringMVC）+ MyBatis + MySQL 8。
 * 启动后接口基址：http://localhost:8080/api/emps
 */
@SpringBootApplication
@MapperScan("com.example.empserver.mapper")
public class EmpServerApplication {

    public static void main(String[] args) {
        SpringApplication.run(EmpServerApplication.class, args);
    }
}

package com.example.empserver.controller;

import com.example.empserver.common.BizException;
import com.example.empserver.common.Result;
import com.example.empserver.entity.Emp;
import com.example.empserver.service.EmpService;
import jakarta.validation.Valid;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/**
 * EMP 表 RESTful JSON 接口（SpringMVC）。
 *
 * <pre>
 * GET    /api/emps?keyword=      查询列表（keyword 可选，按姓名 / 职位模糊匹配）
 * GET    /api/emps/{empno}       查询单个员工
 * POST   /api/emps               新增员工
 * PUT    /api/emps/{empno}       修改员工（路径编号为准）
 * PUT    /api/emps               修改员工（兼容在请求体里传 empno 的写法）
 * DELETE /api/emps/{empno}       删除员工
 * GET    /api/ping               连通性自测
 * </pre>
 */
@RestController
@RequestMapping("/api")
public class EmpController {

    private static final Logger log = LoggerFactory.getLogger(EmpController.class);

    private final EmpService empService;

    public EmpController(EmpService empService) {
        this.empService = empService;
    }

    /** 列表查询：返回 data 数组 + total 总数，客户端用 Gson 反序列化。 */
    @GetMapping("/emps")
    public Result<List<Emp>> list(@RequestParam(required = false) String keyword) {
        List<Emp> list = empService.list(keyword);
        log.info("查询员工列表 keyword={} 共 {} 条", keyword, list.size());
        return Result.ok(list, list.size());
    }

    /** 查询单个员工。 */
    @GetMapping("/emps/{empno}")
    public Result<Emp> get(@PathVariable Integer empno) {
        return Result.ok(empService.get(empno));
    }

    /** 新增员工，成功返回 201 + 新增后的记录。 */
    @PostMapping("/emps")
    public ResponseEntity<Result<Emp>> create(@Valid @RequestBody Emp emp) {
        Emp created = empService.create(emp);
        log.info("新增员工成功: {}", created);
        return ResponseEntity.status(HttpStatus.CREATED).body(Result.ok(created));
    }

    /** 修改员工，路径上的编号为准，请求体里的 empno 会被覆盖。 */
    @PutMapping("/emps/{empno}")
    public Result<Emp> update(@PathVariable Integer empno, @Valid @RequestBody Emp emp) {
        Emp updated = empService.update(empno, emp);
        log.info("修改员工成功: {}", updated);
        return Result.ok(updated);
    }

    /** 兼容写法：PUT /api/emps，编号写在请求体里。 */
    @PutMapping("/emps")
    public Result<Emp> updateByBody(@Valid @RequestBody Emp emp) {
        if (emp.getEmpno() == null) {
            throw new BizException(400, "员工编号不能为空");
        }
        return Result.ok(empService.update(emp.getEmpno(), emp));
    }

    /** 删除员工。 */
    @DeleteMapping("/emps/{empno}")
    public Result<Void> delete(@PathVariable Integer empno) {
        empService.delete(empno);
        log.info("删除员工成功: empno={}", empno);
        return Result.ok(null);
    }

    /** 连通性自测：手机浏览器或 curl 访问 http://主机IP:8080/api/ping 能返回 pong 即网络通畅。 */
    @GetMapping("/ping")
    public Result<String> ping() {
        return Result.ok("pong", empService.count());
    }
}

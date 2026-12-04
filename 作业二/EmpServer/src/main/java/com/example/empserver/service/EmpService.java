package com.example.empserver.service;

import com.example.empserver.common.BizException;
import com.example.empserver.entity.Emp;
import com.example.empserver.mapper.EmpMapper;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.util.List;

/**
 * EMP 业务层：负责“编号是否重复 / 员工是否存在”等业务规则，Controller 只做参数与响应包装。
 */
@Service
public class EmpService {

    private final EmpMapper empMapper;

    public EmpService(EmpMapper empMapper) {
        this.empMapper = empMapper;
    }

    /** 查询列表（支持姓名 / 职位关键字过滤）。 */
    public List<Emp> list(String keyword) {
        String kw = StringUtils.hasText(keyword) ? keyword.trim() : null;
        return empMapper.findAll(kw);
    }

    /** 查询单个员工，不存在抛 404。 */
    public Emp get(Integer empno) {
        Emp emp = empMapper.findById(empno);
        if (emp == null) {
            throw new BizException(404, "员工不存在：" + empno);
        }
        return emp;
    }

    public int count() {
        return empMapper.countAll();
    }

    /** 新增员工，编号重复抛 409；编号由客户端填写。 */
    @Transactional
    public Emp create(Emp emp) {
        if (emp.getEmpno() == null) {
            throw new BizException(400, "员工编号不能为空");
        }
        if (empMapper.findById(emp.getEmpno()) != null) {
            throw new BizException(409, "员工编号已存在：" + emp.getEmpno());
        }
        empMapper.insert(emp);
        return empMapper.findById(emp.getEmpno());
    }

    /** 修改员工，员工不存在抛 404；以路径上的 empno 为准。 */
    @Transactional
    public Emp update(Integer empno, Emp emp) {
        if (empMapper.findById(empno) == null) {
            throw new BizException(404, "员工不存在：" + empno);
        }
        emp.setEmpno(empno);
        empMapper.update(emp);
        return empMapper.findById(empno);
    }

    /** 删除员工，不存在抛 404。 */
    @Transactional
    public void delete(Integer empno) {
        if (empMapper.deleteById(empno) == 0) {
            throw new BizException(404, "员工不存在：" + empno);
        }
    }
}

package com.example.empserver.mapper;

import com.example.empserver.entity.Emp;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.List;

/**
 * EMP 表的 MyBatis 映射接口，SQL 语句写在 resources/mapper/EmpMapper.xml 中。
 */
@Mapper
public interface EmpMapper {

    /** 查询列表，keyword 为空时查全部；否则按姓名或职位模糊匹配。 */
    List<Emp> findAll(@Param("keyword") String keyword);

    /** 按主键查询，查不到返回 null。 */
    Emp findById(@Param("empno") Integer empno);

    /** 新增，返回受影响行数。 */
    int insert(Emp emp);

    /** 按主键更新全部业务字段，返回受影响行数。 */
    int update(Emp emp);

    /** 按主键删除，返回受影响行数。 */
    int deleteById(@Param("empno") Integer empno);

    /** 统计总记录数。 */
    int countAll();
}

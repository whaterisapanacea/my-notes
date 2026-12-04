package com.hsxa.form.form.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.hsxa.form.form.entity.FormShareLink;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Update;

@Mapper
/**
 * FormShareLinkMapper —— 数据库访问的入口。说白了就是告诉 MyBatis 去哪张表查什么，具体 SQL 在注解里，往下翻就能看到。
 */
public interface FormShareLinkMapper extends BaseMapper<FormShareLink> {

    /**
     * 原子消费一次链接额度，避免并发下超用。
     */
    @Update("UPDATE form_share_link SET used_count = used_count + 1 " +
            "WHERE id = #{id} AND status = 1 " +
            "AND (max_uses = 0 OR used_count < max_uses) " +
            "AND (expire_time IS NULL OR expire_time > datetime('now','localtime'))")
    int consume(@Param("id") Long id);
}

package com.hsxa.form.ai.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.hsxa.form.ai.entity.AiReviewRecord;
import org.apache.ibatis.annotations.Mapper;

@Mapper
/**
 * AiReviewRecordMapper —— 数据库访问的入口。说白了就是告诉 MyBatis 去哪张表查什么，具体 SQL 在注解里，往下翻就能看到。
 */
public interface AiReviewRecordMapper extends BaseMapper<AiReviewRecord> {
}

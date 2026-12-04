package com.hsxa.form.ai.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.hsxa.form.ai.entity.AiCheckResult;
import org.apache.ibatis.annotations.Mapper;

@Mapper
/**
 * AiCheckResultMapper —— Mapper 接口，就几行方法，SQL 基本都在注解里写死了。方法名千万别动，改了一片地方要跟着改。
 */
public interface AiCheckResultMapper extends BaseMapper<AiCheckResult> {
}

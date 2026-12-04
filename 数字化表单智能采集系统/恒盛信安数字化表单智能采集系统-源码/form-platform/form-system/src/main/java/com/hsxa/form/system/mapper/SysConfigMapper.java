package com.hsxa.form.system.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.hsxa.form.system.entity.SysConfig;
import org.apache.ibatis.annotations.Mapper;

@Mapper
/**
 * SysConfigMapper —— 这个接口本身没实现，Spring 启动时会自动生成代理。以前觉得挺神奇，用久了也就那样。
 */
public interface SysConfigMapper extends BaseMapper<SysConfig> {
}

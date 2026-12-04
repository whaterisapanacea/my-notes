package com.hsxa.form.submission.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.hsxa.form.submission.entity.FormSubmissionValue;
import org.apache.ibatis.annotations.Mapper;

@Mapper
/**
 * FormSubmissionValueMapper —— 这个接口本身没实现，Spring 启动时会自动生成代理。以前觉得挺神奇，用久了也就那样。
 */
public interface FormSubmissionValueMapper extends BaseMapper<FormSubmissionValue> {
}

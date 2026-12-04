package com.hsxa.form.submission.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.hsxa.form.submission.entity.FormAttachment;
import org.apache.ibatis.annotations.Mapper;

@Mapper
/**
 * FormAttachmentMapper —— Mapper 接口，就几行方法，SQL 基本都在注解里写死了。方法名千万别动，改了一片地方要跟着改。
 */
public interface FormAttachmentMapper extends BaseMapper<FormAttachment> {
}

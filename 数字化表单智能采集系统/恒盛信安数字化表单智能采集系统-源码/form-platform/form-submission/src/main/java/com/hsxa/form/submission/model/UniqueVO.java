package com.hsxa.form.submission.model;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@NoArgsConstructor
@AllArgsConstructor
/**
 * UniqueVO —— 返回给前端的一个视图对象，字段是挑过的，不是数据库里有啥就给啥，隐私那一块不能往外漏。
 */
public class UniqueVO {

    private boolean unique;
    private String message;
}

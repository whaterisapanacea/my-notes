import { describe, expect, it } from 'vitest'
import cases from './validation-cases.json'
import { hasBlockingErrors, validate } from '../src/validation/engine'

describe('前后端共享校验用例', () => {
  for (const testCase of cases.cases) {
    it(`${testCase.caseId} ${testCase.name}`, () => {
      const schema = {
        fields: [
          { ...testCase.field, validators: testCase.rules },
          ...((testCase as { auxFields?: unknown[] }).auxFields ?? []),
        ],
      }
      const errors = validate(schema as never, testCase.values as never)
      expect(errors.length).toBe(testCase.expectedErrors)
    })
  }
  it('表达式禁止函数调用', () => {
    expect(hasBlockingErrors(validate({
      fields: [{ key: 'amount', type: 'number', validators: [
        { type: 'expression', expression: 'alert(1)', message: '非法' },
      ] }],
    }, { amount: 1 }))).toBe(true)
  })
})

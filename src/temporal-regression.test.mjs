import test from 'node:test';
import assert from 'node:assert/strict';
import { validateTemporalDerivation } from '../dist/index.js';
const t=(id,precision,form='INSTANT')=>({id,form,precision,sourceIds:[]});

// Regression: pre-fix implementation used max precision and incorrectly accepted this.
test('REG-TMO106-001 coarse required source prevents precision borrowing',()=>{
 assert.equal(validateTemporalDerivation([t('precise','SECOND'),t('coarse','DAY')],t('out','SECOND')).status,'INVALID');
});

test('REG-TMO106-002 adding a coarser required source never increases permissible precision',()=>{
 const before=validateTemporalDerivation([t('a','SECOND')],t('out','SECOND'));
 const after=validateTemporalDerivation([t('a','SECOND'),t('b','YEAR')],t('out','SECOND'));
 assert.equal(before.status,'VALID');
 assert.equal(after.status,'INVALID');
});

test('REG-TMO106-003 least-precise ceiling is permutation invariant',()=>{
 const permutations=[
  [t('a','SECOND'),t('b','DAY'),t('c','MINUTE')],
  [t('c','MINUTE'),t('a','SECOND'),t('b','DAY')],
  [t('b','DAY'),t('c','MINUTE'),t('a','SECOND')]
 ];
 for(const inputs of permutations) assert.equal(validateTemporalDerivation(inputs,t('out','MINUTE')).status,'INVALID');
});

test('REG-TMO106-004 output at least-precise required source remains valid',()=>{
 assert.equal(validateTemporalDerivation([t('a','SECOND'),t('b','DAY'),t('c','MINUTE')],t('out','DAY')).status,'VALID');
});

test('REG-TMO106-005 INTERVAL is form, not precision',()=>{
 assert.equal(validateTemporalDerivation([t('a','SECOND','INTERVAL')],t('out','SECOND','INTERVAL')).status,'VALID');
 assert.equal(validateTemporalDerivation([t('a','DAY','INTERVAL')],t('out','SECOND','INTERVAL')).status,'INVALID');
});

test('REG-TMO106-006 changing form alone does not alter precision ceiling',()=>{
 const instant=validateTemporalDerivation([t('a','DAY','INSTANT')],t('out','SECOND','INSTANT'));
 const interval=validateTemporalDerivation([t('a','DAY','INTERVAL')],t('out','SECOND','INTERVAL'));
 assert.equal(instant.status,'INVALID');
 assert.equal(interval.status,'INVALID');
});

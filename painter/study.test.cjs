'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const B = require('./brush.js');
const P = require('./preference.js');
const near = (a,b) => assert.ok(Math.abs(a-b)<1e-8, a+' vs '+b);
const line = {a:[0,-3],b:[0,3],length:6};

test('The central crossing and both round caps give segment fractions', () => {
  assert.deepEqual(B.capsuleInterval([-5,0],[5,0],line,1), [.4,.6]);
  for (const y of [-3.8,3.8]) {
    const [lo,hi] = B.capsuleInterval([-5,y],[5,y],line,1);
    near(lo,.44); near(hi,.56);
  }
  assert.equal(B.capsuleInterval([0,0],[0,0],line,1),null);
  assert.equal(B.capsuleInterval([-5,4],[5,4],line,1),null);
});

test('Reversing travel preserves the intersected interval in space', () => {
  const [lo,hi] = B.capsuleInterval([-6,1],[2,1],line,1.2);
  const [r,s] = B.capsuleInterval([2,1],[-6,1],line,1.2);
  near(r,1-hi); near(s,1-lo);
});

test('The simulator leaves a nonzero footprint at zero nominal compression', () => {
  near(B.footprint(4,0),.88);
  near(B.footprint(4,7),4);
  near(B.footprint(4,0,false),4);
});

test('A change in virtual paint load changes the rendering but preserves the geometry', () => {
  const clearance = v => B.opening([-1,1].map(side=>B.leaf(P.stimulus(v),side)));
  assert.equal(clearance([-1,0,0]),0);
  assert.ok(clearance([1,0,0])>2);
  near(clearance([1,0,-1]),clearance([1,0,1]));
  const paint = q => B.render(P.stimulus([1,0,q]),5).pixels;
  assert.deepEqual(paint(1),paint(1));
  assert.notDeepEqual(paint(-1),paint(1));
});

test('Novel test pair and no duplicated training queries', () => {
  const records = P.replay([...'ABABABABA']);
  assert.equal(new Set(records.map(r=>r.id)).size,9);
  assert.ok(records.at(-1).test);
  assert.ok(records.slice(0,-1).every(r=>!r.test));
  for (const v of P.holdout) assert.ok(!P.samples.flat().some(t=>String(v)===String(t)));
  assert.equal(P.order().slice(0,8).filter(Boolean).length,4);
});

test('The first adaptive pair has the lowest absolute score difference remaining', () => {
  const history = P.replay(['A','B','A']);
  const margin = pair => Math.abs(P.predict(history,pair).margin);
  near(margin(P.next(history).pair), Math.min(...P.samples.slice(3).map(margin)));
});

test('Swapping sides and answers together preserves the fit', () => {
  const votes = [...'ABAABBAB'];
  const reverse = votes.map(answer=>answer==='B'?'A':'B');
  const a = P.replay(votes), b = P.replay(reverse, Array(8).fill(true));
  P.fit(a).w.forEach((v,i)=>near(v,P.fit(b).w[i]));
  const score = pair => P.predict(a,pair).margin;
  near(score(P.holdout),-score([...P.holdout].reverse()));
});

test('Passes and the ninth answer cannot train the model', () => {
  const history = P.replay([...'ABABABAB']);
  assert.deepEqual(P.fit(history),P.fit([...history,{choice:'pass'}]));
  const a = P.replay([...'ABABABABA']);
  const b = P.replay([...'ABABABABB']);
  assert.deepEqual(a.at(-1).prediction,b.at(-1).prediction);
  assert.deepEqual(P.fit(history),P.fit(b));
  assert.equal(a.at(-1).prediction.pick,'B');
});

test('Insufficient and single-side answers trigger abstention', () => {
  for (const vote of ['pass','A','B']) {
    const readout = P.replay(Array(9).fill(vote)).at(-1).prediction;
    assert.equal(readout.pick,'pass');
    assert.ok(readout.reason);
  }
  assert.throws(()=>P.replay(['C']));
  assert.throws(()=>P.replay(Array(10).fill('A')));
});

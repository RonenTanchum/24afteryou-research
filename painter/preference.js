'use strict';

// A pairwise logistic model for one viewer in one sitting.
// The first three comparisons isolate the axes. The remaining ones mix them.
// Each vector encodes separation, mid-stroke easing and a virtual paint load.
const Preference = (() => {
  const samples = [
    [[ 1, 0, 0], [-1, 0, 0]],
    [[ 0,-1, 0], [ 0, 1, 0]],
    [[ 0, 0,-1], [ 0, 0, 1]],
    [[ 1, 1,-1], [-1,-1, 1]],
    [[ 1,-1, 1], [-1, 1,-1]],
    [[-1, 1, 1], [ 1,-1,-1]],
    [[ 1, 1, 0], [ 0, 0, 1]],
    [[ 0, 1,-1], [ 1, 0, 0]],
    [[-1,-1, 0], [ 0, 1,-1]],
    [[ 0,-1, 1], [-1, 0, 0]],
    [[ 0, 0,-1], [-1, 1, 0]],
    [[ 1, 0, 1], [ 0,-1,-1]],
    [[ 0, 1, 1], [ 1,-1, 0]],
    [[-1, 0, 1], [ 1, 1, 0]],
    [[ 1,-1, 0], [-1, 1, 1]]
  ];
  // This pair uses values absent from the training set. Never fit on its answer.
  const holdout = [[.75,-.5,.25],[-.55,.85,-.4]];
  const trials = 8;
  const stimulus = ([s,r,q]) => ({
    separation: 7.5 + 1.7*s, relief: 1.6 + 1.6*r, charge: 0.58 + 0.4*q
  });
  const contrast = ([a,b]) => a.map((v,i) => v-b[i]);
  const dot = (a,b) => a.reduce((sum,v,i) => sum + v*b[i], 0);
  const logit = (weights, pair) => dot(weights, contrast(pair));
  const sigmoid = x => 1 / (1 + Math.exp(-x));

  // Minimise sum(logistic losses) + ||w||²/2 by full-batch descent.
  // Includes no intercept: swapping the two drawings reverses the log odds.
  function fit(history) {
    const rows = history.filter(row => row.choice !== 'pass' && !row.test);
    const w = [0,0,0];
    const step = 1 / (1 + rows.reduce((n,row) => {
      const d = contrast(row.pair);
      return n + .25 * dot(d,d);
    }, 0));
    for (let k=0; k<500; k++) {
      const gradient = w.slice(); // L2 penalty
      for (const {pair,choice} of rows) {
        const d = contrast(pair);
        const error = sigmoid(dot(w,d)) - Number(choice === 'A');
        d.forEach((v,i) => { gradient[i] += error*v; });
      }
      if (Math.hypot(...gradient) < 1e-9) break;
      gradient.forEach((g,i) => { w[i] -= step*g; });
    }
    return {w, count:rows.length};
  }

  // Choose the unused pair closest to indifference (maximum binary entropy).
  function select(history) {
    const {w} = fit(history);
    const used = new Set(history.map(row => row.id));
    if (history.length === trials) return {id:'held-out', pair:holdout, test:true};
    if (history.length > trials) throw Error('This sitting is complete.');
    let id = history.length;
    if (id >= 3) {
      const margin = i => Math.abs(logit(w,samples[i]));
      id = samples.map((_,i) => i).filter(i => !used.has(i))
        .sort((a,b) => margin(a)-margin(b) || a-b)[0];
    }
    return {id, pair:samples[id], test:false};
  }

  // Balance the number of reversals in the eight training trials. Store the
  // actual presentation order in the exported record, not a generator seed.
  function order() {
    const flips = Array.from({length:trials}, (_,i) => i < trials/2);
    for (let i=trials-1; i>0; i--) {
      const j = Math.floor(Math.random()*(i+1));
      [flips[i],flips[j]] = [flips[j],flips[i]];
    }
    return [...flips, Math.random() < .5];
  }
  function next(history, flips) {
    const trial = select(history);
    if (flips?.[history.length]) trial.pair = [...trial.pair].reverse();
    return trial;
  }

  function predict(history, pair) {
    const { w,count } = fit(history);
    const margin = logit(w,pair);
    // An illustrative dead band, not a calibrated confidence threshold.
    const sides = new Set(history.filter(r => !r.test && r.choice !== 'pass').map(r=>r.choice));
    const reason = count < 3 ? 'Fewer than three votes.' :
      sides.size < 2 ? 'All votes went to the same side.' :
      Math.abs(margin) < .15 ? 'The two scores were close.' : '';
    const pick = reason ? 'pass' : margin > 0 ? 'A' : 'B';
    return { w, count, margin, pick, reason };
  }

  function replay(answers, flips) {
    const history = [];
    for (const choice of answers) {
      if (!['A','B','pass'].includes(choice)) throw Error('Use A, B or pass.');
      const round = next(history, flips);
      const prediction = predict(history, round.pair);
      history.push({...round, prediction, choice});
    }
    return history;
  }
  return { stimulus, order, fit, next, predict, replay, trials, samples, holdout };
})();
if (typeof module !== 'undefined') module.exports = Preference;

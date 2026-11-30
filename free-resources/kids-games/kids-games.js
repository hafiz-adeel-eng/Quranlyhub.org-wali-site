/* QuranlyHub Kids' Games engine.
   14 game modes, 8 levels each (Level 1 easiest, Level 8 hardest).
   The player can JUMP to any level: level buttons 1-8 sit on every game
   card and inside every game. No level is locked. The last level played
   is remembered on the device (localStorage), along with best stars.
   Games test recognition. Correct pronunciation still needs a teacher
   who listens. Data comes from window.QH_GAMES_DATA (kids-games-data.js).
*/
(function () {
  'use strict';
  var D = window.QH_GAMES_DATA || {};
  var STORE_KEY = 'qh_games';
  var store = {};
  try { store = JSON.parse(localStorage.getItem(STORE_KEY) || '{}'); } catch (e) { store = {}; }
  function saveStore() {
    try { localStorage.setItem(STORE_KEY, JSON.stringify(store)); } catch (e) {}
  }
  function lastLevel(id) {
    return (store[id] && store[id].level) || 1;
  }
  function bestStars(id) {
    return (store[id] && store[id].stars) || 0;
  }

  function shuffle(a) {
    a = a.slice();
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }
  function sample(a, n) { return shuffle(a).slice(0, Math.min(n, a.length)); }
  function esc(s) {
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  var audio = new Audio();
  var audioBtn = null;
  function playAudio(src, btn) {
    if (audioBtn) audioBtn.classList.remove('playing');
    audio.src = src;
    audio.play();
    if (btn) { btn.classList.add('playing'); audioBtn = btn; audio.onended = function () { btn.classList.remove('playing'); }; }
  }

  /* ---------------- game definitions ---------------- */
  function mcqPool(items, level, easyFrac) {
    // Level 1 uses the easiest slice of the pool; higher levels use more.
    var n = items.length;
    var take = Math.max(4, Math.round(n * (easyFrac + (1 - easyFrac) * (level - 1) / 7)));
    return items.slice(0, take);
  }

  var GAMES = [
    { id: 'listen-letter', type: 'mcq', title: 'Suno aur Pehchano',
      build: function (level) {
        var pool = mcqPool(D.letters, level, 0.4);
        var qs = sample(pool, 4 + level).map(function (L) {
          var opts = shuffle([L].concat(sample(pool.filter(function (x) { return x.t !== L.t; }), 3)));
          return { prompt: { audio: L.audio, text: 'Tap the speaker, then pick the letter you heard.' },
                   options: opts.map(function (o) { return { html: '<span class="game-ar" lang="ar" dir="rtl">' + esc(o.t) + '</span>', correct: o.t === L.t }; }) };
        });
        return { questions: qs };
      } },
    { id: 'letter-blitz', type: 'blitz', title: 'Harf Pehchano: Letter Blitz',
      build: function (level) {
        var pool = mcqPool(D.letters, level, 0.4);
        var qs = sample(pool, 4 + level).map(function (L) {
          var opts = shuffle([L].concat(sample(pool.filter(function (x) { return x.t !== L.t; }), 3)));
          return { prompt: { html: '<span class="game-ar" lang="ar" dir="rtl">' + esc(L.t) + '</span><br>What is the name of this letter?' },
                   options: opts.map(function (o) { return { html: esc(o.name), correct: o.t === L.t }; }) };
        });
        return { questions: qs, seconds: 24 - 2 * level };
      } },
    { id: 'dots', type: 'mcq', title: 'Nuqte Wala Harf',
      build: function (level) {
        var pool = mcqPool(D.dots, level, 0.5);
        var qs = sample(pool, 4 + level).map(function (L) {
          var opts = shuffle([L].concat(sample(pool.filter(function (x) { return x.t !== L.t; }), 3)));
          return { prompt: { html: 'Which letter has ' + esc(L.dots) + '?' },
                   options: opts.map(function (o) { return { html: '<span class="game-ar" lang="ar" dir="rtl">' + esc(o.t) + '</span>', correct: o.t === L.t }; }) };
        });
        return { questions: qs };
      } },
    { id: 'harakat', type: 'mcq', title: 'Harakat Hunt',
      build: function (level) {
        var pool = mcqPool(D.harakat, level, 0.5);
        var qs = sample(pool, 4 + level).map(function (H) {
          var opts = shuffle(['Zabar', 'Zer', 'Pesh', 'Tanween']);
          return { prompt: { audio: H.audio, text: 'Tap the speaker. Which harakat do you hear?' },
                   options: opts.map(function (o) { return { html: esc(o), correct: o === H.kind }; }) };
        });
        return { questions: qs };
      } },
    { id: 'join', type: 'mcq', title: 'Jor Tor: Join the Letters',
      build: function (level) {
        var pool = mcqPool(D.joined, level, 0.5);
        var qs = sample(pool, 4 + level).map(function (J) {
          var opts = shuffle([J].concat(sample(pool.filter(function (x) { return x.t !== J.t; }), 3)));
          return { prompt: { html: 'Join these letters: <span class="game-ar" lang="ar" dir="rtl">' + esc(J.letters.join(' + ')) + '</span>' },
                   options: opts.map(function (o) { return { html: '<span class="game-ar" lang="ar" dir="rtl">' + esc(o.t) + '</span>', correct: o.t === J.t }; }) };
        });
        return { questions: qs };
      } },
    { id: 'memory', type: 'memory', title: 'Memory Match',
      build: function (level) {
        var pairs = sample(D.letters, Math.min(2 + level, 6)).map(function (L) {
          return { a: '<span class="game-ar" lang="ar" dir="rtl">' + esc(L.t) + '</span>', b: esc(L.name) };
        });
        return { pairs: pairs };
      } },
    { id: 'madd', type: 'mcq', title: 'Madd Pehchano',
      build: function (level) {
        var pool = mcqPool(D.madd, level, 0.5);
        var qs = sample(pool, 4 + level).map(function (M) {
          var opts = shuffle([M].concat(sample(D.leen, 3)));
          return { prompt: { html: 'Which one has a Madd letter? (It stretches long.)' },
                   options: opts.map(function (o) { return { html: '<span class="game-ar" lang="ar" dir="rtl">' + esc(o.t) + '</span>', correct: o.t === M.t }; }) };
        });
        return { questions: qs };
      } },
    { id: 'qalqalah', type: 'mcq', title: 'Qalqalah Sort',
      build: function (level) {
        var pool = mcqPool(D.letters, level, 0.5);
        var qs = sample(D.qalqalah, 4 + level > D.qalqalah.length ? D.qalqalah.length : 4 + level).map(function (Q) {
          var others = pool.filter(function (x) { return D.qalqalah.indexOf(x.t) < 0; });
          var opts = shuffle([Q].concat(sample(others, 3)));
          return { prompt: { html: 'Which letter bounces (Qalqalah)?' },
                   options: opts.map(function (o) { return { html: '<span class="game-ar" lang="ar" dir="rtl">' + esc(typeof o === 'string' ? o : o.t) + '</span>', correct: (typeof o === 'string' ? o : o.t) === Q }; }) };
        });
        return { questions: qs };
      } },
    { id: 'noon', type: 'mcq', title: 'Noon Sakinah Sort',
      build: function (level) {
        var pool = mcqPool(D.noon, level, 0.6);
        var qs = sample(pool, 4 + level).map(function (N) {
          var opts = shuffle(['Izhar', 'Idgham', 'Ikhfa', 'Iqlab']);
          return { prompt: { html: 'What is the rule in <span class="game-ar" lang="ar" dir="rtl">' + esc(N.w) + '</span>?' },
                   options: opts.map(function (o) { return { html: esc(o), correct: o === N.rule }; }) };
        });
        return { questions: qs };
      } },
    { id: 'dua', type: 'mcq', title: 'Dua Match',
      build: function (level) {
        var pool = mcqPool(D.duas, level, 0.6);
        var qs = sample(pool, 4 + level).map(function (U) {
          var opts = shuffle([U].concat(sample(pool.filter(function (x) { return x.d !== U.d; }), 3)));
          return { prompt: { html: 'When do we read: <strong>' + esc(U.d) + '</strong>?' },
                   options: opts.map(function (o) { return { html: esc(o.o), correct: o.d === U.d }; }) };
        });
        return { questions: qs };
      } },
    { id: 'wudu', type: 'order', title: 'Wudu Steps in Order',
      build: function (level) {
        var n = Math.min(3 + level, D.wudu.length);
        return { items: D.wudu.slice(0, n) };
      } },
    { id: 'salah', type: 'order', title: 'Salah Steps in Order',
      build: function (level) {
        var n = Math.min(3 + level, D.salah.length);
        return { items: D.salah.slice(0, n) };
      } },
    { id: 'names', type: 'mcq', title: '99 Names',
      build: function (level) {
        var pool = mcqPool(D.names, level, 0.5);
        var qs = sample(pool, 4 + level).map(function (N) {
          var opts = shuffle([N].concat(sample(pool.filter(function (x) { return x.n !== N.n; }), 3)));
          return { prompt: { html: 'What does <strong>' + esc(N.n) + '</strong> mean?' },
                   options: opts.map(function (o) { return { html: esc(o.m), correct: o.n === N.n }; }) };
        });
        return { questions: qs };
      } },
    { id: 'quran-quiz', type: 'mcq', title: 'Quran Quiz',
      build: function (level) {
        var pool = mcqPool(D.quiz, level, 0.6);
        var qs = sample(pool, 4 + level).map(function (Q) {
          var opts = shuffle(Q.opts.map(function (o, i) { return { html: esc(o), correct: i === Q.a }; }));
          return { prompt: { html: esc(Q.q) }, options: opts };
        });
        return { questions: qs };
      } }
  ];

  function gameById(id) {
    for (var i = 0; i < GAMES.length; i++) if (GAMES[i].id === id) return GAMES[i];
    return null;
  }

  /* ---------------- engine state ---------------- */
  var play = document.getElementById('game-play');
  var S = null; // {game, level, round, qi, score, timer}

  function starsFor(score, total) {
    var r = total ? score / total : 0;
    if (r >= 0.9) return 3;
    if (r >= 0.7) return 2;
    if (r >= 0.5) return 1;
    return 0;
  }
  function starsHtml(n) {
    var s = '';
    for (var i = 0; i < 3; i++) s += i < n ? '\u2605' : '\u2606';
    return s;
  }

  function headerHtml(game, level) {
    var btns = '';
    for (var l = 1; l <= 8; l++) {
      btns += '<button type="button" class="lvl-btn' + (l === level ? ' on' : '') + '" data-jump-level="' + l + '">' + l + '</button>';
    }
    return '<div class="game-play-head">' +
      '<h3>' + esc(game.title) + '</h3>' +
      '<p class="step-xofy">Level ' + level + ' of 8</p>' +
      '<div class="game-levels"><span>Jump to level:</span>' + btns + '</div>' +
      '<div class="stepbar"><div class="stepbar-track"><div class="stepbar-fill" id="game-progress" style="width:0%"></div></div>' +
      '<span class="stepbar-label" id="game-progress-label">0 of 0</span></div>' +
      '</div>';
  }

  function setProgress(done, total) {
    var f = document.getElementById('game-progress');
    var l = document.getElementById('game-progress-label');
    if (f) f.style.width = (total ? Math.round(done / total * 100) : 0) + '%';
    if (l) l.textContent = done + ' of ' + total;
  }

  function finish(score, total, note, forceStars, scoreLabel) {
    var stars = (typeof forceStars === 'number') ? forceStars : starsFor(score, total);
    var g = S.game;
    var prev = bestStars(g.id);
    if (stars > prev) { store[g.id] = store[g.id] || {}; store[g.id].stars = stars; saveStore(); }
    store[g.id] = store[g.id] || {}; store[g.id].level = S.level; saveStore();
    play.innerHTML = headerHtml(g, S.level) +
      '<div class="game-result"><div class="game-stars">' + starsHtml(stars) + '</div>' +
      '<p class="game-q">' + (scoreLabel || ('You scored ' + score + ' out of ' + total + '.')) + '</p>' +
      (note ? '<p>' + esc(note) + '</p>' : '') +
      '<p><button type="button" class="btn btn-gold" data-again="1">Play again</button> ' +
      '<button type="button" class="btn btn-ghost" data-close="1">Back to games</button></p></div>';
    play.querySelector('[data-again]').addEventListener('click', function () { startGame(g.id, S.level); });
    play.querySelector('[data-close]').addEventListener('click', function () { play.style.display = 'none'; play.innerHTML = ''; });
    bindJump();
    refreshCardStars();
  }

  function bindJump() {
    play.querySelectorAll('[data-jump-level]').forEach(function (b) {
      b.addEventListener('click', function () { startGame(S.game.id, parseInt(b.getAttribute('data-jump-level'), 10)); });
    });
  }

  function startGame(id, level) {
    var game = gameById(id);
    if (!game) return;
    level = Math.max(1, Math.min(8, level || 1));
    store[id] = store[id] || {}; store[id].level = level; saveStore();
    var round = game.build(level);
    S = { game: game, level: level, round: round, qi: 0, score: 0 };
    play.style.display = 'block';
    play.scrollIntoView({ behavior: 'smooth', block: 'start' });
    if (game.type === 'mcq' || game.type === 'blitz') renderMcq();
    else if (game.type === 'order') renderOrder();
    else if (game.type === 'memory') renderMemory();
  }

  /* ---------------- MCQ / Blitz ---------------- */
  var qTimer = null;
  function renderMcq() {
    var g = S.game, qs = S.round.questions, q = qs[S.qi];
    if (!q) { finish(S.score, qs.length); return; }
    var html = headerHtml(g, S.level);
    html += '<p class="game-q">' + (q.prompt.html || '') + '</p>';
    if (q.prompt.audio) {
      html += '<p><button type="button" class="btn btn-gold" id="game-hear">\u25b6 Hear it</button></p>';
    }
    if (g.type === 'blitz') html += '<p class="step-xofy" id="game-timer"></p>';
    html += '<div class="game-opts">';
    q.options.forEach(function (o, i) {
      var ar = /game-ar/.test(o.html) ? ' ar' : '';
      html += '<button type="button" class="game-opt' + ar + '" data-opt="' + i + '">' + o.html + '</button>';
    });
    html += '</div><p><button type="button" class="btn btn-ghost" data-close="1">Back to games</button></p>';
    play.innerHTML = html;
    setProgress(S.qi, qs.length);
    if (q.prompt.audio) {
      play.querySelector('#game-hear').addEventListener('click', function (e) { playAudio(q.prompt.audio, e.currentTarget); });
    }
    play.querySelector('[data-close]').addEventListener('click', function () { clearInterval(qTimer); play.style.display = 'none'; play.innerHTML = ''; });
    bindJump();
    var answered = false;
    var opts = play.querySelectorAll('[data-opt]');
    function answer(i, timedOut) {
      if (answered) return;
      answered = true;
      clearInterval(qTimer);
      var ok = !timedOut && q.options[i].correct;
      opts.forEach(function (b, j) {
        b.disabled = true;
        if (q.options[j].correct) b.classList.add('correct');
        else if (j === i && !ok) b.classList.add('wrong');
      });
      if (ok) S.score++;
      setTimeout(function () { S.qi++; renderMcq(); }, 1100);
    }
    opts.forEach(function (b, i) { b.addEventListener('click', function () { answer(i, false); }); });
    if (g.type === 'blitz') {
      var left = S.round.seconds;
      var tEl = document.getElementById('game-timer');
      tEl.textContent = left + ' seconds left';
      qTimer = setInterval(function () {
        left--;
        if (left <= 0) { clearInterval(qTimer); answer(-1, true); return; }
        tEl.textContent = left + ' seconds left';
      }, 1000);
    }
  }

  /* ---------------- Order ---------------- */
  function renderOrder() {
    var g = S.game, items = S.round.items;
    var shuffled = shuffle(items.map(function (t, i) { return { t: t, i: i }; }));
    var picked = [];
    var html = headerHtml(g, S.level);
    html += '<p class="game-q">Tap the steps in the right order, from first to last.</p>';
    html += '<div class="game-order" id="order-pick"></div>';
    html += '<p><strong>Your order:</strong></p><ol id="order-ans"></ol>';
    html += '<p><button type="button" class="btn btn-gold" id="order-check">Check my order</button> ' +
            '<button type="button" class="btn btn-ghost" data-close="1">Back to games</button></p>';
    play.innerHTML = html;
    setProgress(0, items.length);
    play.querySelector('[data-close]').addEventListener('click', function () { play.style.display = 'none'; play.innerHTML = ''; });
    bindJump();
    var pickBox = play.querySelector('#order-pick');
    var ansBox = play.querySelector('#order-ans');
    shuffled.forEach(function (it) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'game-order-item';
      b.textContent = it.t;
      b.addEventListener('click', function () {
        if (b.disabled) return;
        b.disabled = true; b.classList.add('picked');
        picked.push(it);
        var li = document.createElement('li');
        li.textContent = it.t;
        ansBox.appendChild(li);
        setProgress(picked.length, items.length);
      });
      pickBox.appendChild(b);
    });
    play.querySelector('#order-check').addEventListener('click', function () {
      if (picked.length !== items.length) { alert('Tap all the steps first, in order.'); return; }
      var score = 0;
      picked.forEach(function (it, i) { if (it.i === i) score++; });
      finish(score, items.length, 'The right order is: ' + items.join(' \u2192 ') + '.');
    });
  }

  /* ---------------- Memory ---------------- */
  function renderMemory() {
    var g = S.game, pairs = S.round.pairs;
    var cards = [];
    pairs.forEach(function (p, i) {
      cards.push({ pair: i, html: p.a });
      cards.push({ pair: i, html: p.b });
    });
    cards = shuffle(cards);
    var moves = 0, matched = 0, open = [];
    var html = headerHtml(g, S.level);
    html += '<p class="game-q">Flip the cards and match each letter with its name.</p>';
    html += '<div class="game-board" id="mem-board"></div>';
    html += '<p class="step-xofy" id="mem-moves">Moves: 0</p>';
    html += '<p><button type="button" class="btn btn-ghost" data-close="1">Back to games</button></p>';
    play.innerHTML = html;
    setProgress(0, pairs.length);
    play.querySelector('[data-close]').addEventListener('click', function () { play.style.display = 'none'; play.innerHTML = ''; });
    bindJump();
    var board = play.querySelector('#mem-board');
    cards.forEach(function (c) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'game-cardflip';
      b.innerHTML = '?';
      b.addEventListener('click', function () {
        if (b.classList.contains('matched') || b.textContent !== '?' || open.length >= 2) return;
        b.innerHTML = c.html;
        open.push({ b: b, pair: c.pair });
        if (open.length === 2) {
          moves++;
          play.querySelector('#mem-moves').textContent = 'Moves: ' + moves;
          if (open[0].pair === open[1].pair) {
            open.forEach(function (o) { o.b.classList.add('matched'); });
            matched++;
            setProgress(matched, pairs.length);
            open = [];
            if (matched === pairs.length) {
              var par = pairs.length * 2;
              var stars = moves <= par ? 3 : moves <= par + 2 ? 2 : 1;
              finish(0, 0, null, stars, 'Matched all ' + pairs.length + ' pairs in ' + moves + ' moves.');
            }
          } else {
            var a = open[0], d = open[1];
            open = [];
            setTimeout(function () { a.b.innerHTML = '?'; d.b.innerHTML = '?'; }, 800);
          }
        }
      });
      board.appendChild(b);
    });
  }

  /* ---------------- hub wiring ---------------- */
  function refreshCardStars() {
    document.querySelectorAll('[data-game-card]').forEach(function (card) {
      var id = card.getAttribute('data-game-card');
      var el = card.querySelector('.game-best');
      if (el) {
        var s = bestStars(id);
        el.textContent = s ? 'Best: ' + starsHtml(s) : 'Not played yet';
      }
      var lv = card.querySelector('[data-play-game]');
      if (lv) lv.setAttribute('data-level', String(lastLevel(id)));
    });
  }

  document.querySelectorAll('[data-play-game]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var id = btn.getAttribute('data-play-game');
      var lvl = parseInt(btn.getAttribute('data-level') || '1', 10);
      startGame(id, lvl);
    });
  });
  document.querySelectorAll('[data-game-level]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      startGame(btn.getAttribute('data-game-level'), parseInt(btn.getAttribute('data-level'), 10));
    });
  });
  refreshCardStars();
})();

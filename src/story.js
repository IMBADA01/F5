
/* 6rmo7KeQ 카카오톡 메시지 연출 */
window.setup = window.setup || {};

setup.initF5Chat = function () {
  const scene = document.querySelector(".f5-chat-scene");
  if (!scene) return;

  const area = scene.querySelector("#f5-chat-messages");
  const button = scene.querySelector("#f5-chat-next");
  const hint = scene.querySelector("#f5-chat-hint");
  const cont = document.getElementById("f5-chat-continue"); /* 2026-11-14: 다음 이야기 */

  const messages = [
    {
      sender: "친구2",
      side: "friend",
      text: "6re4656Y7IScIOyWtOuWu+qyjCDtlaDqsbDslbw/"
    },
    {
      sender: "나",
      side: "me",
      text: "64SI6rCAIOuovOyggCDsoJHqt7ztlbTspJg="
    },
    {
      sender: "친구2",
      side: "friend",
      text: "64K06rCAPw=="
    },
    {
      sender: "나",
      side: "me",
      text: "7JW8IOyeoOq5kOunjA=="
    }
  ];

  let step = 0;
  let busy = false;

  function addMessage(sender, side, content) {
    const wrapper = document.createElement("div");
    wrapper.className = "f5-chat-message " + side;

    const name = document.createElement("div");
    name.className = "f5-chat-sender";
    name.textContent = sender;

    const bubble = document.createElement("div");
    bubble.className = "f5-chat-bubble";
    bubble.textContent = content;

    wrapper.appendChild(name);
    wrapper.appendChild(bubble);
    area.appendChild(wrapper);
    setup.sfx.play(side === "me" ? "send" : "receive");

    area.scrollTop = area.scrollHeight;
  }

  button.addEventListener("click", function () {
    if (busy) return;

    if (step < messages.length) {
      const message = messages[step];

      addMessage(
        message.sender,
        message.side,
        message.text
      );

      step++;

      if (step === messages.length) {
        busy = true;
        button.disabled = true;
        hint.textContent = "…";

        setTimeout(function () {
          if (!scene.isConnected) return;

          area.classList.add("f5-chat-vanish");

          setTimeout(function () {
            if (!scene.isConnected) return;

            area.replaceChildren();
            area.classList.remove("f5-chat-vanish");

            button.disabled = false;
            button.textContent = "다시 화면을 누른다";
            hint.textContent = "대화 기록이 사라졌다.";
            busy = false;
          }, 600);
        }, 850);
      }

      return;
    }

    if (step === messages.length) {
      addMessage("친구2", "friend", "왜?");
      step++;
      button.disabled = true;
      button.textContent = "대화가 멈췄다";
      hint.textContent = "";
      if (cont) cont.hidden = false; /* 2026-11-14 */
    }
  });
};


/* 나방 발생 노드 */

setup.initMothScene = function () {
  const scene = document.querySelector(".moth-scene");
  if (!scene) return;

  /* 진동 소리: CSS 진동(.moth-phone, 1.8초 주기)과 시작 시각을 맞춘다.
     단계: 크게 → (「…집어던지고」 문장에 닿으면) 멀리서 먹먹하게 → (「세수라도…」 문장에 닿으면) 멈춤.
     화면이 커서 문장이 처음부터 보여도 각 단계는 최소 한 주기(1.8초)씩 유지한다. */
  const phone = scene.querySelector(".moth-phone");
  if (phone) {
    phone.style.animation = "none"; void phone.offsetWidth; phone.style.animation = "";
    const CYCLE = 1800;
    const paras = scene.querySelectorAll(".moth-narration p");
    const seen = [false, false];
    let io = null;
    if ("IntersectionObserver" in window && paras.length >= 2) {
      io = new IntersectionObserver(function (ents) {
        ents.forEach(function (e) {
          if (!e.isIntersecting) return;
          if (e.target === paras[0]) seen[0] = true;
          if (e.target === paras[1]) seen[1] = true;
        });
      }, { threshold: 0.6 });
      io.observe(paras[0]); io.observe(paras[1]);
    }
    let stage = 0, stageAt = Date.now();         /* 0 크게, 1 먹먹, 2 멈춤 */
    const timer = setInterval(cycle, CYCLE);
    function stop() { clearInterval(timer); if (io) io.disconnect(); }
    function cycle() {
      if (!scene.isConnected) { stop(); return; }
      const held = Date.now() - stageAt >= CYCLE - 100;
      if (stage === 0 && seen[0] && held) { stage = 1; stageAt = Date.now(); }
      else if (stage === 1 && seen[1] && held) { stage = 2; stageAt = Date.now(); }
      if (stage === 2) { phone.classList.add("is-still"); stop(); return; }
      setup.sfx.buzz(0, 0.48, stage === 1);
      setup.sfx.buzz(0.62, 0.48, stage === 1);
      if (stage === 1) phone.classList.add("is-far");
    }
    cycle();
    jQuery(document).one(":passageinit", stop);
  }

  const button = scene.querySelector("#moth-mirror-button");
  const reveal = scene.querySelector("#moth-mirror-reveal");

  if (!button || !reveal) return;

  button.addEventListener("click", function () {
    reveal.hidden = false;
    button.hidden = true;

    setTimeout(function () {
      if (!scene.isConnected) return;

      reveal.scrollIntoView({
        behavior: "smooth",
        block: "center"
      });
    }, 100);
  }, { once: true });
};


/* ═════════ 2026-11-14 추가 ═════════ */

/* 이67OA: 노션 대사. [화자, 대사, 출력 전 지연(ms)] — 화면을 누를 때마다 한 줄씩 출력 */
setup.initJiaScene = function () {
  const scene = document.querySelector("#f5-jia-messages");
  const button = document.getElementById("f5-jia-next");
  const hint = document.getElementById("f5-jia-hint");
  const cont = document.getElementById("f5-jia-continue");
  const phone = document.getElementById("f5-jia-phone");
  if (!scene || !button || !phone) return;

  const lines = [
    ["나", "방금 그 문자 뭐야?"],
    ["지아", "무슨 문자?"],
    ["나", "그 영어같은거"],
    ["지아", "영어? 난 너가 먼저 연락한 거처럼 보였는데?"],
    ["나", "뭔 소리야. 네가 먼저 카톡 보낸거 같던데"],
    ["지아", "아무튼 5시에 뭔 문자야"],
    ["지아", "나한테 관심있냐?", 700],
    ["나", "술 마셨냐"],
    ["지아", "뭐래"],
    ["지아", "아무튼 잘거야", 1000]
  ];
  let i = 0;
  let busy = false;

  button.addEventListener("click", function () {
    if (busy) return;

    if (i === lines.length) {            /* 마지막: 휴대폰 화면 암전 */
      phone.classList.add("f5-screen-off");
      button.hidden = true;
      hint.textContent = "화면이 꺼졌다.";
      if (cont) cont.hidden = false;
      return;
    }

    const line = lines[i++];
    busy = true;
    button.disabled = true;

    setTimeout(function () {
      if (!scene.isConnected) return;

      const row = document.createElement("div");
      row.className = "f5-chat-message " + (line[0] === "나" ? "me" : "friend");

      const name = document.createElement("div");
      name.className = "f5-chat-sender";
      name.textContent = line[0];

      const bubble = document.createElement("div");
      bubble.className = "f5-chat-bubble";
      bubble.textContent = line[1];

      row.append(name, bubble);
      scene.append(row);
      scene.scrollTop = scene.scrollHeight;
      setup.sfx.play(line[0] === "나" ? "send" : "receive");

      busy = false;
      button.disabled = false;
      if (i === lines.length) button.textContent = "화면을 누른다";
    }, line[2] || 0);
  });
};

/* NO ANSWER: 노션 기준 — 한 글자씩(1초 안에) 출력 → 4초 후 사라짐 → 다음 문장.
   마지막 문장 1초 후 사라지고 GIF(없으면 F5 로고)를 보여준 뒤 자동으로 "계속되는 알람음"으로 이동 */
setup.initNoAnswer = function () {
  const scene = document.getElementById("f5-noanswer");
  const line = document.getElementById("f5-noanswer-line");
  const end = document.getElementById("f5-noanswer-end");
  if (!scene || !line || !end) return;

  const steps = [
    { text: "이렇게 빨리 붕괴될 줄은 몰랐는데", hold: 4000 },
    { text: "좀 주변에 주의를 기울여봐", hold: 4000 },
    { text: "7J2066CI6rek65+sCg==", hold: 1000 }
  ];
  const TYPE_MS = 1000;       /* 한 문장이 모두 나타나는 데 걸리는 시간 */
  const END_MS = 2000;        /* GIF 재생 시간 (움짤.gif 원본을 넣으면 그 길이에 맞출 것) */

  function alive() { return scene.isConnected; }

  function run(n) {
    if (!alive()) return;
    if (n >= steps.length) {
      line.textContent = "";
      end.hidden = false;
      setTimeout(function () {
        if (alive()) Engine.play("계속되는 알람음");
      }, END_MS);
      return;
    }
    const step = steps[n];
    const chars = Array.from(step.text);
    const gap = TYPE_MS / chars.length;
    line.textContent = "";
    chars.forEach(function (ch, k) {
      setTimeout(function () {
        if (alive()) line.textContent += ch;
      }, gap * k);
    });
    setTimeout(function () {
      if (!alive()) return;
      line.textContent = "";
      run(n + 1);
    }, TYPE_MS + step.hold);
  }

  setTimeout(function () { run(0); }, 300);
};


/* ANSWER: 노션 대사. 선택지를 누르면 내 말풍선이 나오고, 이어서 2COst가 한 줄씩 답한다.
   (한 단계 안에서 어느 선택지를 골라도 같은 답이 나온다) */
setup.initAnswerScene = function () {
  const box = document.getElementById("f5-answer-messages");
  const opts = document.getElementById("f5-answer-options");
  const cont = document.getElementById("f5-answer-continue");
  if (!box || !opts) return;

  const WHO = "2COst";
  const GAP = 700;                                  /* 답장 사이 간격(ms): 노션에 시간 명시 없음 */
  const steps = [
    { options: ["누구세요?"],
      replies: ["아 잘못 쳤었네.", "이현 맞지?"] },
    { options: ["잘못 연락하셨어요", "네 맞아요"],
      replies: ["어차피 이현인거 알고 연락했어", "아무일도 없었어?"] },
    { options: ["?"],
      replies: ["없었나보네", "조심해", "한 명 뿐이니까"] }
  ];

  function alive() { return box.isConnected; }

  function add(kind, text) {
    const row = document.createElement("div");
    if (kind === "system") {
      row.className = "f5-chat-system";
      row.textContent = text;
    } else {
      row.className = "f5-chat-message " + (kind === "me" ? "me" : "friend");
      const name = document.createElement("div");
      name.className = "f5-chat-sender";
      name.textContent = kind === "me" ? "나" : WHO;
      const bubble = document.createElement("div");
      bubble.className = "f5-chat-bubble";
      bubble.textContent = text;
      row.append(name, bubble);
    }
    box.append(row);
    box.scrollTop = box.scrollHeight;
    if (kind === "me") setup.sfx.play("send");
    else if (kind !== "system") setup.sfx.play("receive");
  }

  function showOptions(n) {
    opts.textContent = "";
    steps[n].options.forEach(function (label) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "f5-chat-option";
      b.textContent = label;
      b.addEventListener("click", function () { choose(n, label); });
      opts.append(b);
    });
  }

  function choose(n, label) {
    opts.querySelectorAll("button").forEach(function (b) { b.disabled = true; });
    add("me", label);
    opts.textContent = "";
    let i = 0;
    (function next() {
      if (!alive()) return;
      if (i < steps[n].replies.length) {
        setTimeout(function () {
          if (!alive()) return;
          add("friend", steps[n].replies[i++]);
          next();
        }, GAP);
      } else if (n + 1 < steps.length) {
        showOptions(n + 1);
      } else {
        setTimeout(function () {
          if (!alive()) return;
          add("system", WHO + "님이 나갔습니다");
          if (cont) cont.hidden = false;
        }, GAP);
      }
    })();
  }

  add("friend", "dlgus akwwl?");       /* CONNECT에서 도착했던 메시지 */
  showOptions(0);
};

/* ═════════ 카톡 효과음 (2026-11-14) ═════════
   setup.sfx.play("receive" | "send")
   - src/assets/sfx/receive.*, send.* 파일이 있으면 build.py 가 setup.sfxFiles 로 넣어 그 파일을 재생한다.
   - 없으면 WebAudio 로 만든 합성음을 낸다.
   - 화면 왼쪽 아래 버튼으로 켜기/끄기. 선택은 localStorage 에 저장(실패해도 동작). */
setup.sfx = (function () {
  let on = true;
  try { if (localStorage.getItem("f5-sfx") === "off") on = false; } catch (e) {}

  let ctx = null;
  const cache = {};

  function audioCtx() {
    if (!ctx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return null;
      ctx = new AC();
    }
    if (ctx.state === "suspended") ctx.resume();
    return ctx;
  }

  function tone(c, freq, start, dur, vol, type) {
    const o = c.createOscillator();
    const g = c.createGain();
    o.type = type || "sine";
    o.frequency.setValueAtTime(freq, start);
    g.gain.setValueAtTime(0.0001, start);
    g.gain.exponentialRampToValueAtTime(vol, start + 0.008);
    g.gain.exponentialRampToValueAtTime(0.0001, start + dur);
    o.connect(g); g.connect(c.destination);
    o.start(start); o.stop(start + dur + 0.02);
  }

  const synth = {
    receive: function (c) {            /* 까-똑: 높은 두 음 */
      const t = c.currentTime;
      tone(c, 1318.5, t,        0.11, 0.18, "triangle");
      tone(c, 1760.0, t + 0.09, 0.20, 0.18, "triangle");
    },
    send: function (c) {               /* 툭: 짧고 낮은 소리 */
      const t = c.currentTime;
      tone(c, 523.3, t,        0.09, 0.14, "sine");
      tone(c, 392.0, t + 0.03, 0.10, 0.08, "sine");
    }
  };

  function play(name) {
    if (!on) return;
    try {
      const files = setup.sfxFiles || {};
      if (files[name]) {
        const a = cache[name] || (cache[name] = new Audio(files[name]));
        a.currentTime = 0;
        a.volume = 0.6;
        const p = a.play();
        if (p && p.catch) p.catch(function () {});
        return;
      }
      const c = audioCtx();
      if (c && synth[name]) synth[name](c);
    } catch (e) { /* 소리 실패는 이야기 진행을 막지 않는다 */ }
  }

  function paint(btn) {
    btn.textContent = on ? "🔊" : "🔇";
    btn.setAttribute("aria-label", on ? "효과음 끄기" : "효과음 켜기");
    btn.title = on ? "효과음 끄기" : "효과음 켜기";
  }

  function ensureButton() {
    if (document.getElementById("f5-sound-toggle")) return;
    const btn = document.createElement("button");
    btn.id = "f5-sound-toggle";
    btn.type = "button";
    paint(btn);
    btn.addEventListener("click", function () {
      on = !on;
      try { localStorage.setItem("f5-sfx", on ? "on" : "off"); } catch (e) {}
      paint(btn);
      if (on) play("receive");        /* 켤 때 한 번 들려줌(자동재생 허용 겸용) */
    });
    document.body.appendChild(btn);
  }

  jQuery(document).on(":passagedisplay", ensureButton);

  /* 진동 소리: 낮은 톱니파를 빠르게 끊어 울리는 "드르르르" (책상 위 폰 느낌).
     start 초 뒤부터 dur 초 동안. 파일 src/assets/sfx/vibrate.* 가 있으면 그걸 대신 재생. */
  function buzz(start, dur, far) {
    if (!on) return;
    try {
      const files = setup.sfxFiles || {};
      if (files.vibrate) {
        setTimeout(function () {
          if (!on) return;
          const a = cache.vibrate || (cache.vibrate = new Audio(files.vibrate));
          a.currentTime = 0; a.volume = far ? 0.2 : 0.6;
          const p = a.play(); if (p && p.catch) p.catch(function () {});
        }, start * 1000);
        return;
      }
      const c = audioCtx(); if (!c) return;
      /* 브라우저가 소리 엔진을 아직 '정지(suspended)' 상태로 두고 있으면 예약하지 않는다.
         (정지 중엔 시계가 멈춰 있어서, 쌓인 예약이 깨어나는 순간 한꺼번에 터져 아주 큰 소리가 난다) */
      if (c.state !== "running") return;
      const t0 = c.currentTime + start, t1 = t0 + dur;
      const osc = c.createOscillator(), osc2 = c.createOscillator();
      osc.type = "sawtooth";  osc.frequency.setValueAtTime(150, t0);
      osc2.type = "square";   osc2.frequency.setValueAtTime(75, t0);
      const lp = c.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = far ? 210 : 520; lp.Q.value = 2;       /* far: 멀리서 먹먹하게 */
      const am = c.createGain(); am.gain.value = 0.5;             /* 떨림(진폭 변조) */
      const lfo = c.createOscillator(); lfo.type = "square"; lfo.frequency.setValueAtTime(32, t0);
      const lfoDepth = c.createGain(); lfoDepth.gain.value = 0.5;
      lfo.connect(lfoDepth); lfoDepth.connect(am.gain);
      const env = c.createGain();
      env.gain.setValueAtTime(0.0001, t0);
      const peak = far ? 0.06 : 0.22;
      env.gain.exponentialRampToValueAtTime(peak, t0 + 0.04);
      env.gain.setValueAtTime(peak, t1 - 0.06);
      env.gain.exponentialRampToValueAtTime(0.0001, t1);
      osc.connect(lp); osc2.connect(lp); lp.connect(am); am.connect(env); env.connect(c.destination);
      [osc, osc2, lfo].forEach(function (n) { n.start(t0); n.stop(t1 + 0.05); });
    } catch (e) { /* 소리 실패는 이야기 진행을 막지 않는다 */ }
  }

  return { play: play, buzz: buzz, isOn: function () { return on; } };
})();


/* ═════════ 오리지널 / 색 다른 것 / OriGin@L? / @nothEr? 연출 (2026-11-18) ═════════ */

/* 문구 도배 → 글리치 → 이동 */
setup.f5SpamTo = function (phrase, target) {
  if (document.getElementById("f5-spam")) return;
  const ov = document.createElement("div");
  ov.id = "f5-spam";
  ov.setAttribute("aria-hidden", "true");
  document.body.appendChild(ov);
  let n = 0;
  const filler = setInterval(function () {
    for (let k = 0; k < 3; k++) {
      const s = document.createElement("span");
      s.textContent = phrase;
      s.style.fontSize = (14 + Math.random() * 34).toFixed(0) + "px";
      s.style.opacity = (0.35 + Math.random() * 0.65).toFixed(2);
      s.style.left = (Math.random() * 90 - 5).toFixed(1) + "%";
      s.style.top = (Math.random() * 100).toFixed(1) + "%";
      ov.appendChild(s);
    }
    if (++n >= 40) clearInterval(filler);
  }, 45);
  setTimeout(function () { ov.classList.add("glitch"); }, 1100);
  setTimeout(function () {
    clearInterval(filler);
    Engine.play(target);
    setTimeout(function () { ov.remove(); }, 80);
  }, 2600);
};

/* "과자에 손을 뻗는다." 버튼 */
setup.initReach = function () {
  const b = document.getElementById("f5-reach");
  if (!b) return;
  b.addEventListener("click", function () {
    b.disabled = true;
    setup.f5SpamTo(b.dataset.text, b.dataset.next);
  });
};

/* 긁어야 보이는 글: 캔버스 덮개를 지운다 */
setup.initScratch = function () {
  const box = document.getElementById("f5-scratch");
  if (!box) return;
  const cv = box.querySelector("canvas");
  const hint = box.querySelector(".f5-scratch-hint");
  const r = box.getBoundingClientRect();
  const d = window.devicePixelRatio || 1;
  cv.width = Math.max(1, Math.round(r.width * d));
  cv.height = Math.max(1, Math.round(r.height * d));
  const c = cv.getContext("2d");
  c.setTransform(d, 0, 0, d, 0, 0);
  const g = c.createLinearGradient(0, 0, r.width, r.height);
  g.addColorStop(0, "#8d97a6"); g.addColorStop(0.5, "#b6bfcc"); g.addColorStop(1, "#7b8594");
  c.fillStyle = g;
  c.fillRect(0, 0, r.width, r.height);
  for (let i = 0; i < 320; i++) {
    c.fillStyle = "rgba(255,255,255," + (Math.random() * 0.2).toFixed(2) + ")";
    c.fillRect(Math.random() * r.width, Math.random() * r.height, 2, 2);
  }
  c.globalCompositeOperation = "destination-out";
  c.lineWidth = 44;
  c.lineCap = "round";
  c.lineJoin = "round";

  let last = null;
  function pt(e) {
    const b = cv.getBoundingClientRect();
    return [e.clientX - b.left, e.clientY - b.top];
  }
  function draw(e) {
    const p = pt(e);
    c.beginPath();
    c.moveTo(last ? last[0] : p[0], last ? last[1] : p[1]);
    c.lineTo(p[0] + 0.01, p[1]);
    c.stroke();
    last = p;
    if (hint) hint.style.opacity = "0";
  }
  cv.addEventListener("pointerdown", function (e) { cv.setPointerCapture(e.pointerId); last = null; draw(e); });
  cv.addEventListener("pointermove", function (e) { if (last) draw(e); });
  function end() { last = null; }
  cv.addEventListener("pointerup", end);
  cv.addEventListener("pointercancel", end);
};

/* 오리지널 / 색 다른 것: 이어폰 줍기 → 매대 → 둘러보기 */
setup.initPickupScene = function () {
  const $ = function (id) { return document.getElementById(id); };
  const btn = $("f5-earbud-btn"), after = $("f5-pickup-after"), look = $("f5-look-btn"),
        stage = $("f5-look-stage"), img = $("f5-look-img"), who = $("f5-who");
  if (!btn || !after || !look || !stage || !img || !who) return;

  btn.addEventListener("click", function () {
    btn.classList.add("gone");
    setTimeout(function () { btn.remove(); after.hidden = false; }, 450);
  });

  look.addEventListener("click", function () {
    look.disabled = true;
    stage.hidden = false;
    /* 왼쪽에서 오른쪽으로 1초 안에 훑고, 이어서 전체 이미지를 보여준다 */
    const pan = img.animate(
      [{ transform: "scale(1.9)", transformOrigin: "0% 50%" }, { transform: "scale(1.9)", transformOrigin: "100% 50%" }],
      { duration: 1000, easing: "linear", fill: "forwards" });
    pan.onfinish = function () {
      const full = img.animate(
        [{ transform: "scale(1.9)", transformOrigin: "100% 50%" }, { transform: "scale(1)", transformOrigin: "50% 50%" }],
        { duration: 700, easing: "ease-in-out", fill: "forwards" });
      full.onfinish = function () { who.hidden = false; };
    };
  });
};


/* ═════════ 2026-12-01: 김민규 최신 대본(HWP) 후속 유닛 연출 ═════════ */

/* 화면 전체 글리치 (ms 뒤에 done 실행) */
setup.f5Glitch = function (ms, done) {
  let ov = document.getElementById("f5-glitch-ov");
  if (!ov) { ov = document.createElement("div"); ov.id = "f5-glitch-ov"; ov.setAttribute("aria-hidden", "true"); document.body.appendChild(ov); }
  ov.className = "on";
  setTimeout(function () {
    ov.remove();
    if (done) done();
  }, ms);
};

/* 카톡 대화 흐름(연결 / UnConnect / 패러독스) — 선택지를 누르면 내 말풍선, 이어서 상대 답장 */
setup.flows = {
  yeongyeol: {
    who: "2COst", init: ["큰일났네"],
    steps: [
      { opts: ["?"], replies: ["이거 빨리 안하면 큰일나겠어"] },
      { opts: ["그니까 뭐가"], replies: [] },
      { opts: ["애초에 누군데"], od: 300,                         /* 문자 출력 0.3초 후 버튼 출력 */
        replies: ["당장 박현준한테 연락해.", { t: "아직 걔는 멀쩡하니까", d: 500 }] }
    ]
  },
  unconnect: {
    who: "지아", init: ["야. 자냐?"],
    steps: [
      { opts: ["뭐야. 너였냐?"], replies: ["뭐가?"] },
      { opts: ["아까부터 메시지 보내던거."], replies: ["…나 아닌데?"] },
      { opts: ["그래서 무슨 일인데?"], replies: ["나 진짜 고민되는 일 있는데 상담 좀 해주면 안돼?"] },
      { opts: ["연애 상담이라도 되냐?"],
        replies: [{ t: "...", typing: true, hold: 1000 }, { t: "아니야.", d: 100 }, "직접 얼굴 보면서 얘기하자.", "제발."] }
    ]
  },
  paradox: {
    who: "지아", init: [],
    steps: [
      { opts: ["화면을 누른다."], silent: true,
        replies: [{ photo: true, d: 300 }, { t: "3분 전에 찍은거야." }, "여기까지.", { sys: "지아님이 나갔습니다" }] }
    ]
  }
};

setup.initFlow = function () {
  const root = document.getElementById("f5-flow");
  if (!root) return;
  const cfg = setup.flows[root.dataset.flow];
  const box = document.getElementById("f5-flow-messages");
  const opts = document.getElementById("f5-flow-options");
  const done = document.getElementById("f5-flow-done");
  if (!cfg || !box || !opts) return;
  const GAP = 700;
  const alive = function () { return box.isConnected; };

  function add(kind, text, extra) {
    const row = document.createElement("div");
    if (kind === "system") {
      row.className = "f5-chat-system"; row.textContent = text;
    } else {
      row.className = "f5-chat-message " + (kind === "me" ? "me" : "friend");
      const name = document.createElement("div");
      name.className = "f5-chat-sender"; name.textContent = kind === "me" ? "나" : cfg.who;
      const bubble = document.createElement("div");
      bubble.className = "f5-chat-bubble" + (extra && extra.photo ? " f5-photo-bubble" : "");
      if (extra && extra.photo) {
        const src = document.getElementById("f5-flow-photo");
        if (src && src.getAttribute("src")) {
          const im = document.createElement("img"); im.src = src.getAttribute("src");
          im.alt = "지아가 보낸 사진: 밤길을 걷는 뒷모습"; im.className = "f5-chat-photo";
          bubble.classList.remove("f5-photo-bubble"); bubble.classList.add("f5-has-photo"); bubble.appendChild(im);
        } else bubble.textContent = "[사진 — 이미지 미제공]";
      } else bubble.textContent = text;
      row.append(name, bubble);
    }
    box.append(row);
    box.scrollTop = box.scrollHeight;
    if (kind === "me") setup.sfx.play("send"); else if (kind !== "system") setup.sfx.play("receive");
    return row;
  }

  function showOptions(n) {
    const st = cfg.steps[n];
    setTimeout(function () {
      if (!alive()) return;
      opts.textContent = "";
      st.opts.forEach(function (label) {
        const b = document.createElement("button");
        b.type = "button"; b.className = "f5-chat-option"; b.textContent = label;
        b.addEventListener("click", function () { choose(n, label); });
        opts.append(b);
      });
    }, st.od || 0);
  }

  function choose(n, label) {
    opts.querySelectorAll("button").forEach(function (b) { b.disabled = true; });
    if (!cfg.steps[n].silent) add("me", label);
    opts.textContent = "";
    const reps = cfg.steps[n].replies.map(function (r) { return typeof r === "string" ? { t: r } : r; });
    let i = 0;
    (function next() {
      if (!alive()) return;
      if (i < reps.length) {
        const r = reps[i++];
        setTimeout(function () {
          if (!alive()) return;
          if (r.sys) { add("system", r.sys); next(); }
          else if (r.photo) { add("friend", "", { photo: true }); next(); }
          else if (r.typing) {
            const row = add("friend", r.t);
            setTimeout(function () { row.remove(); next(); }, r.hold || 1000);
          } else { add("friend", r.t); next(); }
        }, r.d === undefined ? GAP : r.d);
      } else if (n + 1 < cfg.steps.length) {
        showOptions(n + 1);
      } else if (done) {
        setTimeout(function () { if (alive()) done.hidden = false; }, GAP / 2);
      }
    })();
  }

  function start() {
    cfg.init.forEach(function (t) { add("friend", t); });
    showOptions(0);
  }

  if (root.dataset.defer) {                         /* UnConnect: 뒤집힌 휴대폰을 눌러야 시작 */
    const flip = document.getElementById("f5-flip-btn");
    const phone = document.getElementById("f5-flow-phone");
    const hint = document.getElementById("f5-flip-hint");
    flip.addEventListener("click", function () {
      phone.classList.remove("f5-flipped");
      if (hint) hint.hidden = true;
      flip.disabled = true;
      setTimeout(function () { if (alive()) start(); }, 700);
    }, { once: true });
  } else {
    start();
  }
};

/* 문장이 차례로 나타났다 사라지는 연출(Back Do): 한 글자씩 1초 안에 → hold → 다음 → GIF(없으면 로고) 후 이동 */
setup.initTypeSeq = function () {
  const scene = document.getElementById("f5-typeseq");
  const line = document.getElementById("f5-typeseq-line");
  const end = document.getElementById("f5-typeseq-end");
  if (!scene || !line || !end) return;
  const HOLD = 2500;                                     /* 대본에 시간 지정 없음: 임시값 */
  const steps = [
    { text: "처음인가? 아니면 두 번째? 에휴. 나도 모르겠다.", hold: HOLD },
    { text: "안심해. 걔는 네 편이 맞으니까.", hold: HOLD },
    { text: "아. 미리 알아둬. LIMA.", hold: HOLD },
    { text: "대문자야.", hold: HOLD }
  ];
  const TYPE_MS = 1000, END_MS = 2000;
  const alive = function () { return scene.isConnected; };
  function run(n) {
    if (!alive()) return;
    if (n >= steps.length) {
      line.textContent = ""; end.hidden = false;
      setTimeout(function () {
        if (!alive()) return;
        setTimeout(function () { if (alive()) Engine.play("일상"); }, 1000);   /* GIF 출력 1초 후 강제 이동 */
      }, END_MS);
      return;
    }
    const chars = Array.from(steps[n].text), gap = TYPE_MS / chars.length;
    line.textContent = "";
    chars.forEach(function (ch, k) { setTimeout(function () { if (alive()) line.textContent += ch; }, gap * k); });
    setTimeout(function () { if (alive()) { line.textContent = ""; run(n + 1); } }, TYPE_MS + steps[n].hold);
  }
  setTimeout(function () { run(0); }, 300);
};

/* 이걸로 할까: 문장이 한 줄씩 타자 치듯 나타남 */
setup.initTypeIn = function () {
  const box = document.getElementById("f5-yg");
  if (!box) return;
  const ps = Array.from(box.querySelectorAll(".f5-tw"));
  let i = 0;
  (function next() {
    if (!box.isConnected || i >= ps.length) return;
    ps[i++].classList.add("show");
    setTimeout(next, 1150);
  })();
};

/* archive: LIMA(대문자) 입력 시 자료 열람 */
setup.initArchive = function () {
  const form = document.getElementById("f5-pw-form");
  const input = document.getElementById("f5-pw-input");
  const msg = document.getElementById("f5-pw-msg");
  const gate = document.getElementById("f5-pw-gate");
  const body = document.getElementById("f5-archive-body");
  const list = document.getElementById("f5-doc-list");
  const view = document.getElementById("f5-doc-view");
  if (!form || !input || !body) return;
  input.focus();
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (input.value.trim() === "LIMA") {
      gate.hidden = true; body.hidden = false;
    } else {
      msg.textContent = "비밀번호가 일치하지 않습니다.";
      input.classList.remove("f5-shake"); void input.offsetWidth; input.classList.add("f5-shake");
      input.select();
    }
  });
  /* 위키형 열람 화면: 카드 → 문서(왼쪽 제목·문서 목록 / 오른쪽 내용), ✕ 또는 Esc로 목록 복귀 */
  const q = document.getElementById("wk-q"), none = document.getElementById("wk-none");
  const nav = document.getElementById("wk-nav"), titleEl = document.getElementById("wk-title"), crumb = document.getElementById("wk-crumb");
  const secs = Array.prototype.slice.call(view.querySelectorAll("section[data-doc]"));
  const NAMES = {};
  secs.forEach(function (s) { NAMES[s.dataset.doc] = s.querySelector("h3").textContent.trim(); });
  secs.forEach(function (s) {                       // 다른 문서 이름이 나오면 문서 링크로 (위키 상호 링크)
    const own = NAMES[s.dataset.doc];
    const re = new RegExp("(" + Object.keys(NAMES).map(function (k) { return NAMES[k]; }).filter(function (n) { return n !== own; }).join("|") + ")", "g");
    s.querySelectorAll("p").forEach(function (p) {
      const w = document.createTreeWalker(p, NodeFilter.SHOW_TEXT), nodes = [];
      while (w.nextNode()) nodes.push(w.currentNode);
      nodes.forEach(function (n) {
        if (!re.test(n.nodeValue)) return; re.lastIndex = 0;
        const frag = document.createDocumentFragment();
        n.nodeValue.split(re).forEach(function (part) {
          const id = Object.keys(NAMES).filter(function (k) { return NAMES[k] === part; })[0];
          if (id) { const a = document.createElement("button"); a.type = "button"; a.className = "wk-link"; a.dataset.go = id; a.textContent = part; frag.appendChild(a); }
          else frag.appendChild(document.createTextNode(part));
        });
        n.parentNode.replaceChild(frag, n);
      });
    });
  });
  Object.keys(NAMES).forEach(function (id) {
    const a = document.createElement("button"); a.type = "button"; a.className = "wk-nav-item"; a.dataset.go = id; a.textContent = NAMES[id]; nav.appendChild(a);
  });
  function openDoc(id) {
    secs.forEach(function (s) { s.hidden = s.dataset.doc !== id; });
    titleEl.textContent = NAMES[id]; crumb.textContent = NAMES[id];
    nav.querySelectorAll(".wk-nav-item").forEach(function (a) { a.classList.toggle("is-on", a.dataset.go === id); a.setAttribute("aria-current", a.dataset.go === id ? "page" : "false"); });
    list.hidden = true; view.hidden = false;
    document.getElementById("wk-article").scrollTop = 0;
    try { document.getElementById("f5-doc-close").focus({ preventScroll: true }); } catch (e) {}
  }
  function closeDoc() { view.hidden = true; list.hidden = false; }
  list.querySelectorAll("button[data-doc]").forEach(function (b) { b.addEventListener("click", function () { openDoc(b.dataset.doc); }); });
  view.addEventListener("click", function (ev) { const g = ev.target.closest("[data-go]"); if (g) openDoc(g.dataset.go); });
  document.getElementById("f5-doc-close").addEventListener("click", closeDoc);
  document.addEventListener("keydown", function esc(ev) {
    if (!document.body.contains(view)) { document.removeEventListener("keydown", esc); return; }
    if (ev.key === "Escape" && !view.hidden) closeDoc();
  });
  if (q) {                                           // 검색: 문서 이름·본문에서 찾기, Enter로 첫 결과 열기
    const text = {}; secs.forEach(function (s) { text[s.dataset.doc] = (NAMES[s.dataset.doc] + " " + s.textContent).toLowerCase(); });
    function find() {
      const k = q.value.trim().toLowerCase(); let n = 0, first = null;
      list.querySelectorAll("button[data-doc]").forEach(function (b) {
        const ok = !k || text[b.dataset.doc].indexOf(k) >= 0; b.hidden = !ok; if (ok) { n++; if (!first) first = b.dataset.doc; }
      });
      none.hidden = n > 0; return first;
    }
    q.addEventListener("input", find);
    document.getElementById("wk-search").addEventListener("submit", function (e) { e.preventDefault(); const f = find(); if (f) openDoc(f); });
  }
};

/* True Color?: 둘러본다 → 기억나지 않는다(글리치, 버튼이 바뀜) → 고등학생 때? → 선택지 */
setup.initTrueColor = function () {
  const $ = function (id) { return document.getElementById(id); };
  const look = $("f5-tc-look"), a = $("f5-tc-a"), forget = $("f5-tc-forget"), b = $("f5-tc-b"), nx = $("f5-tc-next");
  if (!look || !a || !forget || !b) return;
  look.addEventListener("click", function () { look.hidden = true; a.hidden = false; }, { once: true });
  let stage = 0;
  forget.addEventListener("click", function () {
    if (stage === 0) {
      stage = 1; forget.disabled = true;
      setup.f5Glitch(800, function () { forget.disabled = false; forget.textContent = "고등학생 때?"; });
    } else if (stage === 1) {
      stage = 2; forget.hidden = true; b.hidden = false; if (nx) nx.hidden = false;
    }
  });
};

/* 귀가: 잠시 멈춰선다 → 전체 글리치 → 모든 글자가 기울어짐 */
setup.initGwiga = function () {
  const scene = document.getElementById("f5-gwiga");
  const stop = document.getElementById("f5-gwiga-stop");
  const after = document.getElementById("f5-gwiga-after");
  const nx = document.getElementById("f5-gwiga-next");
  if (!scene || !stop || !after) return;
  stop.addEventListener("click", function () {
    stop.disabled = true;
    setup.f5Glitch(700, function () {
      if (!scene.isConnected) return;
      scene.classList.add("f5-tilt");
      after.hidden = false;
      setup.initScratch();
      if (nx) nx.hidden = false;
    });
  });
};

/* 장?난: 전화하기 → "장난일거야." 3초 떠다님 → 문장 추가 / 받지 않는다 → 안돼. → 장?난 */
setup.initJangnan = function () {
  const call = document.getElementById("f5-jn-call");
  const after = document.getElementById("f5-jn-after");
  const refuse = document.getElementById("f5-jn-refuse");
  const no = document.getElementById("f5-jn-no");
  if (!call || !after) return;
  call.addEventListener("click", function () {
    call.disabled = true;
    const f = document.createElement("div");
    f.className = "f5-wander"; f.textContent = "장난일거야."; f.setAttribute("aria-hidden", "true");
    document.body.appendChild(f);
    $(document).one(":passageinit", function () { f.remove(); });
    setTimeout(function () { f.remove(); if (call.isConnected) after.hidden = false; }, 3000);
  });
  if (refuse) refuse.addEventListener("click", function () {
    refuse.disabled = true; no.hidden = false;
    setTimeout(function () { if (no.isConnected) Engine.play("장?난"); }, 1200);
  });
};

/* 수신: 한 글자씩 → 일정 시간 뒤 사라짐. "그날 그곳"을 누르면 글리치 후 trauma */
setup.initSusin = function () {
  const start = document.getElementById("f5-su-start");
  const line = document.getElementById("f5-su-line");
  const after = document.getElementById("f5-su-after");
  const replay = document.getElementById("f5-su-replay");
  const nx = document.getElementById("f5-su-next");
  if (!start || !line) return;
  const L = [["안녕.", 1000], ["처음인가? 이렇게 만난건.", 2000], ["좀 일이 꼬여버렸네.", 2000],
             ["그냥… 확실하게 말해둘게.", 2000], ["난 이현이야.", 1500], ["응. 나타날 현 쓰는 그 이현.", 2000],
             ["지아가 배신할 줄은 몰랐는데 말이야.", 2300], ["혼란스러워?", 1000],
             ["그날 그곳에 갔다면... 넌 뭐였을까?", 3500, 5]];       /* 앞 5글자 = "그날 그곳" 링크 */
  const TYPE_MS = 1000;
  let token = 0;
  const alive = function () { return line.isConnected; };

  function run(n, my) {
    if (!alive() || my !== token) return;
    if (n >= L.length) { line.textContent = ""; after.hidden = false; if (nx) nx.hidden = false; return; }
    const chars = Array.from(L[n][0]), gap = TYPE_MS / chars.length;
    line.textContent = "";
    let link = null;
    if (L[n][2]) {
      link = document.createElement("button");
      link.type = "button"; link.className = "f5-su-link";
      link.addEventListener("click", function () {
        token++; setup.f5Glitch(900, function () { Engine.play("trauma"); });
      });
    }
    chars.forEach(function (ch, k) {
      setTimeout(function () {
        if (!alive() || my !== token) return;
        if (k === 0 && link) line.append(link);
        if (link && k < L[n][2]) link.textContent += ch; else line.append(document.createTextNode(ch));
      }, gap * k);
    });
    setTimeout(function () { if (alive() && my === token) { line.textContent = ""; run(n + 1, my); } }, TYPE_MS + L[n][1]);
  }
  function go() { token++; after.hidden = true; run(0, token); }
  start.addEventListener("click", function () { start.hidden = true; go(); }, { once: true });
  if (replay) replay.addEventListener("click", go);
};


/* ═════════ 영수증 프린터 모듈 (2026-12-01) ═════════
   React/Tailwind 컴포넌트(ReceiptPrinter)를 HTML/CSS/JS로 옮긴 것.
   단계: processing → printing(한 줄씩 끊겨 나옴) → complete.  마크업은 passage "영수증" 참고 */
setup.initReceipt = function () {
  const root = document.getElementById("f5-receipt");
  if (!root) return;
  const feed = root.querySelector(".f5-rc-feed");
  const paper = root.querySelector(".f5-rc-paper");
  const label = root.querySelector(".f5-rc-label");
  const replay = document.querySelector(".f5-rc-replay");
  const reduce = false;   /* 영수증이 한 줄씩 나오는 것이 이 연출의 핵심이라, OS의 "동작 줄이기" 설정과 상관없이 재생한다 */
  const LABELS = { processing: "주문 처리 중", printing: "영수증 출력 중", complete: "주문 완료" };
  const OFFSETS = [0, 0.075, 0.105, 0.18, 0.21, 0.285, 0.315, 0.39, 0.42, 0.495, 0.525, 0.6, 0.63, 0.705, 0.735, 0.81, 0.84, 0.915, 0.945, 1];
  const STEPS = ["calc(-100% + 2px)", "-91%", "-91%", "-81%", "-81%", "-70%", "-70%", "-58%", "-58%", "-45%", "-45%", "-32%", "-32%", "-20%", "-20%", "-10%", "-10%", "-3%", "-3%", "0%"];
  let token = 0, anim = null;

  /* 영수증 아랫단 톱니 모양 */
  (function teeth() {
    const N = 40, D = 4, pts = [];
    for (let i = 0; i < N * 2; i++) pts.push((100 - ((i + 1) * 100) / (N * 2)) + "% " + (i % 2 === 0 ? "100%" : "calc(100% - " + D + "px)"));
    paper.style.clipPath = "polygon(0 0, 100% 0, 100% calc(100% - " + D + "px), " + pts.join(", ") + ")";
  })();

  function setStage(s) {
    root.dataset.stage = s;
    label.textContent = LABELS[s];
    feed.setAttribute("aria-hidden", s === "complete" ? "false" : "true");
  }
  function alive(my) { return root.isConnected && my === token; }

  function run() {
    const my = ++token;
    if (anim) { anim.cancel(); anim = null; }
    feed.style.opacity = "0";
    feed.style.transform = "translateY(calc(-100% + 2px))";
    if (replay) replay.hidden = true;
    setStage("processing");
    setTimeout(function () {
      if (!alive(my)) return;
      setStage("printing");
      feed.style.opacity = "1";
      if (reduce) { feed.style.transform = "translateY(0)"; }
      else {
        anim = feed.animate(
          STEPS.map(function (y, i) { return { transform: "translateY(" + y + ")", offset: OFFSETS[i] }; }),
          { duration: 1750, easing: "linear", fill: "forwards" });
      }
      setTimeout(function () {
        if (!alive(my)) return;
        if (anim) { anim.cancel(); anim = null; }
        feed.style.transform = "translateY(0)";
        setStage("complete");
        if (replay) replay.hidden = false;
      }, reduce ? 0 : 1800);
    }, reduce ? 0 : 1400);
  }
  if (replay) replay.addEventListener("click", run);
  run();
};


/* ═════════ 2026-12-06: 김경민·문현준 대본 + 김민규 5차 대본 연출 ═════════ */

/* 공통: data-reveal(버튼 → 숨은 영역 표시), data-close(영역 닫기), 천천히 타이핑 */
setup.initGm = function () {
  document.querySelectorAll("[data-reveal]").forEach(function (b) {
    b.addEventListener("click", function () {
      const t = document.getElementById(b.dataset.reveal);
      if (t) t.hidden = false;
      if (b.dataset.hide) b.hidden = true;
      if (b.dataset.hideGroup) document.querySelectorAll('[data-hide-group="' + b.dataset.hideGroup + '"]').forEach(function (o) { o.disabled = true; });
    }, { once: true });
  });
  document.querySelectorAll("[data-close]").forEach(function (b) {
    b.addEventListener("click", function () {
      const t = document.getElementById(b.dataset.close);
      b.disabled = true;
      if (!t) return;
      t.classList.add("f5-closing");
      setTimeout(function () { t.hidden = true; }, 600);
    }, { once: true });
  });
  document.querySelectorAll(".f5-slowtype").forEach(function (el) {
    const chars = Array.from(el.dataset.text || "");
    let i = 0;
    (function step() {
      if (!el.isConnected || i >= chars.length) return;
      el.textContent += chars[i++];
      setTimeout(step, 260);
    })();
  });
};

/* 또각…: 고개를 든다 → 나방 얼굴 1.5초 → 빠르게 내려가며 사라짐 → 쿵! → 다시 거울을 본다 */
setup.initTtogak = function () {
  const $ = function (id) { return document.getElementById(id); };
  const up = $("f5-tg-up"), a = $("f5-tg-a"), moth = $("f5-tg-moth"), thud = $("f5-tg-thud"), mirror = $("f5-tg-mirror"), b = $("f5-tg-b"), nx = $("f5-tg-next");
  if (!up || !a || !moth) return;
  up.addEventListener("click", function () {
    up.hidden = true; a.hidden = false;
    setTimeout(function () {
      if (!moth.isConnected) return;
      const fall = moth.animate([{ transform: "translateY(0)", opacity: 1 }, { transform: "translateY(130%)", opacity: 0 }], { duration: 260, easing: "ease-in", fill: "forwards" });
      fall.onfinish = function () {
        moth.remove(); thud.hidden = false; mirror.hidden = false;
        
      };
    }, 1500);
  }, { once: true });
  mirror.addEventListener("click", function () { mirror.hidden = true; b.hidden = false; }, { once: true });
};

/* Me러: 숨이… → 1초 동안 점점 하얘짐 → Suc/cess? */
setup.initMe = function () {
  const btn = document.getElementById("f5-me-btn");
  if (!btn) return;
  btn.addEventListener("click", function () {
    btn.disabled = true;
    const ov = document.createElement("div");
    ov.className = "f5-white-ov"; ov.setAttribute("aria-hidden", "true");
    document.body.appendChild(ov);
    void ov.offsetWidth;
    ov.style.opacity = "1";
    setTimeout(function () { Engine.play("Suc/cess?"); setTimeout(function () { ov.remove(); }, 120); }, 1000);
  }, { once: true });
};

/* Suc/cess?: 손을 뻗는다(마우스가 가까워지면 흐려지고, 완전히 겹치면 사라짐) / 다음 이야기 → 녹색 문구 2초 */
setup.initSuc = function () {
  const btn = document.getElementById("f5-suc-reach"), after = document.getElementById("f5-suc-after");
  const nx = document.getElementById("f5-suc-next"), msg = document.getElementById("f5-suc-msg");
  if (!btn || !after) return;
  let done = false;
  function reveal() { if (done) return; done = true; btn.hidden = true; after.hidden = false; document.removeEventListener("pointermove", onMove); }
  function onMove(e) {
    if (!btn.isConnected) { document.removeEventListener("pointermove", onMove); return; }
    const r = btn.getBoundingClientRect();
    const dx = Math.max(r.left - e.clientX, 0, e.clientX - r.right), dy = Math.max(r.top - e.clientY, 0, e.clientY - r.bottom);
    const d = Math.hypot(dx, dy);
    if (d === 0) { reveal(); return; }                  /* 완전히 겹침 */
    const k = Math.max(0, Math.min(1, 1 - d / 220));   /* 가까울수록 1 */
    btn.style.opacity = (1 - k * 0.92).toFixed(2);
    btn.style.filter = "blur(" + (k * 5).toFixed(1) + "px)";
  }
  document.addEventListener("pointermove", onMove);
  btn.addEventListener("click", reveal);                /* 터치/키보드: 누르면 겹친 것으로 본다 */
  if (nx && msg) {
    const go = function () {
      if (!msg.hidden) return;
      msg.hidden = false;
      setTimeout(function () { if (msg.isConnected) msg.hidden = true; }, 2000);
    };
    nx.addEventListener("click", go);
    nx.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(); } });
  }
};

/* 같은 파일이 있습니다.: 문장 타이핑 → 파일 드래그 → "같은 파일이 있습니다." → 다시 시도 → 덮어쓰기 게이지 → 완료 */
setup.initSameFile = function () {
  const $ = function (id) { return document.getElementById(id); };
  const lines = $("f5-sf-lines"), ui = $("f5-sf-ui"), file = $("f5-sf-file"), left = $("f5-sf-left"), leftBody = $("f5-sf-leftbody"),
        dlg = $("f5-sf-dlg"), msg = $("f5-sf-dmsg"), retry = $("f5-sf-retry"), bar = $("f5-sf-bar"), barWrap = $("f5-sf-barwrap"),
        after = $("f5-sf-after"), nx = $("f5-sf-next"), hint = $("f5-sf-hint");
  if (!lines || !ui || !file) return;
  const L = lines.dataset.lines.split("|");
  const alive = function () { return lines.isConnected; };
  function typeLine(i) {
    if (!alive()) return;
    if (i >= L.length) { ui.hidden = false; return; }
    const p = document.createElement("p"); lines.appendChild(p);
    const chars = Array.from(L[i]), gap = 1000 / chars.length;
    chars.forEach(function (ch, k) { setTimeout(function () { if (alive()) p.textContent += ch; }, gap * k); });
    setTimeout(function () { typeLine(i + 1); }, 1000 + 350);
  }
  typeLine(0);

  function drop() {
    file.classList.add("f5-sf-dropped"); file.style.transform = "";
    hint.hidden = true; dlg.hidden = false; msg.textContent = "같은 파일이 있습니다."; retry.hidden = false; barWrap.hidden = true;
  }
  let sx = 0, sy = 0, dragging = false, moved = false;
  file.addEventListener("pointerdown", function (e) { if (dlg.hidden === false) return; dragging = true; moved = false; sx = e.clientX; sy = e.clientY; file.setPointerCapture(e.pointerId); file.classList.add("f5-sf-drag"); });
  file.addEventListener("pointermove", function (e) {
    if (!dragging) return;
    moved = true;
    file.style.transform = "translate(" + (e.clientX - sx) + "px," + (e.clientY - sy) + "px)";
  });
  function endDrag(e) {
    if (!dragging) return;
    dragging = false; file.classList.remove("f5-sf-drag");
    const r = left.getBoundingClientRect();
    if (moved && e.clientX >= r.left && e.clientX <= r.right && e.clientY >= r.top && e.clientY <= r.bottom) drop();
    else file.style.transform = "";
  }
  file.addEventListener("pointerup", endDrag);
  file.addEventListener("pointercancel", endDrag);
  file.addEventListener("keydown", function (e) { if (e.key === "Enter") drop(); });   /* 키보드 대체 */

  retry.addEventListener("click", function () {
    retry.hidden = true; msg.textContent = "덮어쓰기 진행중..."; barWrap.hidden = false; bar.style.width = "0%";
    const t0 = performance.now(), D = 2200;
    (function tick(now) {
      if (!alive()) return;
      const k = Math.min(1, ((now || performance.now()) - t0) / D);
      bar.style.width = (k * 100).toFixed(0) + "%";
      if (k < 1) { requestAnimationFrame(tick); return; }
      msg.textContent = "덮어쓰기 완료.";
      leftBody.innerHTML = ""; leftBody.appendChild(file); file.classList.remove("f5-sf-dropped"); file.style.transform = "";
      setTimeout(function () { if (!alive()) return; dlg.hidden = true; after.hidden = false; if (nx) nx.hidden = false; }, 700);
    })();
  });
};


/* ═════════ 임바다 루트: 영수증 출력 / 카세트 테이프 (2026-12-06) ═════════ */

/* 두 번째 기록: 출력기 화면 → 영수증 프린터 연출 → 읽고 나면 다음 문단 */
setup.initRcRoom = function () {
  const start = document.getElementById("f5-rc-start"), stage = document.getElementById("f5-rc-stage"), after = document.getElementById("f5-rc-after");
  if (!start || !stage) return;
  if (start.dataset.auto) setTimeout(function () { if (start.isConnected) start.click(); }, 900);   /* 같은 종이: 이현2가 기계를 눌러 출력 */
  start.addEventListener("click", function () {
    function go() {
      start.hidden = true; stage.hidden = false;
      setup.initReceipt();
      setTimeout(function () { if (after && after.isConnected) after.hidden = false; }, 1400 + 1800 + 500);   /* 출력이 끝난 직후 */
    }
    if (start.dataset.glitch) { start.disabled = true; setup.f5Glitch(550, go); } else go();   /* 임바다 갈래: 화면 글자가 한 번 깨졌다가 출력 */
  }, { once: true });
};

/* 카세트 플레이어: 재생/정지/되감기, 자막처럼 대사가 시간에 맞춰 나타남. 테이프 음원이 생기면 setup.cassetteSrc 에 경로를 넣는다 */
setup.cassetteSrc = "";
setup.initCassette = function () {
  const $ = function (id) { return document.getElementById(id); };
  const root = $("f5-cs"), play = $("f5-cs-play"), stop = $("f5-cs-stop"), rew = $("f5-cs-rew"), state = $("f5-cs-state"),
        tape = $("f5-cs-tape"), box = $("f5-cs-lines"), after = $("f5-cs-after");
  if (!root || !play) return;
  const lines = Array.from(box.querySelectorAll(".f5-cs-l"));
  const END = +(root.dataset.end || 22000);
  let t = 0, timer = null, playing = false, audio = null, hiss = null;

  function hissStart() {
    if (!(setup.sfx && setup.sfx.isOn())) return;
    try {
      if (setup.cassetteSrc) { audio = audio || new Audio(setup.cassetteSrc); audio.currentTime = t / 1000; audio.volume = 0.7; audio.play().catch(function () {}); return; }
      const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
      const c = hiss ? hiss.c : new AC(); if (c.state === "suspended") c.resume();
      const len = c.sampleRate * 2, buf = c.createBuffer(1, len, c.sampleRate), d = buf.getChannelData(0);
      for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * 0.5;
      const src = c.createBufferSource(); src.buffer = buf; src.loop = true;
      const f = c.createBiquadFilter(); f.type = "highpass"; f.frequency.value = 3500;
      const g = c.createGain(); g.gain.value = 0.035;
      src.connect(f); f.connect(g); g.connect(c.destination); src.start();
      hiss = { c: c, src: src };
    } catch (e) {}
  }
  function hissStop() {
    try { if (audio) audio.pause(); if (hiss) { hiss.src.stop(); hiss = { c: hiss.c, src: null }; } } catch (e) {}
    if (hiss && !hiss.src) hiss = { c: hiss.c };
  }
  function paint() {
    root.classList.toggle("f5-cs-on", playing);
    state.textContent = playing ? "재생 중" : (t >= END ? "끝" : (t > 0 ? "일시정지" : "정지"));
    lines.forEach(function (l) { l.classList.toggle("show", +l.dataset.t <= t); });
  }
  function tick() {
    if (!root.isConnected) { clearInterval(timer); hissStop(); return; }
    t += 100;
    if (t >= END) { pause(); t = END; after.hidden = false; }
    paint();
  }
  function pause() { playing = false; clearInterval(timer); hissStop(); paint(); }
  function start() { if (playing) return; if (t >= END) t = 0; playing = true; hissStart(); timer = setInterval(tick, 100); paint(); }
  play.addEventListener("click", function () { playing ? pause() : start(); });
  stop.addEventListener("click", function () { pause(); t = 0; paint(); });
  rew.addEventListener("click", function () {
    pause(); tape.classList.add("f5-cs-rewind");
    const back = setInterval(function () { t = Math.max(0, t - 1500); paint(); if (t === 0) { clearInterval(back); tape.classList.remove("f5-cs-rewind"); } }, 60);
  });
};

/* 인트로: 화면을 누르면(또는 아무 키) 등장 연출을 건너뛴다 */
setup.initIntro = function () {
  const root = document.getElementById("f5i");
  if (!root) return;
  const skip = function () { root.classList.add("skip"); };
  document.addEventListener("pointerdown", function h(e) {
    document.removeEventListener("pointerdown", h);
    if (root.isConnected && !e.target.closest("a")) skip();
  });
  document.addEventListener("keydown", function h() { if (!root.isConnected) { document.removeEventListener("keydown", h); return; } skip(); document.removeEventListener("keydown", h); });
};


/* 덮어씌우시겠습니까?: 문장이 한 줄씩 빠르게 타이핑(한 줄 1초 이내) → 폴더 이미지 → 마우스가 파일을 옮김 → 「같은 파일이 있습니다」 창 */
setup.initOverwrite = function () {
  const root = document.getElementById("f5-ow");
  if (!root) return;
  const alive = function () { return root.isConnected; };
  const wait = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };
  const stage = root.querySelector(".f5-ow-stage");
  const cover = root.querySelector(".f5-ow-cover"), ghost = root.querySelector(".f5-ow-ghost"), cur = root.querySelector(".f5-ow-cursor");
  const end = document.getElementById("f5-ow-end");

  async function typeLine(el) {
    const chars = Array.from(el.dataset.text || "");
    const per = Math.max(12, Math.min(60, Math.floor(950 / Math.max(chars.length, 1))));   /* 한 줄 약 1초 이내 */
    el.hidden = false; el.textContent = "";
    for (const ch of chars) { if (!alive()) return; el.textContent += ch; await wait(per); }
  }
  async function mouseMove() {
    if (!stage || !ghost || !cur) return;
    const W = stage.clientWidth, H = stage.clientHeight;
    cur.hidden = false;
    cur.style.left = "0px"; cur.style.top = "0px";
    const sx = W * 1.02, sy = H * 0.86, gx = W * 0.79, gy = H * 0.40;
    await cur.animate([{ transform: "translate(" + sx + "px," + sy + "px)" }, { transform: "translate(" + gx + "px," + gy + "px)" }],
      { duration: 800, easing: "ease-out", fill: "forwards" }).finished;
    if (!alive()) return;
    await wait(250);
    cover.hidden = false; ghost.hidden = false;                                  /* 파일을 집는다 */
    const dx = -W * 0.445, dy = H * 0.03;
    const move = [{ transform: "translate(0,0)" }, { transform: "translate(" + dx + "px," + dy + "px)" }];
    const opt = { duration: 1500, easing: "ease-in-out", fill: "forwards" };
    ghost.animate(move, opt);
    await cur.animate([{ transform: "translate(" + gx + "px," + gy + "px)" }, { transform: "translate(" + (gx + dx) + "px," + (gy + dy) + "px)" }], opt).finished;
    await wait(500);
  }
  (async function run() {
    for (const el of Array.from(root.children)) {
      if (!alive()) return;
      if (el.classList.contains("f5-ow-line")) {
        await typeLine(el); await wait(350);
        if (el.dataset.text === "덮어쓰기는 완료된 것 같은데." && stage) { stage.hidden = false; await wait(700); }
      } else if (el.classList.contains("f5-ow-pause")) { await wait(+el.dataset.ms || 1000); }
      else if (el.classList.contains("f5-ow-mouse")) { await mouseMove(); }
    }
    if (!alive() || !end) return;
    end.hidden = false;
    const dlg = end.querySelector(".f5-ow-dlg");
    void dlg.offsetWidth; dlg.classList.add("f5-ow-in");
  })();
};


/* 경민·문현준 카톡 장면: data-seq 번호 순서대로 한 줄씩 나타남(폰 안 말풍선 + 폰 밖 서술). 화면을 누르면 전부 표시 */
setup.initGmChat = function () {
  const items = Array.from(document.querySelectorAll("#passages [data-seq]")).sort(function (a, b) { return a.dataset.seq - b.dataset.seq; });
  if (!items.length) return;
  items.forEach(function (e) { e.classList.add("f5-seq-wait"); });
  let i = 0, done = false;
  const scene = items[0].closest(".f5-gm") || document;
  function showAll() { done = true; items.forEach(function (e) { e.classList.remove("f5-seq-wait"); }); }
  function step() {
    if (done || !items[0].isConnected) return;
    if (i >= items.length) { done = true; return; }
    const e = items[i++];
    e.classList.remove("f5-seq-wait"); e.classList.add("f5-seq-in");
    setTimeout(step, e.classList.contains("f5-chat-message") ? 1000 : 900);
  }
  scene.addEventListener("click", function (ev) { if (!ev.target.closest("a, button")) showAll(); }, { once: true });
  setTimeout(step, 500);
};


/* ───────── 인트로 유닛 목차 (펼쳐서 이름을 누르면 해당 유닛으로 이동) ─────────
   setup.unitListMode: "all"     = 모든 유닛 이름 표시
                       "visited" = 이미 지나간 유닛만 표시 (스포일러 방지, 지금 설정)
                       "off"     = 목차 숨김 (배포·제출용으로 끌 때 이 한 줄만 바꾸면 됨) */
setup.unitListMode = "visited";
/* 개발·점검용: 주소 뒤에 ?dev 를 붙이면(예: F5-Twine.html?dev) 모든 유닛 이름이 보인다.
   또는 키보드 Ctrl+Alt+D 로 켜고 끌 수 있다(브라우저에 기억됨). 일반 독자에게는 영향 없음. */
(function () {
  try {
    if (/[?&]dev(=|&|$)/.test(location.search)) localStorage.setItem("f5dev", "1");
    if (/[?&]dev=0/.test(location.search)) localStorage.removeItem("f5dev");
    if (localStorage.getItem("f5dev") === "1") setup.unitListMode = "all";
  } catch (e) {}
  document.addEventListener("keydown", function (ev) {
    if (!(ev.ctrlKey && ev.altKey && (ev.key === "d" || ev.key === "D"))) return;
    try {
      const on = localStorage.getItem("f5dev") !== "1";
      if (on) localStorage.setItem("f5dev", "1"); else localStorage.removeItem("f5dev");
      setup.unitListMode = on ? "all" : "visited";
      const old = document.querySelector(".f5-ul"); if (old) old.remove();
      setup.initUnitList();
    } catch (e) {}
  });
})();

setup.initUnitList = function () {
  if (setup.unitListMode === "off") return;
  const root = document.querySelector("#passages .f5i") || document.querySelector("#passages");
  if (!root || document.querySelector(".f5-ul")) return;
  const SPECIAL = /^(PassageHeader|PassageFooter|PassageReady|PassageDone|StoryInit|StoryCaption|StoryMenu|StoryBanner|StoryAuthor|StoryDisplayTitle|StoryShare|StoryData|StoryTitle)$/;
  let names = SugarCube.Story.filter(function (p) {
    return !SPECIAL.test(p.title) && !(p.tags || []).some(function (t) { return t === "script" || t === "stylesheet" || t === "widget"; });
  }).map(function (p) { return p.title; });
  if (setup.unitListMode === "visited") {
    const seen = {};
    SugarCube.State.history.forEach(function (m) { seen[m.title] = 1; });
    SugarCube.State.expired.forEach(function (t) { seen[t] = 1; });
    names = names.filter(function (n) { return seen[n]; });
  }
  if (names.length < 2) return;      /* 지나간 유닛이 하나뿐이면 목록이 의미 없으므로 숨김 */
  const here = SugarCube.State.passage;
  const wrap = document.createElement("div");
  wrap.className = "f5-ul";
  wrap.innerHTML = '<button type="button" class="f5-ul-btn" aria-expanded="false" aria-controls="f5-ul-panel"><span class="f5-ul-ico" aria-hidden="true">☰</span> 유닛 목록 <b>' + names.length + '</b></button>' +
    '<div class="f5-ul-panel" id="f5-ul-panel" hidden><input type="search" class="f5-ul-find" placeholder="유닛 이름 검색" aria-label="유닛 이름 검색"><ul class="f5-ul-list"></ul><p class="f5-ul-empty" hidden>일치하는 유닛이 없습니다.</p></div>';
  document.body.appendChild(wrap);   // 인트로 요소의 transform 영향을 받지 않도록 body에 붙임
  $(document).one(":passageinit", function () { wrap.remove(); });
  const btn = wrap.querySelector(".f5-ul-btn"), panel = wrap.querySelector(".f5-ul-panel"),
        find = wrap.querySelector(".f5-ul-find"), list = wrap.querySelector(".f5-ul-list"),
        empty = wrap.querySelector(".f5-ul-empty");
  names.forEach(function (n, i) {
    const li = document.createElement("li"), b = document.createElement("button");
    b.type = "button"; b.className = "f5-ul-item"; b.textContent = n; b.dataset.name = n;
    if (n === here) b.disabled = true;
    li.appendChild(b); list.appendChild(li);
  });
  function setOpen(o) {
    panel.hidden = !o; btn.setAttribute("aria-expanded", o ? "true" : "false"); wrap.classList.toggle("is-open", o);
    if (o) { find.value = ""; filter(); setTimeout(function () { try { find.focus({ preventScroll: true }); } catch (e) {} }, 30); }
  }
  function filter() {
    const q = find.value.trim().toLowerCase(); let shown = 0;
    list.querySelectorAll("li").forEach(function (li) {
      const ok = !q || li.firstChild.dataset.name.toLowerCase().indexOf(q) >= 0;
      li.hidden = !ok; if (ok) shown++;
    });
    empty.hidden = shown > 0;
  }
  btn.addEventListener("click", function () { setOpen(panel.hidden); });
  find.addEventListener("input", filter);
  list.addEventListener("click", function (ev) {
    const b = ev.target.closest(".f5-ul-item"); if (!b || b.disabled) return;
    SugarCube.Engine.play(b.dataset.name);
  });
  document.addEventListener("keydown", function esc(ev) {
    if (!document.body.contains(wrap)) { document.removeEventListener("keydown", esc); return; }
    if (ev.key === "Escape" && !panel.hidden) { setOpen(false); btn.focus(); }
  });
};


/* 모든 유닛에서 목록 버튼 표시 (이미 지나간 유닛만 — unitListMode) */
$(document).on(":passagedisplay", function () {
  try { setup.initUnitList(); } catch (e) {}
});


/* 인트로 이동 버튼(‘↩ 인트로로’)을 숨길 유닛 이름 목록. 예: setup.noHomeUnits = ["유닛이름"]; */
setup.noHomeUnits = ["Back Do", "NO ANSWER"];


/* ═════════ 2026-12-10: 임바다 갈래 수정본 연출 엔진 (v0.6.9) ═════════
   한 유닛 안에서 "눌러서 이어지는" 장면을 만든다.
   · .bd-r         숨겨 둔 조각. data-g = 그룹 번호(0부터), data-d = 앞 조각 뒤 지연(ms), data-s = 순서, data-if = 조건
   · .bd-choice    선택. 누르면 data-set("변수=값")을 기록하고 다음 그룹을 이어서 보여 줌 (data-chat이 있으면 내 말풍선으로 전송)
   · data-if       "b_jia=press&b_cafe=hide|b_jia=trust" (&=그리고, |=또는, !=아님). 선택 변수 b_night/b_jia/b_cafe/b_climax
   · 화면을 한 번 누르면 지연이 짧아진다(빠르게 보기). */
setup.bdDefaults = function () {
  const v = SugarCube.State.variables;
  if (!v.b_jia) v.b_jia = "trust";          /* 개발 모드로 중간 유닛에 바로 들어왔을 때의 기본값 */
  if (!v.b_cafe) v.b_cafe = "confess";
};
setup.bdCond = function (expr) {
  if (!expr) return true;
  const v = SugarCube.State.variables;
  return expr.split("|").some(function (g) {
    return g.split("&").every(function (c) {
      const ne = c.indexOf("!=") > -1, kv = c.split(ne ? "!=" : "=");
      return ne ? String(v[kv[0]] || "") !== kv[1] : String(v[kv[0]] || "") === kv[1];
    });
  });
};
setup.mothSVG = function () {
  return '<svg viewBox="0 0 44 30" aria-hidden="true"><g class="bd-wing"><path d="M22 15C14 1 2 3 3 13c1 8 11 9 19 2z"/><path d="M22 15C30 1 42 3 41 13c-1 8-11 9-19 2z"/></g><path class="bd-body" d="M20.5 9h3v15l-1.5 3-1.5-3z"/><path class="bd-ant" d="M21 9C19 4 16 3 14 4M23 9c2-5 5-6 7-5"/></svg>';
};
setup.initBada = function () {
  const root = document.getElementById("f5-bd");
  if (!root) return;
  setup.bdDefaults();
  const V = SugarCube.State.variables;
  const alive = function () { return root.isConnected; };
  let fast = false;
  root.addEventListener("click", function (e) { if (!e.target.closest("button,a")) fast = true; });
  const wait = function (d) { return fast ? Math.min(d, 120) : d; };
  const cond = function (el) { return setup.bdCond(el.dataset.if); };

  root.querySelectorAll("[data-if]:not(.bd-r)").forEach(function (el) { if (!cond(el)) el.remove(); });   /* 조건부 정적 조각 */

  /* 나방(코드로 그림): 문장마다 한 마리씩 늘어난다 */
  const mothBox = root.querySelector(".bd-mothbox");
  let moths = 0;
  function addMoth(n) {
    if (!mothBox) return;
    while (moths < n) {
      const m = document.createElement("span");
      m.className = "bd-moth"; m.innerHTML = setup.mothSVG();
      m.style.left = (6 + Math.random() * 84) + "%"; m.style.top = (8 + Math.random() * 62) + "%";
      m.style.setProperty("--dx", (Math.random() * 40 - 20) + "px"); m.style.setProperty("--dy", (Math.random() * 24 - 12) + "px");
      m.style.animationDelay = (-Math.random() * 3) + "s";
      mothBox.appendChild(m); moths++;
    }
  }
  root.querySelectorAll(".bd-moth1").forEach(function (m) {
    m.innerHTML = setup.mothSVG();
    const fly = function () { m.classList.add("bd-fly"); };
    m.addEventListener("mouseenter", fly); m.addEventListener("click", fly); m.addEventListener("touchstart", fly, { passive: true });
  });
  root.querySelectorAll(".bd-paper").forEach(function (p) {
    p.addEventListener("click", function () { p.classList.toggle("bd-flip"); });
  });

  const sub = root.querySelector(".bd-call-sub");
  let timer = null;
  if (sub && sub.dataset.timer) {                                      /* 통화 시간 00:01, 00:02… */
    let sec = 0;
    timer = setInterval(function () {
      if (!alive()) { clearInterval(timer); return; }
      sec++; sub.textContent = "0" + Math.floor(sec / 60) + ":" + (sec % 60 < 10 ? "0" : "") + (sec % 60);
    }, 1000);
  }
  if (mothBox && mothBox.dataset.start) addMoth(+mothBox.dataset.start);
  function show(el) {
    el.classList.add("bd-on");
    const box = el.closest(".f5-chat-messages");
    if (box) box.scrollTop = box.scrollHeight;
    if (el.dataset.moth) addMoth(+el.dataset.moth);
    if (el.dataset.mothaway && mothBox) mothBox.classList.add("bd-away");
    if (el.dataset.sub && sub) {
      sub.textContent = el.dataset.sub;
      const cs0 = sub.closest(".bd-call"); if (cs0) cs0.classList.remove("bd-screenoff");   /* 껐던 화면이 다시 켜짐(그날 밤의 통화가 이어짐) */
    }
    if (el.dataset.endcall && sub) {                                  /* 통화 종료 → 화면이 꺼지며 글자가 어둡게 반전 */
      if (timer) { clearInterval(timer); timer = null; }
      sub.textContent = "통화 종료 " + sub.textContent;
      const call = sub.closest(".bd-call"); if (call) setTimeout(function () { call.classList.add("bd-off"); }, 1200);
    }
    if (el.dataset.hide) setTimeout(function () { el.classList.remove("bd-on"); }, wait(+el.dataset.hide));
    if (el.dataset.overlap) root.querySelectorAll(".bd-over-pop").forEach(function (o) { o.classList.add("bd-on"); });
    if (el.classList.contains("f5-chat-message")) setup.sfx.play(el.classList.contains("me") ? "send" : "receive");
  }
  function typeInto(el, done) {
    const chars = Array.from(el.dataset.type); el.textContent = ""; let i = 0;
    (function step() {
      if (!alive()) return;
      if (i >= chars.length) return done();
      el.textContent += chars[i++]; setTimeout(step, wait(95));
    })();
  }
  function groupList(g) {
    return Array.from(root.querySelectorAll('.bd-r[data-g="' + g + '"]')).sort(function (a, b) { return (+a.dataset.s || 0) - (+b.dataset.s || 0); });
  }
  function hasGroup(g) { return !!root.querySelector('.bd-r[data-g="' + g + '"]'); }
  function reveal(g) {
    if (!alive()) return;
    const list = groupList(g);
    let i = 0;
    (function next() {
      if (!alive()) return;
      if (i >= list.length) { if (hasGroup(g + 1)) reveal(g + 1); return; }
      const el = list[i++];
      if (!cond(el)) return next();
      setTimeout(function () {
        if (!alive()) return;
        show(el);
        if (el.classList.contains("bd-choice")) return;               /* 선택을 기다린다 */
        if (el.dataset.type) return typeInto(el, next);
        next();
      }, wait(el.dataset.d === undefined ? 700 : +el.dataset.d));
    })();
  }

  root.querySelectorAll(".bd-call.bd-swipe").forEach(function (call) {   /* 화면을 아래로 밀어 닫기 */
    let y0 = null;
    call.addEventListener("pointerdown", function (e) { if (!e.target.closest("button")) y0 = e.clientY; });
    call.addEventListener("pointerup", function (e) {
      const dy = y0 === null ? 0 : e.clientY - y0; y0 = null;
      if (dy > 48) { const later = call.querySelector(".bd-later:not(:disabled)"); if (later && later.closest(".bd-on")) later.click(); }
    });
    call.addEventListener("pointercancel", function () { y0 = null; });
  });

  root.querySelectorAll(".bd-choice").forEach(function (box) {
    const g = +box.dataset.g;
    box.querySelectorAll("button").forEach(function (b) {
      b.addEventListener("click", function () {
        box.querySelectorAll("button").forEach(function (x) { x.disabled = true; if (x !== b) x.classList.add("bd-dim"); });
        b.classList.add("bd-picked");
        if (b.dataset.grey) b.classList.add("bd-grey");
        if (b.classList.contains("bd-later")) {                          /* 화면 끄기 / 아래로 밀어 닫기 = 내일 하자 */
          const cs = b.closest(".bd-call"); if (cs) cs.classList.add("bd-screenoff");
        }
        if (b.dataset.set) { const kv = b.dataset.set.split("="); V[kv[0]] = kv[1]; }
        if (box.dataset.chat) {                                          /* 선택한 문장이 내 말풍선으로 전송된다 */
          const msgs = document.getElementById(box.dataset.chat);
          if (msgs) {
            const row = document.createElement("div"); row.className = "f5-chat-message me";
            row.innerHTML = '<div class="f5-chat-sender">나</div><div class="f5-chat-bubble"></div>';
            row.querySelector(".f5-chat-bubble").textContent = b.dataset.say || b.textContent;
            msgs.append(row); msgs.scrollTop = msgs.scrollHeight; setup.sfx.play("send");
          }
          setTimeout(function () { box.classList.remove("bd-on"); }, 350);
        } else if (box.dataset.vanish) {
          setTimeout(function () { box.classList.remove("bd-on"); }, 350);
        }
        setTimeout(function () { reveal(b.dataset.next ? +b.dataset.next : g + 1); }, wait(600));
      }, { once: true });
    });
  });

  /* 끝 유닛: 「다음 이야기」를 누르면 이름 없는 관리자의 목소리 → 지금까지 지나온 유닛이 거꾸로 되감김(카세트 ◀◀) → 계속되는 알람음 */
  root.addEventListener("click", function (e) {
    const a = e.target.closest("[data-blackout] a, a[data-blackout]");
    if (!a) return;
    e.preventDefault(); e.stopPropagation();
    setup.bdRollback();
  }, true);

  reveal(0);
};

/* 백섭(되돌리기) 연출: 암전 → 관리자 문구(끝마다 다름, setup.bdEndLines — 한 글자씩) → 지나온 유닛 이름이 마지막부터 처음까지 점점 빨리 되감김 → 계속되는 알람음 */
setup.bdLines = ["……원본 식별 실패.", "되돌린다."];
setup.bdEndLines = {                                  /* 끝마다 관리자 문구가 다르다 (대본 수정본) */
  "새로운 약속": ["……원본 식별 실패.", "근데 이번엔 걸었네.", "되돌린다."],
  "지키지 못한 약속": ["……원본 식별 실패.", "되돌린다."]
};
setup.bdRollback = function () {
  if (document.getElementById("bd-black")) return;
  const SKIP = { PassageHeader: 1, PassageFooter: 1, StoryInit: 1 };
  const seen = [];
  (SugarCube.State.expired || []).concat((SugarCube.State.history || []).map(function (m) { return m.title; })).forEach(function (t) {
    if (!t || SKIP[t] || seen[seen.length - 1] === t) return;
    const ps = SugarCube.Story.get(t);
    if (ps && ps.tags.indexOf("임바다분기") > -1) seen.push(t);        /* 임바다 갈래에서 지나온 유닛만 */
  });
  const trail = seen.reverse();                                      /* 마지막으로 지나온 유닛부터 */
  const LINES = setup.bdEndLines[SugarCube.State.passage] || setup.bdLines;
  const ov = document.createElement("div");
  ov.id = "bd-black"; ov.setAttribute("aria-hidden", "true");
  ov.innerHTML = '<div class="bd-rb"><p class="bd-rb-line"></p><div class="bd-rb-rw" hidden><div class="f5-cs-rewind"><i class="f5-cs-reel"></i><i class="f5-cs-reel"></i></div><p class="bd-rb-arrow">◀◀</p><p class="bd-rb-name"></p><div class="bd-rb-bar"><i></i></div></div></div>';
  document.body.appendChild(ov);
  requestAnimationFrame(function () { ov.classList.add("on"); });
  const line = ov.querySelector(".bd-rb-line"), rw = ov.querySelector(".bd-rb-rw"),
        nm = ov.querySelector(".bd-rb-name"), bar = ov.querySelector(".bd-rb-bar i");
  let skip = false;
  ov.addEventListener("click", function () { skip = true; });
  const alive = function () { return ov.isConnected; };
  function finish() { Engine.play("계속되는 알람음"); setTimeout(function () { ov.remove(); }, 160); }
  function typeLine(i) {
    if (!alive()) return;
    if (i >= LINES.length) return setTimeout(rewind, 900);
    const chars = Array.from(LINES[i]); let k = 0; line.textContent = "";
    (function step() {
      if (!alive()) return;
      if (k < chars.length) { line.textContent += chars[k++]; return setTimeout(step, 85); }
      setTimeout(function () { typeLine(i + 1); }, 1000);
    })();
  }
  function rewind() {
    if (!alive()) return;
    line.textContent = ""; rw.hidden = false;
    let n = 0, d = 320;
    (function step() {
      if (!alive()) return;
      if (n >= trail.length || skip) { return setTimeout(finish, 350); }
      nm.textContent = trail[n];
      bar.style.width = (100 - (n / Math.max(1, trail.length - 1)) * 100) + "%";
      n++; d = Math.max(55, d * 0.86);
      setTimeout(step, d);
    })();
  }
  setTimeout(function () { typeLine(0); }, 1300);
};



/* ═════════ 2026-12-10: 유닛 바로가기 (#u=코드) (v0.6.15) ═════════
   · 모든 유닛(패시지)에는 코드 태그가 붙어 있다. S 시작·공통 / M 민규 / B 바다 / K 경민 / H 현준 + 번호 (예: B01). 목록: src/unit_codes.json, docs/유닛_바로가기.md
   · 주소에 #u=코드 가 있으면 그 유닛부터 시작한다. 없는 코드면 시작 화면.
   · 유닛이 바뀔 때마다 주소의 #u= 가 바뀐다(replaceState — 뒤로 가기 기록은 쌓지 않음).
   · 같은 탭에서 주소의 #u= 만 바꿔도 그 유닛으로 이동한다. */
(function () {
  var CODE = /^[SMBKH]\d{2,3}$/;
  var HOME = "F5 : 같은 파일이 있습니다.";
  function want() {                       /* 주소의 #u=값 (없으면 null) */
    var m = /(?:^#|&)u=([^&]*)/i.exec(location.hash || "");
    if (!m) return null;
    try { return decodeURIComponent(m[1]).trim().toUpperCase(); } catch (e) { return m[1].toUpperCase(); }
  }
  function nameOf(code) {                 /* 코드 → 유닛 이름 (없으면 null) */
    if (!code || !CODE.test(code)) return null;
    var list = Story.lookup("tags", code);
    return list && list.length ? list[0].title : null;
  }
  function codeOf(title) {
    var p = Story.get(title), t = (p && p.tags) || [];
    for (var i = 0; i < t.length; i++) if (CODE.test(t[i])) return t[i];
    return null;
  }
  setup.unitNameOf = nameOf; setup.unitCodeOf = codeOf;

  /* 처음 열 때: 주소에 올바른 코드가 있으면 그 유닛을 시작 유닛으로 */
  try { var c0 = want(), n0 = c0 ? nameOf(c0) : null; if (n0) Config.passages.start = n0; } catch (e) {}

  var first = true;
  $(document).on(":passagedisplay", function (ev) {
    var title = ev.passage && ev.passage.title, mine = title && codeOf(title);
    if (first) {
      first = false;
      var w = want();
      if (w !== null) {                   /* 주소로 들어온 경우: 맞는 유닛이 아니면 이동 / 없는 코드면 시작 화면 */
        var n = nameOf(w);
        if (n && n !== title) return Engine.play(n);
        if (!n && title !== HOME) return Engine.play(HOME);
      }
    }
    if (!mine) return;
    try { history.replaceState(history.state, "", location.pathname + location.search + "#u=" + mine); } catch (e) {}
  });

  /* 같은 탭에서 #u= 를 직접 바꿨을 때 (replaceState 로 바꾼 것은 이 이벤트를 일으키지 않는다) */
  window.addEventListener("hashchange", function () {
    var w = want(); if (w === null) return;
    var n = nameOf(w) || HOME, cur = State.passage;
    if (n !== cur) Engine.play(n);
  });
})();

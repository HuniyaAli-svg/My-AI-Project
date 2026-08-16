"""
Quiz Master Game — Flask Backend
=================================
A colorful, animated quiz web game covering 5 subjects
(General Knowledge, Science, Mathematics, Sports, Entertainment),
each with Easy / Medium / Hard difficulty and 6 questions per level.

Features:
  - 10-second countdown timer per question
  - AI-style hint button for each question
  - Player login with name, roll number, and department
  - Best-score tracking per subject and difficulty (saved in the browser)

Run this file, then open the printed local URL in your browser.
"""

from flask import Flask, Response

app = Flask(__name__)

# The entire front-end (HTML + CSS + JavaScript) for the quiz game.
QUIZ_GAME_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Quiz Master Game</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@400;500;600;700&family=Poppins:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
<style>
  :root{
    --bg-1:#150f2d;
    --bg-2:#1f1640;
    --card:#241a4a;
    --card-2:#2c2159;
    --coral:#ff6b8b;
    --gold:#ffd166;
    --teal:#06d6a0;
    --violet:#b98bff;
    --sky:#4cc9f0;
    --text:#f5f0ff;
    --muted:#b3a6d9;
    --success:#06d6a0;
    --error:#ff5c7a;
    --radius:20px;
  }

  *{box-sizing:border-box;margin:0;padding:0;}
  html,body{height:100%;}
  body{
    font-family:'Poppins',sans-serif;
    color:var(--text);
    min-height:100vh;
    overflow-x:hidden;
    background:var(--bg-1);
    position:relative;
  }

  /* ---------- animated aurora background ---------- */
  .aurora{
    position:fixed;
    inset:0;
    z-index:0;
    overflow:hidden;
    background:radial-gradient(circle at 20% 20%, var(--bg-2), var(--bg-1) 60%);
  }
  .blob{position:absolute;border-radius:50%;filter:blur(90px);opacity:.45;will-change:transform;}
  .blob.b1{width:420px;height:420px;background:var(--coral);top:-100px;left:-80px;animation:float1 18s ease-in-out infinite;}
  .blob.b2{width:520px;height:520px;background:var(--violet);bottom:-150px;right:-120px;animation:float2 22s ease-in-out infinite;}
  .blob.b3{width:360px;height:360px;background:var(--sky);top:40%;left:60%;animation:float3 20s ease-in-out infinite;}
  .blob.b4{width:300px;height:300px;background:var(--gold);bottom:10%;left:10%;animation:float1 26s ease-in-out infinite reverse;}
  @keyframes float1{0%,100%{transform:translate(0,0) scale(1);}50%{transform:translate(60px,80px) scale(1.15);}}
  @keyframes float2{0%,100%{transform:translate(0,0) scale(1);}50%{transform:translate(-70px,-50px) scale(1.1);}}
  @keyframes float3{0%,100%{transform:translate(0,0) scale(1);}50%{transform:translate(-40px,60px) scale(1.2);}}

  .stage{
    position:relative;
    z-index:1;
    min-height:100vh;
    display:flex;
    flex-direction:column;
    align-items:center;
    justify-content:center;
    padding:32px 16px;
  }

  .screen{display:none;width:100%;max-width:900px;animation:screenIn .5s ease both;}
  .screen.active{display:flex;flex-direction:column;align-items:center;}
  @keyframes screenIn{from{opacity:0;transform:translateY(18px);}to{opacity:1;transform:translateY(0);}}

  /* ---------- title ---------- */
  .title-wrap{text-align:center;margin-bottom:8px;}
  .title{
    font-family:'Fredoka',sans-serif;
    font-size:clamp(2.2rem,6vw,3.6rem);
    font-weight:700;
    letter-spacing:1px;
    line-height:1.1;
  }
  .title span{display:inline-block;animation:letterPop .6s cubic-bezier(.34,1.56,.64,1) both;}
  @keyframes letterPop{0%{opacity:0;transform:translateY(-30px) rotate(-8deg) scale(.6);}100%{opacity:1;transform:translateY(0) rotate(0) scale(1);}}
  .subtitle{color:var(--muted);font-size:1rem;margin-top:6px;font-weight:400;}

  /* ---------- card ---------- */
  .card{
    background:linear-gradient(160deg,var(--card),var(--card-2));
    border-radius:var(--radius);
    padding:36px 32px;
    box-shadow:0 20px 60px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.05);
    border:1px solid rgba(255,255,255,.06);
    width:100%;
    max-width:460px;
    margin-top:28px;
  }

  .field-label{font-size:.85rem;color:var(--muted);margin-bottom:8px;display:block;font-weight:500;}
  .field-group{margin-bottom:16px;}
  .field-row{display:flex;gap:12px;}
  .field-row .field-group{flex:1;min-width:0;}

  input[type="text"], select{
    width:100%;
    padding:14px 16px;
    border-radius:14px;
    border:2px solid rgba(255,255,255,.08);
    background:rgba(0,0,0,.25);
    color:var(--text);
    font-family:'Poppins',sans-serif;
    font-size:1rem;
    outline:none;
    transition:border-color .25s, box-shadow .25s;
  }
  select{cursor:pointer;}
  select option{background:var(--card);color:var(--text);}
  input[type="text"]:focus, select:focus{border-color:var(--sky);box-shadow:0 0 0 4px rgba(76,201,240,.18);}

  .btn{
    font-family:'Fredoka',sans-serif;
    font-weight:600;
    font-size:1.05rem;
    letter-spacing:.3px;
    border:none;
    border-radius:14px;
    padding:14px 28px;
    cursor:pointer;
    color:#1a1330;
    background:linear-gradient(135deg,var(--gold),var(--coral));
    box-shadow:0 8px 24px rgba(255,107,139,.35);
    transition:transform .2s ease, box-shadow .2s ease, filter .2s ease;
  }
  .btn:hover{transform:translateY(-3px) scale(1.02);box-shadow:0 12px 30px rgba(255,107,139,.5);filter:brightness(1.05);}
  .btn:active{transform:translateY(0) scale(.98);}
  .btn:disabled{opacity:.5;cursor:not-allowed;transform:none;box-shadow:none;}
  .btn.full{width:100%;margin-top:12px;}
  .btn.ghost{background:transparent;color:var(--text);border:2px solid rgba(255,255,255,.18);box-shadow:none;}
  .btn.ghost:hover{border-color:var(--sky);box-shadow:0 0 0 4px rgba(76,201,240,.12);}
  .btn.hint-btn{
    background:linear-gradient(135deg,var(--violet),var(--sky));
    color:#160f2e;
    font-size:.9rem;
    padding:10px 18px;
    box-shadow:0 6px 18px rgba(185,139,255,.35);
  }

  /* ---------- subject grid ---------- */
  .greeting{text-align:center;color:var(--muted);margin-bottom:6px;font-size:1.05rem;}
  .greeting b{color:var(--gold);}

  .grid{
    display:grid;
    grid-template-columns:repeat(auto-fit,minmax(220px,1fr));
    gap:20px;
    width:100%;
    margin-top:28px;
  }

  .subject-card{
    position:relative;
    background:var(--card);
    border-radius:18px;
    padding:26px 22px;
    cursor:pointer;
    overflow:hidden;
    border:1px solid rgba(255,255,255,.06);
    transition:transform .25s ease, box-shadow .25s ease;
    text-align:left;
  }
  .subject-card::before{content:"";position:absolute;left:0;top:0;bottom:0;width:6px;background:var(--accent);transition:width .25s ease;}
  .subject-card:hover{transform:translateY(-8px);box-shadow:0 16px 40px rgba(0,0,0,.4);}
  .subject-card:hover::before{width:100%;opacity:.12;}
  .subject-icon{font-size:2.1rem;display:block;margin-bottom:10px;}
  .subject-name{font-family:'Fredoka',sans-serif;font-size:1.25rem;font-weight:600;margin-bottom:4px;}
  .subject-meta{color:var(--muted);font-size:.85rem;}
  .subject-best{margin-top:12px;font-size:.8rem;color:var(--teal);font-weight:600;}

  /* ---------- difficulty screen ---------- */
  .diff-grid{display:flex;gap:18px;flex-wrap:wrap;justify-content:center;margin-top:28px;}
  .diff-card{
    width:200px;
    background:var(--card);
    border-radius:18px;
    padding:26px 20px;
    text-align:center;
    cursor:pointer;
    border:2px solid rgba(255,255,255,.06);
    transition:transform .25s ease, box-shadow .25s ease, border-color .25s ease;
  }
  .diff-card:hover{transform:translateY(-8px);box-shadow:0 16px 40px rgba(0,0,0,.4);}
  .diff-card.easy:hover{border-color:var(--teal);}
  .diff-card.medium:hover{border-color:var(--gold);}
  .diff-card.hard:hover{border-color:var(--coral);}
  .diff-icon{font-size:2rem;margin-bottom:8px;display:block;}
  .diff-name{font-family:'Fredoka',sans-serif;font-size:1.15rem;font-weight:600;margin-bottom:4px;}
  .diff-meta{color:var(--muted);font-size:.8rem;}

  /* ---------- quiz screen ---------- */
  .quiz-card{max-width:640px;}
  .progress-row{display:flex;justify-content:space-between;align-items:center;width:100%;margin-bottom:14px;font-size:.85rem;color:var(--muted);}
  .progress-track{width:100%;height:10px;background:rgba(255,255,255,.08);border-radius:6px;overflow:hidden;margin-bottom:18px;}
  .progress-fill{height:100%;border-radius:6px;background:linear-gradient(90deg,var(--teal),var(--sky),var(--violet));background-size:200% 100%;animation:gradientMove 3s linear infinite;transition:width .4s ease;}
  @keyframes gradientMove{0%{background-position:0% 0%;}100%{background-position:200% 0%;}}

  /* timer */
  .timer-row{display:flex;align-items:center;justify-content:center;gap:10px;margin-bottom:18px;}
  .timer-ring{
    width:44px;height:44px;
    border-radius:50%;
    display:flex;align-items:center;justify-content:center;
    font-family:'Fredoka',sans-serif;
    font-weight:600;
    font-size:1rem;
    background:conic-gradient(var(--teal) 0deg, rgba(255,255,255,.08) 0deg);
    transition:background 1s linear;
    position:relative;
  }
  .timer-ring::after{
    content:"";
    position:absolute;
    inset:4px;
    border-radius:50%;
    background:var(--card-2);
  }
  .timer-ring span{position:relative;z-index:1;}
  .timer-ring.warning{background:conic-gradient(var(--gold) 0deg, rgba(255,255,255,.08) 0deg);}
  .timer-ring.danger{animation:timerPulse .6s infinite;}
  @keyframes timerPulse{0%,100%{transform:scale(1);}50%{transform:scale(1.08);}}
  .timer-label{color:var(--muted);font-size:.85rem;}

  .question-text{font-family:'Fredoka',sans-serif;font-size:1.4rem;font-weight:600;margin-bottom:16px;line-height:1.4;text-align:center;}

  .hint-row{display:flex;justify-content:center;margin-bottom:18px;}
  .hint-box{
    display:none;
    background:rgba(185,139,255,.12);
    border:1px dashed var(--violet);
    border-radius:12px;
    padding:12px 16px;
    font-size:.9rem;
    color:var(--text);
    margin-bottom:18px;
    animation:hintIn .4s ease both;
  }
  .hint-box.show{display:flex;align-items:flex-start;gap:8px;}
  @keyframes hintIn{from{opacity:0;transform:translateY(-6px);}to{opacity:1;transform:translateY(0);}}

  .options{display:flex;flex-direction:column;gap:12px;}
  .option{
    background:rgba(255,255,255,.04);
    border:2px solid rgba(255,255,255,.08);
    border-radius:14px;
    padding:14px 18px;
    text-align:left;
    color:var(--text);
    font-family:'Poppins',sans-serif;
    font-size:1rem;
    cursor:pointer;
    transition:all .2s ease;
    display:flex;
    align-items:center;
    gap:12px;
  }
  .option:hover{border-color:var(--sky);background:rgba(76,201,240,.08);transform:translateX(4px);}
  .option.correct{background:rgba(6,214,160,.15);border-color:var(--success);animation:pulseGood .5s ease;}
  .option.wrong{background:rgba(255,92,122,.15);border-color:var(--error);animation:shake .4s ease;}
  .option.disabled{pointer-events:none;opacity:.75;}
  .option-letter{width:28px;height:28px;border-radius:8px;background:rgba(255,255,255,.08);display:flex;align-items:center;justify-content:center;font-weight:600;font-size:.85rem;flex-shrink:0;}
  @keyframes pulseGood{0%{transform:scale(1);}50%{transform:scale(1.03);}100%{transform:scale(1);}}
  @keyframes shake{0%,100%{transform:translateX(0);}25%{transform:translateX(-6px);}75%{transform:translateX(6px);}}

  .quiz-footer{display:flex;justify-content:space-between;align-items:center;margin-top:24px;flex-wrap:wrap;gap:10px;}
  .score-pill{background:rgba(255,209,102,.12);color:var(--gold);padding:8px 16px;border-radius:20px;font-weight:600;font-size:.9rem;}

  /* ---------- results screen ---------- */
  .result-emoji{font-size:4rem;margin-bottom:6px;animation:bounceIn .6s cubic-bezier(.34,1.56,.64,1) both;}
  @keyframes bounceIn{0%{transform:scale(.3);opacity:0;}60%{transform:scale(1.15);opacity:1;}100%{transform:scale(1);}}
  .result-score{
    font-family:'Fredoka',sans-serif;
    font-size:2.4rem;
    font-weight:700;
    background:linear-gradient(135deg,var(--gold),var(--coral));
    -webkit-background-clip:text;
    background-clip:text;
    color:transparent;
    margin:8px 0;
  }
  .result-msg{color:var(--muted);margin-bottom:20px;text-align:center;}
  .result-actions{display:flex;gap:14px;flex-wrap:wrap;justify-content:center;margin-top:10px;}

  #confetti-canvas{position:fixed;inset:0;pointer-events:none;z-index:5;}

  footer.credit{position:relative;z-index:1;margin-top:24px;color:var(--muted);font-size:.8rem;text-align:center;}

  /* ---------- credits corner ---------- */
  .credits-corner{
    position:fixed;
    bottom:16px;
    left:16px;
    z-index:20;
    background:rgba(36,26,74,.75);
    backdrop-filter:blur(8px);
    border:1px solid rgba(255,255,255,.1);
    border-radius:14px;
    padding:10px 16px;
    font-size:.72rem;
    color:var(--muted);
    line-height:1.4;
    max-width:220px;
    box-shadow:0 8px 24px rgba(0,0,0,.35);
  }
  .credits-corner b{
    display:block;
    color:var(--gold);
    font-family:'Fredoka',sans-serif;
    font-size:.78rem;
    margin-bottom:2px;
  }

  @media (max-width:520px){
    .card{padding:26px 20px;}
    .field-row{flex-direction:column;gap:0;}
    .credits-corner{max-width:160px;font-size:.65rem;padding:8px 12px;}
  }

  @media (prefers-reduced-motion: reduce){
    *{animation-duration:.01ms !important; animation-iteration-count:1 !important; transition-duration:.01ms !important;}
  }
</style>
</head>
<body>

<div class="aurora">
  <div class="blob b1"></div>
  <div class="blob b2"></div>
  <div class="blob b3"></div>
  <div class="blob b4"></div>
</div>

<canvas id="confetti-canvas"></canvas>

<div class="credits-corner">
  <b>Presented by</b>
  Huniya &middot; Ali &middot; Faria &middot; Rizwan &middot; Minahil &amp; Hadia
</div>

<div class="stage">

  <!-- LOGIN SCREEN -->
  <section class="screen active" id="screen-login">
    <div class="title-wrap">
      <h1 class="title" id="login-title"></h1>
      <p class="subtitle">Test your brain. Beat your best score. Have fun!</p>
    </div>
    <div class="card">
      <div class="field-group">
        <label class="field-label" for="player-name">What should we call you?</label>
        <input type="text" id="player-name" placeholder="Enter your name" maxlength="24" autocomplete="off">
      </div>
      <div class="field-row">
        <div class="field-group">
          <label class="field-label" for="roll-number">Roll number</label>
          <input type="text" id="roll-number" placeholder="e.g. 21-CS-045" maxlength="20" autocomplete="off">
        </div>
        <div class="field-group">
          <label class="field-label" for="department">Department</label>
          <input type="text" id="department" placeholder="e.g. Computer Science" maxlength="30" autocomplete="off">
        </div>
      </div>
      <button class="btn full" id="start-btn">Let's Play 🚀</button>
    </div>
  </section>

  <!-- SUBJECT SELECT SCREEN -->
  <section class="screen" id="screen-subjects">
    <div class="title-wrap">
      <h1 class="title" style="font-size:clamp(1.8rem,4.5vw,2.6rem)">Choose Your Subject</h1>
    </div>
    <p class="greeting">Hey <b id="greet-name">Player</b>, pick a subject to begin!</p>
    <div class="grid" id="subject-grid"></div>
  </section>

  <!-- DIFFICULTY SELECT SCREEN -->
  <section class="screen" id="screen-difficulty">
    <div class="title-wrap">
      <h1 class="title" style="font-size:clamp(1.8rem,4.5vw,2.6rem)">Pick a Difficulty</h1>
    </div>
    <p class="greeting" id="diff-subject-label">Subject</p>
    <div class="diff-grid">
      <div class="diff-card easy" data-diff="easy">
        <span class="diff-icon">🌱</span>
        <div class="diff-name">Easy</div>
        <div class="diff-meta">Simple warm-up questions</div>
      </div>
      <div class="diff-card medium" data-diff="medium">
        <span class="diff-icon">⚡</span>
        <div class="diff-name">Medium</div>
        <div class="diff-meta">A bit more challenging</div>
      </div>
      <div class="diff-card hard" data-diff="hard">
        <span class="diff-icon">🔥</span>
        <div class="diff-name">Hard</div>
        <div class="diff-meta">For the confident minds</div>
      </div>
    </div>
    <button class="btn ghost" style="margin-top:26px;" id="back-to-subjects">← Back to Subjects</button>
  </section>

  <!-- QUIZ SCREEN -->
  <section class="screen" id="screen-quiz">
    <div class="card quiz-card">
      <div class="progress-row">
        <span id="subject-label">Subject</span>
        <span id="question-counter">Question 1 / 6</span>
      </div>
      <div class="progress-track"><div class="progress-fill" id="progress-fill" style="width:0%"></div></div>

      <div class="timer-row">
        <div class="timer-ring" id="timer-ring"><span id="timer-value">10</span></div>
        <span class="timer-label">seconds left</span>
      </div>

      <h2 class="question-text" id="question-text">Question goes here</h2>

      <div class="hint-row">
        <button class="btn hint-btn" id="hint-btn">💡 Need a hint? Ask AI</button>
      </div>
      <div class="hint-box" id="hint-box"><span>🤖</span><span id="hint-text"></span></div>

      <div class="options" id="options-container"></div>
      <div class="quiz-footer">
        <span class="score-pill">Score: <span id="live-score">0</span></span>
        <button class="btn ghost" id="quit-btn">Quit</button>
      </div>
    </div>
  </section>

  <!-- RESULTS SCREEN -->
  <section class="screen" id="screen-results">
    <div class="card" style="text-align:center;">
      <div class="result-emoji" id="result-emoji">🏆</div>
      <h2 class="title" style="font-size:1.6rem;">Well Played!</h2>
      <div class="result-score" id="result-score">0 / 6</div>
      <p class="result-msg" id="result-message"></p>
      <div class="result-actions">
        <button class="btn" id="retry-btn">Retry</button>
        <button class="btn ghost" id="menu-btn">More Subjects</button>
      </div>
    </div>
  </section>

</div>

<footer class="credit">Quiz Master Game &mdash; made with curiosity, coffee &amp; code ☕</footer>

<script>
/* =========================================================
   QUIZ DATA — 5 subjects x 3 difficulty levels x 6 questions
   each question includes a short AI-style hint
========================================================= */
const QUIZ_DATA = {
  gk: {
    name: "General Knowledge", icon: "🧠", color: "var(--coral)",
    levels: {
      easy: [
        { q:"What color do you get by mixing blue and yellow?", options:["Green","Purple","Orange","Pink"], answer:0, hint:"Think of grass and leaves — what color are they usually?" },
        { q:"How many days are there in a week?", options:["5","6","7","8"], answer:2, hint:"Count Monday all the way to Sunday." },
        { q:"What is the capital of Japan?", options:["Seoul","Beijing","Tokyo","Bangkok"], answer:2, hint:"This city hosted the Summer Olympics in 2021." },
        { q:"Which animal is known as the King of the Jungle?", options:["Tiger","Lion","Elephant","Bear"], answer:1, hint:"This big cat has a mane and lives in Africa." },
        { q:"How many continents are there on Earth?", options:["5","6","7","8"], answer:2, hint:"Don't forget the icy one — Antarctica!" },
        { q:"What do bees make?", options:["Milk","Honey","Silk","Butter"], answer:1, hint:"This sweet food is stored in a honeycomb." }
      ],
      medium: [
        { q:"What is the largest country in the world by area?", options:["China","USA","Russia","Canada"], answer:2, hint:"It spans both Europe and Asia." },
        { q:"Which language has the most native speakers worldwide?", options:["English","Spanish","Mandarin Chinese","Hindi"], answer:2, hint:"It's spoken by over a billion people in one country." },
        { q:"What is the national currency of the United Kingdom?", options:["Euro","Pound Sterling","Dollar","Franc"], answer:1, hint:"Its symbol looks like a stylized letter L: £" },
        { q:"Which planet is known as the Red Planet?", options:["Venus","Mars","Jupiter","Saturn"], answer:1, hint:"Its color comes from iron oxide, basically rust." },
        { q:"What is the tallest animal on Earth?", options:["Elephant","Giraffe","Camel","Horse"], answer:1, hint:"This animal has a very long neck." },
        { q:"Which gas makes up most of Earth's atmosphere?", options:["Oxygen","Carbon Dioxide","Nitrogen","Helium"], answer:2, hint:"It makes up about 78% of the air we breathe." }
      ],
      hard: [
        { q:"What is the smallest country in the world by area?", options:["Monaco","Vatican City","San Marino","Malta"], answer:1, hint:"It's located entirely inside the city of Rome." },
        { q:"Which element has the chemical symbol 'Au'?", options:["Silver","Aluminium","Gold","Argon"], answer:2, hint:"Jewelers love this shiny yellow metal." },
        { q:"Who wrote the play 'Romeo and Juliet'?", options:["Charles Dickens","William Shakespeare","Mark Twain","Jane Austen"], answer:1, hint:"This English playwright also wrote 'Hamlet'." },
        { q:"What is the capital of Australia?", options:["Sydney","Melbourne","Canberra","Perth"], answer:2, hint:"It's a common misconception — it's not the biggest city!" },
        { q:"Which organ in the human body produces insulin?", options:["Liver","Pancreas","Kidney","Stomach"], answer:1, hint:"This organ also helps you digest food." },
        { q:"What is the currency of Japan?", options:["Won","Yuan","Yen","Ringgit"], answer:2, hint:"Its symbol looks like this: ¥" }
      ]
    }
  },
  science: {
    name: "Science", icon: "🔬", color: "var(--teal)",
    levels: {
      easy: [
        { q:"What planet do we live on?", options:["Mars","Earth","Venus","Jupiter"], answer:1, hint:"It's the only planet known to support life." },
        { q:"What gas do humans need to breathe to survive?", options:["Carbon Dioxide","Nitrogen","Oxygen","Helium"], answer:2, hint:"Plants release this gas during photosynthesis." },
        { q:"How many legs does a spider have?", options:["6","8","10","4"], answer:1, hint:"Spiders are arachnids, not insects." },
        { q:"What is H2O commonly known as?", options:["Salt","Water","Sugar","Oxygen"], answer:1, hint:"You drink this every single day." },
        { q:"Which part of the body pumps blood?", options:["Brain","Lungs","Heart","Liver"], answer:2, hint:"It's on the left side of your chest." },
        { q:"What force pulls objects toward the Earth?", options:["Magnetism","Gravity","Friction","Energy"], answer:1, hint:"It's why things fall down instead of floating away." }
      ],
      medium: [
        { q:"What is the powerhouse of the cell?", options:["Nucleus","Mitochondria","Ribosome","Cytoplasm"], answer:1, hint:"It's often nicknamed the cell's energy factory." },
        { q:"How many bones are in the adult human body?", options:["186","206","226","246"], answer:1, hint:"Babies actually have more bones than adults!" },
        { q:"What is the boiling point of water in Celsius?", options:["90°C","100°C","110°C","120°C"], answer:1, hint:"This is the boiling point at normal sea-level pressure." },
        { q:"Which planet is closest to the Sun?", options:["Venus","Earth","Mercury","Mars"], answer:2, hint:"It's also the smallest planet in our solar system." },
        { q:"What do plants use sunlight to make food?", options:["Respiration","Photosynthesis","Digestion","Evaporation"], answer:1, hint:"The word starts with 'photo', meaning light." },
        { q:"What is the chemical symbol for sodium?", options:["So","Sd","Na","Sn"], answer:2, hint:"It comes from the Latin word 'natrium'." }
      ],
      hard: [
        { q:"Approximately how fast does light travel per second?", options:["300 km/s","30,000 km/s","300,000 km/s","3,000,000 km/s"], answer:2, hint:"Nothing in the universe travels faster than this." },
        { q:"Which scientist proposed the theory of relativity?", options:["Isaac Newton","Albert Einstein","Galileo Galilei","Nikola Tesla"], answer:1, hint:"He's also known for the equation E = mc²." },
        { q:"What is the atomic number of hydrogen?", options:["0","1","2","3"], answer:1, hint:"It's the simplest and lightest element on the periodic table." },
        { q:"Which blood cells help fight infection?", options:["Red blood cells","White blood cells","Platelets","Plasma cells"], answer:1, hint:"They're a key part of your immune system." },
        { q:"Which gas do plants absorb for photosynthesis?", options:["Oxygen","Nitrogen","Carbon Dioxide","Hydrogen"], answer:2, hint:"We exhale this gas every time we breathe out." },
        { q:"What is the hardest natural substance on Earth?", options:["Iron","Quartz","Diamond","Granite"], answer:2, hint:"It's made of pure carbon and can cut glass." }
      ]
    }
  },
  math: {
    name: "Mathematics", icon: "➗", color: "var(--sky)",
    levels: {
      easy: [
        { q:"What is 5 + 7?", options:["10","11","12","13"], answer:2, hint:"Try counting up from 7, five more times." },
        { q:"What is 9 × 3?", options:["27","18","36","21"], answer:0, hint:"Add 9 three times: 9 + 9 + 9." },
        { q:"How many sides does a triangle have?", options:["2","3","4","5"], answer:1, hint:"Think of a slice of pizza shape." },
        { q:"What is 100 divided by 10?", options:["1","10","100","20"], answer:1, hint:"Move the decimal point one place to the left." },
        { q:"What is half of 50?", options:["20","30","25","15"], answer:2, hint:"Half simply means dividing by 2." },
        { q:"How many minutes are in an hour?", options:["30","45","60","90"], answer:2, hint:"There are also 60 seconds in a minute!" }
      ],
      medium: [
        { q:"What is 12 × 12?", options:["124","144","132","154"], answer:1, hint:"This is the same as 12 squared." },
        { q:"What is the square root of 81?", options:["7","8","9","10"], answer:2, hint:"9 × 9 equals this number." },
        { q:"What is 15% of 200?", options:["20","25","30","35"], answer:2, hint:"Find 10% first, then add half of that again." },
        { q:"How many degrees are in a right angle?", options:["45","90","180","360"], answer:1, hint:"It looks like the corner of a square." },
        { q:"What is 7 squared?", options:["14","42","49","56"], answer:2, hint:"Multiply 7 by itself." },
        { q:"What is the value of pi rounded to 2 decimal places?", options:["3.12","3.14","3.16","3.18"], answer:1, hint:"It's used to find the circumference of a circle." }
      ],
      hard: [
        { q:"What is the square root of 144?", options:["11","12","13","14"], answer:1, hint:"12 × 12 = 144." },
        { q:"What is 13 × 17?", options:["201","211","221","231"], answer:2, hint:"Try 13 × 10 plus 13 × 7." },
        { q:"What is the sum of interior angles of a triangle?", options:["90°","180°","270°","360°"], answer:1, hint:"This is true for every triangle, no matter the shape." },
        { q:"Solve: 2x + 4 = 12. What is x?", options:["2","4","6","8"], answer:1, hint:"Subtract 4 from both sides, then divide by 2." },
        { q:"What is the value of 2 to the power of 5?", options:["16","32","64","10"], answer:1, hint:"Multiply 2 by itself five times: 2×2×2×2×2." },
        { q:"What is the next prime number after 13?", options:["14","15","16","17"], answer:3, hint:"It comes right after 13 in the list of primes." }
      ]
    }
  },
  sports: {
    name: "Sports", icon: "⚽", color: "var(--gold)",
    levels: {
      easy: [
        { q:"How many players are on a football (soccer) team on the field?", options:["9","10","11","12"], answer:2, hint:"Same number as a cricket team on the field." },
        { q:"Which sport uses a shuttlecock?", options:["Tennis","Badminton","Squash","Table Tennis"], answer:1, hint:"The shuttlecock is sometimes called a 'birdie'." },
        { q:"In cricket, how many players are on each team?", options:["9","10","11","12"], answer:2, hint:"Same number as a football (soccer) team." },
        { q:"Which sport is nicknamed 'the beautiful game'?", options:["Basketball","Football (Soccer)","Cricket","Hockey"], answer:1, hint:"It's the world's most popular sport, played with a round ball." },
        { q:"How many rings are there in the Olympic symbol?", options:["4","5","6","7"], answer:1, hint:"Each ring represents a continent." },
        { q:"Which equipment is used to hit the ball in tennis?", options:["Bat","Racket","Stick","Club"], answer:1, hint:"You swing this to hit the ball over the net." }
      ],
      medium: [
        { q:"How many players are on a basketball team on court at once?", options:["4","5","6","7"], answer:1, hint:"Think of positions like point guard and center." },
        { q:"Which country hosted the 2022 FIFA World Cup?", options:["Qatar","Russia","Brazil","UAE"], answer:0, hint:"This Middle Eastern country hosted it in winter, not summer." },
        { q:"In which sport would you perform a 'slam dunk'?", options:["Volleyball","Basketball","Handball","Football"], answer:1, hint:"Players jump high to score this way, right through the hoop." },
        { q:"How many players are on a volleyball team on court?", options:["5","6","7","8"], answer:1, hint:"Three stand in front, three stand behind." },
        { q:"What is the maximum score in ten-pin bowling?", options:["200","250","300","350"], answer:2, hint:"This is called a 'perfect game'." },
        { q:"Which sport is played at Wimbledon?", options:["Golf","Tennis","Cricket","Rugby"], answer:1, hint:"This tournament is famously played on grass courts in London." }
      ],
      hard: [
        { q:"How often are the Summer Olympic Games held?", options:["Every 2 years","Every 3 years","Every 4 years","Every 5 years"], answer:2, hint:"The next Olympics is always a leap-year cycle away." },
        { q:"Which country has won the most FIFA World Cups?", options:["Germany","Argentina","Brazil","Italy"], answer:2, hint:"This South American country has 5 World Cup titles." },
        { q:"What is it called when a bowler takes three wickets on three consecutive balls?", options:["Century","Hat-trick","Maiden Over","Duck"], answer:1, hint:"This term is also used in football when someone scores 3 goals." },
        { q:"What is the approximate length of a marathon?", options:["21 km","32 km","42 km","50 km"], answer:2, hint:"It's named after a famous ancient Greek battle location." },
        { q:"Which sport uses terms like 'love' and 'deuce'?", options:["Badminton","Tennis","Squash","Table Tennis"], answer:1, hint:"A score of zero is called this in this racket sport." },
        { q:"How many players are on the field for one baseball team?", options:["8","9","10","11"], answer:1, hint:"Think of a full baseball lineup taking the field." }
      ]
    }
  },
  entertainment: {
    name: "Entertainment", icon: "🎬", color: "var(--violet)",
    levels: {
      easy: [
        { q:"Which superhero shoots webs and wears a red and blue suit?", options:["Batman","Spider-Man","Superman","Flash"], answer:1, hint:"He was bitten by a radioactive spider." },
        { q:"What is the name of the famous mouse created by Walt Disney?", options:["Jerry","Mickey Mouse","Stuart","Mighty Mouse"], answer:1, hint:"He wears red shorts and big yellow shoes." },
        { q:"Which animated movie features a snowman named Olaf?", options:["Frozen","Moana","Tangled","Encanto"], answer:0, hint:"The most famous song from this movie is 'Let It Go'." },
        { q:"What do we call a movie made using drawings or computer animation?", options:["Documentary","Cartoon / Animated movie","Musical","Thriller"], answer:1, hint:"Pixar and Disney are famous studios for making these." },
        { q:"Which fictional wizard boy has a lightning-shaped scar?", options:["Percy Jackson","Harry Potter","Peter Pan","Aladdin"], answer:1, hint:"He attends a school called Hogwarts." },
        { q:"What color is SpongeBob SquarePants?", options:["Green","Yellow","Orange","Blue"], answer:1, hint:"He lives in a pineapple under the sea." }
      ],
      medium: [
        { q:"Which streaming platform is known for shows like 'Stranger Things'?", options:["Netflix","Hulu","Disney+","Prime Video"], answer:0, hint:"It's one of the most popular platforms for binge-watching." },
        { q:"Who is famously known as the 'King of Pop'?", options:["Elvis Presley","Michael Jackson","Prince","Freddie Mercury"], answer:1, hint:"He was famous for a dance move called the moonwalk." },
        { q:"In Toy Story, who is Woody's best friend, a spaceman toy?", options:["Rex","Buzz Lightyear","Mr. Potato Head","Slinky"], answer:1, hint:"His catchphrase is 'To infinity and beyond!'" },
        { q:"Which movie franchise features lightsabers and the Force?", options:["Star Trek","Star Wars","Marvel","Transformers"], answer:1, hint:"It features Jedi Knights and the Death Star." },
        { q:"What is the name of the fictional African country in 'Black Panther'?", options:["Zamunda","Wakanda","Genovia","Latveria"], answer:1, hint:"It's home to a powerful metal called vibranium." },
        { q:"Which singer is known for the song 'Shape of You'?", options:["Ed Sheeran","Justin Bieber","Shawn Mendes","Bruno Mars"], answer:0, hint:"He's also known for songs like 'Perfect' and 'Photograph'." }
      ],
      hard: [
        { q:"Which Korean film won the Academy Award for Best Picture in 2020?", options:["Oldboy","Parasite","Train to Busan","The Host"], answer:1, hint:"It's a dark comedy about class differences in society." },
        { q:"Who directed the movie 'Jurassic Park'?", options:["James Cameron","Steven Spielberg","George Lucas","Ridley Scott"], answer:1, hint:"He also directed 'E.T.' and 'Jaws'." },
        { q:"Which actor played Iron Man in the Marvel Cinematic Universe?", options:["Chris Evans","Chris Hemsworth","Robert Downey Jr.","Mark Ruffalo"], answer:2, hint:"He played the genius billionaire Tony Stark." },
        { q:"What is the name of the fictional wizarding school in Harry Potter?", options:["Hogwarts","Narnia","Camelot","Xavier's School"], answer:0, hint:"It's located in Scotland in the story." },
        { q:"Which band released the album 'Abbey Road'?", options:["The Rolling Stones","The Beatles","Queen","Pink Floyd"], answer:1, hint:"This British band also released 'Let It Be'." },
        { q:"Which video game franchise features a plumber character named Mario?", options:["Sonic","Super Mario","Zelda","Crash Bandicoot"], answer:1, hint:"His brother in the games is named Luigi." }
      ]
    }
  }
};

const DIFF_SECONDS = 10; // timer duration per question

/* =========================================================
   STATE
========================================================= */
let state = {
  playerName: "", rollNumber: "", department: "",
  currentSubjectKey: null,
  currentDifficulty: null,
  currentIndex: 0,
  score: 0,
  answered: false,
  timeLeft: DIFF_SECONDS,
  timerInterval: null,
  hintUsedThisQuestion: false
};

/* =========================================================
   HELPERS
========================================================= */
function show(screenId){
  document.querySelectorAll(".screen").forEach(s => s.classList.remove("active"));
  document.getElementById(screenId).classList.add("active");
}

function animateTitle(el, text){
  el.innerHTML = "";
  const colors = ["var(--coral)","var(--gold)","var(--teal)","var(--sky)","var(--violet)"];
  [...text].forEach((ch, i) => {
    const span = document.createElement("span");
    span.textContent = ch === " " ? "\\u00A0" : ch;
    span.style.color = ch === " " ? "" : colors[i % colors.length];
    span.style.animationDelay = (i * 0.04) + "s";
    el.appendChild(span);
  });
}

function getBest(subjectKey, diff){
  return localStorage.getItem("qmg_best_" + subjectKey + "_" + diff);
}
function setBest(subjectKey, diff, score, total){
  const current = getBest(subjectKey, diff);
  const label = score + "/" + total;
  if(!current || score > parseInt(current.split("/")[0])){
    localStorage.setItem("qmg_best_" + subjectKey + "_" + diff, label);
  }
}

/* =========================================================
   LOGIN
========================================================= */
animateTitle(document.getElementById("login-title"), "Quiz Master Game");

document.getElementById("start-btn").addEventListener("click", goToSubjects);
["player-name","roll-number","department"].forEach(id => {
  document.getElementById(id).addEventListener("keydown", e => {
    if(e.key === "Enter") goToSubjects();
  });
});

function goToSubjects(){
  const name = document.getElementById("player-name").value.trim() || "Champion";
  const roll = document.getElementById("roll-number").value.trim() || "N/A";
  const dept = document.getElementById("department").value.trim() || "N/A";
  state.playerName = name;
  state.rollNumber = roll;
  state.department = dept;
  document.getElementById("greet-name").textContent = name;
  buildSubjectGrid();
  show("screen-subjects");
}

/* =========================================================
   SUBJECT GRID
========================================================= */
function buildSubjectGrid(){
  const grid = document.getElementById("subject-grid");
  grid.innerHTML = "";
  Object.entries(QUIZ_DATA).forEach(([key, subj]) => {
    const card = document.createElement("div");
    card.className = "subject-card";
    card.style.setProperty("--accent", subj.color);
    card.innerHTML = `
      <span class="subject-icon">${subj.icon}</span>
      <div class="subject-name">${subj.name}</div>
      <div class="subject-meta">3 difficulty levels · 6 questions each</div>
      <div class="subject-best">Tap to choose a difficulty</div>
    `;
    card.addEventListener("click", () => goToDifficulty(key));
    grid.appendChild(card);
  });
}

/* =========================================================
   DIFFICULTY SCREEN
========================================================= */
function goToDifficulty(key){
  state.currentSubjectKey = key;
  const subj = QUIZ_DATA[key];
  document.getElementById("diff-subject-label").innerHTML = subj.icon + " " + subj.name;

  document.querySelectorAll(".diff-card").forEach(card => {
    const diff = card.dataset.diff;
    const best = getBest(key, diff);
    let metaEl = card.querySelector(".diff-meta");
    const baseMeta = {easy:"Simple warm-up questions", medium:"A bit more challenging", hard:"For the confident minds"}[diff];
    metaEl.textContent = baseMeta + (best ? " · Best: " + best : "");
  });

  show("screen-difficulty");
}

document.querySelectorAll(".diff-card").forEach(card => {
  card.addEventListener("click", () => startQuiz(state.currentSubjectKey, card.dataset.diff));
});
document.getElementById("back-to-subjects").addEventListener("click", () => {
  buildSubjectGrid();
  show("screen-subjects");
});

/* =========================================================
   QUIZ FLOW
========================================================= */
function startQuiz(key, difficulty){
  state.currentSubjectKey = key;
  state.currentDifficulty = difficulty;
  state.currentIndex = 0;
  state.score = 0;
  document.getElementById("subject-label").textContent =
    QUIZ_DATA[key].icon + " " + QUIZ_DATA[key].name + " · " + difficulty.charAt(0).toUpperCase() + difficulty.slice(1);
  document.getElementById("live-score").textContent = "0";
  show("screen-quiz");
  renderQuestion();
}

function currentQuestions(){
  return QUIZ_DATA[state.currentSubjectKey].levels[state.currentDifficulty];
}

function renderQuestion(){
  const questions = currentQuestions();
  const q = questions[state.currentIndex];
  state.answered = false;
  state.hintUsedThisQuestion = false;

  document.getElementById("question-counter").textContent =
    "Question " + (state.currentIndex + 1) + " / " + questions.length;
  document.getElementById("progress-fill").style.width =
    (state.currentIndex / questions.length * 100) + "%";
  document.getElementById("question-text").textContent = q.q;

  const hintBox = document.getElementById("hint-box");
  hintBox.classList.remove("show");
  document.getElementById("hint-text").textContent = "";
  const hintBtn = document.getElementById("hint-btn");
  hintBtn.disabled = false;
  hintBtn.textContent = "💡 Need a hint? Ask AI";

  const container = document.getElementById("options-container");
  container.innerHTML = "";
  const letters = ["A","B","C","D"];
  q.options.forEach((opt, i) => {
    const btn = document.createElement("button");
    btn.className = "option";
    btn.innerHTML = `<span class="option-letter">${letters[i]}</span><span>${opt}</span>`;
    btn.addEventListener("click", () => selectAnswer(i, btn, q));
    container.appendChild(btn);
  });

  startTimer();
}

/* ---- hint button ---- */
document.getElementById("hint-btn").addEventListener("click", () => {
  if(state.answered) return;
  const q = currentQuestions()[state.currentIndex];
  const hintBox = document.getElementById("hint-box");
  document.getElementById("hint-text").textContent = q.hint;
  hintBox.classList.add("show");
  state.hintUsedThisQuestion = true;
  const hintBtn = document.getElementById("hint-btn");
  hintBtn.disabled = true;
  hintBtn.textContent = "💡 Hint used";
});

/* ---- timer ---- */
function startTimer(){
  clearInterval(state.timerInterval);
  state.timeLeft = DIFF_SECONDS;
  updateTimerUI();
  state.timerInterval = setInterval(() => {
    state.timeLeft--;
    updateTimerUI();
    if(state.timeLeft <= 0){
      clearInterval(state.timerInterval);
      handleTimeUp();
    }
  }, 1000);
}

function updateTimerUI(){
  const ring = document.getElementById("timer-ring");
  const valueEl = document.getElementById("timer-value");
  valueEl.textContent = state.timeLeft;
  const pct = (state.timeLeft / DIFF_SECONDS) * 360;
  ring.classList.remove("warning","danger");
  let color = "var(--teal)";
  if(state.timeLeft <= 4){ color = "var(--coral)"; ring.classList.add("danger"); }
  else if(state.timeLeft <= 6){ color = "var(--gold)"; ring.classList.add("warning"); }
  ring.style.background = `conic-gradient(${color} ${pct}deg, rgba(255,255,255,.08) 0deg)`;
}

function handleTimeUp(){
  if(state.answered) return;
  state.answered = true;
  const q = currentQuestions()[state.currentIndex];
  const allOptions = document.querySelectorAll(".option");
  allOptions.forEach(o => o.classList.add("disabled"));
  allOptions[q.answer].classList.add("correct");
  document.getElementById("hint-btn").disabled = true;

  setTimeout(goToNextQuestion, 1100);
}

function selectAnswer(selectedIndex, btnEl, q){
  if(state.answered) return;
  state.answered = true;
  clearInterval(state.timerInterval);
  document.getElementById("hint-btn").disabled = true;

  const allOptions = document.querySelectorAll(".option");
  allOptions.forEach(o => o.classList.add("disabled"));

  if(selectedIndex === q.answer){
    btnEl.classList.add("correct");
    state.score++;
    document.getElementById("live-score").textContent = state.score;
  } else {
    btnEl.classList.add("wrong");
    allOptions[q.answer].classList.add("correct");
  }

  setTimeout(goToNextQuestion, 900);
}

function goToNextQuestion(){
  const questions = currentQuestions();
  if(state.currentIndex + 1 < questions.length){
    state.currentIndex++;
    renderQuestion();
  } else {
    finishQuiz();
  }
}

document.getElementById("quit-btn").addEventListener("click", () => {
  clearInterval(state.timerInterval);
  buildSubjectGrid();
  show("screen-subjects");
});

/* =========================================================
   RESULTS
========================================================= */
function finishQuiz(){
  clearInterval(state.timerInterval);
  const questions = currentQuestions();
  const total = questions.length;
  document.getElementById("progress-fill").style.width = "100%";
  setBest(state.currentSubjectKey, state.currentDifficulty, state.score, total);

  const ratio = state.score / total;
  let emoji = "🎉", msg = "";
  if(ratio === 1){ emoji = "🏆"; msg = "Perfect score! You're a true Quiz Master."; }
  else if(ratio >= 0.66){ emoji = "🎉"; msg = "Great job! You really know your stuff."; }
  else if(ratio >= 0.34){ emoji = "👍"; msg = "Nice try! A little more practice and you'll ace it."; }
  else { emoji = "💪"; msg = "Keep going! Every attempt makes you sharper."; }

  document.getElementById("result-emoji").textContent = emoji;
  document.getElementById("result-score").textContent = state.score + " / " + total;
  document.getElementById("result-message").textContent = msg;

  show("screen-results");
  if(ratio >= 0.66) launchConfetti();
}

document.getElementById("retry-btn").addEventListener("click", () => startQuiz(state.currentSubjectKey, state.currentDifficulty));
document.getElementById("menu-btn").addEventListener("click", () => {
  buildSubjectGrid();
  show("screen-subjects");
});

/* =========================================================
   CONFETTI (lightweight canvas burst)
========================================================= */
const canvas = document.getElementById("confetti-canvas");
const ctx = canvas.getContext("2d");
function resizeCanvas(){ canvas.width = window.innerWidth; canvas.height = window.innerHeight; }
resizeCanvas();
window.addEventListener("resize", resizeCanvas);

function launchConfetti(){
  const colors = ["#ff6b8b","#ffd166","#06d6a0","#4cc9f0","#b98bff"];
  const particles = [];
  const count = 120;
  for(let i=0;i<count;i++){
    particles.push({
      x: Math.random() * canvas.width,
      y: -20 - Math.random()*canvas.height*0.3,
      r: 4 + Math.random()*5,
      color: colors[Math.floor(Math.random()*colors.length)],
      vy: 2 + Math.random()*3,
      vx: -1.5 + Math.random()*3,
      rot: Math.random()*360,
      vr: -6 + Math.random()*12
    });
  }
  let frame = 0;
  const maxFrames = 150;
  function animate(){
    ctx.clearRect(0,0,canvas.width,canvas.height);
    particles.forEach(p => {
      p.x += p.vx; p.y += p.vy; p.rot += p.vr;
      ctx.save();
      ctx.translate(p.x, p.y);
      ctx.rotate(p.rot * Math.PI/180);
      ctx.fillStyle = p.color;
      ctx.fillRect(-p.r/2, -p.r/2, p.r, p.r*1.6);
      ctx.restore();
    });
    frame++;
    if(frame < maxFrames){
      requestAnimationFrame(animate);
    } else {
      ctx.clearRect(0,0,canvas.width,canvas.height);
    }
  }
  animate();
}
</script>
</body>
</html>
"""


@app.route("/")
def index():
    """Serve the Quiz Master Game single-page application."""
    return Response(QUIZ_GAME_HTML, mimetype="text/html")


if __name__ == "__main__":
    print("=" * 52)
    print("   QUIZ MASTER GAME is starting...")
    print("   Open this link in your browser:")
    print("   http://127.0.0.1:5000")
    print("=" * 52)
    app.run(debug=True, host="127.0.0.1", port=5000)

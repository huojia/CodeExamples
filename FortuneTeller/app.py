import os
import random
import anthropic
from flask import Flask, jsonify, request, render_template_string

app = Flask(__name__)
client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

# 传统签文数据库（上上签到下下签）
FORTUNES = [
    {
        "id": 1, "grade": "上上签", "title": "乾卦第一签",
        "poem": "春风得意马蹄疾，一日看尽长安花。\n云开雾散见青天，万事如意喜洋洋。",
        "topic": "诸事大吉，前程似锦"
    },
    {
        "id": 2, "grade": "上签", "title": "坤卦第二签",
        "poem": "厚德载物百福来，勤耕细作丰年至。\n积善之家庆有余，天道酬勤自然成。",
        "topic": "厚积薄发，守正待时"
    },
    {
        "id": 3, "grade": "上签", "title": "泰卦第三签",
        "poem": "泰来否往自有时，坚守初心莫动摇。\n好事将临须耐等，云开见日在今朝。",
        "topic": "好运将至，耐心等待"
    },
    {
        "id": 4, "grade": "中签", "title": "谦卦第四签",
        "poem": "谦谦君子温如玉，人情世故需周全。\n低头弯腰非懦弱，退一步来海阔天。",
        "topic": "谦逊处世，以退为进"
    },
    {
        "id": 5, "grade": "中签", "title": "随卦第五签",
        "poem": "顺势而为事半功，随缘不攀心自宁。\n当下因缘莫强求，水到渠成自然成。",
        "topic": "顺应时势，随缘而行"
    },
    {
        "id": 6, "grade": "中签", "title": "观卦第六签",
        "poem": "静观万物皆自得，冷眼旁观看世情。\n心若止水明如镜，是非曲直自分明。",
        "topic": "冷静观察，明辨是非"
    },
    {
        "id": 7, "grade": "中签", "title": "需卦第七签",
        "poem": "时机未到莫强求，蓄势待发积能量。\n山重水复疑无路，柳暗花明又一村。",
        "topic": "蓄势待发，时机将至"
    },
    {
        "id": 8, "grade": "中下签", "title": "困卦第八签",
        "poem": "困境之中见真情，逆境磨砺铸英雄。\n莫因暂难失信心，雨后彩虹更鲜明。",
        "topic": "身处困境，坚守信念"
    },
    {
        "id": 9, "grade": "下签", "title": "否卦第九签",
        "poem": "风云变幻莫测时，凡事三思后行动。\n暗礁险滩需谨慎，逢凶化吉在人心。",
        "topic": "多加谨慎，化险为夷"
    },
    {
        "id": 10, "grade": "下下签", "title": "剥卦第十签",
        "poem": "否极泰来是天道，万物盛极必衰时。\n若问前程宜退守，待时而动是良机。",
        "topic": "退守待时，否极泰来"
    },
    {
        "id": 11, "grade": "上签", "title": "复卦第十一签",
        "poem": "一元复始万象新，旧去新来换乾坤。\n过往已矣不回首，前路光明在眼前。",
        "topic": "旧去新来，重新出发"
    },
    {
        "id": 12, "grade": "上上签", "title": "大有卦第十二签",
        "poem": "天高云淡万里晴，大有所为正当时。\n把握良机勇向前，功成名就在今日。",
        "topic": "大展宏图，功成名就"
    },
    {
        "id": 13, "grade": "中签", "title": "损卦第十三签",
        "poem": "有舍才有得天理，损之又损道自然。\n莫贪眼前小便宜，长远利益在心间。",
        "topic": "舍得之道，长远打算"
    },
    {
        "id": 14, "grade": "上签", "title": "益卦第十四签",
        "poem": "善积财聚福自来，益人益己皆大欢。\n广结善缘行好事，桃李满园香自远。",
        "topic": "广积善缘，福报自来"
    },
    {
        "id": 15, "grade": "中签", "title": "革卦第十五签",
        "poem": "革故鼎新正当时，变中求稳方为佳。\n莫恋旧章失良机，改革创新谱新篇。",
        "topic": "改革创新，变中求稳"
    },
]

# 按主题分类的用户可选场景
TOPICS = [
    {"id": "general", "name": "综合运势", "icon": "🔮"},
    {"id": "career", "name": "事业仕途", "icon": "💼"},
    {"id": "love", "name": "感情姻缘", "icon": "❤️"},
    {"id": "wealth", "name": "财运偏财", "icon": "💰"},
    {"id": "health", "name": "健康平安", "icon": "🌿"},
    {"id": "study", "name": "学业考试", "icon": "📚"},
]

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>🎋 数字签筒 · AI算命</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: "STSong", "SimSun", serif;
    min-height: 100vh;
    background: linear-gradient(135deg, #1a0a00 0%, #3d1a00 50%, #1a0a00 100%);
    color: #f0d080;
    display: flex; flex-direction: column; align-items: center;
    padding: 20px;
  }
  h1 {
    font-size: 2.2em;
    margin: 20px 0 5px;
    text-shadow: 0 0 20px #ff8800;
    letter-spacing: 0.15em;
  }
  .subtitle { color: #c8a060; font-size: 0.95em; margin-bottom: 25px; letter-spacing: 0.1em; }
  .container { width: 100%; max-width: 720px; }

  /* 主题选择 */
  .topic-grid {
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px;
    margin-bottom: 25px;
  }
  .topic-btn {
    background: rgba(255,140,0,0.15);
    border: 1px solid rgba(255,140,0,0.4);
    border-radius: 10px; padding: 12px 8px;
    cursor: pointer; transition: all 0.3s;
    color: #f0d080; font-family: inherit; font-size: 0.9em;
    text-align: center;
  }
  .topic-btn:hover, .topic-btn.active {
    background: rgba(255,140,0,0.35);
    border-color: #ff8800;
    box-shadow: 0 0 12px rgba(255,140,0,0.4);
  }
  .topic-btn .icon { font-size: 1.5em; display: block; margin-bottom: 4px; }

  /* 签筒动画区 */
  .fortune-tube-area {
    display: flex; flex-direction: column; align-items: center;
    margin: 10px 0 25px;
  }
  .tube {
    width: 100px; height: 160px;
    background: linear-gradient(to bottom, #8b4513, #c8832a, #8b4513);
    border-radius: 10px 10px 5px 5px;
    position: relative; cursor: pointer;
    box-shadow: 0 4px 20px rgba(0,0,0,0.5), inset 0 1px 0 rgba(255,255,255,0.2);
    transition: transform 0.1s;
    display: flex; align-items: flex-start; justify-content: center;
    overflow: hidden;
    border: 2px solid #6b3410;
  }
  .tube::before {
    content: "签"; font-size: 1.6em;
    color: rgba(240,208,128,0.6);
    margin-top: 10px; letter-spacing: 0.1em;
  }
  .tube:hover { box-shadow: 0 6px 25px rgba(255,140,0,0.5); }
  .tube.shaking {
    animation: shake 0.5s ease-in-out;
  }
  @keyframes shake {
    0%,100% { transform: rotate(0deg); }
    15% { transform: rotate(-15deg); }
    30% { transform: rotate(12deg); }
    45% { transform: rotate(-10deg); }
    60% { transform: rotate(8deg); }
    75% { transform: rotate(-5deg); }
    90% { transform: rotate(3deg); }
  }
  .draw-btn {
    margin-top: 15px;
    background: linear-gradient(to bottom, #cc6600, #994400);
    border: 2px solid #ff8800;
    color: #ffee99; font-family: inherit;
    font-size: 1.1em; padding: 12px 35px;
    border-radius: 25px; cursor: pointer;
    box-shadow: 0 3px 15px rgba(204,102,0,0.5);
    transition: all 0.3s; letter-spacing: 0.1em;
  }
  .draw-btn:hover:not(:disabled) {
    background: linear-gradient(to bottom, #e67300, #aa5500);
    box-shadow: 0 5px 20px rgba(255,140,0,0.6);
    transform: translateY(-2px);
  }
  .draw-btn:disabled { opacity: 0.6; cursor: not-allowed; }

  /* 签文展示 */
  .fortune-card {
    display: none;
    background: linear-gradient(135deg, rgba(80,30,0,0.9), rgba(50,20,0,0.9));
    border: 1px solid rgba(255,140,0,0.5);
    border-radius: 15px; padding: 25px;
    margin-bottom: 20px;
    box-shadow: 0 5px 25px rgba(0,0,0,0.5);
    animation: fadeIn 0.5s ease;
  }
  @keyframes fadeIn { from { opacity:0; transform:translateY(10px); } to { opacity:1; transform:translateY(0); } }
  .fortune-card.show { display: block; }
  .fortune-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; }
  .fortune-id { font-size: 1.3em; color: #ffcc44; }
  .grade-badge {
    padding: 4px 14px; border-radius: 20px; font-size: 0.85em;
    border: 1px solid currentColor;
  }
  .grade-上上签 { color: #ff4444; border-color: #ff4444; background: rgba(255,68,68,0.1); }
  .grade-上签 { color: #ff8800; border-color: #ff8800; background: rgba(255,136,0,0.1); }
  .grade-中签 { color: #f0d080; border-color: #f0d080; background: rgba(240,208,128,0.1); }
  .grade-中下签 { color: #aabbcc; border-color: #aabbcc; background: rgba(170,187,204,0.1); }
  .grade-下签 { color: #8899aa; border-color: #8899aa; background: rgba(136,153,170,0.1); }
  .grade-下下签 { color: #667788; border-color: #667788; background: rgba(102,119,136,0.1); }
  .fortune-title { font-size: 1.1em; color: #c8a060; margin-bottom: 12px; }
  .fortune-poem {
    font-size: 1.05em; line-height: 2;
    color: #f0e8c0; white-space: pre-line;
    padding: 12px 15px;
    background: rgba(0,0,0,0.2); border-radius: 8px;
    border-left: 3px solid #ff8800;
    margin-bottom: 12px;
  }
  .fortune-topic { color: #c8a060; font-size: 0.9em; }

  /* AI解签 */
  .ai-section {
    background: rgba(0,20,40,0.6);
    border: 1px solid rgba(100,160,255,0.3);
    border-radius: 12px; padding: 20px;
    margin-bottom: 20px;
  }
  .ai-title { color: #88bbff; font-size: 1em; margin-bottom: 12px; display: flex; align-items: center; gap: 8px; }
  .ai-content {
    color: #d0e8ff; line-height: 1.9; font-size: 0.97em;
    min-height: 60px;
  }
  .loading-dots span {
    display: inline-block; width: 8px; height: 8px;
    background: #88bbff; border-radius: 50%; margin: 0 3px;
    animation: bounce 1s infinite;
  }
  .loading-dots span:nth-child(2) { animation-delay: 0.2s; }
  .loading-dots span:nth-child(3) { animation-delay: 0.4s; }
  @keyframes bounce {
    0%,80%,100% { transform: scale(0.6); opacity:0.4; }
    40% { transform: scale(1); opacity:1; }
  }

  /* 再求一签 */
  .again-btn {
    display: none; width: 100%;
    background: rgba(255,140,0,0.1);
    border: 1px solid rgba(255,140,0,0.4);
    color: #f0d080; font-family: inherit; font-size: 1em;
    padding: 12px; border-radius: 10px; cursor: pointer;
    transition: all 0.3s; letter-spacing: 0.1em;
  }
  .again-btn.show { display: block; }
  .again-btn:hover {
    background: rgba(255,140,0,0.2);
    border-color: #ff8800;
  }

  .divider { border: none; border-top: 1px solid rgba(255,140,0,0.2); margin: 20px 0; }
  footer { color: #6b4020; font-size: 0.75em; margin-top: 20px; text-align: center; }
</style>
</head>
<body>
<h1>🎋 数字签筒</h1>
<p class="subtitle">诚心一问，AI为您解签指点迷津</p>

<div class="container">
  <!-- 主题选择 -->
  <div class="topic-grid" id="topicGrid">
    {% for t in topics %}
    <button class="topic-btn {% if loop.first %}active{% endif %}"
            data-id="{{ t.id }}" onclick="selectTopic(this)">
      <span class="icon">{{ t.icon }}</span>{{ t.name }}
    </button>
    {% endfor %}
  </div>

  <!-- 签筒 -->
  <div class="fortune-tube-area">
    <div class="tube" id="tube" onclick="drawFortune()"></div>
    <button class="draw-btn" id="drawBtn" onclick="drawFortune()">🙏 诚心求签</button>
  </div>

  <!-- 签文卡片 -->
  <div class="fortune-card" id="fortuneCard">
    <div class="fortune-header">
      <span class="fortune-id" id="fortuneId"></span>
      <span class="grade-badge" id="gradeBadge"></span>
    </div>
    <div class="fortune-title" id="fortuneTitle"></div>
    <div class="fortune-poem" id="fortunePoem"></div>
    <div class="fortune-topic" id="fortuneTopic"></div>
  </div>

  <!-- AI解签 -->
  <div class="ai-section" id="aiSection" style="display:none">
    <div class="ai-title">🤖 AI解签</div>
    <div class="ai-content" id="aiContent">
      <div class="loading-dots"><span></span><span></span><span></span></div>
    </div>
  </div>

  <button class="again-btn" id="againBtn" onclick="reset()">🔄 再求一签</button>

  <hr class="divider">
  <footer>签文仅供参考 · 信则有，不信则无 · 凡事尽力而为</footer>
</div>

<script>
let currentTopic = 'general';
let isDrawing = false;

function selectTopic(btn) {
  document.querySelectorAll('.topic-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  currentTopic = btn.dataset.id;
}

async function drawFortune() {
  if (isDrawing) return;
  isDrawing = true;

  const tube = document.getElementById('tube');
  const drawBtn = document.getElementById('drawBtn');
  drawBtn.disabled = true;

  // 摇签动画
  tube.classList.add('shaking');
  await new Promise(r => setTimeout(r, 600));
  tube.classList.remove('shaking');

  try {
    const res = await fetch('/draw', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({topic: currentTopic})
    });
    const data = await res.json();

    // 显示签文
    document.getElementById('fortuneId').textContent = `第 ${data.id} 签`;
    const gradeBadge = document.getElementById('gradeBadge');
    gradeBadge.textContent = data.grade;
    gradeBadge.className = `grade-badge grade-${data.grade}`;
    document.getElementById('fortuneTitle').textContent = data.title;
    document.getElementById('fortunePoem').textContent = data.poem;
    document.getElementById('fortuneTopic').textContent = `【${data.topic}】`;

    const card = document.getElementById('fortuneCard');
    card.classList.add('show');

    // 开始AI解签（流式）
    const aiSection = document.getElementById('aiSection');
    const aiContent = document.getElementById('aiContent');
    aiSection.style.display = 'block';
    aiContent.innerHTML = '<div class="loading-dots"><span></span><span></span><span></span></div>';

    const streamRes = await fetch('/interpret', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({fortune: data, topic: currentTopic})
    });

    const reader = streamRes.body.getReader();
    const decoder = new TextDecoder();
    let text = '';
    aiContent.innerHTML = '';

    while (true) {
      const {done, value} = await reader.read();
      if (done) break;
      const chunk = decoder.decode(value, {stream: true});
      text += chunk;
      aiContent.textContent = text;
    }

    document.getElementById('againBtn').classList.add('show');
  } catch(e) {
    alert('求签出错，请稍后再试');
    reset();
  }
}

function reset() {
  isDrawing = false;
  document.getElementById('drawBtn').disabled = false;
  document.getElementById('fortuneCard').classList.remove('show');
  document.getElementById('aiSection').style.display = 'none';
  document.getElementById('againBtn').classList.remove('show');
  document.getElementById('aiContent').innerHTML = '';
}
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE, topics=TOPICS)

@app.route("/draw", methods=["POST"])
def draw():
    fortune = random.choice(FORTUNES)
    return jsonify(fortune)

@app.route("/interpret", methods=["POST"])
def interpret():
    data = request.json
    fortune = data["fortune"]
    topic_id = data.get("topic", "general")

    topic_name = next((t["name"] for t in TOPICS if t["id"] == topic_id), "综合运势")

    prompt = f"""你是一位精通中国传统文化的算命解签大师，擅长结合现代生活给出实用指引。

用户抽到了以下签文，请为其解签：

签号：第{fortune['id']}签（{fortune['grade']}）
签名：{fortune['title']}
签诗：
{fortune['poem']}
主题：{fortune['topic']}

用户所问之事：{topic_name}

请按以下结构解签（用自然流畅的口语，不要用标题标号）：
1. 先用1-2句话点明这支签的总体吉凶走势
2. 结合签诗的意象，对用户所问的"{topic_name}"给出具体的指引和建议（2-3句）
3. 给出1-2条切实可行的行动建议
4. 用一句吉祥话收尾

语言要温暖亲切、通俗易懂，避免过于晦涩的文言文。"""

    def generate():
        with client.messages.stream(
            model="claude-opus-4-6",
            max_tokens=600,
            messages=[{"role": "user", "content": prompt}]
        ) as stream:
            for text in stream.text_stream:
                yield text

    from flask import Response
    return Response(generate(), mimetype="text/plain; charset=utf-8")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)

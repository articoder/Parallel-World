"""Simplified Chinese edition of the offline Reading Bench site.

The exporter builds the Chinese copy from the English page. Each English piece of the page script and
the page shell listed below is replaced by its translation, and each piece must appear exactly as
often as stated. An English edit that leaves a translation behind therefore stops the Chinese build
and names the piece, instead of leaving English text in the Chinese copy.

Kept in English on purpose: the models' own replies (labelled as the original text), model and
product names, image layer codes such as RGB and NDVI, the chart images, and the raw result files
that the pages link to.

Terms used throughout: favourite squares 偏好方格; score beyond favourite squares 扣除偏好方格后的得分;
background false alarms 背景误报; left blank 未作答; likely range 可能范围; mapped feature 已测绘遗迹;
AI assistant AI 助手; image-matching model 图像匹配模型; brightness rule 亮度规则; attempt 尝试;
round 轮; specialist map 专题图; image layer 图层.
"""

from hashlib import sha256
from pathlib import Path

# Each Chinese document records the English text it was translated from, by its SHA-256 hash. When the
# English document changes, the Chinese build stops until the translation is brought up to date and
# the new hash is entered here.
DOCUMENT_SPECS = {
    "progress": {
        "path": Path("report/progress-v2.zh.md"),
        "eyebrow": "项目进展",
        "fallback_title": "项目进展",
        "translated_from": Path("report/progress-v2.md"),
        "source_sha256": "896b53b2244aa3a31b2df2f5d248a89e2edbc0835731bec2123e21c7c14359bf",
    },
    "report": {
        "path": Path("report/technical-results-draft.zh.md"),
        "eyebrow": "技术报告",
        "fallback_title": "技术报告",
        "translated_from": Path("report/technical-results-draft.md"),
        "source_sha256": "1fe391a9440ac2df8038d102b09da6d61b42301a96e3920c73d7b9f00305b11c",
    },
}

DEFAULT_DESTINATION = "exports/local-web-zh"
OFFLINE_NOTE = "离线副本，仅供内部使用。"

# Pieces of web/index.html: (English, Chinese) or (English, Chinese, times it appears).
INDEX = [
    ('<html lang="en-GB">', '<html lang="zh-Hans">'),
    ("<title>Reading Bench · Whitehawk Camp AI Image Review</title>",
     "<title>Reading Bench · Whitehawk Camp AI 读图评估</title>"),
    ('aria-label="Parallel Worlds: AI Image Understanding"', 'aria-label="Parallel Worlds：AI 图像理解"'),
    ('<small aria-hidden="true">AI Image Understanding</small>', '<small aria-hidden="true">AI 图像理解</small>'),
    ('<nav aria-label="Views">', '<nav aria-label="页面">'),
    ('data-view="progress">Progress</a>', 'data-view="progress">项目进展</a>'),
    ('data-view="scores">Results summary</a>', 'data-view="scores">结果摘要</a>'),
    ('data-view="report">Report</a>', 'data-view="report">报告</a>'),
    ('data-view="compare">Compare readings</a>', 'data-view="compare">对比解读</a>'),
    ('data-view="reference">Reference</a>', 'data-view="reference">参考数据</a>'),
    ('data-view="coding">Review descriptions</a>', 'data-view="coding">审阅描述</a>'),
    ('aria-label="Test round"', 'aria-label="测试轮次"'),
    ("Loading Reading Bench…", "正在加载 Reading Bench…"),
    ("Squares marked outside the archaeological map are suggestions to check, not confirmed discoveries.",
     "考古地图以外标出的方格只是有待核查的线索，并非已确认的发现。"),
]

# Pieces of web/app.js, in the order they appear there.
APP = [
    # Test rounds
    ('tab: "Round 1"', 'tab: "第 1 轮"'),
    ('title: "First trial"', 'title: "首次试验"'),
    ("The first version of the test: four AI assistants, an image-matching model and a brightness rule read 19 images of the 10 mapped features and 8 background images, from two image layers.",
     "测试的第一版：四个 AI 助手、一个图像匹配模型和一条亮度规则，读取了两种图层上 10 处已测绘遗迹的 19 张图像和 8 张背景图像。"),
    ("To check that the test works: every tool answers the same blind question, and each answer is scored against the archaeologists' map.",
     "检验测试是否可行：每个工具回答同一个盲测问题，每个回答都对照考古人员绘制的地图计分。"),
    ("A working test and an early warning: three of the four assistants marked squares on at least 7 in 10 background images. None of the 19 images came from a layer where the survey report says the feature can be seen.",
     "得到一套可用的测试，也得到一个早期警示：四个助手中有三个，每 10 张背景图像中至少在 7 张上标出了方格。这 19 张图像都不是来自调查报告认为能看到该遗迹的图层。"),
    ('tab: "Round 2"', 'tab: "第 2 轮"'),
    ('title: "More image layers"', 'title: "增加图层"'),
    ("The same features, tools and instructions, with more image layers, including panels from the figures of ASE Report 2024128. Feature images rose from 19 to 58.",
     "遗迹、工具和指令不变，增加了更多图层，包括取自 ASE Report 2024128 插图的图版。遗迹图像从 19 张增加到 58 张。"),
    ("To compare winter with spring and one type of image with another, and to include images where the survey report says the feature is visible (now 9 of the 10 features).",
     "比较冬季与春季、比较不同类型的图像，并纳入调查报告认为能看到遗迹的图像（现在 10 处遗迹中有 9 处有这类图像）。"),
    ("The winter and spring comparison: no clear difference for the AI assistants. A later check showed that half of the mapped squares sit in the four middle squares, so a tool that favours the middle looks accurate without reading the image.",
     "冬春对比：AI 助手在两季之间没有明显差异。后来的检查发现，一半的遗迹方格位于中间四格，所以偏爱中间的工具不看图像也显得准确。"),
    ('tab: "Round 3"', 'tab: "第 3 轮"'),
    ('title: "Main results"', 'title: "主要结果"'),
    ('tag: "Main"', 'tag: "主结果"'),
    ("The same 66 images. The three main AI assistants read each image with the original instructions and with longer ones (site background, notes on image types, two worked examples), all at Extra High reasoning. Three newer image-matching models joined the original. Each main assistant therefore appears twice; Gemini 3.8 Flash and GPT-6.2-Astra Max were added later for reference.",
     "仍是这 66 张图像。三个主要 AI 助手分别用原始指令和加长指令（场地背景、图像类型说明、两个示例）读取每张图像，推理强度都设为 Extra High。原有的图像匹配模型之外，又加入了三个较新的模型。因此每个主要助手各出现两次；Gemini 3.8 Flash 和 GPT-6.2-Astra Max 是后来加入的，仅供参考。"),
    ("To learn whether better wording, more reasoning or a newer image-matching model helps.",
     "了解改进措辞、加大推理强度或换用较新的图像匹配模型是否有帮助。"),
    ("A clear diagnostic answer: longer instructions, heavier AI settings and newer vision models made no clear difference on 10 features from one site, showing that progress depends on richer multi-site data and paired colour imagery rather than longer prompts. The original instructions and ConvNeXt vision baseline were kept for the final report.",
     "得到明确的诊断：在单一场地的 10 处遗迹上，加长指令、加大 AI 设置和换用较新的视觉模型都没有带来明显差别，说明要取得进展，靠的是更丰富的多场地数据和配对的彩色图像，而不是更长的提示词。最终报告沿用原始指令和 ConvNeXt 视觉基线。"),
    ("Everyday AI assistants spot clear visible marks, but their overall accuracy across all photos is still uncertain.",
     "通用 AI 助手能认出明显可见的痕迹，但在全部照片上的总体准确度仍不确定。"),
    ("When a feature is clearly visible in the survey report, the strongest assistants scored well (+18.9 for GPT-6-Astra and +13.3 for GPT-6.1-Sol). Across all 58 mixed photos, however, their adjusted scores (+2.3 to +7.5) had wide uncertainty ranges crossing zero, showing no clear overall gain beyond picking favourite squares.",
     "在调查报告标为清晰可见的遗迹上，表现最好的助手得分不错（GPT-6-Astra 为 +18.9，GPT-6.1-Sol 为 +13.3）。但在全部 58 张混合照片上，它们扣除偏好后的得分（+2.3 至 +7.5）不确定范围很宽，跨过了零，总体上看不出比挑偏好方格有明显提升。"),
    ("They flag everyday ground marks outside mapped archaeology very often.",
     "它们经常把已测绘遗迹以外的日常地面痕迹标出来。"),
    ("On background photos taken at least 10 metres outside the mapped features, the AI assistants still marked squares on 70.8% to 95.8% of images. Teaching future tools what everyday modern features look like is essential to cut false alarms.",
     "在距已测绘遗迹至少 10 米的背景照片上，AI 助手仍在 70.8% 至 95.8% 的图像上标出了方格。要减少误报，关键是让今后的工具认识日常现代痕迹的样子。"),
    ("Their descriptions match real shapes in the photo, but mistake modern paths and fences for archaeology.",
     "它们的描述与照片中真实的形状相符，但会把现代小路和围栏误认为遗迹。"),
    ("In a review of 264 AI descriptions (awaiting archaeological spot-checking), the assistants almost never invented shapes (0% to 3%) and never wrote vague filler (0%). Instead, they mistook real footpaths, tracks and fences for buried features in 7.6% to 53.0% of replies.",
     "在对 264 条 AI 描述的审阅中（尚待考古人员抽查），助手几乎从不臆造形状（0% 至 3%），也从不写空泛的套话（0%）。它们的问题在于把真实存在的小路、车辙和围栏误认为埋藏遗迹，这类回复占 7.6% 至 53.0%。"),
    ("Example-matching vision tools picked up subtle patterns in open grass, yet left nearly all visible specialist maps blank.",
     "示例匹配视觉工具能捕捉开阔草地上的细微图案，却几乎对所有可见的专题图都未作答。"),
    ("All five vision models beat both favourite-square guessing (+6.3 to +10.1) and random picks on open grass (+6.0 to +9.8). However, specialist plant-health and height maps had too few separate mapped features to compare against, leaving 13 or all 14 visible images blank, and results relied heavily on a few shared-field photos ({further}).",
     "五个视觉模型都胜过按偏好方格猜测（+6.3 至 +10.1），也胜过在开阔草地内随机挑选（+6.0 至 +9.8）。但植被健康图和高程图上可供比对的独立遗迹太少，14 张可见图像中有 13 张或全部未作答，而且结果在很大程度上依赖同一片田地的少数几张照片，详见{further}。"),
    ("Longer instructions and heavier AI settings did not help, while pairing a specialist map with a normal colour photo showed real promise.",
     "加长指令和加大 AI 设置没有帮助，而把专题图与普通彩色照片并排给 AI 看显示出明显潜力。"),
    ("Giving the AI longer instructions with examples (−0.2), more thinking time (+0.3 to +0.6) or newer vision models (+0.0 to +1.9) made no clear difference. In a single exploratory check on GPT-6.1-Sol, showing a specialist map beside a normal colour photo from the same flight was the only change that cut background alarms (from 7 of 8 down to 3 of 8) without losing hits on visible features (64.3%).",
     "给 AI 带示例的加长指令（−0.2）、更多思考时间（+0.3 至 +0.6）或换用较新的视觉模型（+0.0 至 +1.9），都没有明显差别。在对 GPT-6.1-Sol 的一次探索性检查中，把专题图与同一次飞行拍摄的普通彩色照片并排展示，是唯一一项既减少背景误报（从 8 张中 7 张降到 8 张中 3 张）、又没有减少可见遗迹命中（64.3%）的改动。"),
    ("current AI is not a standalone archaeology detector on 10 features from one site, but the assistants' grounded visual observations are ready for workshops alongside archaeologists, and the test results give clear steps for collecting better multi-site and paired colour imagery next.",
     "在单一场地 10 处遗迹的规模上，现有 AI 还不能单独充当考古探测器；但 AI 助手基于画面的观察已经可以在工作坊里配合考古人员使用，测试结果也为下一步收集更好的多场地数据和配对彩色图像指明了具体步骤。"),
    ("The main score measures how well each tool finds mapped features once we remove the habit of guessing the middle squares: 0 means no better than guessing favourite squares, and +10 means 10 percentage points better. Because this test covers 10 features at one site, scores come with wide margins of uncertainty.",
     "主得分衡量的是：扣除猜中间方格的习惯之后，每个工具找到已测绘遗迹的能力。0 表示不比猜偏好方格更好，+10 表示高出 10 个百分点。由于测试只涵盖一个场地的 10 处遗迹，得分的不确定范围较宽。"),
    ("${rounds[id].tab} (${rounds[id].title.toLowerCase()})", "${rounds[id].tab}（${rounds[id].title}）"),

    # How the test images were made
    ("Where the images come from", "图像来源"),
    ("Archaeology South-East recorded two drone surveys of Whitehawk Camp, in December 2023 and April 2024: colour photos plus near-infrared and vegetation layers. Missing layers came from the less detailed figures in ASE Report 2024128. All layers share the same map coordinates.",
     "Archaeology South-East 于 2023 年 12 月和 2024 年 4 月对 Whitehawk Camp 做了两次无人机调查，拍摄了彩色照片以及近红外和植被图层。缺少的图层取自 ASE Report 2024128 中精度较低的插图。所有图层使用同一套地图坐标。"),
    ("How each area was cut", "每块区域如何切取"),
    ("Each mapped feature has one square area, about three times its length (60 to 150 metres across), placed at random over it. The same square is cut from every date and layer. Background areas lie at least 10 metres from any mapped feature.",
     "每处已测绘遗迹对应一块正方形区域，边长约为遗迹长度的三倍（60 至 150 米），随机地覆盖在遗迹上。每个日期、每个图层都切取同一块正方形。背景区域距离任何已测绘遗迹至少 10 米。"),
    ("What each tool receives", "每个工具收到什么"),
    ("The image at a fixed size and a fixed set of instructions. No file name, feature number or answer for the image is given.",
     "固定尺寸的图像和一套固定的指令。不提供文件名、遗迹编号或这张图像的答案。"),
    ("Why a grid", "为什么用网格"),
    ("It turns ‘where is the feature?’ into one question every tool can answer: choose up to three squares, or none. Each square is a known patch of ground, about 15 to 37 metres across, so answers can be checked against the archaeologists’ outline. Matched map is the share of chosen squares the feature covers; Random chance is what choosing at random would score.",
     "网格把“遗迹在哪里？”变成每个工具都能回答的同一个问题：最多选三个方格，也可以一个都不选。每个方格对应一块已知的地面，边长约 15 至 37 米，因此可以对照考古人员绘制的轮廓检查答案。“地图吻合率”是所选方格中被遗迹覆盖的比例；“随机命中率”是随机选择会得到的分数。"),
    ('"Mapped feature"', '"已测绘遗迹"'),
    ('"Background area"', '"背景区域"'),
    ('"Practice image"', '"练习图像"'),
    ("Area ${match[1]} (${windowId})", "区域 ${match[1]}（${windowId}）"),
    ("This document is not included in the offline copy.", "离线副本中没有这份文档。"),
    ("This result is not included in the offline copy.", "离线副本中没有这项结果。"),

    # Compare readings
    ('alt="${escape(item.layer.survey)} ${escape(item.layer.index)} image with a four by four grid"',
     'alt="${escape(item.layer.survey)} ${escape(item.layer.index)} 图像，带四乘四网格"'),
    ('aria-label="AI selections and mapped archaeology overlay"', 'aria-label="AI 选择与已测绘遗迹叠加层"'),
    ("No site areas are available in this round.", "本轮没有可用的场地区域。"),
    ('<span class="size">${w.size_m.toFixed(0)} m</span>', '<span class="size">${w.size_m.toFixed(0)} 米</span>'),
    (" This is an unscored practice image used to check formatting.", "这是一张不计分的练习图像，用来检查回答格式。"),
    (" This background area lies away from the mapped features, so there is no outline to show. Squares marked here count as false alarms.",
     "这块背景区域远离已测绘遗迹，所以没有轮廓可显示。在这里标出的方格算作误报。"),
    (" The amber squares and red line show the feature as mapped by archaeologists; the mapped feature button turns them off and on.",
     "琥珀色方格和红线是考古人员测绘的遗迹，可用“隐藏遗迹轮廓”按钮关闭或重新显示。"),
    ("<h2>Site areas <span", "<h2>场地区域 <span"),
    ("<h1>Compare how each AI read this image</h1>", "<h1>对比各个 AI 如何解读这张图像</h1>"),
    (" · ground area ${item.size_m.toFixed(0)} by ${item.size_m.toFixed(0)} metres",
     " · 地面范围 ${item.size_m.toFixed(0)} × ${item.size_m.toFixed(0)} 米"),
    ("<summary>How these test images were made, and why they have a grid</summary>",
     "<summary>这些测试图像是如何制作的，为什么加网格</summary>"),
    ('aria-label="Image layer"', 'aria-label="图层"'),
    ('id="attempt-label">Attempt</span>', 'id="attempt-label">尝试</span>'),
    ('aria-label="Attempt ${n}"', 'aria-label="第 ${n} 次尝试"'),
    ('"Hide mapped feature"', '"隐藏遗迹轮廓"', 3),
    ('"Show mapped feature"', '"显示遗迹轮廓"', 3),
    (">Show mapped feature</button>", ">显示遗迹轮廓</button>"),
    ("Move your pointer over any square to compare it across all tools. The thickest coloured outline marks each tool's first choice.${areaNote} The AI assistants read each image up to three times: switch Attempt to see their other readings.",
     "把指针移到任一方格上，可在所有工具之间对比这个方格。最粗的彩色框是每个工具的第一选择。${areaNote}AI 助手对每张图像最多读三次：切换“尝试”可查看其他几次的解读。"),
    ("<span>Squares the mapped feature covers</span><span>Feature outline mapped by archaeologists</span>",
     "<span>遗迹覆盖的方格</span><span>考古人员测绘的遗迹轮廓</span>"),
    ("This rule's output", "该规则的输出（英文原文）"),
    ("This image-matching model's output", "该图像匹配模型的输出（英文原文）"),
    ("[0]}'s interpretation", "[0]} 的解读（英文原文）"),
    ('"Fixed rule (same every run)" : `Attempt ${state.repeat}`', '"固定规则（每次结果相同）" : `第 ${state.repeat} 次尝试`'),
    ("This reply was excluded from scoring because of an error, invalid format or disallowed tool call.",
     "这条回复因出错、格式无效或调用了不允许的工具而未计分。"),
    ("<dt>Matched map</dt>", "<dt>地图吻合率</dt>"),
    ("<dt>Random chance</dt>", "<dt>随机命中率</dt>"),
    ("<dt>Stated confidence</dt>", "<dt>自述把握</dt>"),
    ('aria-label="Selected squares"', 'aria-label="所选方格"'),
    ("No squares marked (the tool chose to stay silent)", "未标出方格（该工具选择不作答）"),
    ("No saved reply for this image and attempt.", "这张图像在这次尝试中没有保存的回复。"),

    # Results summary: the four chart views
    ('"the highest score at the top"', '"得分最高的在最上面"', 2),
    ('title: "Score beyond favourite squares"', 'title: "扣除偏好方格后的得分"'),
    ('short: "better than favourite-square guessing"', 'short: "高于偏好方格猜测"'),
    ("How well did it find features after removing middle-square guessing?",
     "扣除猜中间方格的习惯后，它找遗迹的能力如何？"),
    ("Our main score. 0 means no better than always picking favourite squares (skipping a photo also counts as 0), and +10 means 10 percentage points better. The horizontal line shows the uncertainty range across the 10 features: if it crosses 0, there is no clear gain yet.",
     "这是我们的主得分。0 表示不比总挑偏好方格更好（跳过一张照片也计为 0），+10 表示高出 10 个百分点。横线表示 10 处遗迹上的不确定范围：横线跨过 0，就说明还看不出明显提升。"),
    ("Points better than favourite-square guessing (0 = no gain)", "比偏好方格猜测高出的百分点（0 = 无提升）"),
    ('short: "above random guessing (uncorrected)"', 'short: "高于随机猜测（未校正）"'),
    ('title: "Accuracy above random"', 'title: "高于随机的准确度"'),
    ("Raw accuracy before removing middle-square guessing.", "扣除猜中间方格的习惯之前的原始准确度。"),
    ("Raw score on photos where the tool marked at least one square, before subtracting middle-square habits. 0 matches random guessing and +10 means 10 percentage points better. Because half of mapped features sit near the centre, favouring middle squares can boost this raw score.",
     "在工具至少标出一个方格的照片上计算的原始得分，未扣除偏爱中间方格的习惯。0 相当于随机猜测，+10 表示高出 10 个百分点。由于一半的已测绘遗迹靠近中心，偏爱中间方格会抬高这个原始得分。"),
    ("Raw points above random guessing (0 = random)", "高于随机猜测的原始百分点（0 = 随机）"),
    ('title: "Left blank"', 'title: "未作答"'),
    ("How often did it skip a photo that actually contains a mapped feature?",
     "对确实含有已测绘遗迹的照片，它多常不作答？"),
    ("Shows what share of feature photos the tool left completely unmarked. A lower bar means it gave an answer on more features; a high bar means it stayed silent on many mapped features (for example when a vision model had too few other examples to compare against).",
     "显示工具在多大比例的遗迹照片上一个方格也没标。条越短，说明它在越多遗迹上给出了答案；条越长，说明它在许多已测绘遗迹上保持沉默（例如视觉模型可供比对的其他示例太少时）。"),
    ("Share of feature photos left unmarked (%)", "未标记的遗迹照片比例（%）"),
    ('"the fewest skipped photos at the top"', '"未作答最少的在最上面"'),
    ('title: "Background false alarms"', 'title: "背景误报"'),
    ("How often did it raise an alarm on photos outside mapped features?", "在已测绘遗迹以外的照片上，它多常误报？"),
    ("Shows what share of background photos (taken at least 10 metres away from any mapped feature) the tool still marked. A lower bar is better; a high bar means it frequently flags ordinary grass, footpaths, tracks or fences.",
     "显示工具仍在多大比例的背景照片（距任何已测绘遗迹至少 10 米）上标出了方格。条越短越好；条长说明它经常把普通草地、小路、车辙或围栏标出来。"),
    ("Share of background photos marked (%)", "被标记的背景照片比例（%）"),
    ('"the fewest false alarms at the top"', '"误报最少的在最上面"'),

    # Results summary: the selected tool
    ("No results are available yet for this round.", "本轮暂无结果。"),
    ("Not enough usable replies to calculate a score yet.", "可用回复不足，暂时无法计算得分。"),
    ("Clear gain: even at the low end of its uncertainty range, this tool beat favourite-square guessing. Read this alongside skipped photos and false alarms below.",
     "明显提升：即使取不确定范围的下限，这个工具也胜过偏好方格猜测。请结合下面的未作答和误报一起看。"),
    ("Scored above random guessing before removing middle-square habits. Check Score beyond favourite squares for the fairer adjusted result.",
     "在扣除偏爱中间方格的习惯之前，得分高于随机猜测。更公平的校正结果请看“扣除偏好方格后的得分”。"),
    ("Below baseline: it scored worse than favourite-square guessing across these 10 features.",
     "低于基线：在这 10 处遗迹上，它的得分不如偏好方格猜测。"),
    ("Below random guessing across these 10 features.", "在这 10 处遗迹上低于随机猜测。"),
    ("No clear gain confirmed yet: with only 10 features tested, the uncertainty range is wide enough to cross 0.",
     "尚未确认有明显提升：只测试了 10 处遗迹，不确定范围宽到跨过了 0。"),
    ("Too uncertain to separate from random guessing across these 10 features.",
     "在这 10 处遗迹上，不确定性太大，无法与随机猜测区分。"),
    ("${verb} in ${Math.round(rate * total)} of ${total} attempts", "${total} 次尝试中有 ${Math.round(rate * total)} 次${verb}"),
    ('"No usable attempts"', '"没有可用的尝试"'),
    ("Marked at least one square on ${row.n_features_with_lift} of ${row.n_features} features",
     "${row.n_features} 处遗迹中有 ${row.n_features_with_lift} 处至少标出一个方格"),
    ('<div class="eyebrow">Selected tool or model</div>', '<div class="eyebrow">所选工具或模型</div>'),
    ('<span class="reader-lift-unit"> points</span>', '<span class="reader-lift-unit"> 个百分点</span>'),
    ("Uncertainty range (95%): ${points(low)} to ${points(high)} points", "不确定范围（95%）：${points(low)} 至 ${points(high)} 个百分点"),
    ('"Uncertainty range unavailable"', '"无法给出不确定范围"'),
    ("<dt>Mapped features answered</dt>", "<dt>作答的已测绘遗迹</dt>"),
    ("`${row.n_features_with_lift} of ${row.n_features}`", "`${row.n_features_with_lift} / ${row.n_features}`"),
    ("<dt>Skipped feature photos</dt>", "<dt>未作答的遗迹照片</dt>"),
    ('row.n_feature_runs, "Left blank")', 'row.n_feature_runs, "未作答")'),
    ("<dt>False alarms outside features</dt>", "<dt>遗迹以外的误报</dt>"),
    ('row.n_background_runs, "Marked squares")', 'row.n_background_runs, "标出了方格")'),
    ("`${view.guide} Sorted with ${view.best}.`", "`${view.guide}排序：${view.best}。`"),
    ("`${points(value)} pts`", "`${points(value)}`"),

    # Reference: the full score table
    ('"Tool or model", "Name of AI or baseline", "The AI assistant, pre-trained image-matching model or simple rule that read the images."',
     '"工具或模型", "AI 或基线的名称", "读取图像的 AI 助手、预训练图像匹配模型或简单规则。"'),
    ('"Above random", "↑ Higher is better (uncorrected)", "How much better the marked squares matched the archaeological map than uniform random guessing. A value of 0.10 equals +10 percentage points. The count below shows how many of the 10 features were scored. Does not subtract centre-square bias."',
     '"高于随机", "↑ 越高越好（未校正）", "所标方格与考古地图的吻合程度比均匀随机猜测高出多少。0.10 相当于 +10 个百分点。下方的计数显示 10 处遗迹中有几处计了分。未扣除偏爱中心方格的偏差。"'),
    ('"Likely range (95%)", "↑ A higher range is better", "Range of plausible scores estimated by resampling the 10 mapped features. If the range includes zero, the result cannot be separated from chance. Ranking uses the bottom of the range: the higher it sits above zero, the clearer the result."',
     '"可能范围（95%）", "↑ 范围越高越好", "对 10 处已测绘遗迹重复抽样估计出的合理得分范围。范围包含零，结果就无法与偶然区分。排序依据范围的下限：下限高出零越多，结果越明确。"'),
    ('"Random check (p)", "↓ Smaller is less likely by random picks", "How often uniform random guessing would score this high. Because half of the mapped squares sit near the centre of the grid, a tool that favours centre squares can get a small number here without reading the image. Check the position-adjusted scores in the Full scorecard."',
     '"随机检验（p）", "↓ 越小越不像随机挑选", "均匀随机猜测能达到这么高分数的概率。由于一半的遗迹方格靠近网格中心，偏爱中心方格的工具不看图像也可能在这里得到很小的数值。请在完整计分表中查看按位置校正后的得分。"'),
    ('"Left blank", "↓ Lower means fewer silent answers", "Share of valid feature images where the tool chose zero squares. Read this alongside accuracy and background false alarms."',
     '"未作答", "↓ 越低表示沉默越少", "在有效的遗迹图像中，工具一个方格都没选的比例。请结合准确度和背景误报一起看。"'),
    ('"Background marks", "↓ Lower is better", "Share of valid background images where the tool marked at least one square. High values mean frequent false alarms on empty grass or modern traces."',
     '"背景标记", "↓ 越低越好", "在有效的背景图像中，工具至少标出一个方格的比例。数值高，说明它经常在空草地或现代痕迹上误报。"'),
    ('"First choice", "↑ Higher is better", "How often the tool\'s single top-ranked square matched the archaeological map, minus the rate expected by random guessing. Zero means no better than chance."',
     '"第一选择", "↑ 越高越好", "工具排名第一的那个方格与考古地图吻合的频率，减去随机猜测的预期比率。零表示不比偶然更好。"'),
    ('"Consistency", "↑ Higher means steadier repeats", "How closely a tool picked the same squares across three attempts on the same image, from 0 (no overlap) to 1 (identical). A dash means only one fixed run applies."',
     '"一致性", "↑ 越高表示重复越稳定", "工具在同一图像的三次尝试中选出相同方格的程度，从 0（毫无重合）到 1（完全相同）。短横表示只有一次固定运行。"'),
    ('"Shape match", "↑ Higher is better", "Among correctly chosen squares, how often the tool\'s described shape (such as a ring, curve or straight line) matched the mapped archaeological shape."',
     '"形状吻合", "↑ 越高越好", "在选对的方格中，工具描述的形状（如环形、弧线或直线）与测绘的遗迹形状相符的频率。"'),
    ('"Completed", "Aim for full coverage", "Number of saved replies out of all planned replies for that tool. Check Skipped to see whether any saved replies had to be left out."',
     '"已完成", "目标是全部完成", "该工具已保存的回复数与计划回复总数之比。查看“已剔除”列，了解是否有已保存的回复被排除。"'),
    ('"Skipped", "↓ Lower is better", "Saved replies left out of scoring because of an unreadable format, a disallowed tool call or a service error."',
     '"已剔除", "↓ 越低越好", "因格式无法读取、调用了不允许的工具或服务出错而未计分的已保存回复。"'),

    # Results summary: the round guide and findings
    ("You are viewing ${viewing.tab}, the round to quote; the earlier rounds show how the test developed.",
     "你正在查看${viewing.tab}，这是应引用的一轮；前几轮展示了测试的演变过程。"),
    ("You are viewing ${escape(viewing?.tab || state.set)}. ", "你正在查看${escape(viewing?.tab || state.set)}。"),
    ('${rounds[main].tab} gives the main results to quote: <button type="button" class="link-button" data-set="${main}">open ${rounds[main].tab}</button>.',
     '应引用的主要结果在${rounds[main].tab}：<button type="button" class="link-button" data-set="${main}">打开${rounds[main].tab}</button>。', 2),
    ('<h2 id="round-guide-title">What each test round added</h2>', '<h2 id="round-guide-title">每轮测试增加了什么</h2>'),
    (" A tool's score can change between rounds because the images or settings changed, so compare tools within one round.",
     "由于图像或设置有变化，同一工具在不同轮次的得分可能不同，因此请只在同一轮内比较工具。"),
    ('<span class="badge">Viewing</span>', '<span class="badge">当前查看</span>'),
    ("<dt>What it added</dt>", "<dt>增加了什么</dt>"),
    ("<dt>Why</dt>", "<dt>为什么</dt>"),
    ("<dt>What we gained</dt>", "<dt>收获</dt>"),
    ('>Further checks</a>` : "Further checks"', '>补充检查（英文）</a>` : "补充检查"'),
    ('<h2 id="findings-title">What we found</h2>', '<h2 id="findings-title">我们的发现</h2>'),
    ("<strong>What this means:</strong> ${round.meaning}", "<strong>这意味着：</strong>${round.meaning}"),
    ('<h2 id="findings-title">What this round showed</h2>', '<h2 id="findings-title">本轮显示了什么</h2>'),
    ("This round is kept as a record. ", "本轮仅作记录保留。"),

    # Reference: charts by feature and layer
    ('<h2 id="features-and-layers">Results by archaeological feature and image layer</h2>',
     '<h2 id="features-and-layers">按遗迹和图层分列的结果</h2>'),
    ("Each grid shows one tool or model. Rows are the 10 mapped Whitehawk features and columns are different drone or report image layers. Scores average replies that marked at least one square.",
     "每张网格图对应一个工具或模型。行是 Whitehawk 的 10 处已测绘遗迹，列是不同的无人机图层或报告图层。得分是至少标出一个方格的回复的平均值。图表本身为英文。"),
    ("<dt>Blue versus amber</dt>", "<dt>蓝色与琥珀色</dt>"),
    ("Blue means the tool beat random guessing on that feature and layer; amber means it scored below random guessing. A score of +0.10 equals 10 percentage points better than random picks.",
     "蓝色表示该工具在这处遗迹和这个图层上胜过随机猜测；琥珀色表示低于随机猜测。+0.10 相当于比随机挑选高出 10 个百分点。"),
    ("<dt>Grey and dashed boxes</dt>", "<dt>灰色格与虚线框</dt>"),
    ("Abstained means the tool chose zero squares on every valid attempt. No valid runs means no usable reply was saved. No image means that feature did not have a test image on that layer.",
     "图中的 Abstained 表示工具在每次有效尝试中都没有选方格；No valid runs 表示没有保存到可用的回复；No image 表示这处遗迹在该图层上没有测试图像。"),
    ("<dt>Survey visibility notes</dt>", "<dt>调查可见性标注</dt>"),
    ("Small labels record whether ASE Report 2024128 says the feature is visible on that layer. An asterisk flags nearby distractions listed in the CSV, such as paths, tracks or fences.",
     "小标签记录 ASE Report 2024128 是否认为这处遗迹在该图层上可见。星号标出 CSV 中列出的附近干扰物，如小路、车辙或围栏。"),
    ('alt="Feature and layer accuracy chart for ${label}. Full scores and survey notes are available in the CSV."',
     'alt="${label} 按遗迹和图层的准确度图。完整得分和调查标注见 CSV 文件。"'),
    ('alt="Report figure accuracy chart for ${label}."', 'alt="${label} 在报告图版上的准确度图。"'),
    ('aria-label="${label} survey chart PNG">Survey chart (PNG)</a>', 'aria-label="${label} 调查图层图表 PNG">调查图层图表（PNG）</a>'),
    ('aria-label="${label} report figure chart PNG">Report figures chart (PNG)</a>',
     'aria-label="${label} 报告图版图表 PNG">报告图版图表（PNG）</a>'),
    ('aria-label="${label} scores and survey notes CSV">Scores and notes (CSV)</a>',
     'aria-label="${label} 得分与调查标注 CSV">得分与标注（CSV）</a>'),

    # Reference: downloads and table
    ('<h2 id="detailed-scores">Full numbers and downloads</h2>', '<h2 id="detailed-scores">完整数字与下载</h2>'),
    ('">Full scorecard</a>', '">完整计分表（英文）</a>'),
    ('">Every scored reply (CSV)</a>', '">所有计分回复（CSV）</a>'),
    ('">Summary chart (PNG)</a>', '">汇总图（PNG）</a>'),
    ('">Methods and limits</a>', '">方法与局限（英文）</a>'),
    ('">Further checks</a>` : ""}', '">补充检查（英文）</a>` : ""}'),
    ("Select any column heading to rank the tools from best to worst. Select ? beside a heading for a plain-English explanation.",
     "点击任一列标题，可把工具按从好到差排序。点击标题旁的 ? 查看通俗解释。"),
    ('aria-label="About ${label}"', 'aria-label="关于${label}"'),
    ("${r.n_features_with_lift}/${r.n_features} features</small>", "${r.n_features_with_lift}/${r.n_features} 处遗迹</small>"),
    ('a.key.localeCompare(b.key, "en-GB")', 'a.key.localeCompare(b.key, "zh-Hans")'),

    # Results summary page
    ("<h1>Results summary</h1>", "<h1>结果摘要</h1>"),
    (" · mapped archaeology reference</div>", " · 以已测绘遗迹为参照</div>"),
    ("<h1>How the AI tools performed</h1>", "<h1>各 AI 工具的表现</h1>"),
    ("Compare how accurately each AI tool or image-matching model located mapped features, how often it stayed silent, and how often it marked background images.",
     "比较每个 AI 工具或图像匹配模型定位已测绘遗迹的准确度、不作答的频率，以及在背景图像上做标记的频率。"),
    ("<strong>How to read these charts:</strong> start with <strong>Score beyond favourite squares</strong>. Because half of the mapped archaeological squares sit in the four middle squares, simply guessing the centre scores +18.8 on raw accuracy without looking at the photo. Our main score strips out that centre-guessing shortcut; always read it alongside skipped photos and background false alarms.",
     "<strong>怎样读这些图：</strong>先看<strong>扣除偏好方格后的得分</strong>。由于一半的遗迹方格位于中间四格，只猜中心、不看照片，原始准确度就能得到 +18.8。主得分去掉了这条猜中心的捷径；请始终结合未作答和背景误报一起看。"),
    (r'<strong>How to read these charts:</strong> always read raw accuracy alongside background false alarms. Because half of the mapped archaeological squares sit in the four middle squares, simply guessing the centre scores +18.8 points above random without looking at the photo. For scores adjusted for centre-guessing, open the Full scorecard in <a href=\"#/reference\">Reference</a>.',
     r'<strong>怎样读这些图：</strong>请始终把原始准确度和背景误报放在一起看。由于一半的遗迹方格位于中间四格，只猜中心、不看照片，就能比随机高出 +18.8 个百分点。扣除猜中心影响后的得分，请在<a href=\"#/reference\">参考数据</a>中打开完整计分表。'),
    ('aria-label="Explore reader results"', 'aria-label="查看各工具的结果"'),
    ('aria-label="Metric to display"', 'aria-label="显示的指标"'),
    ('aria-label="Select a tool or model"', 'aria-label="选择工具或模型"'),
    ("Click any row to see its plain-English breakdown on the right.", "点击任一行，可在右侧查看通俗解释。"),
    ('aria-label="Selected tool details"', 'aria-label="所选工具详情"'),
    ('Read the full findings and future survey guidance in <a href="#/report">Report</a>, or inspect every raw number and per-feature chart in <a href="#/reference">Reference</a>.',
     '完整的发现和今后调查的建议见<a href="#/report">报告</a>；所有原始数字和逐遗迹图表见<a href="#/reference">参考数据</a>。'),

    # Progress and Report pages
    ('"Project progress" : "Technical report"', '"项目进展" : "技术报告"'),
    ('id="doc-toc-title">Contents</p>', 'id="doc-toc-title">目录</p>'),
    ('Browse interactive scores in <a href="#/scores">Results summary</a> or per-image selections in <a href="#/compare">Compare readings</a>.',
     '交互式得分见<a href="#/scores">结果摘要</a>，逐张图像的选择见<a href="#/compare">对比解读</a>。'),
    ('class="doc-back-top">Back to top</button>', 'class="doc-back-top">回到顶部</button>'),
    (r"/^\d{1,2}\s+[A-Z][a-z]+\s+\d{4}\b/", r"/^\d{4}\s*年\s*\d{1,2}\s*月\s*\d{1,2}\s*日/"),
    (r"/^Figure\s+\d+\.\s*/", r"/^图\s*\d+[.．:：]?\s*/"),

    # Reference page and loading messages
    ("<h1>Detailed results</h1>", "<h1>详细结果</h1>", 2),
    (" · reference</div>", " · 参考数据</div>"),
    ("The full score table for every tool, results for each feature and image layer, and the files they come from.",
     "每个工具的完整得分表、按遗迹和图层分列的结果，以及这些结果的来源文件。"),
    ("This view could not be loaded.", "无法加载此页面。"),
    ("No test rounds are available yet.", "暂无测试轮次。"),
    ("Reading Bench could not be loaded.", "无法加载 Reading Bench。"),
]

# Display labels that come with the data rather than the page script. Names of models, products and
# image layer codes stay as they are.
SURVEYS = {
    "December 2023": "2023 年 12 月",
    "April 2024": "2024 年 4 月",
    "December 2023 or April 2024 (flight not stated)": "2023 年 12 月或 2024 年 4 月（未注明航次）",
}
LAYER_PARTS = {**SURVEYS, "Report figure": "报告图版"}
READERS = {
    "Brightness rule": "亮度规则",
    "GPT-6.1-Sol · Extra High · tuned prompt": "GPT-6.1-Sol · Extra High · 加长指令",
    "Claude Opus 5.5 · Extra High · tuned prompt": "Claude Opus 5.5 · Extra High · 加长指令",
    "GPT-6-Astra · Extra High · tuned prompt": "GPT-6-Astra · Extra High · 加长指令",
    "Vision model ConvNeXt": "视觉模型 ConvNeXt",
    "Vision model DINOv3 ConvNeXt-B": "视觉模型 DINOv3 ConvNeXt-B",
    "Vision model ConvNeXt · one other feature": "视觉模型 ConvNeXt · 只需一处其他遗迹",
    "Vision model DINOv3 ViT-L, web": "视觉模型 DINOv3 ViT-L，网络图像版",
    "Vision model DINOv3 ViT-L, satellite": "视觉模型 DINOv3 ViT-L，卫星图像版",
}
SHAPES = {
    "ring or curve": "环形或弧线",
    "straight line": "直线",
    "patch or area": "斑块或片区",
    "spot or pit": "点状或坑状",
    "unsure": "不确定",
}
CONFIDENCE = {"low": "低", "medium": "中", "high": "高"}

# Appended to the stylesheet. Chinese text uses the system's Chinese fonts, headings drop the negative
# letter spacing that suits Latin type, and running text gets a little more line height.
CSS = """
/* Chinese edition */
:root:lang(zh) {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei",
    "Noto Sans CJK SC", "Source Han Sans SC", system-ui, sans-serif;
  line-height: 1.6;
}
:lang(zh) :is(h1, h2, h3, .panel-heading h2, .round-name strong, .finding-claim, .score-reader h3,
  .doc-article .doc-lead, .doc-article h2, .doc-article h3) { letter-spacing: 0; }
:lang(zh) :is(em, i, cite) { font-style: normal; }
:lang(zh) h1 { line-height: 1.3; }
:lang(zh) .doc-header h1 { max-width: 24em; line-height: 1.3; }
:lang(zh) .doc-article { line-height: 1.8; }
:lang(zh) .doc-article .doc-lead { line-height: 1.7; }
:lang(zh) .finding-claim { line-height: 1.5; }
/* Tool names wrap at their spaces and commas, never inside a Chinese word such as 卫星图像版. */
:lang(zh) :is(.score-row-name, .reader-name) { word-break: keep-all; overflow-wrap: anywhere; }
"""


def translate(text, pieces, where):
    """Replace every English piece with its translation, after checking how often each appears."""
    problems = []
    for english, chinese, *times in pieces:
        expected = times[0] if times else 1
        found = text.count(english)
        if found != expected:
            problems.append(f"found {found} times, expected {expected}: {english[:90]}")
            continue
        text = text.replace(english, chinese)
    if problems:
        raise ValueError(f"The Chinese translation of {where} is out of date with the English text:\n  "
                         + "\n  ".join(problems))
    return text


def translate_data(sets, responses):
    """Translate the display labels that come with the exported data, in place."""
    for test_set in sets:
        for reader in test_set["readers"]:
            reader["label"] = READERS.get(reader["label"], reader["label"])
    for data in responses.values():
        for window in data.get("/api/windows", []):
            for item in window["items"]:
                layer = item["layer"]
                layer["survey"] = SURVEYS.get(layer["survey"], layer["survey"])
                layer["label"] = " · ".join(LAYER_PARTS.get(part, part) for part in layer["label"].split(" · "))
        for path, runs in data.items():
            if not path.startswith("/api/runs"):
                continue
            for run in runs:
                run["label"] = READERS.get(run.get("label"), run.get("label"))
                run["confidence"] = CONFIDENCE.get(run.get("confidence"), run.get("confidence"))
                for cell in run.get("cells") or []:
                    cell["shape"] = SHAPES.get(cell.get("shape"), cell.get("shape"))
    return sets, responses


def check_documents(root_dir):
    """Stop the build when a Chinese document is missing or was translated from an older English text."""
    problems = []
    for spec in DOCUMENT_SPECS.values():
        english, chinese = root_dir / spec["translated_from"], root_dir / spec["path"]
        if not english.is_file():
            continue
        if not chinese.is_file():
            problems.append(f"{spec['path']} is missing; translate {spec['translated_from']}")
            continue
        found = sha256(english.read_bytes()).hexdigest()
        if found != spec["source_sha256"]:
            problems.append(f"{spec['translated_from']} has changed since it was translated. Update {spec['path']} "
                            f"to match, then set its source_sha256 in readbench/zh.py to {found}")
    if problems:
        raise ValueError("The Chinese documents are out of date:\n  " + "\n  ".join(problems))

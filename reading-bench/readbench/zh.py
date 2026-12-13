"""Simplified Chinese edition of the offline Reading Bench site.

The exporter builds the Chinese copy from the English page. Each English piece of the page script and
the page shell listed below is replaced by its translation, and each piece must appear exactly as
often as stated. An English edit that leaves a translation behind therefore stops the Chinese build
and names the piece, instead of leaving English text in the Chinese copy.

Kept in English on purpose: the models' own replies (labelled as the original text), model and
product names, image layer codes such as RGB and NDVI, the chart images, and the raw result files
that the pages link to.

Terms used throughout: main score (position-adjusted) 主得分（已校正位置）;
raw score 未校正得分; guessing by position 按位置盲猜; blind guessing 盲猜;
background false alarms 背景误报; left blank 未作答; likely range 可能范围; mapped feature 已测绘遗迹;
everyday AI assistant 通用 AI 助手; visual matching model 视觉匹配模型; brightness rule 亮度规则; attempt 尝试;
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
        "source_sha256": "07d646c733b9ef614b0ed053edac46a8780a12697c7d76b2d5a74f0a00c598a9",
    },
    "report": {
        "path": Path("report/technical-results-draft.zh.md"),
        "eyebrow": "完整报告",
        "fallback_title": "完整报告",
        "translated_from": Path("report/technical-results-draft.md"),
        "source_sha256": "5b957825a7c08a45873b47aa44635b1954c636e1533226b4a1e9015ddd077fd0",
    },
}

DEFAULT_DESTINATION = "exports/local-web-zh"
OFFLINE_NOTE = "离线副本，仅供内部使用。"
# The English page of the Chinese edition links back to the Chinese page under this name.
LANGUAGE_NAME = "中文"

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
    ("The first version of the test: four everyday AI assistants, one visual matching model and a simple rule that picks unusually bright or dark squares read 19 images of the 10 mapped features and 8 background images, from two map layers.",
     "测试的第一版：四个通用 AI 助手、一个视觉匹配模型和一条“只挑格外亮或暗的方格”的简单规则，读取了两种地图图层上 10 处已测绘遗迹的 19 张图像和 8 张背景图像。"),
    ("To check that the test works: every tool answers the same blind question, and each answer is scored against the archaeologists' map.",
     "检验测试是否可行：每个工具回答同一个不给答案的问题，每个回答都对照考古人员绘制的地图计分。"),
    ("A working test and an early warning: three of the four AI assistants marked squares on at least 7 in 10 background images. None of the 19 feature images came from a layer where the survey report says the feature can be seen.",
     "得到一套可用的测试，也得到一个早期警示：四个通用 AI 助手中有三个，每 10 张背景图像里至少在 7 张上标出了方格。这 19 张遗迹图像都不是来自调查报告标明可以看到遗迹的图层。"),
    ('tab: "Round 2"', 'tab: "第 2 轮"'),
    ('title: "More image layers"', 'title: "增加图层"'),
    ("The same features, tools and instructions, with more map layers added, including figures extracted from ASE Report 2024128. Feature images rose from 19 to 58.",
     "遗迹、工具和指令不变，增加了更多地图图层，包括从 ASE Report 2024128 插图中提取的地图。遗迹图像从 19 张增加到 58 张。"),
    ("To compare winter with spring and one map type with another, and to include images where the survey report says the feature is visible (now 9 of the 10 features).",
     "比较冬季与春季、比较不同类型的地图，并纳入调查报告标明可以看到遗迹的图像（覆盖 10 处遗迹中的 9 处）。"),
    ("The winter and spring comparison showed no clear difference for the AI assistants. A follow-up check showed that half of all mapped feature squares sit in the middle four squares, so a tool that favours the centre looks good on raw scores without reading the image.",
     "冬春对比显示，通用 AI 助手在两季之间没有明显差异。随后的检查发现，一半的遗迹方格落在正中间的四格里，所以偏爱中间的工具即使没看懂图像，未校正得分也会显得偏高。"),
    ('tab: "Round 3"', 'tab: "第 3 轮"'),
    ('title: "Main results"', 'title: "主要结果"'),
    ('tag: "Main"', 'tag: "主结果"'),
    ("The same 66 images. The three main AI assistants read each image with the original short instructions and again with longer guided instructions (site background, notes on map types and two examples), all at Extra High thinking effort. Three newer visual matching models joined the original. Each main assistant therefore appears twice; Gemini 3.8 Flash and GPT-6.2-Astra Max were added later for reference.",
     "仍是这 66 张图像。三个主要通用 AI 助手分别用简短的原始指令和带示例的加长指令（包含场地背景、地图类型说明和两个样例）读取每张图像，均采用高强度思考模式（Extra High）。原有的视觉匹配模型之外，又加入了三个较新的模型。因此每个主要助手各出现两次；Gemini 3.8 Flash 和 GPT-6.2-Astra Max 是后来补充加入的，仅供参考。"),
    ("To test whether longer instructions, more thinking time or a newer visual matching model helps.",
     "检验加长指令、增加思考时间或换用较新的视觉匹配模型是否有帮助。"),
    ("A clear answer: longer instructions, heavier AI settings and newer visual models made no clear difference on 10 features from one site, showing that real progress depends on broader multi-site data and paired colour photos rather than longer instructions. The original instructions and ConvNeXt visual baseline were kept for the final report.",
     "得到明确的结论：在单一场地的 10 处遗迹上，加长指令、加大 AI 设置和换用较新的视觉模型都没有带来明显差别，说明真正取得进展要靠更丰富的多场地数据和配对彩色照片，而不是把指令写得更长。最终报告沿用原始指令和 ConvNeXt 视觉基线。"),
    ("Everyday AI assistants spot clear visible marks, but their overall score across all images is still uncertain.",
     "通用 AI 助手能认出明显可见的痕迹，但在全部图像上的总体得分仍不确定。"),
    ("On the 14 images where the survey report marks a feature as visible, the strongest assistants scored well (+18.9 points for GPT-6-Astra and +13.3 points for GPT-6.1-Sol). Across all 58 mixed test images, however, their main scores (+2.3 to +7.5 points) had wide likely ranges crossing 0, showing no clear overall gain beyond guessing by position.",
     "在调查报告标明遗迹清晰可见的 14 张图像上，表现最好的助手得分不错（GPT-6-Astra 为 +18.9 个百分点，GPT-6.1-Sol 为 +13.3 个百分点）。但在全部 58 张混合测试图上，它们的主得分（+2.3 至 +7.5 个百分点）可能范围很宽且跨过了 0，总体上看不出比按位置盲猜有明确优势。"),
    ("They flag everyday ground marks outside mapped archaeology very often.",
     "它们经常把已测绘遗迹以外的日常地面痕迹标出来。"),
    ("On background images taken at least 10 metres outside the mapped features, the AI assistants still marked squares on 70.8% to 95.8% of images (roughly 7 to 10 out of every 10). Teaching future tools what everyday modern features look like is essential to cut false alarms.",
     "在距已测绘遗迹至少 10 米的背景图像上，AI 助手仍在 70.8% 至 95.8% 的图像上标出了方格（大约每 10 张就有 7 到 10 张被误标）。要减少误报，关键是让今后的工具认识日常现代痕迹的样子。"),
    ("Their descriptions match real shapes in the image, but mistake modern paths and fences for archaeology.",
     "它们的描述与图像中真实的形状相符，但容易把现代小路和围栏误认为遗迹。"),
    ("In an AI-assisted review of 264 descriptions (not independently checked by an archaeologist), the assistants almost never invented shapes (0% to 3%) and never wrote vague filler (0%). Instead, they mistook real footpaths, tracks and fences for buried features in 7.6% to 53.0% of replies.",
     "在对 264 条描述的 AI 辅助审阅中（未经考古人员独立复核），助手几乎从不臆造形状（0% 至 3%），也从不写空泛的套话（0%）。它们的问题在于把真实存在的小路、车辙和围栏误认为埋藏遗迹，这类回复占 7.6% 至 53.0%。"),
    ("Visual matching models picked up subtle patterns in open grass, yet left nearly all visible specialist maps blank.",
     "视觉匹配模型能捕捉开阔草地上的细微图案，却几乎对所有可见的专题图都未作答。"),
    ("All five visual matching models beat both guessing by position (+6.3 to +10.1 points) and blind picks inside open grass (+6.0 to +9.8 points). However, specialist plant health and ground height maps had too few separate mapped features to compare against, leaving 13 or all 14 visible images blank, and results relied heavily on a few photos of the same grass field ({further}).",
     "五个视觉匹配模型都胜过按位置盲猜（+6.3 至 +10.1 个百分点），也胜过在开阔草地内盲选（+6.0 至 +9.8 个百分点）。但植被健康图和地形高度图上可供比对的独立遗迹太少，14 张可见图像中有 13 张或全部未作答，而且结果高度依赖同一片草地的少数几张照片，详见{further}。"),
    ("Longer instructions and heavier AI settings did not help, while pairing a specialist map with a normal colour photo showed real promise.",
     "加长指令和加大 AI 设置没有带来明显帮助，而把专题图与普通彩色照片并排展示显示出明显潜力。"),
    ("Compared with the original settings, longer instructions with examples (score change −0.2 points), more thinking time (+0.3 to +0.6 points) and newer visual models (+0.0 to +1.9 points) made no clear difference. In a single exploratory check on GPT-6.1-Sol, showing a specialist map beside a normal colour photo from the same flight was the only change that cut background false alarms (from 7 of 8 down to 3 of 8) without losing hits on visible features (64.3%).",
     "与原始设置相比，带示例的加长指令（得分变化 −0.2 个百分点）、更多思考时间（+0.3 至 +0.6 个百分点）以及换用较新的视觉模型（+0.0 至 +1.9 个百分点），都没有带来明显差别。在对 GPT-6.1-Sol 的一次探索性检查中，把专题图与同一次飞行拍摄的普通彩色照片并排展示，是唯一一项既减少背景误报（从 8 张中 7 张降到 8 张中 3 张）、又没有减少可见遗迹命中（64.3%）的改动。"),
    ("current AI is not a standalone archaeology detector on 10 features from one site. Even so, the assistants' grounded visual observations are ready to spark workshop discussions alongside archaeologists, and these tests point directly to multi-site data and paired colour imagery for future work.",
     "在单一场地 10 处遗迹的规模上，现有 AI 还不能单独充当考古探测器。即便如此，通用 AI 助手基于画面的观察已经适合在工作坊里配合考古人员引发讨论，测试结果也为今后收集多场地数据和配对彩色图像指明了具体方向。"),
    ("Each test image is divided into a 4×4 grid of 16 squares, and each tool picks up to three squares where it thinks a feature lies, or leaves the image blank. Because half of the mapped feature squares sit in the middle four squares, our main score subtracts what a tool's chosen grid positions alone would earn on the other features: 0 means no better than guessing by position, positive scores are better and negative scores are worse. Because this test covers 10 features at one site, scores come with wide margins of uncertainty.",
     "每张测试图分为 4×4 共 16 个方格，每个工具最多挑出三个它认为有遗迹的方格，也可以留空不选。由于一半的已测绘遗迹方格落在正中间的四格里，我们的主得分先扣掉靠挑固定位置本身在其他遗迹上就能拿到的分数：0 表示不比按位置盲猜更好，正分越高越准，负分说明不如盲猜。由于测试只涵盖单一场地的 10 处遗迹，得分的可能范围较宽。"),
    ("${rounds[id].tab} (${rounds[id].title.toLowerCase()})", "${rounds[id].tab}（${rounds[id].title}）"),

    # How the test images were made
    ("Where the images come from", "图像来源"),
    ("Archaeology South-East recorded two drone surveys of Whitehawk Camp, in December 2023 and April 2024: colour photos plus near-infrared and plant health maps. Missing layers came from the less detailed figures in ASE Report 2024128. All layers share the same map coordinates.",
     "Archaeology South-East 于 2023 年 12 月和 2024 年 4 月对 Whitehawk Camp 做了两次无人机调查，拍摄了彩色照片、近红外图和植被健康图。缺少的图层取自 ASE Report 2024128 中精度较低的插图。所有图层使用同一套地图坐标。"),
    ("How each area was cut", "每块区域如何切取"),
    ("Each mapped feature has one square area, about three times its length (60 to 150 metres across), placed at random over it. The same square is cut from every date and layer. Background areas lie at least 10 metres from any mapped feature.",
     "每处已测绘遗迹对应一块正方形区域，边长约为遗迹长度的三倍（60 至 150 米），随机地覆盖在遗迹上。每个日期、每个图层都切取同一块正方形。背景区域距离任何已测绘遗迹至少 10 米。"),
    ("What each tool receives", "每个工具收到什么"),
    ("Everyday AI assistants receive the gridded image at a fixed size with fixed written instructions. Visual matching models (ConvNeXt and DINOv3) receive the same ground patch without grid lines or text instructions, comparing each square against example squares from other separate features on the same layer. No file name, feature number or answer for the target image is ever given.",
     "通用 AI 助手收到带网格的固定尺寸图像和一套固定的文字指令。视觉匹配模型（ConvNeXt 和 DINOv3）收到不含网格线和文字指令的同一块地面图像，将每个方格与同一图层上其他独立遗迹的样例方格进行比较。任何工具都不会收到待测图像的文件名、遗迹编号或答案。"),
    ("Why a grid", "为什么用网格"),
    ("It turns ‘where is the feature?’ into one question every tool can answer: choose up to three squares, or none. Each square is a known patch of ground, about 15 to 37 metres across, so answers can be checked against the archaeologists’ outline. On mapped feature images, Matched map is the share of chosen squares that overlap the feature, and Blind-guess chance is the hit rate expected from picking squares blindly.",
     "网格把“遗迹在哪里？”变成每个工具都能回答的同一个问题：最多选三个方格，也可以一个都不选。每个方格对应一块已知的地面，边长约 15 至 37 米，因此可以对照考古人员绘制的轮廓检查答案。在已测绘遗迹图像上，“地图吻合率”是所选方格中命中遗迹的比例，“盲猜命中率”是完全盲选时的预期命中比例。"),
    ("Ordinary colour drone photograph", "普通彩色航拍照片"),
    ("Near-infrared greyscale map showing subtle differences in grass moisture and vigour",
     "近红外灰度图，凸显草地水分与长势的细微差异"),
    ("Shaded ground height map showing slight bumps and hollows",
     "地形高低阴影图，凸显地表的微弱起伏与洼地"),
    ("Plant health map highlighting subtle grass differences",
     "植被健康专题图，凸显肉眼难见的草地微弱变化"),
    ("`${base} (extracted from ASE Report 2024128, lower detail than raw survey files)`",
     "`${base}（提取自 ASE Report 2024128 插图，清晰度低于原始调查文件）`"),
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
    (" The amber squares and red line show the feature as mapped by archaeologists; the button above turns them off and on.",
     "琥珀色方格和红线是考古人员测绘的遗迹，上方按钮可以隐藏或重新显示它们。"),
    ("<h2>Site areas <span", "<h2>场地区域 <span"),
    ("<h1>Compare how each AI read this image</h1>", "<h1>对比各个 AI 如何解读这张图像</h1>"),
    (" · ground area ${item.size_m.toFixed(0)} by ${item.size_m.toFixed(0)} metres",
     " · 地面范围 ${item.size_m.toFixed(0)} × ${item.size_m.toFixed(0)} 米"),
    ("<summary>How these test images were made, and why they have a grid</summary>",
     "<summary>这些测试图像是如何制作的，为什么加网格</summary>"),
    ('For a fuller walkthrough of how everyday AI assistants, visual matching models (ConvNeXt and DINOv3) and the brightness rule were tested, see <a href="#/report/9">Section 9 of the Report</a>.',
     '关于通用 AI 助手、视觉匹配模型（ConvNeXt 和 DINOv3）及亮度规则的具体测试方式，详见<a href="#/report/9">报告第 9 节</a>。'),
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
    ("This visual matching model's output", "该视觉匹配模型的输出（英文原文）"),
    ("[0]}'s interpretation", "[0]} 的解读（英文原文）"),
    ('"Same every run" : `Attempt ${state.repeat}`', '"每次结果相同" : `第 ${state.repeat} 次尝试`'),
    ("This reply was excluded from scoring because of an error, invalid format or disallowed tool call.",
     "这条回复因出错、格式无效或调用了不允许的工具而未计分。"),
    ("<dt>Matched map</dt>", "<dt>地图吻合率</dt>"),
    ("<dt>Blind-guess chance</dt>", "<dt>盲猜命中率</dt>"),
    ('"Not scored (excluded)"', '"未计分（已剔除）"'),
    ('"No false alarm (left blank)"', '"无误报（未作答）"'),
    ('"False alarm (1 square marked)"', '"误报（标出 1 格）"'),
    ("`False alarm (${run.cells.length} squares marked)`", "`误报（标出 ${run.cells.length} 格）`"),
    ("<dt>Result</dt>", "<dt>结果</dt>"),
    ("<dt>Stated confidence</dt>", "<dt>自述把握</dt>"),
    ('aria-label="Selected squares"', 'aria-label="所选方格"'),
    ("No squares marked (the tool chose to stay silent)", "未标出方格（该工具选择不作答）"),
    ("No saved reply for this image and attempt.", "这张图像在这次尝试中没有保存的回复。"),

    # Results summary: the four chart views
    ('"the highest score at the top"', '"得分最高的在最上面"', 2),
    ('title: "Main score"', 'title: "主得分"'),
    ('short: "above guessing by position"', 'short: "高于按位置盲猜"'),
    ("After removing position habits, such as picking the centre.",
     "扣除总猜中间等固定位置影响后的得分。"),
    ("0 means no better than guessing by position (blank replies also count as 0). Each horizontal line shows the likely range across the 10 features: if it crosses 0, there is no clear gain yet.",
     "0 表示不比按位置盲猜更好（未作答也计为 0）。每条横线代表 10 处遗迹上的可能范围：横线跨过 0，说明还看不出明确优势。"),
    ("Main score (0 = no better than guessing by position)", "主得分（0 = 不比按位置盲猜更好）"),
    ('short: "above blind guessing (unadjusted)"', 'short: "高于盲猜（未校正）"'),
    ('title: "Raw score"', 'title: "未校正得分"'),
    ("Score above blind guessing before removing position habits.", "未扣除固定位置影响前、比盲猜高出的原始得分。"),
    ("Score on images where the tool marked at least one square, before subtracting position habits. 0 matches blind guessing, positive is better and negative is worse; favouring the middle four squares can inflate this raw score.",
     "只在工具至少标出一个方格的图像上计算，未扣除总猜中间等固定位置影响。0 相当于盲猜，正分更好，负分更差；偏爱中间四格会抬高这个未校正得分。"),
    ("Raw score above blind guessing (0 = blind guessing)", "高于盲猜的未校正得分（0 = 盲猜）"),
    ('title: "Left blank"', 'title: "未作答"'),
    ("How often did it leave a mapped feature image blank?",
     "面对含有已测绘遗迹的图像，它多常留空不答？"),
    ("Share of feature images where the tool marked zero squares. A shorter bar means it answered on more features; a long bar means it stayed silent often (for example when a visual model had too few other examples to compare against).",
     "工具在多大比例的遗迹图像上一个方格也没标。条越短，说明它在越多遗迹上给出了答案；条越长，说明它经常保持沉默（例如视觉匹配模型缺少可供比对的其他样例时）。"),
    ("Feature images left blank (%)", "未作答的遗迹图像比例（%）"),
    ('"the fewest blank images at the top"', '"未作答最少的在最上面"'),
    ('short: "of feature images left blank"', 'short: "遗迹图像中未作答的比例"'),
    ("Each blank reply counts as 0 in the main score, the same as guessing by position, so frequent blanks pull that score towards 0.",
     "每次未作答在主得分中计为 0，与按位置盲猜相同，因此未作答越多，主得分越被拉向 0。"),
    ("The raw score counts only attempts where the tool marked squares, so blank replies do not enter that score.",
     "未校正得分只统计工具标出了方格的尝试，未作答的尝试不计入这个得分。"),
    ('title: "Background false alarms"', 'title: "背景误报"'),
    ("How often did it flag images outside mapped features?", "在已测绘遗迹以外的背景图像上，它多常误报？"),
    ("Share of background images (at least 10 metres away from any mapped feature) where the tool still marked squares. A shorter bar is better; a long bar means it often flags ordinary grass, footpaths, tracks or fences.",
     "工具仍在多大比例的背景图像（距任何已测绘遗迹至少 10 米）上标出了方格。条越短越好；条越长说明它经常把普通草地、小路、车辙或围栏标出来。"),
    ("Background images marked (%)", "被标记的背景图像比例（%）"),
    ('"the fewest false alarms at the top"', '"误报最少的在最上面"'),
    ('short: "of background images marked"', 'short: "背景图像中标出方格的比例"'),
    ("Background images lie at least 10 metres from any mapped feature. Every attempt that marked a square there counts as a false alarm.",
     "背景图像距任何已测绘遗迹至少 10 米。凡是在这里标出了方格的尝试，都算作误报。"),

    # Results summary: the selected tool
    ("No results are available yet for this round.", "本轮暂无结果。"),
    ("Not enough usable replies to calculate a score yet.", "可用回复不足，暂时无法计算得分。"),
    ("Clear gain: even at the low end of its likely range, this tool beat guessing by position. Read this alongside blank images and false alarms below.",
     "明确优势：即使取可能范围的下限，这个工具也胜过按位置盲猜。请结合下面的未作答比例和误报率一起看。"),
    ("Scored above blind guessing before removing position habits. Switch to Main score for the fairer position-adjusted result.",
     "在扣除固定位置影响之前高于盲猜。更公平的校正结果请切换到“主得分”。"),
    ('Scored above blind guessing before removing position habits. For the fairer position-adjusted result, open the Full scorecard in <a href="#/reference">Reference</a>.',
     '在扣除固定位置影响之前高于盲猜。按位置校正后更公平的结果，请在<a href="#/reference">参考数据</a>中打开完整计分表。'),
    ("Below guessing: it scored worse than guessing by position across these 10 features.",
     "不如盲猜：在这 10 处遗迹上，表现不如按位置盲猜。"),
    ("Below blind guessing across these 10 features.", "在这 10 处遗迹上不如盲猜。"),
    ("No clear gain yet: with only 10 features tested, the likely range is wide enough to cross 0.",
     "尚无明确优势：只测试了 10 处遗迹，可能范围宽到跨过了 0。"),
    ("Too uncertain to separate from blind guessing across these 10 features.",
     "在这 10 处遗迹上不确定性太大，无法与盲猜区分。"),
    ("${verb} in ${Math.round(rate * total)} of ${total} attempts", "${total} 次尝试中有 ${Math.round(rate * total)} 次${verb}"),
    ('"No usable attempts"', '"没有可用的尝试"'),
    ("Marked at least one square on ${row.n_features_with_lift} of ${row.n_features} features",
     "${row.n_features} 处遗迹中有 ${row.n_features_with_lift} 处至少标出一个方格"),
    ("Partial run: ${row.n_valid} usable replies saved out of ${row.n_expected} planned, so attempt counts are lower than for complete runs.",
     "部分运行：计划 ${row.n_expected} 条回复中保存了 ${row.n_valid} 条可用回复，因此尝试次数少于完整运行。"),
    ('<div class="eyebrow">Selected tool or model</div>', '<div class="eyebrow">所选工具或模型</div>'),
    ('<span class="reader-lift-unit"> points</span>', '<span class="reader-lift-unit"> 个百分点</span>'),
    ("Likely range (95%): ${points(low)} to ${points(high)} points", "可能范围（95%）：${points(low)} 至 ${points(high)} 个百分点"),
    ('"Likely range unavailable"', '"无法给出可能范围"'),
    ("<dt>Mapped features answered</dt>", "<dt>作答的已测绘遗迹</dt>"),
    ("`${row.n_features_with_lift} of ${row.n_features}`", "`${row.n_features_with_lift} / ${row.n_features}`"),
    ("<dt>Feature images left blank</dt>", "<dt>未作答的遗迹图像</dt>"),
    ('row.n_feature_runs, "Left blank")', 'row.n_feature_runs, "未作答")'),
    ("<dt>Background false alarms</dt>", "<dt>背景区域误报</dt>"),
    ('row.n_background_runs, "Marked squares")', 'row.n_background_runs, "标出了方格")'),
    ("`${view.guide} Sorted with ${view.best}.`", "`${view.guide}排序：${view.best}。`"),
    ("`${points(value)} pts`", "`${points(value)}`"),

    # Reference: the full score table
    ('"Tool or model", "Name of AI or baseline", "The everyday AI assistant, visual matching model or simple rule that read the images."',
     '"工具或模型", "AI 或基线的名称", "读取图像的通用 AI 助手、视觉匹配模型或简单规则。"'),
    ('"Main score", "↑ Higher is better (position-adjusted)", "Our main score after removing what a tool\'s chosen grid positions alone would earn on the other features, in percentage points (blank replies count as 0). 0 means no better than guessing by position, positive is better and negative is worse. The 95% likely range sits underneath."',
     '"主得分", "↑ 越高越好（已校正位置）", "扣除工具所选网格位置本身在其他遗迹上就能拿到的分数后的主得分，单位为百分点（未作答计为 0）。0 表示不比按位置盲猜更好，正分更好，负分更差。下方括号为 95% 可能范围。"'),
    ('"Raw score", "↑ Higher is better (unadjusted)", "How much better the marked squares matched the archaeologists\' map than blind guessing, in percentage points (0 = blind guessing). Does not subtract position habits such as favouring the centre. The count below shows how many of the 10 features were scored."',
     '"未校正得分", "↑ 越高越好（未校正）", "所标方格与考古地图的吻合程度比盲猜高出多少个百分点（0 = 盲猜），未扣除总猜中间等固定位置影响。下方计数显示 10 处遗迹中有几处计了分。"'),
    ('"Likely range (95%)", "↑ A higher range is better", "Range of plausible raw scores across the 10 mapped features (in percentage points). If the range includes 0, the raw score cannot be separated from blind guessing. Ranking uses the bottom of the range: the higher it sits above 0, the clearer the result."',
     '"可能范围（95%）", "↑ 范围越高越好", "未校正得分在这 10 处已测绘遗迹上的合理范围（单位为百分点）。范围包含 0，就无法与盲猜区分。排序依据范围下限：下限高出 0 越多，结果越明确。"'),
    ('"Blind-guess check (p)", "↓ Smaller is less likely by blind guessing", "How often blind guessing would score this high. Because half of the mapped squares sit near the centre of the grid, a tool that favours centre squares can get a small number here without reading the image. Check Main score or the Full scorecard for adjusted results."',
     '"盲猜检验（p）", "↓ 越小越不像盲猜", "完全盲猜能拿到这么高分数的概率。由于一半的遗迹方格靠近网格中心，偏爱中心方格的工具不看图像也可能在这里得到很小的数值。校正后的结果请看主得分或完整计分表。"'),
    ('"Left blank", "↓ Lower means fewer blank answers", "Share of valid feature images where the tool chose zero squares. Read this alongside scores and background false alarms."',
     '"未作答", "↓ 越低表示留空越少", "在有效的遗迹图像中，工具一个方格都没选的比例。请结合得分和背景误报一起看。"'),
    ('"Background false alarms", "↓ Lower is better", "Share of valid background images where the tool marked at least one square. High values mean frequent false alarms on empty grass or modern traces."',
     '"背景误报", "↓ 越低越好", "在有效的背景图像中，工具至少标出一个方格的比例。数值高，说明它经常在空草地或现代痕迹上误报。"'),
    ('"First choice", "↑ Higher is better", "How much better the tool\'s single top-ranked square matched the archaeologists\' map than blind guessing, in percentage points. 0 means no better than blind guessing."',
     '"第一选择", "↑ 越高越好", "工具排名第一的那个方格与考古地图吻合的程度比盲猜高出多少个百分点。0 表示不比盲猜更好。"'),
    ('"Consistency", "↑ Higher means steadier repeats", "How closely a tool picked the same squares across three attempts on the same image, from 0 (no overlap) to 1 (identical). A dash means only one fixed run applies."',
     '"一致性", "↑ 越高表示重复越稳定", "工具在同一图像的三次尝试中选出相同方格的程度，从 0（毫无重合）到 1（完全相同）。短横表示只有一次固定运行。"'),
    ('"Shape match", "↑ Higher is better", "Among correctly chosen squares, how often the tool\'s described shape (such as a ring, curve or straight line) matched the mapped archaeological shape."',
     '"形状吻合", "↑ 越高越好", "在选对的方格中，工具描述的形状（如环形、弧线或直线）与测绘的遗迹形状相符的频率。"'),
    ('"Completed", "Aim for full coverage", "Number of saved replies out of all planned replies for that tool. Check Excluded to see whether any saved replies had to be left out."',
     '"已完成", "目标是全部完成", "该工具已保存的回复数与计划回复总数之比。查看“已剔除”列，了解是否有已保存的回复被排除。"'),
    ('"Excluded", "↓ Lower is better", "Saved replies left out of scoring because of an unreadable format, a disallowed tool call or a service error."',
     '"已剔除", "↓ 越低越好", "因格式无法读取、调用了不允许的工具或服务出错而未计分的已保存回复。"'),

    # Results summary: the round guide and findings
    ("You are viewing ${viewing.tab}, the main results for the project; the earlier rounds show how the test developed.",
     "你正在查看${viewing.tab}，这是本项评估的主要结果；前两轮展示了测试逐步完善的过程。"),
    ("You are viewing ${escape(viewing?.tab || state.set)}. ", "你正在查看${escape(viewing?.tab || state.set)}。"),
    ('For the main results, <button type="button" class="link-button" data-set="${main}">open ${rounds[main].tab}</button>.',
     '查看主要结果请<button type="button" class="link-button" data-set="${main}">打开${rounds[main].tab}</button>。', 2),
    ('<h2 id="round-guide-title">What each test round added</h2>', '<h2 id="round-guide-title">每轮测试增加了什么</h2>'),
    (" A tool's score can change between rounds because the images or settings changed, so compare tools within one round.",
     "由于图像或设置有变化，同一工具在不同轮次的得分可能不同，因此请只在同一轮内比较工具。"),
    ('<span class="badge">Viewing</span>', '<span class="badge">当前查看</span>'),
    ("<dt>What it added</dt>", "<dt>增加了什么</dt>"),
    ("<dt>Why</dt>", "<dt>为什么</dt>"),
    ("<dt>What we gained</dt>", "<dt>收获</dt>"),
    ('>technical checks</a>` : "technical checks"', '>技术补充检查（英文）</a>` : "技术补充检查"'),
    ('<h2 id="findings-title">What we found</h2>', '<h2 id="findings-title">我们的发现</h2>'),
    ("<strong>What this means:</strong> ${round.meaning}", "<strong>这意味着：</strong>${round.meaning}"),
    ('<h2 id="findings-title">What this round showed</h2>', '<h2 id="findings-title">本轮显示了什么</h2>'),
    ("This earlier round is kept as background. ", "较早的这一轮保留作过程记录。"),

    # Reference: charts by feature and layer
    ('<h2 id="features-and-layers">Results by archaeological feature and image layer</h2>',
     '<h2 id="features-and-layers">按遗迹和图层分列的结果</h2>'),
    ("Each grid shows one tool or model. Rows are the 10 mapped Whitehawk features and columns are different drone or report image layers. Values show raw scores (before removing position habits) averaged over replies that marked at least one square.",
     "每张网格图对应一个工具或模型。行是 Whitehawk 的 10 处已测绘遗迹，列是不同的无人机图层或报告图层。数值为未校正得分（未扣除固定位置影响），仅对至少标出一个方格的回复取平均。图表本身为英文。"),
    ("<dt>Blue versus amber</dt>", "<dt>蓝色与琥珀色</dt>"),
    ("Blue means the tool beat blind guessing on that feature and layer; amber means it scored worse than blind guessing. In these charts, +0.10 equals +10 percentage points.",
     "蓝色表示该工具在这处遗迹和这个图层上高于盲猜；琥珀色表示低于盲猜。图中的 +0.10 相当于 +10 个百分点。"),
    ("<dt>Grey and dashed boxes</dt>", "<dt>灰色格与虚线框</dt>"),
    ("Abstained means the tool chose zero squares on every valid attempt. No valid runs means no usable reply was saved. No image means that feature did not have a test image on that layer.",
     "图中的 Abstained 表示工具在每次有效尝试中都没有选方格；No valid runs 表示没有保存到可用的回复；No image 表示这处遗迹在该图层上没有测试图像。"),
    ("<dt>Survey visibility notes</dt>", "<dt>调查可见性标注</dt>"),
    ("Small labels record whether ASE Report 2024128 says the feature is visible on that layer. An asterisk flags nearby distractions listed in the downloadable notes (CSV), such as paths, tracks or fences.",
     "小标签记录 ASE Report 2024128 是否认为这处遗迹在该图层上可见。星号标出附带标注表（CSV）中列出的附近干扰物，如小路、车辙或围栏。"),
    ('alt="Feature and layer accuracy chart for ${label}. Full scores and survey notes are available in the CSV."',
     'alt="${label} 按遗迹和图层的得分图。完整得分和调查标注见 CSV 文件。"'),
    ('alt="Report figure accuracy chart for ${label}."', 'alt="${label} 在报告图版上的得分图。"'),
    ('aria-label="${label} survey chart PNG">Survey chart (PNG)</a>', 'aria-label="${label} 调查图层图表 PNG">调查图层图表（PNG）</a>'),
    ('aria-label="${label} report figure chart PNG">Report figures chart (PNG)</a>',
     'aria-label="${label} 报告图版图表 PNG">报告图版图表（PNG）</a>'),
    ('aria-label="${label} scores and survey notes CSV">Scores and notes (CSV)</a>',
     'aria-label="${label} 得分与调查标注 CSV">得分与标注（CSV）</a>'),

    # Reference: downloads and table
    ('<h2 id="detailed-scores">Full numbers and downloads</h2>', '<h2 id="detailed-scores">完整数字与下载</h2>'),
    ('">Full scorecard</a>', '">完整计分表（英文）</a>'),
    ('">Every scored reply (CSV)</a>', '">所有计分回复（CSV）</a>'),
    ('">Raw score chart (PNG)</a>', '">未校正得分图（PNG）</a>'),
    ('">Methods and limits</a>', '">方法与局限（英文）</a>'),
    ('">Technical checks</a>` : ""}', '">技术补充检查（英文）</a>` : ""}'),
    ("Scores are shown in percentage points (0 = no better than guessing; downloaded files keep raw decimals). Select any column heading to rank the tools from best to worst, or ? for an explanation.",
     "表中得分以百分点显示（0 = 与盲猜无异；下载文件保留原始小数）。点击任一列标题可按从好到差排序，点击 ? 可查看通俗解释。"),
    ('aria-label="About ${label}"', 'aria-label="关于${label}"'),
    ("${r.n_features_with_lift}/${r.n_features} features</small>", "${r.n_features_with_lift}/${r.n_features} 处遗迹</small>"),
    ('a.key.localeCompare(b.key, "en-GB")', 'a.key.localeCompare(b.key, "zh-Hans")'),

    # Results summary page
    ("<h1>Results summary</h1>", "<h1>结果摘要</h1>"),
    (" · compared with archaeologists' map</div>", " · 对照考古遗迹地图</div>"),
    ("<h1>How the AI tools performed</h1>", "<h1>各 AI 工具的表现</h1>"),
    ("Compare how well each everyday AI assistant, visual matching model or brightness rule scored on mapped features, how often it left feature images blank, and how often it raised false alarms on background areas.",
     "比较各个通用 AI 助手、视觉匹配模型和亮度规则在已测绘遗迹上的得分、在遗迹图像上未作答的比例，以及在背景区域误报的频率。"),
    ("<strong>How to read these charts:</strong> start with <strong>Main score</strong>. Simply picking the middle four squares earns +18.8 points on the raw score without looking at the image; our main score removes that position shortcut. Always read it alongside how often a tool left feature images blank and how often it flagged background areas.",
     "<strong>怎样读下面的图表：</strong>先看<strong>主得分</strong>。只挑中间四格、不看图像，在未校正得分里就能拿到 +18.8 个百分点；主得分已扣掉这种靠位置拿分的捷径。请始终结合“未作答”和“背景误报”一起看。"),
    (r'<strong>How to read these charts:</strong> always read the raw score alongside background false alarms. Simply picking the middle four squares earns +18.8 points above blind guessing without looking at the image. For position-adjusted scores, open the Full scorecard in <a href=\"#/reference\">Reference</a>.',
     r'<strong>怎样读下面的图表：</strong>请始终把未校正得分和背景误报放在一起看。只挑中间四格、不看图像，就能比盲猜高出 +18.8 个百分点。按位置校正后的主得分，请在<a href=\"#/reference\">参考数据</a>中打开完整计分表。'),
    ('aria-label="Explore reader results"', 'aria-label="查看各工具的结果"'),
    ('aria-label="Metric to display"', 'aria-label="显示的指标"'),
    ('aria-label="Select a tool or model"', 'aria-label="选择工具或模型"'),
    ("Click any row to see its plain-English breakdown on the right.", "点击任一行，可在右侧查看通俗解释。"),
    ('aria-label="Selected tool details"', 'aria-label="所选工具详情"'),
    ('Read the full findings and future survey checklists in <a href="#/report">Report</a>, inspect individual image readings in <a href="#/compare">Compare readings</a>, or view the full tables in <a href="#/reference">Reference</a>.',
     '完整的发现与今后调查清单见<a href="#/report">报告</a>，逐张图像的解读见<a href="#/compare">对比解读</a>，完整数字表格见<a href="#/reference">参考数据</a>。'),

    # Progress and Report pages
    ('"Project progress" : "Full report"', '"项目进展" : "完整报告"'),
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
    "GPT-6.1-Sol · Extra High · longer instructions": "GPT-6.1-Sol · Extra High · 加长指令",
    "Claude Opus 5.5 · Extra High · longer instructions": "Claude Opus 5.5 · Extra High · 加长指令",
    "GPT-6-Astra · Extra High · longer instructions": "GPT-6-Astra · Extra High · 加长指令",
    "Vision model ConvNeXt · 3+ examples": "视觉模型 ConvNeXt · 至少 3 处样例",
    "Vision model DINOv3 ConvNeXt-B": "视觉模型 DINOv3 ConvNeXt-B",
    "Vision model ConvNeXt · 1+ example": "视觉模型 ConvNeXt · 至少 1 处样例",
    "Vision model DINOv3 ViT-L · web": "视觉模型 DINOv3 ViT-L · 通用图像版",
    "Vision model DINOv3 ViT-L · satellite": "视觉模型 DINOv3 ViT-L · 卫星图像版",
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

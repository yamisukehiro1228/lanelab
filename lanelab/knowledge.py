"""Fault-pattern knowledge base for LaneLab.

Each pattern is authored from coaching practice (four-stroke Grade-2
competitive swimmer, certified lifeguard + community sports instructor).
Content is educational only: mechanisms, self-checks, single-variable
interventions. No diagnosis, no treatment.
"""

FAULTS = [
    {
        "id": "free-unilateral-breathing-shoulder",
        "stroke": "freestyle",
        "title": "One-sided breathing with opposite-shoulder ache",
        "keywords": ["shoulder", "one side", "only right", "only left", "breathing side",
                     "肩", "单侧", "右侧换气", "左侧换气", "只会一侧"],
        "mechanism": (
            "Breathing to one side only loads the two shoulders asymmetrically: the "
            "non-breathing arm tends to cross the midline and pull with a dropped elbow, "
            "while body roll becomes one-directional. Over hundreds of strokes the "
            "overloaded shoulder complains first. This is a load-distribution problem, "
            "not necessarily a tissue problem — which is exactly why it is testable."
        ),
        "self_checks": [
            "Swim 25 m breathing only to your weak side. Note: does the ache move, ease, or stay?",
            "Film from the front (phone on deck): does the non-breathing hand enter across your head's midline?",
            "Count strokes per length breathing right vs left. A gap >2 suggests asymmetric roll.",
        ],
        "variable": "breathing pattern: every-2 (strong side) -> every-3 (alternating)",
        "intervention": "Breathe every 3 strokes (alternating sides) at easy pace; exhale continuously underwater so the weak-side breath is not rushed.",
        "primary_metric": "pain",
        "guardrail": "stroke_count",
        "success": "mean pain drops by >= 1.5 points (0-10) with stroke count not worsening by > 10%",
    },
    {
        "id": "free-sinking-legs",
        "stroke": "freestyle",
        "title": "Legs sink, hips low, swimming uphill",
        "keywords": ["legs sink", "sinking", "hips low", "drag", "tired quickly", "沉腿", "塌腰", "游不远", "累"],
        "mechanism": (
            "A lifted head and pressing-down lead arm tilt the body like a seesaw: head up, "
            "hips and legs down. Frontal drag rises steeply, so the same effort buys far "
            "less speed and fatigue arrives early."
        ),
        "self_checks": [
            "Push off and glide face-down, arms extended: do your feet break the surface or hang below?",
            "Swim 25 m looking straight down at the black line vs looking forward. Compare stroke count.",
            "Ask: is your kick mostly from the knees (bicycle) rather than the hips?",
        ],
        "variable": "head position: looking forward -> eyes down, waterline at the hairline",
        "intervention": "Keep eyes looking at the pool floor, chin slightly tucked, and press the chest gently down ('swim downhill'). Change nothing else.",
        "primary_metric": "stroke_count",
        "guardrail": "pain",
        "success": "mean strokes per 25 m drops by >= 2 with no pain increase",
    },
    {
        "id": "free-slipping-catch",
        "stroke": "freestyle",
        "title": "Pulling fast but not moving (slipping catch)",
        "keywords": ["slipping", "no catch", "pull fast", "stroke rate", "打滑", "划得快", "不走水", "划幅"],
        "mechanism": (
            "If the forearm never becomes vertical early in the pull, the hand slices "
            "backward through the water instead of anchoring on it. Stroke rate climbs, "
            "distance per stroke collapses — effort goes into churn, not travel."
        ),
        "self_checks": [
            "Count strokes and time for 25 m at normal effort; compute distance per stroke.",
            "Fist drill check: swim 25 m with closed fists. If you barely slow down, your forearm was contributing little.",
            "Does your elbow drop below your hand during the pull (watch from deck or video)?",
        ],
        "variable": "catch shape: straight-arm pull -> high-elbow catch (forearm vertical before pulling)",
        "intervention": "After entry, tip the fingertips down and set a vertical forearm (elbow stays high and still) before pulling back. Same tempo, same kick.",
        "primary_metric": "stroke_count",
        "guardrail": "time",
        "success": "mean strokes per 25 m drops by >= 2 without time worsening by > 3%",
    },
    {
        "id": "free-breathlessness",
        "stroke": "freestyle",
        "title": "Out of breath after 50 m despite decent fitness",
        "keywords": ["out of breath", "breathless", "gasping", "can't breathe", "喘", "憋气", "换气", "上气不接下气"],
        "mechanism": (
            "Most 'fitness' breathlessness in freestyle is CO2 retention: holding the breath "
            "underwater, then trying to exhale and inhale in the short window above water. "
            "The urge to breathe is driven by CO2, so late exhalation makes every breath feel desperate."
        ),
        "self_checks": [
            "Are bubbles leaving your nose/mouth continuously while your face is in the water?",
            "Can you hum underwater for a full stroke cycle?",
            "Does slowing down 10% fix it, or does it happen at any pace (points to exhalation, not fitness)?",
        ],
        "variable": "exhalation timing: hold-then-blast -> continuous exhale underwater",
        "intervention": "Exhale steadily through nose and mouth the whole time your face is submerged, finishing just before you turn to inhale. Same pace, same breathing side.",
        "primary_metric": "rpe",
        "guardrail": "time",
        "success": "mean RPE (1-10) for the same set drops by >= 2 with time not worsening by > 5%",
    },
    {
        "id": "breast-wide-recovery-kick",
        "stroke": "breaststroke",
        "title": "Breaststroke kick slows you down (wide knee recovery)",
        "keywords": ["breaststroke kick", "knees wide", "frog", "蛙泳", "收腿", "蹬腿", "越蹬越慢", "膝盖"],
        "mechanism": (
            "Recovering the heels with knees flaring wide turns the thighs into a brake: "
            "frontal area spikes exactly when the body should be gliding. The kick then "
            "has to repay the speed the recovery just spent."
        ),
        "self_checks": [
            "Glide after a push-off, then recover the legs only: how much speed do you lose before the kick?",
            "Are your knees wider than your hips during recovery (check from deck/video)?",
            "Count strokes per 25 m; wide recovery usually shows as high count + long glide stall.",
        ],
        "variable": "knee width on recovery: wide flare -> knees inside hip width, heels to glutes",
        "intervention": "Recover with knees no wider than hips, heels drawing up toward the glutes, feet flexed and turned out only at the catch. Same tempo.",
        "primary_metric": "stroke_count",
        "guardrail": "time",
        "success": "mean strokes per 25 m drops by >= 1.5 without time worsening by > 3%",
    },
    {
        "id": "breast-timing-glide",
        "stroke": "breaststroke",
        "title": "Breaststroke timing: pull and kick overlap, no glide",
        "keywords": ["breaststroke timing", "no glide", "pull kick", "蛙泳节奏", "没有滑行", "手脚配合", "时序"],
        "mechanism": (
            "Breaststroke speed lives in the glide. If the kick fires while the arms are "
            "still recovering (or the pull starts before the kick finishes), propulsion "
            "phases cancel each other's streamline and the stroke becomes continuous drag."
        ),
        "self_checks": [
            "Can you feel a distinct still glide with arms extended and legs together each cycle?",
            "Count: does one full cycle take <1.5 s at easy pace (usually too rushed to glide)?",
            "Video from the side: are arms fully extended before the kick lands?",
        ],
        "variable": "glide duration: continuous cycling -> deliberate 1-count glide in streamline",
        "intervention": "Insert a clear 1-count glide (arms extended, head down, legs together) after each kick before starting the next pull. Change nothing else.",
        "primary_metric": "stroke_count",
        "guardrail": "time",
        "success": "mean strokes per 25 m drops by >= 1.5 without time worsening by > 5%",
    },
    {
        "id": "back-sitting-posture",
        "stroke": "backstroke",
        "title": "Backstroke 'sitting' posture, hips submerged",
        "keywords": ["backstroke", "sitting", "hips sink", "仰泳", "坐着游", "髋沉", "仰头"],
        "mechanism": (
            "Chin tucked to chest and a bent waist drop the hips below the surface; the "
            "body plows instead of planing. Head position is the steering wheel: where the "
            "head goes, the hips follow."
        ),
        "self_checks": [
            "Is the waterline at your ears with your face dry, or washing over your chin?",
            "Can you see your toes breaking the surface when you kick?",
            "Does your kick splash mostly upward (knees bending out of water)?",
        ],
        "variable": "head/hip line: chin tucked -> head back, ears submerged, hips pressed up",
        "intervention": "Lay the head back until ears are submerged, eyes to the ceiling, and press the hips up toward the surface. Same kick, same arms.",
        "primary_metric": "stroke_count",
        "guardrail": "time",
        "success": "mean strokes per 25 m drops by >= 2 without time worsening by > 3%",
    },
    {
        "id": "back-flat-shoulders",
        "stroke": "backstroke",
        "title": "Flat backstroke shoulders, arm enters across the body",
        "keywords": ["backstroke shoulder", "flat", "rotation", "仰泳转肩", "身体转动", "入水过中线"],
        "mechanism": (
            "Without body roll, the recovering arm must enter across the midline and the "
            "pull starts from a mechanically weak, shoulder-stressing position. Roll is "
            "what lets the arm enter in line with its own shoulder."
        ),
        "self_checks": [
            "Does your hand enter above your face rather than above your shoulder?",
            "Do your shoulders stay flat while only the arms move?",
            "Is one side's pull noticeably weaker or splashier?",
        ],
        "variable": "body roll: flat shoulders -> roll ~30-45 degrees toward the pulling arm",
        "intervention": "Roll the whole body toward the arm that is pulling, so the recovering shoulder lifts clear of the water. Head stays still.",
        "primary_metric": "stroke_count",
        "guardrail": "pain",
        "success": "mean strokes per 25 m drops by >= 1.5 with no pain increase",
    },
    {
        "id": "fly-timing-two-kick",
        "stroke": "butterfly",
        "title": "Butterfly falls apart after 15 m (kick timing)",
        "keywords": ["butterfly", "fly", "dolphin", "蝶泳", "海豚腿", "游不完", "时机"],
        "mechanism": (
            "Butterfly has two dolphin kicks per cycle: one as the hands enter, one as they "
            "finish the pull. When the second kick disappears under fatigue, the hips sink, "
            "the recovery drags, and the stroke collapses within metres."
        ),
        "self_checks": [
            "Can you feel two distinct kicks per arm cycle at easy pace?",
            "Does the second kick vanish when you breathe?",
            "Where exactly does it break: metres 10, 15, 20? (That boundary is your metric.)",
        ],
        "variable": "second kick emphasis: single-kick rhythm -> deliberate kick as hands exit",
        "intervention": "Exaggerate the second dolphin kick exactly as the hands finish the pull and exit. Same tempo, same breathing pattern.",
        "primary_metric": "distance_before_breakdown",
        "guardrail": "rpe",
        "success": "mean distance before technique breakdown grows by >= 5 m at similar RPE",
    },
    {
        "id": "free-crossover-entry",
        "stroke": "freestyle",
        "title": "Hand crosses the midline on entry, body fishtails",
        "keywords": ["crossover", "crossing", "fishtail", "wiggle", "过中线", "身体晃", "蛇形"],
        "mechanism": (
            "Entering across the body's midline pulls the hips sideways with every stroke. "
            "The swimmer zigzags, and part of every pull is spent correcting direction "
            "instead of moving forward."
        ),
        "self_checks": [
            "Front video: does the hand enter in front of the opposite shoulder?",
            "Do your hips sway side to side (feel for it, or check wake)?",
            "Is one arm's entry clearly wider than the other's?",
        ],
        "variable": "entry width: across midline -> enter in line with own shoulder ('on railroad tracks')",
        "intervention": "Enter each hand directly in front of its own shoulder, as if on two railroad tracks. Same tempo and breathing.",
        "primary_metric": "stroke_count",
        "guardrail": "time",
        "success": "mean strokes per 25 m drops by >= 1.5 without time worsening by > 3%",
    },
    {
        "id": "general-pacing-collapse",
        "stroke": "any",
        "title": "First 100 m fine, then pace collapses",
        "keywords": ["pace", "collapse", "fade", "positive split", "配速", "后程", "掉速", "前快后慢"],
        "mechanism": (
            "Going out above sustainable effort creates an oxygen debt that is repaid with "
            "interest: technique degrades, drag rises, and the slowdown compounds. Often "
            "the fix is not more fitness but a cheaper first quarter."
        ),
        "self_checks": [
            "Record splits per 50 m for a 200 m swim. How big is the first-to-last gap?",
            "Does stroke count per length climb as pace falls (technique decay signature)?",
            "At what distance does breathing rhythm break?",
        ],
        "variable": "opening pace: usual start -> first 25% deliberately ~5% slower",
        "intervention": "Swim the first quarter at a capped, almost-too-easy pace (stroke count ceiling), then build. Same total distance.",
        "primary_metric": "time",
        "guardrail": "rpe",
        "success": "total time improves or holds within 1% while end RPE drops by >= 1.5",
    },
    {
        "id": "general-kick-overuse",
        "stroke": "any",
        "title": "Kicking hard, exhausted, barely faster",
        "keywords": ["kick", "legs tired", "flutter", "打腿", "腿累", "踢水", "费力"],
        "mechanism": (
            "Legs are oxygen-expensive. A big, knee-driven kick can consume a large share "
            "of energy for a small share of propulsion in distance swimming, starving the "
            "pull that actually moves you."
        ),
        "self_checks": [
            "Pull-buoy test: 25 m with buoy and no kick vs normal. How much slower, really?",
            "Does your kick splash high above the surface (energy into air, not water)?",
            "Do your legs die before your arms on longer swims?",
        ],
        "variable": "kick amplitude: big splashy kick -> compact kick, feet stay under surface",
        "intervention": "Shrink the kick: small, fast, from the hips, feet just under the surface, toes pointed. Same arm tempo.",
        "primary_metric": "rpe",
        "guardrail": "time",
        "success": "mean RPE drops by >= 1.5 with time not worsening by > 3%",
    },
]

METRICS = {
    "pain": {"label": "Pain (0-10)", "lower_is_better": True, "unit": "pts"},
    "stroke_count": {"label": "Strokes per 25 m", "lower_is_better": True, "unit": "strokes"},
    "time": {"label": "Time per 25 m (s)", "lower_is_better": True, "unit": "s"},
    "rpe": {"label": "Effort RPE (1-10)", "lower_is_better": True, "unit": "pts"},
    "distance_before_breakdown": {"label": "Distance before breakdown (m)", "lower_is_better": False, "unit": "m"},
}

RED_FLAGS = [
    "numb", "tingling", "weakness", "can't lift", "cannot lift", "sharp pain",
    "night pain", "wakes me", "trauma", "fell", "dislocated", "chest pain",
    "dizzy", "faint", "shortness of breath at rest", "fever", "swelling that",
    "麻木", "无力", "锐痛", "刺痛", "夜间痛", "痛醒", "外伤", "摔", "脱臼",
    "胸痛", "头晕", "晕厥", "发烧", "抬不起来",
]

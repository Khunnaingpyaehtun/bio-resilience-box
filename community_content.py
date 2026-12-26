"""Static, locally stored content for the Community Health Awareness & Self-Reporting module.

All articles are DRAFT paraphrases for demonstration. They must be reviewed and approved by
locally qualified health workers before field use. No CDN, streaming or external fonts.
"""

CONTENT_VERSION = "1.0-draft"
CONTENT_REVIEW_DATE = None  # set when a local health worker approves the content
CONTENT_STATUS = "draft"    # draft content stays in demo/preview until reviewed

URGENT_NOTICE = {
    "mm": "အရေးပေါ်ဖြစ်နိုင်သော လက္ခဏာရှိပါက ဤ Report တင်ပြီး အဖြေကို မစောင့်ပါနှင့်။ အနီးဆုံးရရှိနိုင်သော ဆေးဘက်ဆိုင်ရာ သို့မဟုတ် အရေးပေါ်အကူအညီထံ ယခုချက်ချင်း ဆက်သွယ်ပါ။",
    "en": "If there may be an emergency, do not submit this report and wait for an answer. Contact the nearest available medical or emergency help now.",
}
URGENT_BANNER = {
    "mm": "အရေးပေါ်အခြေအနေဖြစ်ပါက Report အဖြေကို မစောင့်ဘဲ အနီးဆုံးရရှိနိုင်သော ကျန်းမာရေးဝန်ထမ်း သို့မဟုတ် အရေးပေါ်အကူအညီထံ ချက်ချင်းဆက်သွယ်ပါ။",
    "en": "In an emergency, do not wait for a reply to a report. Contact the nearest available health worker or emergency help immediately.",
}
PRIVACY_NOTICE = {
    "mm": "တင်ပြချက်အသေးစိတ်ကို ခွင့်ပြုထားသော ကျန်းမာရေးဝန်ထမ်းများသာ ကြည့်ရှုနိုင်ပါသည်။ ဤစနစ်သည် အရေးပေါ်ဝန်ဆောင်မှု မဟုတ်ပါ။",
    "en": "Report details are available only to authorized healthcare staff. This is not an emergency service.",
}
PERMISSION_NOTICE_VERSION = "1.0"
PERMISSION_NOTICE = {
    "mm": "ဤတင်ပြချက်ကို ဤကျန်းမာရေးစခန်းရှိ ခွင့်ပြုထားသော ကျန်းမာရေးဝန်ထမ်းများ (medic / doctor) ထံ ပေးပို့ရန် ခွင့်ပြုပါသည်။",
    "en": "I give permission to share this report with authorized healthcare staff (medic / doctor) at this health post.",
}

URGENT_EXAMPLES = {
    "mm": ["အသက်ရှူရန် အလွန်ခက်ခဲခြင်း", "ရင်ဘတ် ပြင်းထန်စွာ နာကျင်ခြင်း / ဖိအားခံစားရခြင်း", "သတိလစ်ခြင်း",
           "ရုတ်တရက် စကားမပြောနိုင်ခြင်း သို့မဟုတ် ပုံမှန် မလှုပ်ရှားနိုင်ခြင်း", "ထိန်းမရသော ပြင်းထန်သည့် သွေးထွက်ခြင်း"],
    "en": ["Severe difficulty breathing", "Severe chest pain or pressure", "Loss of consciousness",
           "Sudden inability to speak or move normally", "Serious bleeding that cannot be controlled"],
}

# (group_id, group_mm, group_en, [(code, mm, en), ...])
REPORT_OPTION_GROUPS = [
    ("general", "အထွေထွေ", "General", [
        ("HEADACHE", "ခေါင်းကိုက်ခြင်း", "Headache"),
        ("DIZZINESS", "ခေါင်းမူးခြင်း", "Dizziness"),
        ("FEVERISH", "ကိုယ်ပူသလိုခံစားရခြင်း", "Feeling feverish"),
        ("FATIGUE", "ပင်ပန်းနွမ်းနယ်ခြင်း", "Fatigue"),
        ("BODY_ACHES", "ကိုယ်လက်ကိုက်ခဲခြင်း", "Body aches"),
        ("APPETITE_LOSS", "စားချင်စိတ်မရှိခြင်း", "Loss of appetite"),
    ]),
    ("blood_pressure", "သွေးပေါင်ချိန်", "Blood pressure", [
        ("BP_HIGH_CONCERN", "သွေးပေါင်ချိန်တက်နေသည်ဟု စိုးရိမ်ခြင်း", "Concern about high blood pressure"),
        ("BP_LOW_CONCERN", "သွေးပေါင်ချိန်ကျနေသည်ဟု စိုးရိမ်ခြင်း", "Concern about low blood pressure"),
    ]),
    ("respiratory", "အသက်ရှူလမ်းကြောင်း", "Respiratory", [
        ("COUGH", "ချောင်းဆိုးခြင်း", "Cough"),
        ("SORE_THROAT", "လည်ချောင်းနာခြင်း", "Sore throat"),
        ("NASAL_SYMPTOMS", "နှာစေး၊ နှာရည်ယိုခြင်း", "Nasal symptoms"),
    ]),
    ("digestive", "အစာခြေလမ်းကြောင်း", "Digestive", [
        ("ABDOMINAL_PAIN", "ဗိုက်နာခြင်း", "Abdominal pain"),
        ("DIARRHEA", "ဝမ်းလျှောခြင်း", "Diarrhea"),
        ("VOMITING", "အန်ခြင်း", "Vomiting"),
        ("NAUSEA", "ပျို့အန်ချင်ခြင်း", "Nausea"),
    ]),
    ("mobility", "လှုပ်ရှားမှု", "Mobility", [
        ("JOINT_PAIN", "အဆစ်နာခြင်း", "Joint pain"),
        ("MUSCLE_PAIN", "ကြွက်သားနာခြင်း", "Muscle pain"),
        ("MOBILITY_DIFFICULTY", "လှုပ်ရှားရန်ခက်ခဲခြင်း", "Difficulty moving"),
    ]),
    ("wellness", "စိတ်ကျန်းမာရေး", "Wellness", [
        ("SLEEP_DIFFICULTY", "အိပ်မပျော်ခြင်း / အိပ်ရေးမဝခြင်း", "Sleep difficulty"),
        ("STRESS", "စိတ်ဖိစီးမှု", "Stress"),
        ("WORRY", "စိုးရိမ်ပူပန်မှု", "Worry"),
        ("EMOTIONAL_SUPPORT", "စိတ်ပိုင်းဆိုင်ရာအကူအညီလိုခြင်း", "Emotional support needed"),
    ]),
    ("support", "အထောက်အပံ့", "Support", [
        ("MEDICINE_SHORTAGE", "လက်ရှိဆေးဝါး မလုံလောက်ခြင်း", "Medication supply concern"),
        ("FOLLOW_UP_NEEDED", "ကျန်းမာရေးပြန်လည်စစ်ဆေးမှု လိုအပ်ခြင်း", "Follow-up requested"),
        ("FOOD_SHORTAGE", "အစားအစာ မလုံလောက်ခြင်း", "Food access concern"),
        ("WATER_SHORTAGE", "ရေ မလုံလောက်ခြင်း", "Water access concern"),
        ("WATER_SAFETY", "ရေဘေးကင်းမှု စိုးရိမ်ခြင်း", "Water safety concern"),
        ("OTHER", "အခြား", "Other"),
    ]),
]
CONCERN_CODES = tuple(code for _, _, _, items in REPORT_OPTION_GROUPS for code, _, _ in items)
CONCERN_GROUP = {code: gid for gid, _, _, items in REPORT_OPTION_GROUPS for code, _, _ in items}
CONCERN_LABEL_EN = {code: en for _, _, _, items in REPORT_OPTION_GROUPS for code, _, en in items}

FIELD_OPTIONS = {
    "reporting_for": [("self", "ကိုယ်တိုင်အတွက်", "Myself"), ("assisted", "ကျွန်ုပ်ကူညီပေးသူအတွက်", "Someone I assist")],
    "age_group": [("Child", "ကလေး", "Child"), ("Adolescent", "ဆယ်ကျော်သက်", "Adolescent"), ("Adult", "အရွယ်ရောက်သူ", "Adult"),
                  ("Older adult", "သက်ကြီးရွယ်အို", "Older adult"), ("Unknown", "မသိပါ", "Unknown")],
    "onset": [("today", "ယနေ့", "Today"), ("1_3_days", "၁–၃ ရက်", "1–3 days"), ("4_7_days", "၄–၇ ရက်", "4–7 days"),
              ("over_7_days", "၇ ရက်ထက်ပို", "More than 7 days"), ("unsure", "မသေချာပါ", "Unsure")],
    "perceived_severity": [("mild", "အနည်းငယ်", "Mild"), ("moderate", "အသင့်အတင့်", "Moderate"),
                           ("severe", "ပြင်းထန်", "Severe"), ("unsure", "မသေချာပါ", "Unsure")],
    "urgent_concern": [("yes", "ဟုတ်ကဲ့", "Yes"), ("no", "မဟုတ်ပါ", "No"), ("unsure", "မသေချာပါ", "Unsure")],
    "measurement_source": [("self", "ကိုယ်တိုင်တိုင်းထားသည်", "Self-measured"), ("health_worker", "ကျန်းမာရေးဝန်ထမ်း တိုင်းထားသည်", "Measured by health worker"),
                           ("other_person", "အခြားသူ ပြောပြသည်", "Reported by another person"), ("unknown", "မသိပါ", "Unknown")],
}

SOURCES = {
    "S1": ("WHO/UNICEF, Guidelines on hand hygiene in community settings (2025)", "https://www.who.int/publications/i/item/9789240116559"),
    "S2": ("CDC, About Sleep", "https://www.cdc.gov/sleep/about/"),
    "S3": ("WHO, Doing What Matters in Times of Stress", "https://www.who.int/publications/i/item/9789240003927/"),
    "S4": ("WHO, Physical activity fact sheet", "https://www.who.int/news-room/fact-sheets/detail/physical-activity/"),
    "S5": ("WHO, Five keys to safer food", "https://www.who.int/activities/promoting-safe-food-handling/five-key-to-safer-food/"),
    "S6": ("WHO, Arsenic", "https://www.who.int/teams/environment-climate-change-and-health/chemical-safety-and-health/health-impacts/chemicals/arsenic"),
}

ARTICLES = [
    {
        "id": "preventive", "icon": "shield", "color": "",
        "title": {"mm": "ရောဂါကာကွယ်ရေး အသိပညာ", "en": "Preventive health"},
        "summary": {"mm": "နေ့စဉ်ဘဝမှာ ရောဂါကူးစက်မှုနဲ့ ကျန်းမာရေးထိခိုက်မှုကို လျော့နည်းစေနိုင်မယ့် အခြေခံအလေ့အကျင့်များ။",
                    "en": "Basic habits that can reduce infection and harm to health in daily life."},
        "points": {"mm": [
            "အစားအစာမပြင်ဆင်ခင်၊ မစားခင်၊ အိမ်သာသုံးပြီးနောက်နှင့် ချောင်းဆိုး၊ နှာချေပြီးနောက် လက်ကို ဆပ်ပြာနှင့်ရေဖြင့် ဆေးပါ။",
            "ချောင်းဆိုး၊ နှာချေသည့်အခါ တစ်ရှူး သို့မဟုတ် တံတောင်ဆစ်အတွင်းပိုင်းဖြင့် ဖုံးအုပ်ပါ။",
            "ကာကွယ်ဆေးနှင့် ပုံမှန်ကျန်းမာရေးစစ်ဆေးမှုများအကြောင်း ကျန်းမာရေးဝန်ထမ်းထံ မေးမြန်းပါ။",
            "နာတာရှည်ရောဂါရှိပါက သတ်မှတ်ထားသည့် ပြန်လည်စစ်ဆေးရမည့်အချိန်နှင့် ဆေးဝါးညွှန်ကြားချက်များကို မှတ်သားပါ။ မိမိဘာသာ ဆေးအမျိုးအစား သို့မဟုတ် ပမာဏမပြောင်းပါနှင့်။",
        ], "en": [
            "Wash hands with soap and water before preparing food, before eating, after using the toilet and after coughing or sneezing.",
            "Cover coughs and sneezes with a tissue or the inside of your elbow.",
            "Ask a health worker about vaccination and routine health checks.",
            "If you have a long-term condition, keep track of review dates and medicine instructions. Do not change a medicine type or amount yourself.",
        ]},
        "cta": {"mm": "ဖျားခြင်း၊ ချောင်းဆိုးခြင်း သို့မဟုတ် အခြားကျန်းမာရေးပြဿနာ ရှိပါသလား — တင်ပြရန်။",
                "en": "Fever, cough or another health problem? Report it."},
        "sources": ["S1"],
    },
    {
        "id": "sleep", "icon": "moon", "color": "blue",
        "title": {"mm": "အိပ်စက်ခြင်းနှင့် အနားယူခြင်း", "en": "Sleep & rest"},
        "summary": {"mm": "အိပ်စက်မှုနဲ့ အနားယူချိန်ကို အခြေအနေခွင့်ပြုသလောက် စီမံနိုင်စေရန်။",
                    "en": "Managing sleep and rest as far as circumstances allow."},
        "points": {"mm": [
            "လုံခြုံပြီး အခြေအနေခွင့်ပြုပါက အိပ်ချိန်နှင့် နိုးချိန်ကို ပုံမှန်ထားရန် ကြိုးစားပါ။",
            "အိပ်ရာနေရာတွင် အလင်းနှင့် အသံအနှောင့်အယှက်များ လျှော့ချနိုင်သလောက် လျှော့ချပါ။",
            "ဖြစ်နိုင်ပါက အိပ်ခါနီး ဖုန်းမျက်နှာပြင်အသုံးပြုမှုနှင့် ညနေပိုင်း ကဖိန်းပါသော အချိုရည်များကို လျှော့ပါ။",
            "မကြာခဏ အိပ်မပျော်ခြင်း၊ အိပ်ရာမှ အကြိမ်ကြိမ်နိုးခြင်း သို့မဟုတ် နေ့ဘက် အလွန်ပင်ပန်းခြင်းရှိပါက ကျန်းမာရေးဝန်ထမ်းထံ တင်ပြပါ။",
        ], "en": [
            "When it is safe and possible, try to keep regular sleep and wake times.",
            "Reduce light and noise where you sleep as much as you can.",
            "If possible, cut down on screens before bed and caffeinated drinks in the evening.",
            "Tell a health worker about frequent trouble sleeping, waking many times, or feeling very tired during the day.",
        ]},
        "cta": {"mm": "အိပ်မပျော်ခြင်း၊ အိပ်ရေးမဝခြင်း၊ နေ့ဘက်ပင်ပန်းနွမ်းနယ်ခြင်း — တင်ပြရန်။",
                "en": "Trouble sleeping, not enough sleep, daytime tiredness? Report it."},
        "sources": ["S2"],
    },
    {
        "id": "stress", "icon": "wellness", "color": "rose",
        "title": {"mm": "စိတ်တည်ငြိမ်ရေးနှင့် အထောက်အပံ့", "en": "Stress & support"},
        "summary": {"mm": "စိတ်ဖိစီးမှုကို သတိပြုနားလည်ပြီး ဘေးကင်းသည့်နေရာတွင် အထောက်အပံ့ရယူနိုင်စေရန်။",
                    "en": "Noticing stress and finding support in a safe place."},
        "points": {"mm": [
            "အန္တရာယ်ရှိနေပါက မည်သည့်အပန်းဖြေလေ့ကျင့်ခန်းထက်မဆို ဘေးကင်းရာသို့ ရောက်ရှိရေးနှင့် အရေးပေါ်အကူအညီရယူရေးကို ဦးစားပေးပါ။",
            "ဘေးကင်းပြီး သက်သောင့်သက်သာဖြစ်ချိန်တွင် မိမိခံစားချက်နှင့် ပတ်ဝန်းကျင်ကို ခဏတာ သတိပြုနိုင်ပါသည်။ မနှစ်သက်သောလေ့ကျင့်ခန်းကို မဖြစ်မနေလုပ်ရန် မလိုပါ။",
            "ယုံကြည်ရသူနှင့် စကားပြောပါ။ လိုအပ်ပါက လေ့ကျင့်ထားသည့် စိတ်ပိုင်းဆိုင်ရာအထောက်အပံ့ပေးသူ သို့မဟုတ် ကျန်းမာရေးဝန်ထမ်းထံ အကူအညီတောင်းပါ။",
            "အိပ်စက်မှု၊ အလုပ်လုပ်နိုင်မှု သို့မဟုတ် နေ့စဉ်ဘဝကို ဆက်တိုက်ထိခိုက်နေပါက တင်ပြပါ။",
        ], "en": [
            "If you are in danger, getting to safety and emergency help comes before any relaxation exercise.",
            "When you are safe and settled, you can take a moment to notice your feelings and surroundings. You do not have to do an exercise you dislike.",
            "Talk with someone you trust. If needed, ask a trained psychosocial support worker or health worker for help.",
            "Report it if stress keeps affecting your sleep, your ability to work, or daily life.",
        ]},
        "cta": {"mm": "စိတ်ဖိစီးမှု၊ စိုးရိမ်ပူပန်မှု သို့မဟုတ် စိတ်ပိုင်းဆိုင်ရာ အကူအညီလိုအပ်မှု — လုံခြုံစွာတင်ပြရန်။",
                "en": "Stress, worry or need emotional support? Report it safely."},
        "sources": ["S3"], "note": {"mm": "ဤအချက်အလက်သည် ကုထုံးမဟုတ်ပါ။", "en": "This is not therapy."},
    },
    {
        "id": "movement", "icon": "activity", "color": "",
        "title": {"mm": "နေရာကျဉ်းအတွင်း ကိုယ်လက်လှုပ်ရှားမှု", "en": "Movement in small spaces"},
        "summary": {"mm": "မိမိစွမ်းရည်နှင့် ပတ်ဝန်းကျင်အခြေအနေကိုက်ညီသော လှုပ်ရှားမှုများ။",
                    "en": "Movement that suits your ability and surroundings."},
        "points": {"mm": [
            "ဘေးကင်းသောအခြေအနေတွင် ကြာရှည်ထိုင်ခြင်းကို ခဏရပ်နားပြီး သက်သောင့်သက်သာရှိသော လှုပ်ရှားမှုများ ပြုလုပ်နိုင်ပါသည်။",
            "ထိုင်လျက် ခြေ၊ လက်များ ဖြည်းဖြည်းလှုပ်ခြင်း သို့မဟုတ် လုံခြုံသောနေရာတွင် လမ်းလျှောက်ခြင်းကို မိမိစွမ်းရည်နှင့် ကိုက်ညီသလို ရွေးချယ်ပါ။",
            "လှုပ်ရှားနေစဉ် နာကျင်ခြင်း၊ မူးဝေခြင်း သို့မဟုတ် အသက်ရှူခက်ခြင်းဖြစ်ပါက ဆက်လက်မလုပ်ဘဲ ကျန်းမာရေးဝန်ထမ်း၏ အကူအညီရယူပါ။",
            "ထိခိုက်ဒဏ်ရာရှိသူ၊ ကိုယ်ဝန်ဆောင်နှင့် နာတာရှည်ရောဂါရှိသူတို့သည် သင့်တော်သော လှုပ်ရှားမှုပုံစံကို ကျန်းမာရေးဝန်ထမ်းထံ မေးမြန်းပါ။",
        ], "en": [
            "When it is safe, break up long periods of sitting with comfortable movement.",
            "Choose what suits you: slow arm and leg movements while seated, or walking in a safe place.",
            "If you feel pain, dizziness or breathlessness while moving, stop and get help from a health worker.",
            "People with injuries, pregnant women and people with long-term conditions should ask a health worker which movement suits them.",
        ]},
        "cta": {"mm": "အရိုးအဆစ်နာခြင်း၊ ကြွက်သားနာခြင်း၊ လှုပ်ရှားရန်ခက်ခဲခြင်း — တင်ပြရန်။",
                "en": "Joint pain, muscle pain or difficulty moving? Report it."},
        "sources": ["S4"],
    },
    {
        "id": "nutrition", "icon": "food", "color": "orange",
        "title": {"mm": "အာဟာရနှင့် အစားအသောက်ဘေးကင်းရေး", "en": "Nutrition & food safety"},
        "summary": {"mm": "ရရှိနိုင်သော ရိက္ခာများကို ဘေးကင်းစွာ ပြင်ဆင်စားသောက်ခြင်းနှင့် လိုအပ်သည့် အာဟာရအကူအညီ ရယူခြင်း။",
                    "en": "Preparing available food safely and getting nutrition support when needed."},
        "points": {"mm": [
            "ရရှိနိုင်သမျှ အစားအစာမျိုးစုံကို အတတ်နိုင်ဆုံး စားသုံးပါ။",
            "ချက်ပြုတ်ရာတွင် လက်၊ အသုံးအဆောင်နှင့် ချက်ပြုတ်နေရာကို သန့်ရှင်းထားပါ။",
            "အစိမ်းနှင့် ချက်ပြီးအစားအစာများကို သီးခြားထားပါ။ အစားအစာကို ကျက်အောင်ချက်ပြုတ်ပြီး ဘေးကင်းသောရေ အသုံးပြုပါ။",
            "ကလေး၊ ကိုယ်ဝန်ဆောင်နှင့် နာတာရှည်ရောဂါရှိသူများအတွက် အာဟာရအထောက်အပံ့ လိုအပ်ပါက ကျန်းမာရေး သို့မဟုတ် အာဟာရဝန်ထမ်းထံ မေးမြန်းပါ။",
            "အစားအစာမလုံလောက်ခြင်းကို အကူအညီလိုအပ်ချက်အဖြစ် တင်ပြနိုင်ပါသည်။ အစားအစာကို သတ္တုအဆိပ်သင့်မှုကုသရန် အစားထိုးအသုံးမပြုပါနှင့်။",
        ], "en": [
            "Eat as wide a variety of the available foods as you can.",
            "Keep hands, utensils and cooking areas clean.",
            "Keep raw and cooked food apart. Cook food thoroughly and use safe water.",
            "Ask a health or nutrition worker if a child, a pregnant woman or someone with a long-term condition needs nutrition support.",
            "Not having enough food can be reported as a support need. Do not use food as a substitute for treating metal poisoning.",
        ]},
        "cta": {"mm": "စားချင်စိတ်မရှိခြင်း၊ ဝမ်းဗိုက်မအီမသာဖြစ်ခြင်း၊ အစာ/ရေ မလုံလောက်ခြင်း — တင်ပြရန်။",
                "en": "Loss of appetite, stomach discomfort, not enough food or water? Report it."},
        "sources": ["S5", "S6"],
    },
    {
        "id": "water", "icon": "water", "color": "blue",
        "title": {"mm": "ရေနှင့် တစ်ကိုယ်ရေသန့်ရှင်းရေး", "en": "Water & hygiene"},
        "summary": {"mm": "သောက်သုံးရေ၊ တစ်ကိုယ်ရေသန့်ရှင်းရေးနှင့် ရောဂါကာကွယ်မှု။",
                    "en": "Drinking water, personal hygiene and preventing illness."},
        "points": {"mm": [
            "ဒေသတွင်း ရေနှင့် သန့်ရှင်းရေးတာဝန်ခံက သောက်သုံးရန် သတ်မှတ်ထားသော ရေအရင်းအမြစ်ကို အသုံးပြုပါ။",
            "ရေကို သန့်ရှင်းပြီး အဖုံးပါသော သင့်တော်သည့် ဘူး/အိုးတွင် သိမ်းပါ။",
            "လက်ဆေးနိုင်ရန် ဆပ်ပြာနှင့်ရေ ရရှိသည့်နေရာများကို အသုံးပြုပါ။",
            "ရေကြည်လင်နေသည်ဖြစ်စေ၊ pH/TDS ကောင်းနေပုံရသည်ဖြစ်စေ သောက်သုံးရန်ဘေးကင်းကြောင်း သက်သေမဟုတ်ပါ။ သတ္တုအဆိပ်အန္တရာယ်အတွက် သီးခြားစစ်ဆေးမှုလိုသည်။",
            "ရေမလုံလောက်ခြင်း၊ ရေအရင်းအမြစ်အပေါ် စိုးရိမ်မှု သို့မဟုတ် သန့်ရှင်းရေးအခက်အခဲများရှိပါက တာဝန်ရှိသူထံ တင်ပြပါ။",
        ], "en": [
            "Use the water source that the local water and sanitation lead has marked for drinking.",
            "Store water in a clean, suitable container with a lid.",
            "Use places where soap and water are available for handwashing.",
            "Clear water or a good-looking pH/TDS reading does not prove water is safe to drink. Metal contamination needs a separate test.",
            "Tell the responsible person about water shortages, worries about a water source, or sanitation problems.",
        ]},
        "cta": {"mm": "ဝမ်းလျှောခြင်း၊ အန်ခြင်း၊ ရေမလုံလောက်ခြင်း သို့မဟုတ် ရေဘေးကင်းမှု စိုးရိမ်ချက် — တင်ပြရန်။",
                "en": "Diarrhea, vomiting, not enough water or a water safety worry? Report it."},
        "sources": ["S1", "S6"],
    },
]

# Locally verified clinic contact details. Leave empty until staff configure and verify them:
# never invent a hotline or promise 24/7 monitoring.
HELP_CONTACTS: list[dict] = []

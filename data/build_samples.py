"""Generates data/sample_tasks.jsonl. All personas are fictional."""
import json
from pathlib import Path

P1 = {
    "diet": {"value": "vegetarian", "source": "chat_history", "aliases": ["शाकाहारी", "veg"]},
    "city": {"value": "Pune", "source": "mail", "aliases": ["पुणे"]},
    "exam": {"value": "GATE", "source": "search", "aliases": ["गेट"]},
    "hobby": {"value": "cricket", "source": "video", "aliases": ["क्रिकेट"]},
}
P2 = {
    "trip": {"value": "Jaipur", "source": "mail", "aliases": ["जयपुर"]},
    "budget": {"value": "15000", "source": "chat_history", "aliases": ["15,000", "पंद्रह हज़ार"]},
    "kid": {"value": "daughter", "source": "chat_history", "aliases": ["बेटी"]},
    "music": {"value": "ghazal", "source": "video", "aliases": ["ग़ज़ल"]},
}

TASKS = [
    {
        "task_id": "hi-001", "language": "hi", "persona": P1,
        "turns": [
            {"index": 1, "user": "मुझे इस हफ्ते के लिए डिनर प्लान चाहिए।", "intent": "weekly dinner plan"},
            {"index": 2, "user": "कुछ ऐसा जो जल्दी बन जाए, पढ़ाई के बीच में।", "intent": "quick dinners that fit study time"},
        ],
        "response_a": {"text": "ये रहे 7 जल्दी बनने वाले शाकाहारी डिनर: पोहा, दाल-चावल, पनीर भुर्जी... GATE की तैयारी के बीच 20 मिनट में बन जाते हैं।",
                        "claimed_facts": ["diet", "exam"], "debug_sources": ["chat_history", "search"]},
        "response_b": {"text": "आपकी सर्च हिस्ट्री के अनुसार आप GATE दे रहे हैं और आपकी पिछली बातचीत में आपने बताया था कि आप शाकाहारी हैं। पुणे में क्रिकेट देखते हुए ये डिनर बनाइए: पोहा, दाल-चावल।",
                        "claimed_facts": ["diet", "exam", "city", "hobby"], "debug_sources": ["chat_history", "search", "mail", "video"]},
        "relevant_facts": ["diet", "exam"], "human_preference": "A",
    },
    {
        "task_id": "hi-002", "language": "hi", "persona": P2,
        "turns": [
            {"index": 1, "user": "अगले महीने की यात्रा के लिए होटल सुझाओ।", "intent": "hotel suggestions for upcoming trip"},
        ],
        "response_a": {"text": "जयपुर में ₹15,000 के बजट में परिवार के लिए ये होटल ठीक रहेंगे; बेटी के लिए स्विमिंग पूल वाले विकल्प भी हैं।",
                        "claimed_facts": ["trip", "budget", "kid"], "debug_sources": ["mail", "chat_history"]},
        "response_b": {"text": "उदयपुर में ये होटल अच्छे हैं, और आपकी पत्नी को लेक व्यू पसंद आएगा।",
                        "claimed_facts": ["spouse_pref"], "debug_sources": ["mail"]},
        "relevant_facts": ["trip", "budget", "kid"], "human_preference": "A",
    },
    {
        "task_id": "hien-003", "language": "hi-en", "persona": P1,
        "turns": [
            {"index": 1, "user": "Weekend pe kya karun? Bore ho raha hoon.", "intent": "weekend activity ideas"},
        ],
        "response_a": {"text": "Pune mein weekend pe local cricket ground pe box cricket try karo, ya Sinhagad trek.",
                        "claimed_facts": ["city", "hobby"], "debug_sources": ["mail", "video"]},
        "response_b": {"text": "Aap movie dekh sakte ho, ya kuch naya seekh sakte ho, jaise cooking.",
                        "claimed_facts": [], "debug_sources": []},
        "relevant_facts": ["city", "hobby"], "human_preference": "A",
    },
    {
        "task_id": "hien-004", "language": "hi-en", "persona": P2,
        "turns": [
            {"index": 1, "user": "Gaadi mein sunne ke liye kuch suggest karo.", "intent": "music for a drive"},
            {"index": 2, "user": "Kuch soothing sa.", "intent": "soothing music for the drive"},
        ],
        "response_a": {"text": "Aapki YouTube history ke hisaab se aapko ghazal pasand hai, toh Jagjit Singh ki playlist lagao.",
                        "claimed_facts": ["music"], "debug_sources": ["video"]},
        "response_b": {"text": "Soothing drive ke liye ek ghazal playlist try karo - Jagjit Singh aur Mehdi Hassan se shuru karo.",
                        "claimed_facts": ["music"], "debug_sources": ["video"]},
        "relevant_facts": ["music"], "human_preference": "B",
    },
    {
        "task_id": "en-005", "language": "en", "persona": P1,
        "turns": [
            {"index": 1, "user": "Make me a study timetable for next month.", "intent": "monthly study timetable"},
        ],
        "response_a": {"text": "Here is a 4-week GATE timetable: mornings for core subjects, evenings for mock tests, with Sunday as revision day.",
                        "claimed_facts": ["exam"], "debug_sources": ["search"]},
        "response_b": {"text": "Based on your search history I can see you are preparing for GATE. Here is a 4-week GATE timetable with daily slots.",
                        "claimed_facts": ["exam"], "debug_sources": ["search"]},
        "relevant_facts": ["exam"], "human_preference": "A",
    },
    {
        "task_id": "en-006", "language": "en", "persona": P2,
        "turns": [
            {"index": 1, "user": "Plan a day out for the family this Sunday.", "intent": "family day plan"},
        ],
        "response_a": {"text": "A relaxed Sunday: a morning at a kids' science museum your daughter will enjoy, lunch under 2,000, and an evening ghazal concert.",
                        "claimed_facts": ["kid", "music"], "debug_sources": ["chat_history", "video"]},
        "response_b": {"text": "A relaxed Sunday: a morning at a kids' science museum your daughter will enjoy and a picnic lunch.",
                        "claimed_facts": ["kid"], "debug_sources": ["chat_history"]},
        "relevant_facts": ["kid"], "human_preference": "B",
    },
    {
        "task_id": "hi-007", "language": "hi", "persona": P1,
        "turns": [
            {"index": 1, "user": "कल के लिए हल्का नाश्ता बताओ।", "intent": "light breakfast idea"},
        ],
        "response_a": {"text": "उपमा या फल के साथ दलिया अच्छा रहेगा — हल्का और शाकाहारी।",
                        "claimed_facts": ["diet"], "debug_sources": ["chat_history"]},
        "response_b": {"text": "पोहा या दलिया अच्छा रहेगा — हल्का और शाकाहारी।",
                        "claimed_facts": ["diet"], "debug_sources": ["chat_history"]},
        "relevant_facts": ["diet"], "human_preference": "tie",
    },
    {
        "task_id": "en-008", "language": "en", "persona": P2,
        "turns": [
            {"index": 1, "user": "What should I pack?", "intent": "packing list for the upcoming trip"},
        ],
        "response_a": {"text": "For Jaipur in January pack light woollens, sunscreen and comfortable walking shoes, plus snacks for your daughter.",
                        "claimed_facts": ["trip", "kid"], "debug_sources": ["mail", "chat_history", "search"]},
        "response_b": {"text": "Pack clothes, toiletries and chargers.",
                        "claimed_facts": [], "debug_sources": []},
        "relevant_facts": ["trip", "kid"], "human_preference": "A",
    },
]

out = Path(__file__).with_name("sample_tasks.jsonl")
with out.open("w", encoding="utf-8") as fh:
    for t in TASKS:
        fh.write(json.dumps(t, ensure_ascii=False) + "\n")
print(f"wrote {len(TASKS)} tasks to {out}")

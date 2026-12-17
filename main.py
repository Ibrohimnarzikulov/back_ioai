import os
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="IOAI mashq API")

# Render'da ALLOWED_ORIGINS = https://sizning-sayt.vercel.app (vergul bilan bir nechta bo'lishi mumkin)
origins = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "*").split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

# answer = to'g'ri variantning indeksi (0 dan boshlanadi)
QUESTIONS = [
    {"id": 1, "topic": "Ehtimollik", "q": "Kubik tashlandi. 4 tushish ehtimoli qancha?", "options": ["1/4", "1/6", "4/6", "6/1"], "answer": 1, "why": "1 ta kerakli yo'l / 6 ta hamma yo'l = 1/6."},
    {"id": 2, "topic": "Ehtimollik", "q": "Qutida 3 qizil va 2 ko'k shar bor. Qizil chiqish ehtimoli?", "options": ["2/5", "3/5", "1/2", "3/2"], "answer": 1, "why": "3 qizil / jami 5 ta = 3/5."},
    {"id": 3, "topic": "Ehtimollik", "q": "2 ta tanga tashlandi. Ikkalasi ham gerb tushish ehtimoli?", "options": ["1/2", "1/3", "3/4", "1/4"], "answer": 3, "why": "Hamma yo'l 4 ta (GG, GR, RG, RR), kerakli 1 ta."},
    {"id": 4, "topic": "Kombinatorika", "q": "3 ta kitobni javonga qatorga necha xil usulda qo'yish mumkin?", "options": ["3", "9", "12", "6"], "answer": 3, "why": "3! = 3 · 2 · 1 = 6."},
    {"id": 5, "topic": "Kombinatorika", "q": "5 kishidan 2 tasini necha xil usulda tanlash mumkin?", "options": ["10", "5", "20", "25"], "answer": 0, "why": "C(5,2) = 5 · 4 / 2 = 10. Tartib muhim emas."},
    {"id": 6, "topic": "Statistika", "q": "[2, 4, 6, 8] sonlarining o'rtacha qiymati?", "options": ["4", "6", "5", "20"], "answer": 2, "why": "(2 + 4 + 6 + 8) / 4 = 20 / 4 = 5."},
    {"id": 7, "topic": "Statistika", "q": "[1, 3, 9] sonlarining medianasi?", "options": ["1", "3", "4.33", "9"], "answer": 1, "why": "Median — tartiblangan sonlarning o'rtasidagisi."},
    {"id": 8, "topic": "Chiziqli algebra", "q": "[1, 2] va [3, 4] vektorlarning skalyar ko'paytmasi?", "options": ["7", "14", "10", "11"], "answer": 3, "why": "1·3 + 2·4 = 3 + 8 = 11."},
    {"id": 9, "topic": "ML", "q": "Overfitting nima?", "options": ["Model train'da juda yaxshi, yangi ma'lumotda yomon ishlaydi", "Model hech narsa o'rganmaydi", "Dataset juda katta bo'ladi", "Model juda tez ishlaydi"], "answer": 0, "why": "Model train ma'lumotni yodlab oladi, yangi ma'lumotga umumlashtira olmaydi."},
    {"id": 10, "topic": "ML", "q": "Qaysi biri supervised learning?", "options": ["Mijozlarni noma'lum guruhlarga ajratish", "Narxi ma'lum uylardan o'rganib, yangi uy narxini bashorat qilish", "Robotning mukofot orqali yurishni o'rganishi", "Ma'lumotni siqish"], "answer": 1, "why": "Supervised — to'g'ri javob (label) ma'lum ma'lumotdan o'rganish."},
    {"id": 11, "topic": "Python", "q": "print(10 // 3, 10 % 3) nima chiqaradi?", "options": ["3 1", "3.33 1", "3 0", "4 1"], "answer": 0, "why": "// — butun bo'lish (3), % — qoldiq (1)."},
    {"id": 12, "topic": "ML", "q": "Gradient descent nima uchun kerak?", "options": ["Loss'ni kamaytirish uchun parametrlarni yangilash", "Ma'lumotni tozalash", "Rasmni kattalashtirish", "Datasetni ko'paytirish"], "answer": 0, "why": "Loss kamayadigan tomonga parametrlarni qadam-baqadam suradi."},
    {"id": 13, "topic": "Python", "q": "print(len([1, 2, 3]) * 2) nima chiqaradi?", "options": ["3", "5", "6", "9"], "answer": 2, "why": "len = 3, 3 * 2 = 6."},
    {"id": 14, "topic": "Ehtimollik", "q": "2 ta kubik tashlandi. Yig'indi 12 bo'lish ehtimoli?", "options": ["1/12", "1/36", "1/6", "1/18"], "answer": 1, "why": "Hamma yo'l 6 · 6 = 36 ta, faqat (6, 6) kerak."},
    {"id": 15, "topic": "Kombinatorika", "q": "4 xonali PIN-kod (har bir raqam 0-9, takrorlanishi mumkin). Nechta variant?", "options": ["40", "100", "1000", "10000"], "answer": 3, "why": "10 · 10 · 10 · 10 = 10000."},
    {"id": 16, "topic": "Chiziqli algebra", "q": "2x3 matritsa 3x2 matritsaga ko'paytirilsa, natija qanday o'lchamda?", "options": ["3x3", "2x3", "2x2", "3x2"], "answer": 2, "why": "(a x b) · (b x c) = (a x c). Bu yerda 2x2."},
    {"id": 17, "topic": "ML", "q": "Test to'plami nima uchun kerak?", "options": ["Modelni o'rgatish uchun", "Model ko'rmagan ma'lumotda sifatini tekshirish uchun", "Datasetni ko'paytirish uchun", "Modelni tezlashtirish uchun"], "answer": 1, "why": "Test ma'lumotni model o'rganish vaqtida ko'rmaydi, shuning uchun halol baho beradi."},
    {"id": 18, "topic": "Neyron tarmoq", "q": "ReLU(x) = max(0, x). ReLU(-3) nechaga teng?", "options": ["-3", "3", "0", "1"], "answer": 2, "why": "Manfiy sonlar 0 ga aylanadi."},
    {"id": 19, "topic": "Statistika", "q": "[5, 5, 7, 9] sonlarining modasi (eng ko'p uchraydigan son)?", "options": ["5", "6.5", "7", "9"], "answer": 0, "why": "5 soni ikki marta uchraydi, qolganlari bir martadan."},
    {"id": 20, "topic": "Python", "q": "x = [1, 2, 3]; x.append(4); print(x[-1]) nima chiqaradi?", "options": ["1", "3", "4", "[1, 2, 3, 4]"], "answer": 2, "why": "append oxiriga qo'shadi, x[-1] — oxirgi element."},
]


class Check(BaseModel):
    id: int
    # answer = to'g'ri variantning indeksi (0 dan boshlanadi)
    choice: int = Field(ge=0)


def public_question(q: dict) -> dict:
    """Javob va izohni olib tashlaydi."""
    return {k: v for k, v in q.items() if k not in ("answer", "why")}


@app.get("/")
def root():
    return {"ok": True, "app": "IOAI mashq API"}


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/topics")
def topics():
    """Mavzular va har biridagi savollar soni (birinchi uchrash tartibida)."""
    counts = {}
    for q in QUESTIONS:
        counts[q["topic"]] = counts.get(q["topic"], 0) + 1
    return [{"topic": t, "count": c} for t, c in counts.items()]


@app.get("/questions")
def questions(topic: Optional[str] = Query(default=None)):
    # javob va izoh yashirin, /check orqali olinadi
    items = QUESTIONS
    if topic is not None:
        items = [q for q in items if q["topic"].lower() == topic.lower()]
        if not items:
            raise HTTPException(status_code=404, detail="Bu mavzuda savol topilmadi")
    return [public_question(q) for q in items]


@app.post("/check")
def check(body: Check):
    q = next((x for x in QUESTIONS if x["id"] == body.id), None)
    if q is None:
        raise HTTPException(status_code=404, detail="Savol topilmadi")
    if body.choice >= len(q["options"]):
        raise HTTPException(status_code=422, detail="Variant raqami noto'g'ri")
    return {"correct": body.choice == q["answer"], "answer": q["answer"], "why": q["why"]}

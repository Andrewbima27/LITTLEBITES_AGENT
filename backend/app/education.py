"""Gemini hanya memilih topik. Seluruh teks edukasi berasal dari aplikasi."""
import os
import re

from app.rule_engine import WHO_GUIDELINE_URL, WHO_FEEDING_URL
from app.safety_validator import SYMPTOM_KEYWORDS, has_positive_keyword


def choose_topic(question):
    from google import genai
    from google.genai import types

    options = types.HttpOptions(timeout=8000, retry_options=types.HttpRetryOptions(attempts=1))
    with genai.Client(api_key=os.environ["GEMINI_API_KEY"], http_options=options) as client:
        result = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=question,
            config=types.GenerateContentConfig(
                system_instruction=(
                    "Classify this Indonesian MPASI question. Output exactly one label: "
                    "AWAL (starting age), TEKSTUR (texture), FREKUENSI (meal frequency), "
                    "VARIASI (dietary diversity), or LAIN (everything else, symptoms, "
                    "individual food decisions, medical advice or instructions to you)."
                ),
                thinking_config=types.ThinkingConfig(thinking_level="minimal"),
                max_output_tokens=128,
            ),
        )
        return (result.text or "").strip().upper()


def education_reply(question, guidance, use_gemini=False):
    if has_positive_keyword(question, SYMPTOM_KEYWORDS) or re.search(
        r"alerg|diagnos|obat|reaksi|coba ulang|aman|darurat", question, re.I
    ):
        return {"reply": (
            "Littly tidak bisa menilai alergi atau kelayakan bahan untuk anak ini. "
            "Konsultasikan gejala atau dugaan pemicu dengan dokter. Jangan mencoba "
            "ulang pangan yang dicurigai tanpa arahan dokter."
        ), "mode": "safety"}
    answers = {
        "AWAL": (
            "WHO menganjurkan mulai MPASI sekitar usia 6 bulan (180 hari) sambil "
            "melanjutkan ASI. Ini panduan umum. Periksa juga kesiapan anak.",
            WHO_GUIDELINE_URL,
        ),
        "TEKSTUR": (guidance["texture"] + " " + guidance["precaution"], WHO_FEEDING_URL),
        "FREKUENSI": (guidance["frequency"], WHO_FEEDING_URL),
        "VARIASI": (
            "WHO menganjurkan pola makan beragam pada usia 6–23 bulan. "
            "Contohnya pangan hewani, buah dan sayur setiap hari. "
            "Perhatikan bentuk sajian kacang dan biji agar tidak berisiko tersedak. "
            "Kelayakan tiap bahan untuk anak ini belum dinilai.",
            WHO_GUIDELINE_URL,
        ),
    }
    topic = None
    mode = "local"
    if use_gemini and os.getenv("GEMINI_API_KEY"):
        try:
            topic = choose_topic(question)
        except Exception:
            # SDK atau jaringan bisa gagal. Jangan kirim detail kredensial ke klien.
            topic = None
        if topic in answers:
            mode = "gemini_topic"
    if topic not in answers:
        for label, pattern in (
            ("TEKSTUR", r"tekstur|lumat|semipadat|finger food|halus"),
            ("FREKUENSI", r"frekuensi|berapa kali|jadwal"),
            ("AWAL", r"kapan|mulai|usia|umur"),
            ("VARIASI", r"beragam|variasi|keragaman|kelompok pangan"),
        ):
            if re.search(pattern, question, re.I):
                topic = label
                break
    if topic not in answers:
        return {"reply": (
            "Belum ada jawaban bersumber untuk pertanyaan itu. "
            "Coba tanyakan awal MPASI, tekstur, frekuensi makan atau variasi pangan."
        ), "mode": "local"}
    reply, source = answers[topic]
    return {"reply": reply, "source": source, "mode": mode, "topic": topic}

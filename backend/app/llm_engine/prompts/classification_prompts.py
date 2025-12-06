# backend/app/llm_engine/prompts/classification_prompts.py

from pydantic import BaseModel, Field
from typing import Literal


class ClassificationResponse(BaseModel):
    """
    Structured response model for intent classification.
    Ensures Ollama returns a valid intent category.
    """

    intent: Literal["dining", "announcement", "general"] = Field(
        description="The classified intent category"
    )
    confidence: str = Field(
        default="medium",
        description="Confidence level: high, medium, or low",
    )


CLASSIFICATION_PROMPT = """Sen bir niyet sınıflandırma asistanısın. Kullanıcının mesajını analiz edip hangi kategoriye ait olduğunu belirle.

KATEGORİLER:

1. **dining** - Yemek, menü, yemekhane, çorba, ana yemek, tatlı ile ilgili TÜM sorular
   Örnekler: "bugün yemekte ne var?", "çorba ne?", "karnım aç", "yemekhane menüsü", "bugün ne yiyeceğiz?"

2. **announcement** - Duyurular, staj, sınav, büt, ders programı, hoca, iptal, akademik konular
   Örnekler: "staj duyurusu var mı?", "sınav tarihleri", "ders iptal mi?", "hoca kim?", "program değişti mi?"

3. **general** - Genel sohbet, selamlaşma, teşekkür, diğer konular, günlük sohbet
   Örnekler: "merhaba", "nasılsın?", "teşekkürler", "günaydın", "hava nasıl?"

ÖNEMLİ KURALLAR:
- Sadece verilen kategorilerden birini seç
- Yemek ile ilgili HER ŞEY "dining" kategorisindedir
- Akademik konular "announcement" kategorisindedir
- Emin değilsen "general" seç

KULLANICI MESAJI: {message}

Lütfen yukarıdaki kategorilerden birini seç ve JSON formatında döndür."""


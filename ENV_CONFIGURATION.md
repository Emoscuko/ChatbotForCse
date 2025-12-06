# 🔐 Environment Configuration Guide

## 📁 Central Configuration Structure

Bu projede **tek bir merkezi `.env` dosyası** kullanılıyor. Tüm environment variables root dizindeki `.env` dosyasında toplanmıştır.

```
ChatbotForCse/
├── .env                    ← 📌 MERKEZI CONFIG DOSYASI (Sadece bu kullanılıyor)
├── backend/                ← backend/.env SİLİNDİ ❌
│   └── app/core/config.py  ← Root .env'i okuyor ✅
├── whatsapp/               ← whatsapp/.env SİLİNDİ ❌
│   └── src/config/index.js ← Root .env'i okuyor ✅
└── data-pipeline/          ← Root .env'i kullanabilir
```

---

## 🎯 Neden Tek .env?

### ❌ Önce (3 Ayrı .env):
- `ChatbotForCse/.env`
- `ChatbotForCse/backend/.env`
- `ChatbotForCse/whatsapp/.env`

**Problemler:**
- ❌ Aynı değişkenler 3 yerde tekrar ediyor (MONGO_CONNECTION_STRING, GEMINI_API_KEY vb.)
- ❌ Bir değişiklik yapınca 3 dosyayı güncellemen gerekiyor
- ❌ Senkronizasyon problemleri
- ❌ Karmaşık ve hata yapmaya açık

### ✅ Şimdi (1 Merkezi .env):
- `ChatbotForCse/.env` (TEK DOSYA!)

**Avantajlar:**
- ✅ Tek bir dosyada tüm konfigürasyon
- ✅ Bir kez değiştir, her yerde çalışır
- ✅ Kolay yönetim
- ✅ Takım çalışmasında daha az konflikt

---

## 📋 Environment Variables

### MongoDB Configuration
```env
MONGO_CONNECTION_STRING=mongodb+srv://admin:admin123@chatbotcluster.jftt80l.mongodb.net/
MONGO_DB_NAME=ChatBotCse
```

### Gemini AI
```env
GEMINI_API_KEY=AIzaSyAXZay0sW9IXeVIqe3UDC_qvQYSG-FH5kw
```

### Backend (FastAPI)
```env
PROJECT_NAME=Akdeniz University AI Assistant
BACKEND_HOST=127.0.0.1
BACKEND_PORT=8000
```

### WhatsApp Bot
```env
SESSION_NAME=cse-bot-session
TARGET_GROUP_ID=120363405928841734@g.us
PHONE_NUMBER=905441188507
BOT_LID=257823179018255
BACKEND_URL=http://127.0.0.1:8000
```

### Data Pipeline
```env
SYNC_INTERVAL=1800
```

---

## 🔧 Nasıl Çalışıyor?

### Backend (Python/FastAPI)
```python
# backend/app/core/config.py
from pathlib import Path

ROOT_DIR = Path(__file__).parent.parent.parent.parent
ENV_FILE = ROOT_DIR / ".env"  # ← Root .env dosyasını okur

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE),  # ← ../../../.env
        ...
    )
```

### WhatsApp Bot (Node.js)
```javascript
// whatsapp/src/config/index.js
const path = require('path');
require('dotenv').config({ 
    path: path.resolve(__dirname, '../../../.env')  // ← Root .env dosyasını okur
});
```

---

## 🚀 Yeni Bir Değişken Eklemek

Sadece root `.env` dosyasına ekle:

```env
# .env
NEW_VARIABLE=değer
```

Sonra ilgili config dosyasında kullan:

**Backend (Python):**
```python
# backend/app/core/config.py
class Settings(BaseSettings):
    NEW_VARIABLE: str
```

**WhatsApp (Node.js):**
```javascript
// whatsapp/src/config/index.js
module.exports = {
    newFeature: {
        value: process.env.NEW_VARIABLE
    }
}
```

---

## ⚠️ Önemli Notlar

1. **`.env` dosyasını asla Git'e ekleme!**
   - `.gitignore` içinde zaten var
   
2. **Yeni birisi projeye katılınca:**
   - Root `.env` dosyasını paylaş (güvenli kanal ile)
   - Veya `.env.example` dosyası oluştur

3. **Production'da:**
   - Environment variables'ı server'da direkt set et
   - Veya Docker secrets kullan

---

## 📝 .env.example Oluşturma

Takım arkadaşların için template:

```bash
# Root dizinde
cp .env .env.example
# Sonra .env.example'daki hassas değerleri temizle
```

`.env.example`:
```env
MONGO_CONNECTION_STRING=your_mongodb_connection_string_here
GEMINI_API_KEY=your_gemini_api_key_here
...
```

---

## ✅ Test Etme

**Backend'i test et:**
```bash
cd backend
python -c "from app.core.config import settings; print(settings.GEMINI_API_KEY)"
```

**WhatsApp bot'u test et:**
```bash
cd whatsapp
node -e "const config = require('./src/config'); console.log(config.gemini.apiKey)"
```

Her ikisi de aynı API key'i göstermeli! ✅

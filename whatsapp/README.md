# CSE WhatsApp Bot

WhatsApp entegrasyonu için WPPConnect kütüphanesini kullanan Node.js servisi.

## 🚀 Özellikler

- ✅ WhatsApp Web üzerinden bağlantı
- ✅ "CSE BOT" grubundaki mesajları dinleme
- ✅ Mesajları MongoDB'ye kaydetme
- 🔜 AI ile mesaj işleme ve yanıt verme (yakında)

## 📁 Proje Yapısı

```
whatsapp/
├── src/
│   ├── index.js              # Ana giriş noktası
│   ├── config/
│   │   └── index.js          # Konfigürasyon ayarları
│   ├── database/
│   │   └── mongo.js          # MongoDB bağlantısı
│   ├── services/
│   │   └── messageService.js # Mesaj kaydetme servisi
│   └── bot/
│       └── whatsappClient.js # WhatsApp client
├── tokens/                   # WhatsApp oturum verileri (git'e eklenmez)
├── .env                      # Ortam değişkenleri (git'e eklenmez)
├── .env.example              # Örnek ortam değişkenleri
└── package.json
```

## 📦 Kurulum

1. **Bağımlılıkları yükle:**
   ```bash
   cd whatsapp
   npm install
   ```

2. **Ortam değişkenlerini ayarla:**
   ```bash
   cp .env.example .env
   # .env dosyasını düzenle ve MongoDB connection string'ini ekle
   ```

3. **Botu başlat:**
   ```bash
   npm start
   ```

4. **QR kodu tara:**
   - Terminal'de QR kod görünecek
   - WhatsApp'tan QR kodu tara (Linked Devices > Link a Device)

## 🔧 Konfigürasyon

`.env` dosyasındaki değişkenler:

| Değişken | Açıklama | Varsayılan |
|----------|----------|------------|
| `MONGO_CONNECTION_STRING` | MongoDB bağlantı string'i | - |
| `MONGO_DB_NAME` | Veritabanı adı | `ChatBotCse` |
| `SESSION_NAME` | WhatsApp oturum adı | `cse-bot-session` |
| `TARGET_GROUP_NAME` | Dinlenecek grup adı | `CSE BOT` |

## 📊 MongoDB Şeması

Mesajlar `messages` collection'ına şu formatta kaydedilir:

```json
{
  "messageId": "3EB0ABC123...",
  "from": {
    "number": "905441188507",
    "name": "Egemen",
    "isMe": false
  },
  "group": {
    "id": "120363...",
    "name": "CSE BOT"
  },
  "content": {
    "type": "text",
    "text": "Bugün yemekte ne var?",
    "caption": null,
    "mimetype": null,
    "filename": null
  },
  "timestamp": "2025-12-06T10:30:00.000Z",
  "quotedMessage": null,
  "processed": false,
  "response": null,
  "metadata": {
    "isForwarded": false,
    "isFromMe": false,
    "hasMedia": false
  },
  "createdAt": "2025-12-06T10:30:00.000Z",
  "updatedAt": "2025-12-06T10:30:00.000Z"
}
```

## 🔮 Gelecek Özellikler

- [ ] AI pipeline entegrasyonu
- [ ] Otomatik yanıt verme
- [ ] Gemini API ile mesaj işleme
- [ ] Rate limiting
- [ ] Mesaj kuyruk sistemi

## ⚠️ Önemli Notlar

- İlk çalıştırmada QR kod taraması gerekir
- Oturum bilgileri `tokens/` klasöründe saklanır
- Telefon internete bağlı olmalı
- WhatsApp Web'de başka oturum varsa çakışabilir

## 🐛 Sorun Giderme

**QR kod görünmüyor:**
- `tokens/` klasörünü sil ve yeniden başlat

**MongoDB bağlantı hatası:**
- Connection string'i kontrol et
- IP whitelist'i kontrol et

**Grup bulunamıyor:**
- Telefondaki grubun adını kontrol et
- Bot'un gruba eklendiğinden emin ol
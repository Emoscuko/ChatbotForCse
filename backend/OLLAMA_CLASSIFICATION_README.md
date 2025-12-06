# Ollama Intent Classification System

## Genel Bakış

Bu sistem, kullanıcı mesajlarını **3 kategoriye** sınıflandırır:
- **dining**: Yemek, menü, yemekhane ile ilgili sorular
- **announcement**: Duyurular, staj, sınav, ders programı
- **general**: Genel sohbet ve diğer konular

## Özellikler

✅ **Strategy Pattern** ile esnek mimari  
✅ **3 farklı sınıflandırma yöntemi**: Ollama, Fuzzy Matching, Hybrid  
✅ **Otomatik fallback**: Ollama başarısız olursa fuzzy matching devreye girer  
✅ **Async/Await** desteği  
✅ **Pydantic** ile type safety  
✅ **Comprehensive logging**  
✅ **Kolay test edilebilir**  

## Kurulum

### 1. Gerekli Kütüphaneleri Yükleyin

```bash
cd backend
pip install -r requirements.txt
```

### 2. Ollama'yı Kurun ve Modeli İndirin

**Ollama Kurulumu:**
- Windows: https://ollama.com/download/windows
- Mac: `brew install ollama`
- Linux: `curl -fsSL https://ollama.com/install.sh | sh`

**qwen2:7b Modelini İndirin:**
```bash
ollama pull qwen2:7b
```

**Ollama Servisini Başlatın:**
```bash
ollama serve
```

### 3. Çevre Değişkenlerini Ayarlayın

`.env` dosyanızda aşağıdaki ayarları yapın:

```env
# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2:7b
OLLAMA_TIMEOUT=10
OLLAMA_TEMPERATURE=0.3

# Classification Strategy
# Options: "ollama", "fuzzy", "hybrid"
CLASSIFICATION_METHOD=hybrid
```

## Sınıflandırma Yöntemleri

### 1. **ollama** (Pure Ollama)
Sadece Ollama LLM kullanır. En akıllı ama Ollama servisi gerekli.

```env
CLASSIFICATION_METHOD=ollama
```

### 2. **fuzzy** (Fuzzy Matching)
Anahtar kelime bazlı fuzzy matching. Hızlı ama basit.

```env
CLASSIFICATION_METHOD=fuzzy
```

### 3. **hybrid** (Önerilen) ⭐
Önce Ollama dener, başarısız olursa fuzzy matching'e fallback yapar.

```env
CLASSIFICATION_METHOD=hybrid
```

## Test Etme

### Otomatik Test

```bash
cd backend
python test_classifier.py
```

**Çıktı örneği:**
```
================================================================================
Starting Intent Classifier Tests
Classification Method: hybrid
Ollama Model: qwen2:7b
================================================================================
Using classifier: HybridClassifier
Ollama service available: True
================================================================================
Running test cases...
================================================================================
✓ Message: 'bugün yemekte ne var?' | Expected: dining | Got: dining
✓ Message: 'çorba ne?' | Expected: dining | Got: dining
✓ Message: 'staj duyurusu var mı?' | Expected: announcement | Got: announcement
...
================================================================================
Test Results Summary:
  Total Tests: 17
  Passed: 17 ✓
  Failed: 0 ✗
  Accuracy: 100.0%
================================================================================
🎉 Perfect! All tests passed!
```

### İnteraktif Test

```bash
python test_classifier.py interactive
```

Manuel olarak mesajlar girerek test edebilirsiniz.

## API Kullanımı

### Kod İçinde Kullanım

```python
from app.llm_engine.classifier import decide_intent

# Async fonksiyon içinde
intent = await decide_intent("bugün yemekte ne var?")
print(intent)  # Output: "dining"
```

### REST API

```bash
curl -X POST http://localhost:8000/api/v1/chat/ \
  -H "Content-Type: application/json" \
  -d '{"message": "bugün yemekte ne var?"}'
```

## Mimari

```
backend/app/llm_engine/
│
├── classifier.py                    # Factory & Public API
├── classifiers/
│   ├── base.py                     # Abstract base class
│   ├── fuzzy_classifier.py         # Fuzzy matching implementation
│   ├── ollama_classifier.py        # Ollama LLM implementation
│   └── hybrid_classifier.py        # Hybrid (Ollama + fallback)
│
├── clients/
│   └── ollama_client.py            # Ollama API wrapper
│
└── prompts/
    └── classification_prompts.py    # Prompt templates
```

## Performans İpuçları

### Model Seçimi
- **qwen2:7b**: Dengeli (önerilen) - İyi accuracy, makul hız
- **qwen2:1.5b**: Hızlı ama daha düşük accuracy
- **llama3.2:3b**: Alternatif, iyi Türkçe desteği

### Timeout Ayarı
```env
OLLAMA_TIMEOUT=10  # Varsayılan
OLLAMA_TIMEOUT=5   # Daha hızlı ama timeout riski
OLLAMA_TIMEOUT=15  # Daha yavaş ama daha güvenli
```

### Temperature Ayarı
```env
OLLAMA_TEMPERATURE=0.3  # Önerilen (deterministik)
OLLAMA_TEMPERATURE=0.0  # Çok deterministik
OLLAMA_TEMPERATURE=0.5  # Biraz daha yaratıcı
```

## Sorun Giderme

### "Ollama service not available"
```bash
# Ollama servisini başlatın
ollama serve

# Model indirilmiş mi kontrol edin
ollama list

# Eğer qwen2:7b yoksa
ollama pull qwen2:7b
```

### "Timeout Error"
- `OLLAMA_TIMEOUT` değerini artırın
- Veya `CLASSIFICATION_METHOD=fuzzy` kullanın

### "Low Accuracy"
- Prompt'u özelleştirin: `prompts/classification_prompts.py`
- Farklı model deneyin
- Temperature değerini ayarlayın

## Özelleştirme

### Yeni Kategori Ekleme

1. Prompt'u güncelleyin:
```python
# prompts/classification_prompts.py
intent: Literal["dining", "announcement", "general", "new_category"]
```

2. Test case'leri ekleyin:
```python
# test_classifier.py
("yeni kategori mesajı", "new_category"),
```

### Anahtar Kelime Ekleme (Fuzzy için)

```python
# classifiers/fuzzy_classifier.py
DINING_KEYWORDS: List[str] = [
    "yemek",
    "menü",
    # Yeni kelimeler ekleyin
    "açım",
    "menu",
]
```

## Log İzleme

Detaylı loglar için log level'ı ayarlayın:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Gelecek İyileştirmeler

- [ ] Caching sistemi (Redis ile)
- [ ] A/B testing metrikleri
- [ ] Multi-language support
- [ ] Confidence scoring
- [ ] Model hot-swapping

## Hata Bildirimi

Bir sorunla karşılaşırsanız:
1. `test_classifier.py` çalıştırın
2. Log çıktılarını kontrol edin
3. Ollama servisini doğrulayın

## Lisans

Bu proje Akdeniz Üniversitesi CSE-351 Design Patterns dersi kapsamında geliştirilmiştir.


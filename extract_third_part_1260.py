#!/usr/bin/env python3
"""
Satır 1260 - 3. Kısım (Referans Bilgileri) Çıkarma
Bu script, satır 1260'daki 3. kısmı (cuneiform işaretine ait bilgiler) çıkarır.
"""

import cv2
import numpy as np
import os
from datetime import datetime
import easyocr

def extract_third_part_1260():
    """Satır 1260'ın 3. kısmını çıkar"""
    
    # Satır 1260 dosyasını yükle
    line_path = "web_outputs/20250908_021517/line_1260_20250908_021519.jpg"
    
    if not os.path.exists(line_path):
        print(f"❌ Satır 1260 dosyası bulunamadı: {line_path}")
        return
    
    print(f"🔍 Satır 1260 - 3. Kısım Çıkarma...")
    print(f"📁 Dosya: {line_path}")
    
    # Görseli yükle
    image = cv2.imread(line_path)
    if image is None:
        print("❌ Görsel yüklenemedi")
        return
    
    height, width = image.shape[:2]
    print(f"📐 Satır boyutu: {width}x{height} piksel")
    
    # Cuneiform işaretinin konumunu bul (daha önceki analizden)
    cuneiform_x = 302  # Ana cuneiform işaretinin X konumu
    cuneiform_width = 342  # Ana cuneiform işaretinin genişliği
    
    # 3. kısım: Cuneiform işaretinin sağındaki bölge
    third_part_x = cuneiform_x + cuneiform_width + 20  # 20px boşluk
    third_part_width = width - third_part_x - 50  # Sağ kenardan 50px boşluk
    
    print(f"🎯 3. KISIM KONUMU:")
    print(f"  Başlangıç X: {third_part_x}")
    print(f"  Genişlik: {third_part_width}")
    print(f"  Bölge: {third_part_x} - {third_part_x + third_part_width}")
    
    # 3. kısmı çıkar
    third_part_region = image[:, third_part_x:third_part_x + third_part_width]
    
    # Görseli kopyala ve 3. kısmı işaretle
    analysis_image = image.copy()
    cv2.rectangle(analysis_image, (third_part_x, 0), (third_part_x + third_part_width, height), (0, 255, 0), 3)
    cv2.putText(analysis_image, "3. KISIM - REFERANS BILGILERI", 
               (third_part_x, 30), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    
    # OCR ile 3. kısmı analiz et
    print(f"\n🔤 3. KISIM OCR ANALİZİ:")
    reader = easyocr.Reader(['en'])
    ocr_results = reader.readtext(third_part_region)
    
    print(f"✅ {len(ocr_results)} metin bölgesi tespit edildi")
    
    # Her OCR sonucunu analiz et
    third_part_texts = []
    for i, (bbox, text, confidence) in enumerate(ocr_results):
        print(f"  {i+1}. Metin: '{text}' (Güven: {confidence:.2f})")
        third_part_texts.append(text)
        
        # Bbox'ı orijinal görselde işaretle
        bbox = np.array(bbox, dtype=np.int32)
        bbox[:, 0] += third_part_x  # X koordinatını ayarla
        cv2.polylines(analysis_image, [bbox], True, (255, 0, 0), 2)
        cv2.putText(analysis_image, f"T{i+1}: {text}", 
                   (bbox[0][0], bbox[0][1] - 10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)
    
    # 3. kısmı ayrı dosya olarak kaydet
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    third_part_path = f"satir_1260_ucuncu_kisim_{timestamp}.jpg"
    cv2.imwrite(third_part_path, third_part_region)
    print(f"📁 3. kısım kaydedildi: {third_part_path}")
    
    # Analiz görselini kaydet
    analysis_path = f"satir_1260_ucuncu_kisim_analiz_{timestamp}.jpg"
    cv2.imwrite(analysis_path, analysis_image)
    print(f"📁 Analiz görseli kaydedildi: {analysis_path}")
    
    # 3. kısım metnini birleştir
    combined_text = " ".join(third_part_texts)
    print(f"\n📝 3. KISIM METNİ: '{combined_text}'")
    
    return third_part_region, combined_text

if __name__ == "__main__":
    extract_third_part_1260()

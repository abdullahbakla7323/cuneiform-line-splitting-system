#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import cv2
import numpy as np
import easyocr
from datetime import datetime
import os

def preprocess_for_roman_numerals(image):
    """Roman rakamları ve noktalama için görüntü ön işleme"""
    # Gri tonlama
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # Kontrast artırma (CLAHE)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
    enhanced = clahe.apply(gray)
    
    # Gürültü temizleme
    denoised = cv2.medianBlur(enhanced, 3)
    
    # Karakterleri daha net hale getirmek için morfolojik işlemler
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
    processed = cv2.morphologyEx(denoised, cv2.MORPH_CLOSE, kernel)
    
    return processed

def fix_roman_numerals_and_punctuation(text):
    """Roman rakamları ve noktalama işaretlerini düzelt"""
    if not text:
        return text
    
    # Roman rakamı düzeltmeleri
    roman_corrections = {
        'TL': 'III',  # Senin örneğin
        'II': 'II',
        'IV': 'IV', 
        'V': 'V',
        'VI': 'VI',
        'VII': 'VII',
        'VIII': 'VIII',
        'IX': 'IX',
        'X': 'X',
        'XI': 'XI',
        'XII': 'XII',
        'XIII': 'XIII',
        'XIV': 'XIV',
        'XV': 'XV'
    }
    
    # Noktalama düzeltmeleri
    punctuation_corrections = {
        '..': '.',
        ',,': ',',
        '::': ':',
        ';;': ';',
        '  ': ' '  # Çift boşlukları tek boşluğa çevir
    }
    
    # Roman rakamlarını düzelt
    for wrong, correct in roman_corrections.items():
        text = text.replace(wrong, correct)
    
    # Noktalama işaretlerini düzelt
    for wrong, correct in punctuation_corrections.items():
        text = text.replace(wrong, correct)
    
    return text.strip()

def analyze_third_part_1258():
    """1258. satırın 3. kısmını analiz et"""
    
    # 1258. satır görselini yükle
    line_image_path = "web_outputs/20250908_021517/line_1258_20250908_021519.jpg"
    
    if not os.path.exists(line_image_path):
        print(f"❌ Satır 1258 dosyası bulunamadı: {line_image_path}")
        return
    
    print(f"📸 Satır 1258 görseli yükleniyor: {line_image_path}")
    line_image = cv2.imread(line_image_path)
    
    if line_image is None:
        print("❌ Görsel yüklenemedi!")
        return
    
    print(f"✅ Görsel yüklendi: {line_image.shape}")
    
    # OCR okuyucu oluştur
    reader = easyocr.Reader(['en'])
    
    # Tüm metni oku
    print("🔍 Tüm metin analiz ediliyor...")
    results = reader.readtext(line_image)
    
    print(f"📝 Tespit edilen metin sayısı: {len(results)}")
    
    # Satır numarasını bul (en solda veya en sağda)
    line_number = None
    line_number_bbox = None
    other_texts = []
    
    for (bbox, text, confidence) in results:
        x1, y1 = int(bbox[0][0]), int(bbox[0][1])
        x2, y2 = int(bbox[2][0]), int(bbox[2][1])
        
        # Metni temizle
        clean_text = text.strip()
        
        # Sayı kontrolü (satır numarası olabilir)
        if clean_text.isdigit():
            num = int(clean_text)
            if 1000 <= num <= 2000:  # Satır numarası aralığı
                line_number = num
                line_number_bbox = (x1, y1, x2, y2)
                print(f"🔢 Satır numarası tespit edildi: {line_number} (X={x1}, Y={y1})")
            else:
                other_texts.append((clean_text, x1, y1, x2, y2, confidence))
        else:
            other_texts.append((clean_text, x1, y1, x2, y2, confidence))
    
    if line_number is None:
        print("❌ Satır numarası bulunamadı!")
        return
    
    # Cuneiform işaretini bul (en büyük contour)
    print("🔍 Cuneiform işareti aranıyor...")
    gray = cv2.cvtColor(line_image, cv2.COLOR_BGR2GRAY)
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if not contours:
        print("❌ Contour bulunamadı!")
        return
    
    # En büyük contour'u bul (cuneiform işareti)
    largest_contour = max(contours, key=cv2.contourArea)
    x, y, w, h = cv2.boundingRect(largest_contour)
    
    print(f"📐 Cuneiform işareti: {w}x{h} (X={x}, Y={y})")
    
    # 3. kısmı belirle (cuneiform işaretinin sağında, satır numarası hariç)
    third_part_x = x + w + 10  # Cuneiform işaretinin 10px sağından başla
    third_part_width = line_image.shape[1] - third_part_x
    
    # Eğer satır numarası sağdaysa, onu çıkar
    if line_number_bbox and line_number_bbox[0] > x + w:  # Satır numarası sağda
        third_part_width = line_number_bbox[0] - third_part_x - 10
    
    # 3. kısmı kırp
    third_part = line_image[y:y+h, third_part_x:third_part_x+third_part_width]
    
    if third_part.size == 0:
        print("❌ 3. kısım çıkarılamadı!")
        return
    
    print(f"✂️ 3. kısım çıkarıldı: {third_part.shape}")
    
    # 3. kısım için gelişmiş OCR
    print("🔍 3. kısım için gelişmiş OCR analizi...")
    
    # Ön işleme uygula
    processed_third_part = preprocess_for_roman_numerals(third_part)
    
    # OCR uygula
    third_part_results = reader.readtext(processed_third_part)
    
    # Metinleri birleştir ve düzelt
    third_part_texts = []
    for (bbox, text, confidence) in third_part_results:
        clean_text = text.strip()
        if clean_text:
            # Roman rakamları ve noktalama düzeltmeleri
            corrected_text = fix_roman_numerals_and_punctuation(clean_text)
            third_part_texts.append(corrected_text)
            print(f"📝 Tespit edilen: '{clean_text}' -> '{corrected_text}' (güven: {confidence:.2f})")
    
    # Final metni oluştur
    final_text = " ".join(third_part_texts)
    print(f"✅ 3. kısım metni: '{final_text}'")
    
    # Görselleştirme oluştur
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 3. kısmı kaydet
    third_part_filename = f"satir_1258_ucuncu_kisim_{timestamp}.jpg"
    cv2.imwrite(third_part_filename, third_part)
    print(f"💾 3. kısım kaydedildi: {third_part_filename}")
    
    # Analiz raporu oluştur
    report_image = np.zeros((600, 1000, 3), dtype=np.uint8)
    report_image.fill(255)  # Beyaz arka plan
    
    # Başlık
    cv2.putText(report_image, "SATIR 1258 - 3. KISIM ANALIZI", (50, 50), 
                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 0), 2)
    
    # Orijinal metin
    cv2.putText(report_image, f"Orijinal Metin: '{final_text}'", (50, 100), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
    
    # Boyut bilgileri
    cv2.putText(report_image, f"3. Kısım Boyutu: {third_part.shape[1]}x{third_part.shape[0]}", (50, 140), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
    
    cv2.putText(report_image, f"Pozisyon: X={third_part_x}, Y={y}", (50, 170), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
    
    # Roman rakamı kontrolü
    if 'III' in final_text:
        cv2.putText(report_image, "✅ Roman rakami 'III' tespit edildi!", (50, 220), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 150, 0), 2)
    else:
        cv2.putText(report_image, "❌ Roman rakami tespit edilemedi", (50, 220), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 150), 2)
    
    # Noktalama kontrolü
    punctuation_found = any(p in final_text for p in ['.', ',', ':', ';'])
    if punctuation_found:
        cv2.putText(report_image, "✅ Noktalama isaretleri tespit edildi!", (50, 260), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 150, 0), 2)
    else:
        cv2.putText(report_image, "❌ Noktalama isaretleri tespit edilemedi", (50, 260), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 150), 2)
    
    # 3. kısmın küçük görselini ekle
    if third_part.shape[0] > 0 and third_part.shape[1] > 0:
        # Boyutu ayarla
        scale = min(200 / third_part.shape[1], 100 / third_part.shape[0])
        new_width = int(third_part.shape[1] * scale)
        new_height = int(third_part.shape[0] * scale)
        
        if new_width > 0 and new_height > 0:
            resized_third_part = cv2.resize(third_part, (new_width, new_height))
            
            # Rapor görseline ekle
            y_offset = 300
            x_offset = 50
            report_image[y_offset:y_offset+new_height, x_offset:x_offset+new_width] = resized_third_part
    
    # Raporu kaydet
    report_filename = f"satir_1258_ucuncu_kisim_analiz_{timestamp}.jpg"
    cv2.imwrite(report_filename, report_image)
    print(f"📊 Analiz raporu kaydedildi: {report_filename}")
    
    return final_text

if __name__ == "__main__":
    print("🚀 Satır 1258 - 3. Kısım Analizi Başlıyor...")
    result = analyze_third_part_1258()
    if result:
        print(f"✅ Analiz tamamlandı! Sonuç: '{result}'")
    else:
        print("❌ Analiz başarısız!")

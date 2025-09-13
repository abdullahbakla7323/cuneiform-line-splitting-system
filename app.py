#!/usr/bin/env python3
"""
Cuneiform Satır Bölme Web Uygulaması
Bu Flask uygulaması, splitting-1.txt dosyasındaki metodları kullanarak
cuneiform fotoğraflarını satırlara böler.
"""

from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for, flash
from werkzeug.utils import secure_filename
import os
import cv2
import numpy as np
import easyocr
import json
from datetime import datetime
import zipfile
import io
import shutil
import glob

app = Flask(__name__)
app.config['SECRET_KEY'] = 'cuneiform_line_splitter_2025'
app.config['UPLOAD_FOLDER'] = 'web_uploads'
app.config['OUTPUT_FOLDER'] = 'web_outputs'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Klasörleri oluştur
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

# İzin verilen dosya uzantıları
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff'}

def allowed_file(filename):
    """Dosya uzantısını kontrol et"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def create_cuneiform_catalog():
    """Cuneiform katalog tablosu oluştur - gönderilen fotoğraflardan"""
    catalog = {
        # İlk fotoğraftan (A-Ş arası)
        "Aai": "Adad-aplu-iddin: 26.",
        "Ab": "Ammi-bail: 23 (Hana).",
        "Ad": "Ammi-ditana: 23.",
        "Adi": "Arik-dên-ilu: 35.",
        "Adn": "Adad-nirâri: 35.",
        "Ae": "Abi-êšuh: 23.",
        "Aei": "Ašur-etil-ilâni: 35.",
        "Alex": "Alexandre: 34.",
        "Ame": "Amêl-Marduk: 32.",
        "Ant": "Antiochus: 34.",
        "Anub": "Anubanini: 18 (Lulubu).",
        "Ari": "Ašur-reš-iši: 35.",
        "Arn": "Arad-Nannar: 20 (Lagaš).",
        "Ars": "Arsacès.",
        "Art": "Artaxerxès: 33.",
        "As": "Abil-Sin: 23.",
        "Asare": "Abi-sare: 22.",
        "Ash": "Asarhaddon: 31 et 35.",
        "Ašb": "Ašur-bâni-aplu: 35.",
        "Ašbt": "Ašur-uballit: 35.",
        "Ašd": "Ašur-dân: 35.",
        "Ašduni": "Ašduni-erim: 23 (Kiš).",
        "Aši": "Adad-šum-iddin: 25.",
        "Ašn": "Ašur-naşir-aplu: 35.",
        "Ašnr": "Ašir-nirâri: 35.",
        "Ašrn": "Ašir rim-nišėšu: 35.",
        "Ašu": "Adad-šum-uşur: 25.",
        "Az": "Ammi-zaduga: 23.",
        "Baša-M": "Baša-Mama (Lagaš).",
        "Bi": "Bêl-ibni: 31.",
        "B-Sin": "Bûr-Sin: 20.",
        "Bši": "Bêl-šimanni: 33.",
        "Bunu": "Bunutahtum-ilu: 23 (Sippar).",
        "Burn": "Burnaburiaš: 25.",
        "Camb": "Cambyse: 33.",
        "Cyr": "Cyrus: 33.",
        "Dar": "Darius: 33.",
        "Dém": "Démétrius: 34.",
        "Di": "Damik- ilišu: 21.",
        "Ean": "Eannatum (Lagaš).",
        "Ena": "Enlil-nadin-aplu: 26.",
        "Enan": "Enannatum (Lagaš).",
        "Enanna": "Enšagkušanna: 9.",
        "Ent": "Entemena (Lagaš).",
        "Gud": "Gudea (Lagaš).",
        
        # İkinci fotoğraftan (G-Ş arası)
        "Gung": "Gungunum: 22.",
        "G-Sin": "Gimil-Sin 20.",
        "H": "Galu-šagga.",
        "Ibi": "Hammurapi: 22 et 23.",
        "Idin-D": "Ibik-Ištar 23 (Malgûm).",
        "Ili": "Idin-Dagan: 21.",
        "Imb": "Ilumma-ila: 23 (Sippar).",
        "Im": "Itti-Marduk-balâtu: 26.",
        "Iri": "Immerum: 23 (Sippar).",
        "I-Sin": "Irišum: 35.",
        "Išl": "Ibi-Sin: 20.",
        "Išmed": "Išarlim: 23 (Hana).",
        "Ja": "Išme-Dagan: 21.",
        "Kade": "Jawium: 23 (Kiš).",
        "Kadh": "Kadašman-Enlil: 25.",
        "Kadt": "Kadašman-Harbe: 25.",
        "Kand": "Kadašman-Turgu: 25.",
        "Karain": "Kandalanu: 31.",
        "Kaš": "Karaindaš: 25.",
        "Kašt": "Kaštiliaš: 25.",
        "Kude": "Kaštiliaš: 23 (Hana).",
        "Kum": "Kudur-Enlil: 95.",
        "Kurig": "Kurigalzu: 25.",
        "L-anda": "Lugal-anda (Lagaš).",
        "L-dudu": "Lugal-kigubnidudu: 15.",
        "Libiti": "Libit-Ištar: 21.",
        "L-gisi": "Lugal-zaggisi: 15.",
        "L-M": "Labaši-Marduk: 32.",
        "L-salsi": "Lugal-kisalsi: 15.",
        "L-tarsi": "Lugal-tarsi: 8.",
        "L-ušumgal": "Lugal-ušumgal: 16 (Lagaš).",
        "Mae": "Marduk-ahê-erba: 26.",
        "Mai": "Marduk-aplu-iddin: 25 et 31.",
        "Mana": "Mananâ: 23 (Kiš).",
        "Mbi": "Marduk-balâtsu-ikbi: 30.",
        "Meli": "Melišipak: 25.",
        "Mna": "Marduk-nadin-ahê: 26.",
        "Mšz": "Marduk-šâpik-zêrim: 26.",
        "Mšzm": "Marduk-šâpik-zêr-mâti: 26.",
        "Mtusu": "Maništusu: 16.",
        "Mutabil": "Anu-mutabil.",
        "Mzš": "Marduk-zakir-šum: 30.",
        "Nai": "Nabû-aplu-iddin: 30.",
        "Nar-S": "Narâm-Sin 33 (Sippar).",
        
        # Üçüncü fotoğraftan (N-Ş arası)
        "Nau": "Nabû-aplu-uşur: 32.",
        "Nam": "Nammahi (Lagaš).",
        "Nbn": "Nabû-nâid: 32.",
        "Nazim": "Nazimaruttaš: 25.",
        "Nbk": "Nabû-kudurri-uşur II: 32.",
        "Nku": "Nabû-kudurri-uşur ler: 26.",
        "Nma": "Nabû-mukin-aplu: 30.",
        "Nmz": "Nabû-mukin-zêri: 30.",
        "Nn": "Nabû-nâşir: 30.",
        "N-Sin": "Narâm-Sin: 16.",
        "Nš": "Nergal-šar-uşur: 32.",
        "Nši": "Nergal-šum-iškun.",
        "Nšu": "Nabû-šum-iškun: 30.",
        "Nura": "Nabû-šum-ukîn: 30.",
        "Nzš": "Nûr-Adad: 22.",
        "Rs": "Nabu-zakir-šumi.",
        "Sal": "Rim-Sin: 22.",
        "Sar": "Salmanasar: 35.",
        "Sarat": "Sargon 31 et 35.",
        "Sd": "Saratigubisin: 18.",
        "Sel": "Samsu-ditana: 23.",
        "Sen": "Séleucus: 34.",
        "Si": "Sennacherib: 31 et 35.",
        "Singa": "Samsu-iluna 22 et 23.",
        "Singam": "Sin-gâšid: 23 (Uruk).",
        "Sinid": "Sin-gâmil: 23 (Uruk).",
        "Sinik": "Sin-idinnam: 22.",
        "Sinir": "Sin-ikišam: 92.",
        "Sinm": "Sin-eribam: 22.",
        "Sl": "Sin-mâgir: 21.",
        "Sm": "Suinu-la-ilu: 23.",
        "Smer": "Sin-muballit: 23.",
        "Sš": "Smerdis: 33.",
        "Sši": "Simmaš-šipak: 27.",
        "Sšl": "Sin-šar-iškun: 35.",
        "Sšn": "Sin-šum-lišir: 35.",
        "Sua": "Sin-šum-ukin.",
        "Sudi": "Sumu-abum: 23.",
        "Su-i": "Sumu-ditana: 23 (Kiš).",
        "Sad": "Suma-ilu Sumu-la-ilum: 23.",
        "Sag": "Šamši-Adad: 35.",
        "Šargani": "Šagaraktišuriaš: 25.",
        "Ser": "Šargani-sarri: 16.",
        "Šu": "Šamaš-erba: 33.",
        "Tig": "Tiglatphalasar: 35.",
        "U-Ištar": "Ubil-Ištar: 22.",
        "Xer": "Xerxès: 33.",
        "Z": "Zâbum: 22."
    }
    return catalog

def match_reference_with_catalog(reference_text, catalog):
    """Referans metnini katalog ile eşleştir"""
    if not reference_text or not reference_text.strip():
        return None
    
    # Referans metnini temizle
    clean_ref = reference_text.strip()
    
    # Doğrudan eşleşme ara
    if clean_ref in catalog:
        return catalog[clean_ref]
    
    # İlk kelimeyi al (örn: "Kuig: [R,h,XIV,8,8 ." -> "Kuig")
    first_word = clean_ref.split(':')[0].split(' ')[0].strip()
    if first_word in catalog:
        return catalog[first_word]
    
    # OCR hatalarını düzelt - benzer harfler
    ocr_corrections = {
        'u': ['n', 'm', 'w'],
        'i': ['l', '1', '|'],
        'g': ['q', '9', '6'],
        'n': ['u', 'm'],
        'm': ['n', 'u'],
        'q': ['g', '9'],
        'l': ['i', '1', '|']
    }
    
    # Benzer kelimeler ara
    for key, value in catalog.items():
        if len(key) == len(first_word):
            # Karakter karşılaştırması
            similar_chars = 0
            for i, char in enumerate(first_word):
                if i < len(key):
                    if char == key[i]:
                        similar_chars += 1
                    elif char in ocr_corrections.get(key[i], []):
                        similar_chars += 0.5
            
            # %50 benzerlik varsa eşleştir (daha esnek)
            if similar_chars / len(key) >= 0.5:
                return value
    
    # Kısmi eşleşme ara (başlangıç)
    for key, value in catalog.items():
        if clean_ref.startswith(key):
            return value
        if first_word.startswith(key):
            return value
    
    # Ters eşleşme ara (katalog değerinde referans metni var mı)
    for key, value in catalog.items():
        if key in clean_ref:
            return value
        if key in first_word:
            return value
    
    return None

def create_detailed_analysis_json(result_data, timestamp, output_dir):
    """Detaylı analiz JSON dosyası oluştur - 3 kısım bilgileri dahil"""
    try:
        # Cuneiform katalogunu yükle
        catalog = create_cuneiform_catalog()
        
        # Her satır için detaylı analiz yap
        detailed_analysis = []
        
        # result_data yapısını kontrol et
        line_regions = result_data.get('line_regions', [])
        line_files = result_data.get('line_files', [])
        
        print(f"🔍 Creating JSON: {len(line_regions)} line regions, {len(line_files)} files")
        
        for i, line_region in enumerate(line_regions):
            line_number = line_region.get('line_number')
            if line_number:
                # Line region'a filename ekle - doğru timestamp ile
                line_region_with_filename = line_region.copy()
                # Satır dosyalarının gerçek timestamp'ini bul
                line_files = result_data.get('line_files', [])
                actual_filename = None
                for line_file in line_files:
                    if line_file.get('line_number') == line_number:
                        actual_filename = line_file.get('filename')
                        break
                
                if actual_filename:
                    line_region_with_filename['filename'] = actual_filename
                else:
                    line_region_with_filename['filename'] = f"line_{line_number}_{timestamp}.jpg"
                
                # Satır analizi yap (3 kısım bilgileri dahil)
                analysis = analyze_line_three_parts(line_region_with_filename, line_number, timestamp)
                if analysis:
                    detailed_analysis.append({
                        'line_number': line_number,
                        'analysis': analysis,
                        'original_data': line_region
                    })
                else:
                    # Analiz başarısız olsa bile temel bilgileri ekle
                    detailed_analysis.append({
                        'line_number': line_number,
                        'analysis': None,
                        'original_data': line_region
                    })
        
        # Sadece satır bilgileri - basit JSON
        analysis_data = {
            'lines': []
        }
        
        # Her satır için sadece gerekli bilgileri ekle
        for line in detailed_analysis:
            line_number = line.get('line_number')
            analysis = line.get('analysis')
            
            if analysis:
                # Referans metnini katalog ile eşleştir
                reference_text = analysis.get('reference_info', {}).get('text', '')
                catalog_match = match_reference_with_catalog(reference_text, catalog)
                
                line_data = {
                    'line_number': line_number,
                    'cuneiform_sign': {
                        'width': analysis.get('cuneiform_sign', {}).get('width', 0),
                        'height': analysis.get('cuneiform_sign', {}).get('height', 0),
                        'position_x': analysis.get('cuneiform_sign', {}).get('position_x', 0),
                        'position_y': analysis.get('cuneiform_sign', {}).get('position_y', 0)
                    },
                    'reference_text': reference_text,
                    'catalog_match': catalog_match
                }
            else:
                # Analiz başarısız olsa bile temel bilgileri ekle
                line_data = {
                    'line_number': line_number,
                    'cuneiform_sign': {
                        'width': 0,
                        'height': 0,
                        'position_x': 0,
                        'position_y': 0
                    },
                    'reference_text': '',
                    'catalog_match': None
                }
            
            analysis_data['lines'].append(line_data)
        
        # JSON dosyasını kaydet
        json_file = os.path.join(output_dir, f'analysis_{timestamp}.json')
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(analysis_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Detailed analysis JSON file created: {json_file}")
        print(f"📊 {len(detailed_analysis)} line analyses added")
        
    except Exception as e:
        print(f"❌ JSON creation error: {e}")
        import traceback
        traceback.print_exc()

def fix_sequential_line_number(detected_number, previous_number, position, used_numbers):
    """Ardışık satır numarası mantığına göre düzelt - UNIQUE kontrolü ile"""
    expected_number = previous_number + 1
    
    # Eğer tespit edilen sayı beklenen sayı ise ve kullanılmamışsa, olduğu gibi kabul et
    if detected_number == expected_number and detected_number not in used_numbers:
        return detected_number
    
    # Yaygın OCR hatalarını düzelt
    corrections = {
        # Fazla rakam hataları (2701 → 270)
        2701: 270, 2702: 270, 2703: 270, 2704: 270, 2705: 270,
        2706: 270, 2707: 270, 2708: 270, 2709: 270, 2710: 270,
        # Yanlış rakam hataları (366 → 266)
        366: 266, 367: 267, 368: 268, 369: 269, 370: 270,
        # 4 → 1 hataları (4259 → 1259)
        4259: 1259, 4258: 1258, 4257: 1257, 4256: 1256,
        4255: 1255, 4254: 1254, 4253: 1253, 4252: 1252,
        4251: 1251, 4250: 1250, 4249: 1249, 4248: 1248,
        # 0 → 8 hataları (SADECE ÇOK ÖZEL DURUMLARDA)
        # 1250: 1258, 1260: 1268, 1270: 1278, 1280: 1288,  # BU SATIRI KALDIRDIM
        # Eksik rakam hataları
        126: 1260, 125: 1259, 127: 1270, 128: 1280,
        # Diğer yaygın hatalar
        239: 269, 213: 273, 274: 274, 275: 275, 276: 276, 277: 277, 278: 278, 279: 279
    }
    
    # Önce yaygın hataları kontrol et
    if detected_number in corrections:
        corrected = corrections[detected_number]
        # Eğer düzeltilmiş sayı kullanılmamışsa, onu kullan
        if corrected not in used_numbers:
            print(f"    🔧 OCR error corrected: {detected_number} → {corrected}")
            return corrected
        else:
            # Düzeltilmiş sayı kullanılmışsa, beklenen sayıyı kullan
            print(f"    🔧 OCR error corrected but number already used: {detected_number} → {expected_number}")
            return expected_number
    
    # Mantıksal kontrol - beklenen sayıyı kullan
    if expected_number not in used_numbers:
        print(f"    🔧 Logical correction: {detected_number} → {expected_number}")
        return expected_number
    else:
        # Beklenen sayı kullanılmışsa, bir sonraki sayıyı dene
        next_number = expected_number + 1
        while next_number in used_numbers:
            next_number += 1
        print(f"    🔧 Unique correction: {detected_number} → {next_number}")
        return next_number

def detect_line_numbers_region(image):
    """
    Sayfanın sol veya sağ %15'lik kısmında satır numaralarını tespit et
    """
    height, width = image.shape[:2]
    
    # Sol ve sağ %15'lik bölgeleri hesapla
    left_region = int(width * 0.15)
    right_region = int(width * 0.85)
    
    # Sol bölgeyi test et
    left_section = image[:, :left_region]
    right_section = image[:, right_region:]
    
    # EasyOCR ile sayıları tespit et
    reader = easyocr.Reader(['en'])
    
    # Sol bölgedeki sayıları bul
    left_results = reader.readtext(left_section, allowlist='0123456789')
    right_results = reader.readtext(right_section, allowlist='0123456789')
    
    # Hangi bölgede daha fazla sayı var tespit et
    if len(left_results) > len(right_results):
        return "left", left_results, left_section
    else:
        return "right", right_results, right_section

def apply_special_padding_system(line_regions, height):
    """
    Özel padding sistemi uygula (splitting-1.txt'deki metod)
    """
    min_line_spacing = 20  # Minimum 20 piksel boşluk
    
    for i, region in enumerate(line_regions):
        line_number = region['line_number']
        top_y = region['top_y']
        bottom_y = region['bottom_y']
        
        # Özel padding sistemi
        if i == 0:  # En üst satır
            # Üst padding: 20 piksel yukarı (daha az) - SABİT
            top_point = max(0, top_y - 20)
            # Alt padding: 150 piksel aşağı (genişletildi)
            bottom_point = min(height, bottom_y + 150)
            padding_type = "En Üst Satır"
        elif i == len(line_regions) - 1:  # En alt satır
            # Üst padding: 150 piksel yukarı (genişletildi)
            top_point = max(0, top_y - 150)
            # Alt padding: 20 piksel aşağı (daha az) - SABİT
            bottom_point = min(height, bottom_y + 20)
            padding_type = "En Alt Satır"
        else:  # Orta satırlar
            # Üst padding: 150 piksel yukarı (çok daha fazla)
            top_point = max(0, top_y - 150)
            # Alt padding: 150 piksel aşağı (çok daha fazla)
            bottom_point = min(height, bottom_y + 150)
            padding_type = "Orta Satır"
        
        # Güncelle
        region['top_y'] = top_point
        region['bottom_y'] = bottom_point
        region['padding_type'] = padding_type
        
        # Çakışma kontrolü ve düzeltme
        if i > 0:
            prev_region = line_regions[i-1]
            if top_point - prev_region['bottom_y'] < min_line_spacing:
                # Orta noktayı bul
                mid_point = (prev_region['bottom_y'] + top_point) // 2
                # Önceki satırın alt sınırını yukarı çek
                prev_region['bottom_y'] = mid_point - (min_line_spacing // 2)
                # Bu satırın üst sınırını aşağı çek
                region['top_y'] = mid_point + (min_line_spacing // 2)
                print(f"    Distance between line {prev_region['line_number']} and {line_number} corrected")
    
    return line_regions

def split_image_into_lines(image_path, output_dir):
    """
    Cuneiform fotoğrafını satırlara böl (splitting-1.txt metodları)
    """
    print(f"🔍 Starting line splitting process: {image_path}")
    
    # Görseli yükle
    image = cv2.imread(image_path)
    if image is None:
        return None, "Image could not be loaded"
    
    height, width = image.shape[:2]
    print(f"📷 Image size: {width}x{height}")
    
    # Satır numaralarını tespit et
    region_type, results, region_section = detect_line_numbers_region(image)
    
    if not results:
        return None, "Line number not found"
    
    print(f"✅ {len(results)} line numbers detected ({region_type} edge)")
    
    # Satır numaralarını sırala (y koordinatına göre)
    results.sort(key=lambda x: x[0][0][1])
    
    # Satır bölgelerini oluştur
    line_regions = []
    corrected_numbers = []
    used_numbers = set()  # Kullanılan sayıları takip et
    
    for i, (bbox, text, conf) in enumerate(results):
        try:
            original_number = int(text)
            
            # Mantıksal düzeltme uygula
            if i == 0:
                # İlk satır - olduğu gibi kabul et
                corrected_number = original_number
            else:
                # Önceki satır numarasına göre düzelt
                prev_number = corrected_numbers[i-1] if corrected_numbers else original_number
                corrected_number = fix_sequential_line_number(original_number, prev_number, i, used_numbers)
            
            corrected_numbers.append(corrected_number)
            used_numbers.add(corrected_number)  # Kullanılan sayıyı ekle
            
            print(f"  Line {original_number} → {corrected_number}: Y={bbox[0][1]:.0f}, Confidence={conf:.2f}")
            
            # Bbox koordinatlarını al
            top_left = bbox[0]
            bottom_right = bbox[2]
            
            # Y koordinatlarını al
            top_y = int(top_left[1])
            bottom_y = int(bottom_right[1])
            
            # Koordinatları tam görsele göre ayarla
            if region_type == "right":
                top_left[0] += int(width * 0.85)
                bottom_right[0] += int(width * 0.85)
            
            line_regions.append({
                'line_number': corrected_number,
                'original_number': original_number,
                'top_y': top_y,
                'bottom_y': bottom_y,
                'bbox': bbox,
                'confidence': conf
            })
            
        except ValueError:
            print(f"⚠️ Invalid line number: {text}")
            continue
    
    # Özel padding sistemi uygula
    line_regions = apply_special_padding_system(line_regions, height)
    
    # Görselleştirme oluştur
    vis_image = image.copy()
    
    # Her satır için görselleştirme
    for i, region in enumerate(line_regions):
        line_num = region['line_number']
        top_y = region['top_y']
        bottom_y = region['bottom_y']
        
        # Satır bölgesini renkli çerçeve ile işaretle
        color = (0, 255, 0) if i % 2 == 0 else (255, 0, 255)
        cv2.rectangle(vis_image, (0, top_y), (width, bottom_y), color, 2)
        
        # Satır numarasını yaz
        cv2.putText(vis_image, f"Line {line_num}", 
                   (10, top_y + 20), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        # Satır yüksekliğini yaz
        line_height = bottom_y - top_y
        cv2.putText(vis_image, f"H:{line_height}px", 
                   (10, top_y + 50), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (128, 128, 128), 1)
    
    # Özet görselleştirme oluştur
    summary_image = image.copy()
    for region in line_regions:
        # Üst sınır çizgisi (kırmızı)
        cv2.line(summary_image, (0, region['top_y']), (width, region['top_y']), (0, 0, 255), 2)
        # Alt sınır çizgisi (mavi)
        cv2.line(summary_image, (0, region['bottom_y']), (width, region['bottom_y']), (255, 0, 0), 2)
        # Satır numarası
        cv2.putText(summary_image, f"{region['line_number']}", 
                   (10, region['top_y'] + 20), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    
    # Dosyaları kaydet
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Ana görselleştirme
    vis_path = os.path.join(output_dir, f"line_visualization_{timestamp}.jpg")
    cv2.imwrite(vis_path, vis_image)
    
    # Özet görselleştirme
    summary_path = os.path.join(output_dir, f"summary_visualization_{timestamp}.jpg")
    cv2.imwrite(summary_path, summary_image)
    
    # Her satırı ayrı dosya olarak kaydet
    line_files = []
    for region in line_regions:
        line_image = image[region['top_y']:region['bottom_y'], :]
        line_filename = f"line_{region['line_number']}_{timestamp}.jpg"
        line_path = os.path.join(output_dir, line_filename)
        cv2.imwrite(line_path, line_image)
        
        line_height = region['bottom_y'] - region['top_y']
        line_files.append({
            'filename': line_filename,
            'line_number': region['line_number'],
            'height': line_height,
            'confidence': region['confidence']
        })
    
    # Sonuçları döndür
    result = {
        'success': True,
        'total_lines': len(line_regions),
        'line_regions': line_regions,
        'line_files': line_files,
        'visualization_path': vis_path,
        'summary_path': summary_path,
        'timestamp': timestamp
    }
    
    print(f"✅ Line splitting completed: {len(line_regions)} lines")
    return result, None

@app.route('/')
def index():
    """Ana sayfa"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Dosya yükleme ve satır bölme"""
    if 'file' not in request.files:
        flash('No file selected')
        return redirect(request.url)
    
    file = request.files['file']
    if file.filename == '':
        flash('No file selected')
        return redirect(request.url)
    
    if file and allowed_file(file.filename):
        # Güvenli dosya adı oluştur
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{filename}"
        
        # Dosyayı kaydet
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # Çıktı klasörü oluştur
        output_dir = os.path.join(app.config['OUTPUT_FOLDER'], timestamp)
        os.makedirs(output_dir, exist_ok=True)
        
        # Satır bölme işlemini başlat
        result, error = split_image_into_lines(file_path, output_dir)
        
        if error:
            flash(f'Error: {error}')
            return redirect(url_for('index'))
        
        # Sonuçları session'a kaydet (JSON serializable hale getir)
        def convert_numpy_types(obj):
            """NumPy tiplerini Python tiplerine dönüştür"""
            if isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, dict):
                return {key: convert_numpy_types(value) for key, value in obj.items()}
            elif isinstance(obj, list):
                return [convert_numpy_types(item) for item in obj]
            return obj
        
        # Result'ı JSON serializable hale getir
        result_serializable = convert_numpy_types(result)
        
        session_data = {
            'filename': filename,
            'timestamp': timestamp,
            'result': result_serializable
        }
        
        # JSON dosyası olarak kaydet
        session_file = os.path.join(output_dir, 'session.json')
        with open(session_file, 'w') as f:
            json.dump(session_data, f, indent=2)
        
        # Detaylı analiz JSON dosyası oluştur
        create_detailed_analysis_json(result_serializable, timestamp, output_dir)
        
        return redirect(url_for('results', timestamp=timestamp))
    
    flash('Invalid file format')
    return redirect(url_for('index'))

@app.route('/results/<timestamp>')
def results(timestamp):
    """Sonuçları göster"""
    session_file = os.path.join(app.config['OUTPUT_FOLDER'], timestamp, 'session.json')
    
    if not os.path.exists(session_file):
        flash('Result not found')
        return redirect(url_for('index'))
    
    with open(session_file, 'r') as f:
        session_data = json.load(f)
    
    return render_template('results.html', data=session_data)

@app.route('/download/<timestamp>/<filename>')
def download_file(timestamp, filename):
    """Dosya indir"""
    file_path = os.path.join(app.config['OUTPUT_FOLDER'], timestamp, filename)
    
    if not os.path.exists(file_path):
        flash('File not found')
        return redirect(url_for('index'))
    
    return send_file(file_path, as_attachment=True)

@app.route('/download_json/<timestamp>')
def download_json(timestamp):
    """Tüm analiz verilerini JSON olarak indir"""
    output_dir = os.path.join(app.config['OUTPUT_FOLDER'], timestamp)
    
    if not os.path.exists(output_dir):
        flash('Result not found')
        return redirect(url_for('index'))
    
    # JSON dosyasını oku
    json_file = os.path.join(output_dir, f'analysis_{timestamp}.json')
    
    if not os.path.exists(json_file):
        flash('JSON analysis file not found')
        return redirect(url_for('index'))
    
    return send_file(
        json_file,
        mimetype='application/json',
        as_attachment=True,
        download_name=f'cuneiform_analysis_{timestamp}.json'
    )

@app.route('/download_all/<timestamp>')
def download_all(timestamp):
    """Tüm satırları ZIP olarak indir"""
    output_dir = os.path.join(app.config['OUTPUT_FOLDER'], timestamp)
    
    if not os.path.exists(output_dir):
        flash('Result not found')
        return redirect(url_for('index'))
    
    # ZIP dosyası oluştur
    memory_file = io.BytesIO()
    
    with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(output_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, output_dir)
                zf.write(file_path, arcname)
    
    memory_file.seek(0)
    
    return send_file(
        io.BytesIO(memory_file.read()),
        mimetype='application/zip',
        as_attachment=True,
        download_name=f'cuneiform_lines_{timestamp}.zip'
    )

@app.route('/line_detail/<int:line_number>')
def line_detail(line_number):
    """Satır detay sayfası - 3 kısmı gösterir"""
    # Session dosyasını bul
    session_files = glob.glob('web_outputs/*/session.json')
    if not session_files:
        return "❌ Session not found!", 404
    
    # En son session'ı al
    latest_session = max(session_files, key=os.path.getctime)
    
    with open(latest_session, 'r') as f:
        session_data = json.load(f)
    
    result = session_data.get('result', {})
    lines = result.get('line_files', [])
    
    # İlgili satırı bul
    target_line = None
    for line in lines:
        if line.get('line_number') == line_number:
            target_line = line
            break
    
    if not target_line:
        return f"❌ Line {line_number} not found!", 404
    
    # Satırın 3 kısmını analiz et
    line_analysis = analyze_line_three_parts(target_line, line_number, session_data['timestamp'])
    
    return render_template('line_detail.html', 
                         line_number=line_number,
                         line_data=target_line,
                         analysis=line_analysis)

def analyze_line_three_parts(line_data, line_number, timestamp):
    """Satırın 3 kısmını analiz et"""
    try:
        # Satır görselini yükle
        line_image_path = os.path.join('web_outputs', timestamp, line_data['filename'])
        if not os.path.exists(line_image_path):
            return None
        
        line_image = cv2.imread(line_image_path)
        if line_image is None:
            return None
        
        # OCR okuyucu oluştur
        reader = easyocr.Reader(['en'])
        
        # Tüm metni oku
        results = reader.readtext(line_image)
        
        # Satır numarasını bul
        line_number_bbox = None
        other_texts = []
        
        for (bbox, text, confidence) in results:
            x1, y1 = int(bbox[0][0]), int(bbox[0][1])
            x2, y2 = int(bbox[2][0]), int(bbox[2][1])
            
            clean_text = text.strip()
            
            # Sayı kontrolü (satır numarası olabilir)
            if clean_text.isdigit():
                num = int(clean_text)
                if 1000 <= num <= 2000:  # Satır numarası aralığı
                    line_number_bbox = (x1, y1, x2, y2)
                    break
            else:
                other_texts.append((clean_text, x1, y1, x2, y2, confidence))
        
        # Cuneiform işaretini bul (en büyük contour)
        gray = cv2.cvtColor(line_image, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return None
        
        # En büyük contour'u bul (cuneiform işareti)
        largest_contour = max(contours, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(largest_contour)
        
        # Kenarlardan 2 piksel fazla al ki hiçbir parça kaçmasın
        x = max(0, x - 2)
        y = max(0, y - 2)
        w = min(line_image.shape[1] - x, w + 4)  # +4 çünkü hem sol hem sağdan 2'şer piksel
        h = min(line_image.shape[0] - y, h + 4)  # +4 çünkü hem üst hem alttan 2'şer piksel
        
        # 3. kısmı belirle (cuneiform işaretinin sağında, satır numarası hariç)
        third_part_x = x + w + 10
        third_part_width = line_image.shape[1] - third_part_x
        
        # Eğer satır numarası sağdaysa, onu çıkar
        if line_number_bbox and line_number_bbox[0] > x + w:
            third_part_width = line_number_bbox[0] - third_part_x - 10
        
        # 3. kısmı kırp
        third_part = line_image[y:y+h, third_part_x:third_part_x+third_part_width]
        
        if third_part.size == 0:
            return None
        
        # 3. kısım için OCR
        third_part_results = reader.readtext(third_part)
        
        # Metinleri birleştir
        third_part_texts = []
        for (bbox, text, confidence) in third_part_results:
            clean_text = text.strip()
            if clean_text:
                third_part_texts.append(clean_text)
        
        final_text = " ".join(third_part_texts)
        
        # Cuneiform işaretini ayrı olarak kaydet (beyaz arka plan ile)
        cuneiform_sign = line_image[y:y+h, x:x+w]
        
        # Beyaz arka plan oluştur
        white_background = np.ones((h, w, 3), dtype=np.uint8) * 255
        
        # Cuneiform işaretini beyaz arka plan üzerine kopyala
        # Sadece siyah pikselleri kopyala (cuneiform işareti)
        gray = cv2.cvtColor(cuneiform_sign, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        # Siyah pikselleri beyaz arka plan üzerine kopyala ve kontrast artır
        for i in range(h):
            for j in range(w):
                if binary[i, j] > 0:  # Siyah piksel (cuneiform işareti)
                    # Orijinal pikseli al
                    original_pixel = cuneiform_sign[i, j]
                    
                    # Kontrast artırma - siyahı daha siyah yap
                    enhanced_pixel = np.zeros(3, dtype=np.uint8)
                    for k in range(3):  # BGR kanalları
                        # Siyah pikselleri daha koyu yap (0-80 arası değerleri 0'a çek)
                        if original_pixel[k] < 80:
                            enhanced_pixel[k] = 0  # Tam siyah
                        else:
                            # Diğer değerleri biraz koyulaştır
                            enhanced_pixel[k] = max(0, original_pixel[k] - 40)
                    
                    white_background[i, j] = enhanced_pixel
        
        cuneiform_filename = f"cuneiform_{line_number}_{timestamp}.jpg"
        cuneiform_path = os.path.join('web_outputs', timestamp, cuneiform_filename)
        cv2.imwrite(cuneiform_path, white_background)
        
        # Vektörel cuneiform işareti oluştur
        vector_info = create_vector_cuneiform(cuneiform_sign, line_number, timestamp)
        
        # Analiz sonucunu döndür
        return {
            'line_number': {
                'number': line_number,
                'position': 'left' if line_number_bbox and line_number_bbox[0] < line_image.shape[1]//2 else 'right',
                'bbox': line_number_bbox
            },
            'cuneiform_sign': {
                'width': w,
                'height': h,
                'area': w * h,
                'aspect_ratio': w / h if h > 0 else 0,
                'position_x': x,
                'position_y': y,
                'image_path': cuneiform_filename,
                'vector_info': vector_info
            },
            'reference_info': {
                'text': final_text,
                'position_x': third_part_x,
                'position_y': y,
                'width': third_part_width,
                'height': h
            }
        }
        
    except Exception as e:
        print(f"❌ Line analysis error: {e}")
        return None

def create_vector_cuneiform(cuneiform_image, line_number, timestamp):
    """Cuneiform işaretini vektörel SVG formatında oluştur"""
    try:
        # Beyaz arka plan oluştur
        h, w = cuneiform_image.shape[:2]
        white_background = np.ones((h, w, 3), dtype=np.uint8) * 255
        
        # Cuneiform işaretini beyaz arka plan üzerine kopyala
        gray = cv2.cvtColor(cuneiform_image, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        # Siyah pikselleri beyaz arka plan üzerine kopyala ve kontrast artır
        for i in range(h):
            for j in range(w):
                if binary[i, j] > 0:  # Siyah piksel (cuneiform işareti)
                    # Orijinal pikseli al
                    original_pixel = cuneiform_image[i, j]
                    
                    # Kontrast artırma - siyahı daha siyah yap
                    enhanced_pixel = np.zeros(3, dtype=np.uint8)
                    for k in range(3):  # BGR kanalları
                        # Siyah pikselleri daha koyu yap (0-80 arası değerleri 0'a çek)
                        if original_pixel[k] < 80:
                            enhanced_pixel[k] = 0  # Tam siyah
                        else:
                            # Diğer değerleri biraz koyulaştır
                            enhanced_pixel[k] = max(0, original_pixel[k] - 40)
                    
                    white_background[i, j] = enhanced_pixel
        
        # Gri tonlama (beyaz arka plan ile)
        gray = cv2.cvtColor(white_background, cv2.COLOR_BGR2GRAY)
        
        # Binary threshold
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        # Contour'ları bul
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return None
        
        # En büyük contour'u al (ana cuneiform işareti)
        main_contour = max(contours, key=cv2.contourArea)
        
        # Contour'u basitleştir (daha az nokta, daha temiz SVG)
        epsilon = 0.01 * cv2.arcLength(main_contour, True)
        simplified_contour = cv2.approxPolyDP(main_contour, epsilon, True)
        
        # SVG dosyası oluştur
        svg_filename = f"cuneiform_vector_{line_number}_{timestamp}.svg"
        svg_path = os.path.join('web_outputs', timestamp, svg_filename)
        
        # SVG içeriği
        h, w = cuneiform_image.shape[:2]
        svg_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" style="background-color: white;">
    <rect width="100%" height="100%" fill="white" stroke="none"/>
    <defs>
        <style>
            .cuneiform-path {{
                fill: #000000 !important;
                stroke: #000000 !important;
                stroke-width: 1;
                stroke-linejoin: round;
                stroke-linecap: round;
            }}
        </style>
    </defs>
    <path class="cuneiform-path" d="'''
        
        # Contour noktalarını SVG path'e çevir
        if len(simplified_contour) > 0:
            # İlk nokta
            first_point = simplified_contour[0][0]
            svg_content += f"M {first_point[0]} {first_point[1]} "
            
            # Diğer noktalar
            for point in simplified_contour[1:]:
                svg_content += f"L {point[0][0]} {point[0][1]} "
            
            # Kapat
            svg_content += "Z"
        
        svg_content += f'''"/>
</svg>'''
        
        # SVG dosyasını kaydet
        with open(svg_path, 'w', encoding='utf-8') as f:
            f.write(svg_content)
        
        # Yüksek çözünürlüklü PNG de oluştur (SVG'den dönüştürme için)
        png_filename = f"cuneiform_hd_{line_number}_{timestamp}.png"
        png_path = os.path.join('web_outputs', timestamp, png_filename)
        
        # 3x büyütme ile yüksek çözünürlük
        scale_factor = 3
        new_h, new_w = h * scale_factor, w * scale_factor
        
        # Lanczos interpolation ile en yüksek kaliteli büyütme (beyaz arka plan ile)
        enhanced_image = cv2.resize(white_background, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
        
        # Gürültü temizleme
        denoised = cv2.bilateralFilter(enhanced_image, 15, 80, 80)
        
        # Keskinlik artırma
        gaussian = cv2.GaussianBlur(denoised, (0, 0), 2.0)
        sharpened = cv2.addWeighted(denoised, 1.5, gaussian, -0.5, 0)
        
        # Kontrast iyileştirme
        lab = cv2.cvtColor(sharpened, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
        l = clahe.apply(l)
        
        # LAB'ı tekrar BGR'ye çevir
        enhanced = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        
        # Ek kontrast artırma - siyah pikselleri daha koyu yap
        h_enhanced, w_enhanced = enhanced.shape[:2]
        for i in range(h_enhanced):
            for j in range(w_enhanced):
                pixel = enhanced[i, j]
                # Eğer piksel koyu ise (siyah cuneiform işareti), daha koyu yap
                if np.mean(pixel) < 100:  # Koyu piksel
                    enhanced[i, j] = [0, 0, 0]  # Tam siyah
                elif np.mean(pixel) < 150:  # Orta koyu piksel
                    enhanced[i, j] = [max(0, pixel[0] - 50), max(0, pixel[1] - 50), max(0, pixel[2] - 50)]
        
        # PNG olarak kaydet
        cv2.imwrite(png_path, enhanced)
        
        return {
            'svg_path': svg_filename,
            'png_hd_path': png_filename,
            'original_size': f"{w}x{h}",
            'enhanced_size': f"{new_w}x{new_h}",
            'scale_factor': scale_factor,
            'contour_points': len(simplified_contour)
        }
        
    except Exception as e:
        print(f"❌ Vector cuneiform creation error: {e}")
        return None

@app.route('/api/process', methods=['POST'])
def api_process():
    """API endpoint - JSON response"""
    if 'file' not in request.files:
        return jsonify({'error': 'Dosya seçilmedi'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Dosya seçilmedi'}), 400
    
    if file and allowed_file(file.filename):
        # Geçici dosya oluştur
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{filename}"
        
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # Çıktı klasörü oluştur
        output_dir = os.path.join(app.config['OUTPUT_FOLDER'], timestamp)
        os.makedirs(output_dir, exist_ok=True)
        
        # Satır bölme işlemini başlat
        result, error = split_image_into_lines(file_path, output_dir)
        
        if error:
            return jsonify({'error': error}), 400
        
        # Result'ı JSON serializable hale getir
        def convert_numpy_types(obj):
            """NumPy tiplerini Python tiplerine dönüştür"""
            if isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, dict):
                return {key: convert_numpy_types(value) for key, value in obj.items()}
            elif isinstance(obj, list):
                return [convert_numpy_types(item) for item in obj]
            return obj
        
        result_serializable = convert_numpy_types(result)
        return jsonify(result_serializable)
    
    return jsonify({'error': 'Geçersiz dosya formatı'}), 400

if __name__ == '__main__':
    print("🚀 Cuneiform Line Splitting Web Application Starting...")
    print("📁 Upload folder:", app.config['UPLOAD_FOLDER'])
    print("📁 Output folder:", app.config['OUTPUT_FOLDER'])
    print("🌐 Website: http://localhost:3001")
    
    app.run(debug=True, host='0.0.0.0', port=3001)

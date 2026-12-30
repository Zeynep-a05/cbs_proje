"""Tüm betiklerin ortak ayarları: klasörler, çalışma alanı ve ızgara tanımı."""
import os

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HAM = os.path.join(KOK, 'veri', 'ham')
CIKTI = os.path.join(KOK, 'cikti')
os.makedirs(CIKTI, exist_ok=True)
os.chdir(CIKTI)  # ara ve son çıktılar cikti/ klasörüne yazılır


def ham(dosya):
    """veri/ham/ altındaki bir dosyanın yolu."""
    return os.path.join(HAM, dosya)


# Çalışma alanı (WGS84): Karabük merkez, KBÜ kampüsü, Kardemir ve OSB
S, W0, N, E = 41.12, 32.52, 41.28, 32.75
# Izgara: 2 açı saniyesi (yaklaşık 47 m x 62 m hücre)
H, W = 288, 414

# Referans noktaları (OSM'den)
MERKEZ = (41.19679, 32.62196)   # Karabük Kent Meydanı
MUH_FAK = (41.20603, 32.65961)  # KBÜ Mühendislik Fakültesi

# Nihai adaylar: (analiz, 04_teknokent_analizi.py ilk çalıştırmadaki bölge numarası)
NIHAI = {'B1': ('1', 28), 'B2': ('1', 25), 'T1': ('2', 104), 'T4': ('2', 155), 'T3': ('2', 189)}
ELENEN_ORNEK = {'B3': ('1', 23), 'T2': ('2', 168)}

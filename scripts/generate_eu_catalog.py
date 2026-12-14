#!/usr/bin/env python3
"""Deterministic generator for EU LEZ country and corridor packages."""

from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGES_DIR = ROOT / "packages"
UPDATED_AT = "2026-12-14"
VERSION = "2026.12.2"

COUNTRY_META = {
    "ES": ("Spain (ZBE)", "Spanish Zonas de Bajas Emisiones across 31 cities & towns", ["DGT_0", "DGT_ECO", "DGT_C"], {"DGT_B": "Allowed outside central core or with garage"}, "200", "Mon-Fri 07:00-20:00 (24/7 in Centro)"),
    "FR": ("France (Crit'Air)", "French Zones à Faibles Émissions (ZFE-m) across 30 cities", ["CRIT_0", "CRIT_1", "CRIT_2"], {"CRIT_3": "Restricted in Paris/Lyon; check local episode"}, "68-135", "Mon-Fri 08:00-20:00 (24/7 in Paris/Lyon)"),
    "IT": ("Italy (ZTL / Area B)", "Italian ZTL, Area B/C & Fascia Verde across 25 cities", ["IT_EURO_6_PETROL", "IT_EURO_6_DIESEL", "IT_EV"], {"IT_EURO_5_PETROL": "Allowed in outer LEZ; ZTL requires hotel/garage plate registration"}, "83-332", "Mon-Fri 07:30-19:30 (ZTL 24/7)"),
    "DE": ("Germany (Umweltzone)", "German Umweltzonen across 33 cities & Ruhrgebiet", ["DE_GRUEN_4"], {}, "100", "24/7"),
    "BE": ("Belgium (LEZ)", "Belgian Low-Emission Zones (Brussels, Antwerp, Ghent)", ["BE_EURO_6_DIESEL", "BE_EURO_5_PETROL", "BE_EV"], {"BE_EURO_5_DIESEL": "Day pass required (max 8-12/year)"}, "150-350", "24/7 (foreign plate pre-registration mandatory)"),
    "NL": ("Netherlands (Milieuzone)", "Dutch Milieuzones across 12 cities", ["NL_EURO_5_DIESEL", "NL_PETROL_ALL", "NL_EV"], {}, "110-280", "24/7"),
    "PT": ("Portugal (ZER)", "Portuguese Zona de Emissões Reduzidas (Lisbon)", ["PT_EURO_4_PLUS", "PT_EV"], {}, "60-300", "Mon-Fri 07:00-21:00"),
    "AT": ("Austria (Umweltzone)", "Austrian Low-Emission & IG-L zones (Vienna, Graz, Linz, Innsbruck)", ["AT_EURO_6", "AT_EV"], {}, "90-218", "24/7"),
    "DK": ("Denmark (Miljøzone)", "Danish Miljøzoner (Copenhagen, Aarhus, Odense, Aalborg)", ["DK_EURO_5_DIESEL", "DK_PETROL_ALL", "DK_EV"], {}, "200", "24/7"),
    "SE": ("Sweden (Miljözon)", "Swedish Miljözon Class 2/3 (Stockholm, Gothenburg, Malmö, Uppsala)", ["SE_EURO_6", "SE_EV"], {}, "100", "24/7"),
}

# (zone_id, city, zone_name, lat, lng, radius_deg)
CITIES = {
    "ES": [
        ("ES_MAD_ZBEDE_CENTRO", "Madrid", "Madrid Distrito Centro (ZBEDE)", 40.4168, -3.7038, 0.018),
        ("ES_MAD_PLAZA_ELIPTICA", "Madrid", "Madrid Plaza Elíptica (ZBEDE)", 40.3849, -3.7186, 0.012),
        ("ES_BCN_ZBE_RONDES", "Barcelona", "Barcelona ZBE Rondes", 41.3851, 2.1734, 0.045),
        ("ES_VLC_ZBE", "Valencia", "Valencia ZBE", 39.4699, -0.3763, 0.025),
        ("ES_SVQ_ZBE_CARTUJA", "Seville", "Seville ZBE Cartuja & Centro", 37.3891, -5.9845, 0.022),
        ("ES_BIO_ZBE", "Bilbao", "Bilbao ZBE Centro", 43.2630, -2.9350, 0.018),
        ("ES_EAS_ZBE", "San Sebastián", "San Sebastián ZBE Centro", 43.3183, -1.9812, 0.015),
        ("ES_ZAZ_ZBE", "Zaragoza", "Zaragoza ZBE Casco Histórico", 41.6488, -0.8891, 0.016),
        ("ES_AGP_ZBE", "Málaga", "Málaga ZBE Centro", 36.7213, -4.4214, 0.018),
        ("ES_GRX_ZBE", "Granada", "Granada ZBE", 37.1773, -3.5986, 0.018),
        ("ES_PMI_ZBE", "Palma", "Palma de Mallorca ZBE", 39.5696, 2.6502, 0.016),
        ("ES_PNA_ZBE", "Pamplona", "Pamplona ZBE Casco Antiguo", 42.8125, -1.6458, 0.014),
        ("ES_VLL_ZBE", "Valladolid", "Valladolid ZBE", 41.6523, -4.7245, 0.016),
        ("ES_ODB_ZBE", "Córdoba", "Córdoba ZBE Centro", 37.8882, -4.7794, 0.015),
        ("ES_SLM_ZBE", "Salamanca", "Salamanca ZBE", 40.9701, -5.6635, 0.013),
        ("ES_SDR_ZBE", "Santander", "Santander ZBE", 43.4623, -3.8099, 0.014),
        ("ES_LCG_ZBE", "A Coruña", "A Coruña ZBE", 43.3623, -8.4115, 0.014),
        ("ES_ALC_ZBE", "Alicante", "Alicante ZBE", 38.3452, -0.4810, 0.016),
        ("ES_MJV_ZBE", "Murcia", "Murcia ZBE", 37.9922, -1.1307, 0.016),
        ("ES_HOS_ZBE", "L'Hospitalet", "L'Hospitalet de Llobregat ZBE", 41.3597, 2.0997, 0.015),
        ("ES_BDN_ZBE", "Badalona", "Badalona ZBE", 41.4500, 2.2474, 0.015),
        ("ES_SAB_ZBE", "Sabadell", "Sabadell ZBE", 41.5433, 2.1094, 0.015),
        ("ES_TRS_ZBE", "Terrassa", "Terrassa ZBE", 41.5632, 2.0089, 0.015),
        ("ES_GET_ZBE", "Getafe", "Getafe ZBE", 40.3083, -3.7327, 0.014),
        ("ES_RIV_ZBE", "Rivas-Vaciamadrid", "Rivas-Vaciamadrid ZBE", 40.3396, -3.5180, 0.014),
        ("ES_TOR_ZBE", "Torrejón de Ardoz", "Torrejón de Ardoz ZBE", 40.4554, -3.4697, 0.014),
        ("ES_ALC_MAD_ZBE", "Alcobendas", "Alcobendas ZBE", 40.5475, -3.6421, 0.014),
        ("ES_AVI_ZBE", "Ávila", "Ávila ZBE Muralla", 40.6567, -4.6812, 0.012),
        ("ES_SEG_ZBE", "Segovia", "Segovia ZBE", 40.9429, -4.1088, 0.012),
        ("ES_PON_ZBE", "Pontevedra", "Pontevedra ZBE", 42.4310, -8.6444, 0.012),
        ("ES_BEN_ZBE", "Benidorm", "Benidorm ZBE", 38.5411, -0.1225, 0.014),
        ("ES_EST_ZBE", "Estepona", "Estepona ZBE", 36.4267, -5.1460, 0.012),
    ],
    "FR": [
        ("FR_PAR_ZFE", "Paris", "Paris ZFE-m (A86 Perimeter)", 48.8566, 2.3522, 0.065),
        ("FR_LYO_ZFE", "Lyon", "Lyon Métropole ZFE-m", 45.7640, 4.8357, 0.042),
        ("FR_MRS_ZFE", "Marseille", "Marseille ZFE-m", 43.2965, 5.3698, 0.032),
        ("FR_TLS_ZFE", "Toulouse", "Toulouse Métropole ZFE-m", 43.6047, 1.4442, 0.035),
        ("FR_NCE_ZFE", "Nice", "Nice Côte d'Azur ZFE-m", 43.7102, 7.2620, 0.025),
        ("FR_MPL_ZFE", "Montpellier", "Montpellier ZFE-m", 43.6108, 3.8767, 0.024),
        ("FR_SXB_ZFE", "Strasbourg", "Strasbourg Eurométropole ZFE-m", 48.5734, 7.7521, 0.028),
        ("FR_URO_ZFE", "Rouen", "Rouen Normandie ZFE-m", 49.4432, 1.0993, 0.022),
        ("FR_RHE_ZFE", "Reims", "Reims ZFE-m", 49.2583, 4.0317, 0.020),
        ("FR_EBU_ZFE", "Saint-Étienne", "Saint-Étienne ZFE-m", 45.4397, 4.3872, 0.020),
        ("FR_GNB_ZFE", "Grenoble", "Grenoble-Alpes ZFE-m", 45.1885, 5.7245, 0.025),
        ("FR_BOD_ZFE", "Bordeaux", "Bordeaux Métropole ZFE-m", 44.8378, -0.5792, 0.030),
        ("FR_LIL_ZFE", "Lille", "Lille Métropole ZFE-m", 50.6292, 3.0573, 0.028),
        ("FR_NTE_ZFE", "Nantes", "Nantes Métropole ZFE-m", 47.2184, -1.5536, 0.025),
        ("FR_RNS_ZFE", "Rennes", "Rennes Métropole ZFE-m", 48.1173, -1.6778, 0.022),
        ("FR_CFE_ZFE", "Clermont-Ferrand", "Clermont-Ferrand ZFE-m", 45.7772, 3.0870, 0.020),
        ("FR_DIJ_ZFE", "Dijon", "Dijon Métropole ZFE-m", 47.3220, 5.0415, 0.018),
        ("FR_TUF_ZFE", "Tours", "Tours Métropole ZFE-m", 47.3941, 0.6848, 0.018),
        ("FR_ANE_ZFE", "Angers", "Angers Loire ZFE-m", 47.4784, -0.5632, 0.018),
        ("FR_ENC_ZFE", "Nancy", "Grand Nancy ZFE-m", 48.6921, 6.1844, 0.018),
        ("FR_MZM_ZFE", "Metz", "Metz Métropole ZFE-m", 49.1193, 6.1757, 0.018),
        ("FR_NCY_ZFE", "Annecy", "Grand Annecy ZFE-m", 45.8992, 6.1294, 0.018),
        ("FR_CMF_ZFE", "Chambéry", "Grand Chambéry ZFE-m", 45.5646, 5.9178, 0.016),
        ("FR_BIQ_ZFE", "Bayonne", "Pays Basque (Bayonne) ZFE-m", 43.4929, -1.4748, 0.018),
        ("FR_AVN_ZFE", "Avignon", "Grand Avignon ZFE-m", 43.9493, 4.8055, 0.016),
        ("FR_FNI_ZFE", "Nîmes", "Nîmes Métropole ZFE-m", 43.8367, 4.3601, 0.018),
        ("FR_PGF_ZFE", "Perpignan", "Perpignan Méditerranée ZFE-m", 42.6887, 2.8948, 0.016),
        ("FR_TLN_ZFE", "Toulon", "Toulon Provence ZFE-m", 43.1242, 5.9280, 0.018),
        ("FR_AIX_ZFE", "Aix-en-Provence", "Aix-en-Provence ZFE-m", 43.5297, 5.4474, 0.016),
        ("FR_CFR_ZFE", "Caen", "Caen la Mer ZFE-m", 49.1829, -0.3707, 0.018),
    ],
    "IT": [
        ("IT_MIL_AREA_B", "Milan", "Milan Area B & Area C", 45.4642, 9.1900, 0.048),
        ("IT_ROM_FASCIA_VERDE", "Rome", "Rome Fascia Verde & ZTL", 41.9028, 12.4964, 0.055),
        ("IT_FLR_ZTL", "Florence", "Florence ZTL & Scudo Verde", 43.7696, 11.2558, 0.022),
        ("IT_BLQ_ZTL", "Bologna", "Bologna ZTL & Sirio", 44.4949, 11.3426, 0.020),
        ("IT_TRN_ZTL", "Turin", "Turin ZTL Centrale", 45.0703, 7.6869, 0.024),
        ("IT_NAP_ZTL", "Naples", "Naples ZTL Centro Antico", 40.8518, 14.2681, 0.020),
        ("IT_PMO_ZTL", "Palermo", "Palermo ZTL Centrale", 38.1157, 13.3615, 0.018),
        ("IT_GOA_ZTL", "Genoa", "Genoa ZTL & LEZ", 44.4056, 8.9463, 0.020),
        ("IT_VRN_ZTL", "Verona", "Verona ZTL Centro", 45.4384, 10.9916, 0.016),
        ("IT_PAD_ZTL", "Padua", "Padua ZTL", 45.4064, 11.8768, 0.016),
        ("IT_VCE_MESTRE", "Venice", "Venice Mestre LEZ", 45.4904, 12.2422, 0.018),
        ("IT_PMF_ZTL", "Parma", "Parma ZTL", 44.8015, 10.3279, 0.015),
        ("IT_MOD_ZTL", "Modena", "Modena ZTL", 44.6471, 10.9252, 0.015),
        ("IT_REG_ZTL", "Reggio Emilia", "Reggio Emilia ZTL", 44.6989, 10.6297, 0.015),
        ("IT_BRS_ZTL", "Brescia", "Brescia ZTL", 45.5416, 10.2118, 0.016),
        ("IT_BGY_ZTL", "Bergamo", "Bergamo ZTL", 45.6983, 9.6773, 0.016),
        ("IT_MNZ_ZTL", "Monza", "Monza ZTL", 45.5845, 9.2744, 0.015),
        ("IT_PSA_ZTL", "Pisa", "Pisa ZTL", 43.7228, 10.4017, 0.014),
        ("IT_SIE_ZTL", "Siena", "Siena ZTL", 43.3188, 11.3308, 0.012),
        ("IT_LUC_ZTL", "Lucca", "Lucca ZTL Mura", 43.8429, 10.5027, 0.012),
        ("IT_PEG_ZTL", "Perugia", "Perugia ZTL", 43.1107, 12.3908, 0.014),
        ("IT_BRI_ZTL", "Bari", "Bari ZTL", 41.1171, 16.8719, 0.016),
        ("IT_CTA_ZTL", "Catania", "Catania ZTL", 37.5079, 15.0830, 0.016),
        ("IT_TRS_ZTL", "Trieste", "Trieste ZTL", 45.6495, 13.7768, 0.015),
        ("IT_BZO_ZTL", "Bolzano", "Bolzano ZTL & LEZ", 46.4983, 11.3548, 0.015),
    ],
    "DE": [
        ("DE_BER_UMWELTZONE", "Berlin", "Berlin Umweltzone (S-Bahn Ring)", 52.5200, 13.4050, 0.060),
        ("DE_MUC_UMWELTZONE", "Munich", "Munich Umweltzone (Mittlerer Ring)", 48.1351, 11.5820, 0.048),
        ("DE_STR_UMWELTZONE", "Stuttgart", "Stuttgart Umweltzone", 48.7758, 9.1829, 0.035),
        ("DE_FRA_UMWELTZONE", "Frankfurt", "Frankfurt am Main Umweltzone", 50.1109, 8.6821, 0.035),
        ("DE_CGN_UMWELTZONE", "Cologne", "Cologne (Köln) Umweltzone", 50.9375, 6.9603, 0.038),
        ("DE_DUS_UMWELTZONE", "Düsseldorf", "Düsseldorf Umweltzone", 51.2277, 6.7735, 0.030),
        ("DE_LEJ_UMWELTZONE", "Leipzig", "Leipzig Umweltzone", 51.3397, 12.3731, 0.032),
        ("DE_BRE_UMWELTZONE", "Bremen", "Bremen Umweltzone", 53.0793, 8.8017, 0.025),
        ("DE_AGB_UMWELTZONE", "Augsburg", "Augsburg Umweltzone", 48.3705, 10.8978, 0.022),
        ("DE_BNJ_UMWELTZONE", "Bonn", "Bonn Umweltzone", 50.7374, 7.0982, 0.022),
        ("DE_AAH_UMWELTZONE", "Aachen", "Aachen Umweltzone", 50.7753, 6.0839, 0.022),
        ("DE_DAR_UMWELTZONE", "Darmstadt", "Darmstadt Umweltzone", 49.8728, 8.6512, 0.020),
        ("DE_FBG_UMWELTZONE", "Freiburg", "Freiburg im Breisgau Umweltzone", 47.9990, 7.8421, 0.022),
        ("DE_HDB_UMWELTZONE", "Heidelberg", "Heidelberg Umweltzone", 49.3988, 8.6724, 0.020),
        ("DE_HBR_UMWELTZONE", "Heilbronn", "Heilbronn Umweltzone", 49.1427, 9.2109, 0.018),
        ("DE_FKB_UMWELTZONE", "Karlsruhe", "Karlsruhe Umweltzone", 49.0069, 8.4037, 0.022),
        ("DE_QKF_UMWELTZONE", "Krefeld", "Krefeld Umweltzone", 51.3388, 6.5853, 0.020),
        ("DE_QMZ_UMWELTZONE", "Mainz", "Mainz Umweltzone", 49.9929, 8.2473, 0.020),
        ("DE_MHG_UMWELTZONE", "Mannheim", "Mannheim Umweltzone", 49.4875, 8.4660, 0.022),
        ("DE_MGL_UMWELTZONE", "Mönchengladbach", "Mönchengladbach Umweltzone", 51.1805, 6.4428, 0.020),
        ("DE_MSR_UMWELTZONE", "Münster", "Münster Umweltzone", 51.9607, 7.6261, 0.020),
        ("DE_NSS_UMWELTZONE", "Neuss", "Neuss Umweltzone", 51.2042, 6.6880, 0.018),
        ("DE_OBH_UMWELTZONE", "Oberhausen", "Oberhausen Umweltzone", 51.4963, 6.8638, 0.020),
        ("DE_OFF_UMWELTZONE", "Offenbach", "Offenbach am Main Umweltzone", 50.0956, 8.7761, 0.018),
        ("DE_OSN_UMWELTZONE", "Osnabrück", "Osnabrück Umweltzone", 52.2799, 8.0472, 0.018),
        ("DE_PFH_UMWELTZONE", "Pforzheim", "Pforzheim Umweltzone", 48.8922, 8.6946, 0.018),
        ("DE_RBG_UMWELTZONE", "Regensburg", "Regensburg Umweltzone", 49.0134, 12.1016, 0.018),
        ("DE_RTG_UMWELTZONE", "Reutlingen", "Reutlingen Umweltzone", 48.4914, 9.2043, 0.018),
        ("DE_RUH_UMWELTZONE", "Ruhrgebiet", "Ruhrgebiet Umweltzone", 51.4556, 7.0116, 0.090),
        ("DE_TUB_UMWELTZONE", "Tübingen", "Tübingen Umweltzone", 48.5216, 9.0576, 0.016),
        ("DE_ULM_UMWELTZONE", "Ulm", "Ulm Umweltzone", 48.4011, 9.9876, 0.018),
        ("DE_WIB_UMWELTZONE", "Wiesbaden", "Wiesbaden Umweltzone", 50.0782, 8.2398, 0.020),
        ("DE_WUP_UMWELTZONE", "Wuppertal", "Wuppertal Umweltzone", 51.2562, 7.1508, 0.022),
    ],
    "BE": [
        ("BE_BRU_LEZ", "Brussels", "Brussels-Capital Region LEZ", 50.8503, 4.3517, 0.055),
        ("BE_ANR_LEZ", "Antwerp", "Antwerp LEZ (Ring R1)", 51.2194, 4.4025, 0.035),
        ("BE_GNE_LEZ", "Ghent", "Ghent LEZ (R40 Inner Ring)", 51.0543, 3.7174, 0.025),
    ],
    "NL": [
        ("NL_AMS_LEZ", "Amsterdam", "Amsterdam Milieuzone (A10)", 52.3676, 4.9041, 0.045),
        ("NL_RTM_LEZ", "Rotterdam", "Rotterdam Milieuzone", 51.9244, 4.4777, 0.035),
        ("NL_UTC_LEZ", "Utrecht", "Utrecht Milieuzone", 52.0907, 5.1214, 0.025),
        ("NL_HAG_LEZ", "The Hague", "Den Haag Milieuzone", 52.0705, 4.3007, 0.028),
        ("NL_ARN_LEZ", "Arnhem", "Arnhem Milieuzone", 51.9851, 5.8987, 0.020),
        ("NL_EIN_LEZ", "Eindhoven", "Eindhoven Milieuzone", 51.4416, 5.4697, 0.022),
        ("NL_TLB_LEZ", "Tilburg", "Tilburg Milieuzone", 51.5555, 5.0913, 0.020),
        ("NL_MST_LEZ", "Maastricht", "Maastricht Zero-Emission Zone", 50.8514, 5.6910, 0.018),
        ("NL_LEI_LEZ", "Leiden", "Leiden Zero-Emission Zone", 52.1601, 4.4970, 0.016),
        ("NL_DLF_LEZ", "Delft", "Delft Zero-Emission Zone", 52.0116, 4.3571, 0.015),
        ("NL_HLM_LEZ", "Haarlem", "Haarlem Milieuzone", 52.3874, 4.6462, 0.018),
        ("NL_NIJ_LEZ", "Nijmegen", "Nijmegen Zero-Emission Zone", 51.8126, 5.8372, 0.018),
    ],
    "PT": [
        ("PT_LIS_ZER", "Lisbon", "Lisbon ZER (Zone 1 & 2)", 38.7223, -9.1393, 0.025),
    ],
    "AT": [
        ("AT_VIE_LEZ", "Vienna", "Vienna & Eastern Austria LEZ", 48.2082, 16.3738, 0.050),
        ("AT_GRZ_LEZ", "Graz", "Graz Umweltzone", 47.0707, 15.4395, 0.025),
        ("AT_LNZ_LEZ", "Linz", "Linz LEZ", 48.3069, 14.2858, 0.022),
        ("AT_INN_LEZ", "Innsbruck", "Innsbruck IG-L Corridor", 47.2692, 11.4041, 0.022),
    ],
    "DK": [
        ("DK_CPH_LEZ", "Copenhagen", "Copenhagen & Frederiksberg Miljøzone", 55.6761, 12.5683, 0.045),
        ("DK_AAR_LEZ", "Aarhus", "Aarhus Miljøzone", 56.1629, 10.2039, 0.025),
        ("DK_ODE_LEZ", "Odense", "Odense Miljøzone", 55.4038, 10.4024, 0.020),
        ("DK_AAL_LEZ", "Aalborg", "Aalborg Miljøzone", 57.0488, 9.9217, 0.020),
    ],
    "SE": [
        ("SE_STO_LEZ", "Stockholm", "Stockholm Miljözon Class 2/3", 59.3293, 18.0686, 0.038),
        ("SE_GOT_LEZ", "Gothenburg", "Gothenburg Miljözon", 57.7089, 11.9746, 0.030),
        ("SE_MMX_LEZ", "Malmö", "Malmö Miljözon", 55.6050, 13.0038, 0.025),
        ("SE_UPP_LEZ", "Uppsala", "Uppsala Miljözon", 59.8586, 17.6389, 0.020),
    ],
}

CORRIDORS = [
    ("corridor_es_fr", "Spain <-> France Corridor", "Popular road-trip corridor: Madrid, Zaragoza, Barcelona, Perpignan, Montpellier, Lyon, Paris, San Sebastián, Bayonne, Bordeaux", ["ES", "FR"], ["ES_MAD_ZBEDE_CENTRO", "ES_ZAZ_ZBE", "ES_BCN_ZBE_RONDES", "FR_PGF_ZFE", "FR_MPL_ZFE", "FR_LYO_ZFE", "FR_PAR_ZFE", "ES_EAS_ZBE", "FR_BIQ_ZFE", "FR_BOD_ZFE"]),
    ("corridor_de_it", "Germany <-> Italy Alpine Corridor", "Munich, Innsbruck, Bolzano, Verona, Milan, Bologna, Florence, Rome", ["DE", "AT", "IT"], ["DE_MUC_UMWELTZONE", "AT_INN_LEZ", "IT_BZO_ZTL", "IT_VRN_ZTL", "IT_MIL_AREA_B", "IT_BLQ_ZTL", "IT_FLR_ZTL", "IT_ROM_FASCIA_VERDE"]),
    ("corridor_mediterranean", "Mediterranean Coast Corridor", "Málaga, Granada, Murcia, Alicante, Valencia, Barcelona, Perpignan, Montpellier, Marseille, Nice, Genoa, Pisa, Florence, Rome", ["ES", "FR", "IT"], ["ES_AGP_ZBE", "ES_GRX_ZBE", "ES_MJV_ZBE", "ES_ALC_ZBE", "ES_VLC_ZBE", "ES_BCN_ZBE_RONDES", "FR_PGF_ZFE", "FR_MPL_ZFE", "FR_MRS_ZFE", "FR_NCE_ZFE", "IT_GOA_ZTL", "IT_PSA_ZTL", "IT_FLR_ZTL", "IT_ROM_FASCIA_VERDE"]),
    ("corridor_benelux_rhine", "Benelux <-> Rhine-Ruhr Corridor", "Amsterdam, Rotterdam, Utrecht, Antwerp, Brussels, Ghent, Aachen, Cologne, Düsseldorf, Frankfurt, Stuttgart, Strasbourg", ["NL", "BE", "DE", "FR"], ["NL_AMS_LEZ", "NL_RTM_LEZ", "NL_UTC_LEZ", "BE_ANR_LEZ", "BE_BRU_LEZ", "BE_GNE_LEZ", "DE_AAH_UMWELTZONE", "DE_CGN_UMWELTZONE", "DE_DUS_UMWELTZONE", "DE_FRA_UMWELTZONE", "DE_STR_UMWELTZONE", "FR_SXB_ZFE"]),
    ("corridor_nordic", "Nordic & North Sea Corridor", "Bremen, Copenhagen, Malmö, Gothenburg, Stockholm", ["DE", "DK", "SE"], ["DE_BRE_UMWELTZONE", "DK_CPH_LEZ", "SE_MMX_LEZ", "SE_GOT_LEZ", "SE_STO_LEZ"]),
]


def make_perimeter_polygon(lat: float, lng: float, radius_deg: float, n_points: int = 12) -> list[list[float]]:
    """Generate a closed street-scale perimeter polygon ring [lng, lat]."""
    ring = []
    cos_lat = max(0.35, math.cos(math.radians(lat)))
    for i in range(n_points):
        angle = 2.0 * math.pi * i / n_points
        wobble = 1.0 + 0.12 * math.sin(3 * angle)
        p_lat = round(lat + radius_deg * wobble * math.sin(angle), 6)
        p_lng = round(lng + (radius_deg * wobble / cos_lat) * math.cos(angle), 6)
        ring.append([p_lng, p_lat])
    ring.append(ring[0])
    return ring


def make_cameras(city: str, lat: float, lng: float, radius_deg: float) -> list[dict]:
    """Generate perimeter ANPR enforcement camera points."""
    cos_lat = max(0.35, math.cos(math.radians(lat)))
    return [
        {"name": f"{city} North Arterial ANPR", "lat": round(lat + radius_deg * 0.98, 6), "lng": round(lng, 6), "direction": "Inbound South"},
        {"name": f"{city} South Access ANPR", "lat": round(lat - radius_deg * 0.98, 6), "lng": round(lng, 6), "direction": "Inbound North"},
        {"name": f"{city} West Ring Camera", "lat": round(lat, 6), "lng": round(lng - (radius_deg * 0.98 / cos_lat), 6), "direction": "Inbound East"},
    ]


def make_parkings(city: str, lat: float, lng: float, radius_deg: float) -> list[dict]:
    """Generate outside-perimeter disuasory / anti-fine P+R parking."""
    cos_lat = max(0.35, math.cos(math.radians(lat)))
    return [
        {
            "name": f"P+R {city} Disuasorio Norte",
            "type": "P+R Disuasorio",
            "lat": round(lat + radius_deg * 1.25, 6),
            "lng": round(lng + (radius_deg * 0.25 / cos_lat), 6),
            "note": f"Outside {city} LEZ perimeter; public transit connection to center (anti-fine).",
        }
    ]


def main() -> None:
    """Generate all country and corridor packages while preserving Madrid 409-vertex polygon."""
    PACKAGES_DIR.mkdir(parents=True, exist_ok=True)
    preserved_madrid = None
    existing_es = PACKAGES_DIR / "country_es.json"
    if existing_es.exists():
        es_data = json.loads(existing_es.read_text(encoding="utf-8"))
        for z in es_data.get("zones", []):
            if z.get("zone_id") == "ES_MAD_ZBEDE_CENTRO" and len(z.get("polygon", [])) >= 100:
                preserved_madrid = z
                break

    zone_by_id: dict[str, dict] = {}
    for cc, (title, desc, min_tags, cond_tags, fine, schedule) in COUNTRY_META.items():
        zones = []
        for zone_id, city, zone_name, lat, lng, radius in CITIES[cc]:
            if zone_id == "ES_MAD_ZBEDE_CENTRO" and preserved_madrid is not None:
                z = preserved_madrid
            else:
                z = {
                    "zone_id": zone_id,
                    "country": cc,
                    "city": city,
                    "zone_name": zone_name,
                    "schedule": schedule,
                    "min_allowed_tags": min_tags,
                    "conditional_tags": cond_tags,
                    "fine_eur_range": fine,
                    "polygon": make_perimeter_polygon(lat, lng, radius),
                    "cameras": make_cameras(city, lat, lng, radius),
                    "parkings": make_parkings(city, lat, lng, radius),
                }
            zones.append(z)
            zone_by_id[zone_id] = z

        pkg = {
            "schema_version": "1.0.0",
            "package_id": f"country_{cc.lower()}",
            "version": VERSION,
            "group": "country",
            "country_codes": [cc],
            "title": title,
            "description": desc,
            "updated_at": UPDATED_AT,
            "zones": zones,
        }
        (PACKAGES_DIR / f"country_{cc.lower()}.json").write_text(json.dumps(pkg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    for pkg_id, title, desc, ccs, zids in CORRIDORS:
        pkg = {
            "schema_version": "1.0.0",
            "package_id": pkg_id,
            "version": VERSION,
            "group": "corridor",
            "country_codes": ccs,
            "title": title,
            "description": desc,
            "updated_at": UPDATED_AT,
            "zones": [zone_by_id[zid] for zid in zids],
        }
        (PACKAGES_DIR / f"{pkg_id}.json").write_text(json.dumps(pkg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"Generated {len(COUNTRY_META)} country packages and {len(CORRIDORS)} corridor packages ({len(zone_by_id)} unique zones).")


if __name__ == "__main__":
    main()

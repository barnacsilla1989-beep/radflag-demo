import os
import random
import datetime
from faker import Faker
from PIL import Image, ImageDraw, ImageFilter
fake = Faker("hu_HU")
OUTPUT_DIR = "simulated_erad_feed"
os.makedirs(OUTPUT_DIR, exist_ok=True)
INSTITUTIONS = [
{"code": "SBO-01", "name": "Szent Borbala Korhaz - SBO"},
{"code": "BEL-04", "name": "Josa Andras Korhaz - I. Belgyogyaszat"},
{"code": "NEU-02", "name": "Peterfy Sandor Utcai Korhaz - Neurologia"},
{"code": "TRA-01", "name": "Baleseti Kozpont - Traumatologia"},
]
SCENARIOS = [
{
"id": "CASE_001_STROKE",
"modality": "CT",
"procedure": "Koponya CT + Koponya-nyaki CT angiografia",
"sla_hours": 1,
"clinical_question": "Hirtelen jobb oldali hemiparesis, aphasia. Ischaemia? Verzes?",
"has_phone": False,
"report_text": "Klinikum: Hirtelen jobb oldali gyengeseg.\nLeiras: A bal a. cerebri media M1 szakaszaban kontrasztanyag-telodesi hiany abrazolodik. Bal insularis keregben kezdodo hypodensitas, ASPECTS: 7. Verzes nincs.\nVelemeny: Acut bal oldali ACM M1 occlusio. Azonnali neurologiai konzilium javasolt.",
"dose_info": {"ctdi": "48.5 mGy", "dlp": "890.2 mGycm"},
"operator_sheet": {"site": "jobb konyokhajlat (18G branul)", "handwritten_contrast": "Ultravist 370 - 70 ml iv."}
},
{
"id": "CASE_002_HEAD_TRAUMA",
"modality": "CT",
"procedure": "Nativ koponya CT",
"sla_hours": 1,
"clinical_question": "Esett, feje serult. Koponya CT kerve.",
"has_phone": False,
"report_text": "Klinikum: Esett, feje serult.\nLeiras: A jobb fronto-parietalis regioban 14 mm-es hyperdens epiduralis haematoma lathato, 6 mm-es balra iranyulo kozepvonali attolassal. Jobb os parietale fractura.\nVelemeny: Acut jobb oldali epiduralis haematoma. Surgos idegsebeszeti konzilium szukseges.",
"dose_info": {"ctdi": "52.1 mGy", "dlp": "940.0 mGycm"},
"operator_sheet": None
},
{
"id": "CASE_003_LATERALITY_ERR",
"modality": "MR",
"procedure": "Bal terdizuleti nativ MR vizsgalat",
"sla_hours": 24,
"clinical_question": "Bal terd fajdalom, elakadas. Meniscus laesio?",
"has_phone": False,
"report_text": "Klinikum: Bal terd fajdalom.\nLeiras: A jobb terdizuletben a medialis meniscus hatso szarvaban horizontalis szakadas lathato. A jobb oldali keresztszalagok epek.\nVelemeny: Ruptura menisci medialis l. d.",
"dose_info": None,
"operator_sheet": None
},
{
"id": "CASE_004_MISSING_ANSWER",
"modality": "CT",
"procedure": "Hasi es kismedencei CT",
"sla_hours": 3,
"clinical_question": "Jobb alhasi fajdalom, laz, emelkedett CRP. Appendicitis kizarasa.",
"has_phone": True,
"report_text": "Klinikum: Jobb alhasi fajdalom.\nLeiras: A maj, epeholyag, vesek, lep, pancreas elteres nelkul. Szabad hasi folyadek nincs.\nVelemeny: Negativ hasi status.",
"dose_info": {"ctdi": "11.2 mGy", "dlp": "540.8 mGycm"},
"operator_sheet": None
},
{
"id": "CASE_005_CLEAN_CT",
"modality": "CT",
"procedure": "Mellkas CT",
"sla_hours": 72,
"clinical_question": "Onkologiai kontroll (colon cc. utan 1 evvel). Metastasis?",
"has_phone": False,
"report_text": "Klinikum: Onkologiai kontroll.\nLeiras: A tudoparenchymaban goc nem abrazolodik. Pathologias nyirokcsomo nincs.\nVelemeny: Mellkasi attetre utalo jel nincs.",
"dose_info": {"ctdi": "8.4 mGy", "dlp": "310.5 mGycm"},
"operator_sheet": {"site": "bal alkar vena (20G)", "handwritten_contrast": "Iomeron 350 - 80ml"}
},
{
"id": "CASE_006_XRAY_CHEST",
"modality": "DX",
"procedure": "Mellkas rontgen (PA)",
"sla_hours": 24,
"clinical_question": "Kohoges, hoemelkedes. Pneumonia?",
"has_phone": False,
"report_text": "Klinikum: Kohoges.\nLeiras: A rekesz eles, sinusok szabadok. Infiltratum nincs.\nVelemeny: Sine morbo.",
"dose_info": None,
"operator_sheet": None
},
{
"id": "CASE_007_XRAY_ANKLE",
"modality": "CR",
"procedure": "Jobb boka rontgen 2 iranyu",
"sla_hours": 1,
"clinical_question": "Boka distorsio. Tores?",
"has_phone": False,
"report_text": "Klinikum: Boka serules.\nLeiras: A jobb kulboka csucsan dislocatio nelkuli fractura.\nVelemeny: Fractura malleoli lateralis l. d.",
"dose_info": None,
"operator_sheet": None
},
{
"id": "CASE_008_XRAY_SPINE",
"modality": "DX",
"procedure": "Lumbalis gerinc rontgen 2 iranyu",
"sla_hours": 72,
"clinical_question": "Derekfajdalom. Discopathia?",
"has_phone": False,
"report_text": "Klinikum: Derekfajdalom.\nLeiras: A lordosis kiegyenesedett, L.IV-V. res beszukult.\nVelemeny: Spondylosis et discopathia lumbalis.",
"dose_info": None,
"operator_sheet": None
},
{
"id": "CASE_009_XRAY_HAND",
"modality": "CR",
"procedure": "Bal kez rontgen 2 iranyu",
"sla_hours": 3,
"clinical_question": "Raesett a bal kezere. Fractura?",
"has_phone": False,
"report_text": "Klinikum: Trauma.\nLeiras: Csontserules nem lathato.\nVelemeny: Friss csontserules nem igazolhato.",
"dose_info": None,
"operator_sheet": None
},
{
"id": "CASE_010_XRAY_KNEE",
"modality": "DX",
"procedure": "Jobb terd rontgen 2 iranyu",
"sla_hours": 72,
"clinical_question": "Terdfajdalom. Gonarthrosis?",
"has_phone": False,
"report_text": "Klinikum: Terdfajdalom.\nLeiras: Az izuleti res medialisan beszukult.\nVelemeny: Gonarthrosis l. d.",
"dose_info": None,
"operator_sheet": None
}
]
def generate_taj():
return "".join([str(random.randint(0, 9)) for _ in range(9)])
def create_scanned_referral(filepath, patient, inst, scenario):
img = Image.new("RGB", (800, 1000), (248, 248, 245))
draw = ImageDraw.Draw(img)
draw.rectangle([40, 40, 760, 960], outline=(50, 50, 50), width=2)
draw.text((60, 60), "BEUTALO VIZSGALATRA / KERELEMLAP", fill=(0, 0, 0))
phone_str = f"Tel: +36 30 {random.randint(100,999)} {random.randint(1000,9999)}" if scenario["has_phone"] else "Tel: - (nincs megadva)"
draw.text((60, 110), f"Intezmeny/osztaly: {inst['name']} [{inst['code']}]", fill=(0, 0, 0))
draw.text((60, 135), f"Bekuldo orvos: Dr. {fake.name()} - {phone_str}", fill=(0, 0, 0))
draw.text((60, 180), f"Paciens neve: {patient['name']}", fill=(0, 0, 0))
draw.text((60, 205), f"TAJ-szam: {patient['taj']} - Szuletesi ido: {patient['dob']}", fill=(0, 0, 0))
draw.text((60, 230), f"Lakcim: {patient['address']}", fill=(0, 0, 0))
draw.text((60, 280), f"Kert vizsgalat ({scenario['modality']}): {scenario['procedure']}", fill=(0, 0, 0))
draw.text((60, 310), f"Leletezesi hatarido (SLA): {scenario['sla_hours']} ora", fill=(0, 0, 0))
draw.text((60, 350), "Klinikai kerdes / Iranydiagnozis:", fill=(0, 0, 0))
draw.text((60, 380), scenario["clinical_question"], fill=(20, 20, 80))
img = img.rotate(random.uniform(-1.0, 1.0), fillcolor=(240, 240, 238))
img = img.filter(ImageFilter.GaussianBlur(radius=0.3))
img.save(filepath, "JPEG", quality=82)
def create_secondary_capture(filepath, patient, scenario, exam_id):
if not scenario["dose_info"]:
return
img = Image.new("RGB", (600, 320), (15, 18, 22))
draw = ImageDraw.Draw(img)
draw.text((20, 20), "RADIATION DOSE REPORT (SECONDARY CAPTURE)", fill=(0, 220, 180))
draw.text((20, 60), f"Patient Name: {patient['name'].upper()}", fill=(220, 220, 220))
draw.text((20, 85), f"Patient ID (TAJ): {patient['taj']} - DOB: {patient['dob']}", fill=(220, 220, 220))
draw.text((20, 110), f"Accession: {exam_id} - Modality: {scenario['modality']}", fill=(220, 220, 220))
d = scenario["dose_info"]
draw.text((20, 160), f"Total CTDIvol: {d['ctdi']}", fill=(255, 255, 255))
draw.text((20, 190), f"Total DLP:     {d['dlp']}", fill=(255, 255, 255))
img.save(filepath, "JPEG", quality=90)
def create_operator_sheet(filepath, patient, scenario, exam_id):
if not scenario["operator_sheet"]:
return
img = Image.new("RGB", (600, 450), (245, 243, 235))
draw = ImageDraw.Draw(img)
draw.rectangle([20, 20, 580, 430], outline=(80, 80, 80), width=1)
draw.text((40, 35), "RADIOLOGIAI OPERATORI / ASSZISZTENS ADATLAP", fill=(0, 0, 0))
draw.text((40, 75), f"Paciens: {patient['name']} (TAJ: {patient['taj']})", fill=(0, 0, 0))
draw.text((40, 100), f"Vizsgalat ID: {exam_id}", fill=(0, 0, 0))
op = scenario["operator_sheet"]
draw.text((40, 150), f"Venabiztositas / szuras helye: {op['site']}", fill=(0, 0, 0))
draw.text((40, 200), "Beadott kontrasztanyag (kezirasos feljegyzes):", fill=(0, 0, 0))
draw.text((55, 235), f"- {op['handwritten_contrast']} -", fill=(25, 45, 160))
img = img.rotate(random.uniform(-1.5, 1.5), fillcolor=(240, 238, 230))
img = img.filter(ImageFilter.GaussianBlur(radius=0.7))
img.save(filepath, "JPEG", quality=75)
def create_hl7_oru(filepath, patient, inst, scenario, exam_id):
now = datetime.datetime.now()
deadline = now + datetime.timedelta(hours=scenario["sla_hours"])
ts_now = now.strftime("%Y%m%d%H%M%S")
ts_deadline = deadline.strftime("%Y%m%d%H%M%S")
p = chr(124)
c = chr(94)
sep = c + chr(126) + chr(92) + chr(38)
pname = patient["name"].replace(" ", c)
pdob = patient["dob"].replace("-", "")
paddr = patient["address"]
ptaj = patient["taj"]
mod = scenario["modality"]
proc = scenario["procedure"]
sla = scenario["sla_hours"]
hl7_lines = [
p.join(["MSH", sep, "eRAD_RIS", inst["code"], "RADFLAG_QA", "TELERAD", ts_now, "", f"ORU{c}R01", f"MSG{exam_id}", "P", "2.5"]),
p.join(["PID", "1", "", f"{ptaj}{c}{c}{c}HUN_TAJ", "", pname, "", pdob, patient["sex"], "", "", paddr]),
p.join(["PV1", "1", "E", f"{inst['code']}{c}{c}{c}HOSP", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", exam_id]),
p.join(["OBR", "1", exam_id, exam_id, f"{mod}{c}{proc}", "", "", ts_now, "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", mod, "F", "", f"{c}{c}{c}{c}{ts_deadline}{c}SLA_{sla}H"]),
]
for idx, line in enumerate(scenario["report_text"].split("\n"), start=1):
hl7_lines.append(p.join(["OBX", str(idx), "TX", f"REPORT{c}Lelet", "", line, "", "", "", "", "", "F"]))
with open(filepath, "w", encoding="utf-8") as f:
f.write("\r".join(hl7_lines))
def run_generator():
for i, sc in enumerate(SCENARIOS, start=1):
exam_id = f"ACC2026{1000 + i}"
inst = random.choice(INSTITUTIONS)
sex = random.choice(["M", "F"])
patient = {
"name": fake.name_male() if sex == "M" else fake.name_female(),
"taj": generate_taj(),
"dob": fake.date_of_birth(minimum_age=18, maximum_age=88).strftime("%Y-%m-%d"),
"sex": sex,
"address": fake.address().replace("\n", ", ")
}
base_name = f"{exam_id}_{sc['id']}"
create_hl7_oru(os.path.join(OUTPUT_DIR, f"{base_name}.hl7"), patient, inst, sc, exam_id)
create_scanned_referral(os.path.join(OUTPUT_DIR, f"{base_name}_beutalo.jpg"), patient, inst, sc)
create_secondary_capture(os.path.join(OUTPUT_DIR, f"{base_name}_dose_sc.jpg"), patient, sc, exam_id)
create_operator_sheet(os.path.join(OUTPUT_DIR, f"{base_name}_operator_lap.jpg"), patient, sc, exam_id)
if name == "main":
run_generator()

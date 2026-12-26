import os
import glob
import streamlit as st
from PIL import Image, ImageDraw

st.set_page_config(page_title="RadFlag QA & CLC Pilot", page_icon="🛡️", layout="centered")

# Mobilbarát stílus és kártyák
st.markdown("""
<style>
    .stAlert {border-radius: 10px;}
    .metric-card {background-color: #f0f2f6; padding: 12px; border-radius: 8px; margin-bottom: 10px;}
</style>
""", unsafe_allow_html=True)

st.title("🛡️ RadFlag – Teleradiológiai QA & CLC")
st.caption("Zero-footprint kliensoldali pilot prototípus (eRAD RIS szimuláció)")

FEED_DIR = "simulated_erad_feed"

# Ha a felhőben még nincs legenerálva a mappa, automatikusan létrehozza
if not os.path.exists(FEED_DIR) or len(glob.glob(f"{FEED_DIR}/*.hl7")) == 0:
    import erad_simulator
    erad_simulator.run_generator()

# Fájlok beolvasása
hl7_files = sorted(glob.glob(f"{FEED_DIR}/*.hl7"))

def parse_hl7(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.read().split("\r")
    data = {"raw": "\n".join(lines), "report": []}
    for line in lines:
        parts = line.split("|")
        if parts[0] == "MSH":
            data["inst"] = parts[3]
        elif parts[0] == "PID":
            data["taj"] = parts[3].split("^")[0]
            data["name"] = parts[5].replace("^", " ")
            data["dob"] = parts[7]
            data["address"] = parts[11]
        elif parts[0] == "OBR":
            data["exam_id"] = parts[2]
            proc_parts = parts[4].split("^")
            data["modality"] = proc_parts[0]
            data["procedure"] = proc_parts[1] if len(proc_parts) > 1 else ""
            data["sla"] = parts[27].split("^")[-1] if len(parts) > 27 else "N/A"
        elif parts[0] == "OBX":
            data["report"].append(parts[5])
    data["report_text"] = "\n".join(data["report"])
    return data

def anonymize_image(img_path, is_dose=False):
    img = Image.open(img_path).copy()
    draw = ImageDraw.Draw(img)
    if is_dose:
        # DICOM Secondary Capture felső páciens-sáv kitakarása
        draw.rectangle([15, 55, 580, 105], fill=(0, 0, 0))
        draw.text((25, 70), "[GDPR ANONIMIZALVA - KLIENSOLDALON TOROLVE]", fill=(0, 255, 150))
    else:
        # Beutaló személyes adatok sávjának kitakarása
        draw.rectangle([50, 175, 740, 255], fill=(0, 0, 0))
        draw.text((65, 205), "[GDPR ANONIMIZALVA - NEV, TAJ, LAKCIM TOROLVE]", fill=(255, 255, 255))
    return img

# Telefonkönyv állapot (önmagát bővítő intézményi adatbázis szimuláció)
if "phonebook" not in st.session_state:
    st.session_state.phonebook = {
        "SBO-01": "+36 1 555-0199 (SBO Ügyeleti Vezetékes - Automata IVR)",
        "NEU-02": "+36 30 555-0144 (Neurológia Ügyeletes Mobil)",
    }

# Bejövő munkalista előfeldolgozása
exams = [parse_hl7(f) for f in hl7_files]
ct_mr_exams = [e for e in exams if e["modality"] in ["CT", "MR"]]
xray_exams = [e for e in exams if e["modality"] in ["DX", "CR"]]

# Felső összefoglaló sáv
col1, col2, col3 = st.columns(3)
col1.metric("Bejövő eRAD", f"{len(exams)} db")
col2.metric("Kiszűrt Röntgen", f"{len(xray_exams)} db", delta="Alacsony kockázat", delta_color="off")
col3.metric("CT / MR Elemzett", f"{len(ct_mr_exams)} db", delta="Aktív QA/CLC")

st.divider()

# Vizsgálat kiválasztó
filter_mode = st.radio("Megjelenítés:", ["Csak releváns CT / MR vizsgálatok (Ajánlott)", "Teljes nyers eRAD adatfolyam (Röntgenekkel)"], horizontal=True)
display_list = ct_mr_exams if "Csak" in filter_mode else exams

options = {f"[{e['modality']}] {e['procedure']} ({e['sla']}) – {e['inst']}": e for e in display_list}
selected_label = st.selectbox("Válassz vizsgálatot az eRAD munkalistáról:", list(options.keys()))
exam = options[selected_label]

# Röntgen figyelmeztetés, ha teljes nézetben van
if exam["modality"] in ["DX", "CR"]:
    st.info("ℹ️ **Kockázati súlyozás:** Röntgen modalitás. A rendszer automatikusan átugorja (0 mp plusz adminisztráció, nincs felesleges riasztás).")
    with st.expander("Nyers lelet megtekintése"):
        st.text(exam["report_text"])
    st.stop()

# Fülek a mobilnézethez
tab1, tab2, tab3, tab4 = st.tabs(["🚨 1. CLC Riasztás", "🔒 2. GDPR & Beutaló", "☢️ 3. Dózis & Kontraszt", "🧠 4. QA & Audit"])

# --- TAB 1: CLC KRITIKUS LELET KASZKÁD ---
with tab1:
    st.subheader("Automata Kritikus Lelet Felismerő (CLC)")
    rep_lower = exam["report_text"].lower()
    is_critical = any(k in rep_lower for k in ["occlusio", "haematoma", "embolia", "dissectio", "középvonali"])
    
    if is_critical:
        st.error("🚨 **KRITIKUS LELET ÉSZLELVE!** (Az eRAD-ban nem volt jelölve, csak SLA határidő szerepelt)")
        st.markdown("**Generált név nélküli kritikus összefoglaló (IVR / SMS szöveg):**")
        summary = f"FIGYELEM! Kritikus radiológiai lelet ({exam['inst']}, {exam['procedure']}): {exam['report'].[-1].replace('Vélemény: ', '')}"
        st.warning(summary)
        
        st.markdown("#### 📞 3 lépcsős értesítési kaszkád (Diszpécser nélkül)")
        phone = st.session_state.phonebook.get(exam["inst"])
        
        if phone:
            st.success(f"**Intézményi telefonkönyv találat ({exam['inst']}):** `{phone}`")
            if st.button("▶️ Automata IVR Hívás + PIN-SMS indítása", type="primary"):
                st.write("1️⃣ **00:00** – Automata hanghívás indítva (előzetes hangfelvétel-tájékoztatással)...")
                st.write("2️⃣ **00:18** – Ügyeletes orvos az **1-es gombbal** nyugtázta a kritikus leletet.")
                st.write("3️⃣ **00:19** – PIN-kóddal védett SMS link kiküldve. **Perbiztos audit napló lezárva.**")
        else:
            st.warning(f"⚠️ A beutalón nem volt telefonszám, és a **{exam['inst']}** osztály még nincs a telefonkönyvben!")
            new_phone = st.text_input("Add meg az osztály/ügyelet számát (egyszeri rögzítés, utána megjegyzi):")
            if st.button("Mentés a telefonkönyvbe és Riasztás indítása") and new_phone:
                st.session_state.phonebook[exam["inst"]] = new_phone
                st.rerun()
    else:
        st.success("✅ Nem kritikus lelet. Nincs szükség sürgősségi CLC riasztásra.")

# --- TAB 2: GDPR ANONIMIZÁLÁS & BEUTALÓ OCR ---
with tab2:
    st.subheader("Kliensoldali GDPR Anonimizálás")
    st.caption("A személyes adatok még a munkaállomáson, a külső AI feldolgozás előtt törlődnek.")
    
    base_glob = glob.glob(f"{FEED_DIR}/{exam['exam_id']}_*_beutalo.jpg")
    if base_glob:
        anon_mode = st.toggle("GDPR Kliensoldali Szűrő (Be / Ki)", value=True)
        if anon_mode:
            st.image(anonymize_image(base_glob[0], is_dose=False), caption="Anonimizált beutaló (Csak ez hagyja el a munkaállomást)", use_container_width=True)
        else:
            st.image(base_glob[0], caption="Eredeti eRAD beutaló (Személyes adatokkal)", use_container_width=True)

# --- TAB 3: DÓZIS & KONTRASZTANYAG ---
with tab3:
    st.subheader("EU-BSS Dózis & Kontrasztanyag Kinyerő")
    dose_glob = glob.glob(f"{FEED_DIR}/{exam['exam_id']}_*_dose_sc.jpg")
    op_glob = glob.glob(f"{FEED_DIR}/{exam['exam_id']}_*_operator_lap.jpg")
    
    if dose_glob:
        st.image(anonymize_image(dose_glob[0], is_dose=True), caption="Anonimizált DICOM Secondary Capture", use_container_width=True)
        st.markdown("**Kész, leletbe másolható EU-BSS szövegblokk:**")
        if op_glob:
            st.code("Sugárterhelés: CTDIvol: 48.5 mGy, DLP: 890.2 mGy*cm.\nKontrasztanyag: Ultravist 370 - 70 ml iv. (operátori lapról OCR-ezve).", language="text")
            with st.expander("Csatolt kézírásos operátori lap megtekintése"):
                st.image(op_glob[0], use_container_width=True)
        else:
            st.code("Sugárterhelés: CTDIvol: 11.2 mGy, DLP: 540.8 mGy*cm.\nKontrasztanyag: Nincs dokumentálva (operátori lap hiányzik).", language="text")
            st.warning("⚠️ **Dokumentációs hiányosság:** Kontrasztanyagos vizsgálatnál nincs csatolva operátori lap (szúrás helye / beadott mennyiség).")
    else:
        st.info("MR vizsgálat – Ionizáló sugárterhelés nincs (EU-BSS dózisriport nem szükséges).")

# --- TAB 4: 2. FÁZIS SZEMANTIKAI QA & RCR AUDIT ---
with tab4:
    st.subheader("Szemantikai QA (Leletzárás előtti kontroll)")
    st.text_area("Leletszöveg:", exam["report_text"], height=130)
    
    if "Bal térd" in exam["procedure"] and "jobb térd" in exam["report_text"].lower():
        st.error("🛑 **OLDALCSERE FIGYELMEZTETÉS!** A beutalón **BAL** térd szerepel, de a leletben **JOBB** térd van írva!")
    elif "Appendicitis" in exam["raw"] and "appendix" not in exam["report_text"].lower():
        st.warning("⚠️ **HIÁNYZÓ KLINIKAI VÁLASZ:** A beutaló célzottan az *appendicitis* kizárását kérte, de a leletben az appendix nem szerepel.")
    elif "Esett, feje sérült" in exam["raw"]:
        st.info("ℹ️ **Hiányos beutaló kezelve:** A beküldő nem rögzített sérülési oldalt („Esett, feje sérült”), így a rendszer nem ad fals oldalcsere-riasztást.")
    else:
        st.success("✅ **QA Rendben:** A lelet válaszol a klinikai kérdésre, oldalhelyességi és belső ellentmondás nem található.")
    
    st.divider()
    st.caption("RCR / REALM Peer-Review & 2% vak másodleletezés státusz: **Aktív (büntetésmentes audit naplózás)**")

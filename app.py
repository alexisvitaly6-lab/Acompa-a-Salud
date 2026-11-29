import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import date, datetime, time
import json

st.set_page_config(page_title="Acompaña Salud", page_icon="💚", layout="wide")

DATA = Path("datos")
DATA.mkdir(exist_ok=True)
PATIENTS_FILE = DATA / "participantes.csv"
MEDS_FILE = DATA / "medicamentos.csv"
TAKES_FILE = DATA / "registros_tomas.csv"
APPTS_FILE = DATA / "citas.csv"
NOTES_FILE = DATA / "seguimiento.csv"

def load_csv(path, columns):
    if path.exists():
        try:
            return pd.read_csv(path)
        except Exception:
            pass
    return pd.DataFrame(columns=columns)

def save_csv(df, path):
    df.to_csv(path, index=False)

def init_data():
    defaults = {
        PATIENTS_FILE: ["id", "nombre", "edad", "condicion", "contacto", "medio", "fecha_registro"],
        MEDS_FILE: ["id", "paciente_id", "medicamento", "dosis", "indicaciones", "hora"],
        TAKES_FILE: ["fecha", "paciente_id", "medicamento_id", "medicamento", "estado"],
        APPTS_FILE: ["paciente_id", "fecha", "hora", "motivo", "estado"],
        NOTES_FILE: ["fecha", "paciente_id", "barrera", "nota", "responsable"]
    }
    for path, cols in defaults.items():
        if not path.exists():
            save_csv(pd.DataFrame(columns=cols), path)

init_data()

st.markdown("""
<style>
.main {background-color:#f7faf9;}
.block-container {padding-top:2rem; padding-bottom:2rem;}
.hero {background:linear-gradient(120deg,#0f766e,#2a9d8f); padding:1.5rem 1.8rem; border-radius:18px; color:white;}
.hero h1 {color:white; margin-bottom:.25rem;}
.hero p {color:#e7fffa; margin-bottom:0;}
.small-muted {color:#64748b; font-size:.9rem;}
div[data-testid="stMetric"] {background:white; border:1px solid #e5eeeb; padding:14px; border-radius:14px;}
</style>
""", unsafe_allow_html=True)

patients = load_csv(PATIENTS_FILE, ["id","nombre","edad","condicion","contacto","medio","fecha_registro"])
meds = load_csv(MEDS_FILE, ["id","paciente_id","medicamento","dosis","indicaciones","hora"])
takes = load_csv(TAKES_FILE, ["fecha","paciente_id","medicamento_id","medicamento","estado"])
appts = load_csv(APPTS_FILE, ["paciente_id","fecha","hora","motivo","estado"])
notes = load_csv(NOTES_FILE, ["fecha","paciente_id","barrera","nota","responsable"])

def patient_options():
    if patients.empty:
        return {}
    return {f"{r['nombre']} · ID {r['id']}": str(r["id"]) for _, r in patients.iterrows()}

st.sidebar.markdown("## 💚 Acompaña Salud")
st.sidebar.caption("Herramienta de apoyo al seguimiento de enfermedades crónicas")
page = st.sidebar.radio("Navegación", [
    "Inicio", "Registrar participante", "Medicamentos", "Registro diario",
    "Citas", "Educación para la salud", "Panel de seguimiento"
])
st.sidebar.divider()
st.sidebar.caption("Prototipo académico · No sustituye la atención médica")

if page == "Inicio":
    st.markdown('<div class="hero"><h1>💚 Acompaña Salud</h1><p>Tu salud, acompañada todos los días.</p></div>', unsafe_allow_html=True)
    st.write("")
    st.subheader("¿Qué puedes hacer aquí?")
    c1,c2,c3 = st.columns(3)
    c1.info("💊 **Organizar tratamientos**\n\nRegistrar medicamentos y horarios indicados por el profesional de salud.")
    c2.info("📅 **Dar seguimiento**\n\nLlevar un control sencillo de tomas y consultas.")
    c3.info("📚 **Aprender**\n\nConsultar información clara sobre diabetes tipo 2 e hipertensión.")
    st.subheader("Resumen del programa")
    a,b,c,d = st.columns(4)
    a.metric("Participantes", len(patients))
    b.metric("Medicamentos registrados", len(meds))
    b2 = len(takes[takes["estado"].astype(str).str.lower().isin(["tomado","sí","si"])]) if not takes.empty else 0
    c.metric("Tomas registradas", len(takes))
    d.metric("Citas registradas", len(appts))
    st.markdown("### ¿Cómo funciona?")
    st.write("1. El equipo registra al participante con su consentimiento.\n2. Se anotan los medicamentos y horarios exactamente como fueron prescritos.\n3. El paciente o promotor registra las tomas y las citas.\n4. El equipo revisa las barreras y los indicadores para proponer mejoras.")
    st.warning("Este prototipo no envía SMS ni llamadas automáticamente. Los recordatorios se muestran dentro de la aplicación; el envío real requiere integrar un proveedor externo y consentimiento del paciente.")

elif page == "Registrar participante":
    st.title("👤 Registro de participante")
    st.write("Registrar únicamente con autorización. Para la demostración, utiliza datos ficticios.")
    with st.form("patient_form", clear_on_submit=True):
        name = st.text_input("Nombre o código del participante")
        age = st.number_input("Edad", min_value=18, max_value=110, value=55)
        condition = st.selectbox("Condición principal", ["Diabetes mellitus tipo 2", "Hipertensión arterial", "Diabetes e hipertensión", "Otra"])
        contact = st.text_input("Teléfono (opcional; evitar datos reales en demostraciones)")
        medium = st.selectbox("Medio de seguimiento preferido", ["SMS", "Llamada", "Tarjeta impresa", "Aplicación"])
        consent = st.checkbox("Confirmo que la persona aceptó participar y conoce el uso de sus datos.")
        submitted = st.form_submit_button("Guardar participante", type="primary")
        if submitted:
            if not name.strip():
                st.error("Escribe un nombre o código.")
            elif not consent:
                st.error("Se requiere confirmar el consentimiento.")
            else:
                new_id = str(int(pd.to_numeric(patients["id"], errors="coerce").max())+1) if not patients.empty and pd.to_numeric(patients["id"], errors="coerce").notna().any() else "1"
                new = pd.DataFrame([{"id":new_id,"nombre":name.strip(),"edad":age,"condicion":condition,"contacto":contact,"medio":medium,"fecha_registro":str(date.today())}])
                patients = pd.concat([patients,new], ignore_index=True)
                save_csv(patients, PATIENTS_FILE)
                st.success(f"Participante registrado con ID {new_id}.")
    st.subheader("Participantes registrados")
    st.dataframe(patients.drop(columns=["contacto"], errors="ignore"), use_container_width=True, hide_index=True)

elif page == "Medicamentos":
    st.title("💊 Medicamentos y horarios")
    st.caption("Captura únicamente lo indicado por el profesional tratante. La aplicación no recomienda ni modifica dosis.")
    opts = patient_options()
    if not opts:
        st.info("Primero registra un participante.")
    else:
        with st.form("med_form", clear_on_submit=True):
            who_label = st.selectbox("Participante", list(opts.keys()))
            medname = st.text_input("Nombre del medicamento")
            dose = st.text_input("Dosis prescrita (tal como aparece en la receta)")
            instructions = st.text_input("Indicaciones prescritas")
            medtime = st.time_input("Hora de recordatorio", value=time(8,0))
            ok = st.form_submit_button("Guardar medicamento", type="primary")
            if ok:
                if not medname.strip() or not dose.strip():
                    st.error("Completa el nombre y la dosis prescrita.")
                else:
                    new_id = str(int(pd.to_numeric(meds["id"], errors="coerce").max())+1) if not meds.empty and pd.to_numeric(meds["id"], errors="coerce").notna().any() else "1"
                    new = pd.DataFrame([{"id":new_id,"paciente_id":opts[who_label],"medicamento":medname.strip(),"dosis":dose.strip(),"indicaciones":instructions.strip(),"hora":medtime.strftime("%H:%M")}])
                    meds = pd.concat([meds,new], ignore_index=True)
                    save_csv(meds, MEDS_FILE)
                    st.success("Medicamento registrado.")
        st.subheader("Tratamientos registrados")
        st.dataframe(meds.merge(patients[["id","nombre"]], left_on="paciente_id", right_on="id", how="left", suffixes=("","_p"))[["nombre","medicamento","dosis","indicaciones","hora"]], use_container_width=True, hide_index=True)

elif page == "Registro diario":
    st.title("☑️ Registro diario de tomas")
    opts = patient_options()
    if not opts:
        st.info("Primero registra un participante.")
    else:
        who_label = st.selectbox("Selecciona al participante", list(opts.keys()))
        pid = opts[who_label]
        person_meds = meds[meds["paciente_id"].astype(str) == str(pid)]
        if person_meds.empty:
            st.info("Este participante todavía no tiene medicamentos registrados.")
        else:
            st.write("Selecciona el estado de cada medicamento para hoy. El registro no modifica el tratamiento.")
            for _, med in person_meds.iterrows():
                with st.container(border=True):
                    col1,col2,col3 = st.columns([3,2,2])
                    col1.markdown(f"**{med['medicamento']}**")
                    col1.caption(f"{med['dosis']} · {med['hora']}")
                    state = col2.selectbox("Estado", ["Pendiente","Tomado","No tomado"], key=f"state_{pid}_{med['id']}_{date.today()}")
                    if col3.button("Guardar", key=f"save_{pid}_{med['id']}"):
                        takes = takes[~((takes["fecha"].astype(str)==str(date.today())) & (takes["paciente_id"].astype(str)==str(pid)) & (takes["medicamento_id"].astype(str)==str(med["id"])))]
                        new = pd.DataFrame([{"fecha":str(date.today()),"paciente_id":pid,"medicamento_id":str(med["id"]),"medicamento":med["medicamento"],"estado":state}])
                        takes = pd.concat([takes,new], ignore_index=True)
                        save_csv(takes, TAKES_FILE)
                        st.success("Registro guardado.")
        st.subheader("Recordatorio del día")
        st.info("Revisa los horarios registrados y sigue siempre las indicaciones de tu receta. Si olvidaste una dosis, consulta las instrucciones de tu profesional de salud o farmacéutico; no dupliques dosis por tu cuenta.")

elif page == "Citas":
    st.title("📅 Seguimiento de consultas")
    opts = patient_options()
    if not opts:
        st.info("Primero registra un participante.")
    else:
        with st.form("appt_form", clear_on_submit=True):
            who = st.selectbox("Participante", list(opts.keys()))
            ap_date = st.date_input("Fecha de la cita", value=date.today())
            ap_time = st.time_input("Hora", value=time(9,0))
            reason = st.text_input("Motivo de la consulta")
            save = st.form_submit_button("Registrar cita", type="primary")
            if save:
                new = pd.DataFrame([{"paciente_id":opts[who],"fecha":str(ap_date),"hora":ap_time.strftime("%H:%M"),"motivo":reason,"estado":"Pendiente"}])
                appts = pd.concat([appts,new], ignore_index=True)
                save_csv(appts, APPTS_FILE)
                st.success("Cita registrada.")
        st.subheader("Citas")
        if not appts.empty:
            view = appts.merge(patients[["id","nombre"]], left_on="paciente_id", right_on="id", how="left")
            st.dataframe(view[["nombre","fecha","hora","motivo","estado"]], use_container_width=True, hide_index=True)
        else:
            st.caption("Todavía no hay citas registradas.")

elif page == "Educación para la salud":
    st.title("📚 Aprende sobre tu salud")
    st.write("Información general en lenguaje sencillo. Las decisiones de diagnóstico y tratamiento corresponden al personal de salud.")
    with st.expander("Diabetes mellitus tipo 2", expanded=True):
        st.write("La diabetes tipo 2 es una enfermedad crónica en la que la glucosa en sangre se mantiene elevada porque el organismo no utiliza adecuadamente la insulina o no produce la cantidad suficiente.")
        st.markdown("- Mantén tus consultas de seguimiento.\n- Sigue el plan de alimentación y actividad física acordado con tu equipo de salud.\n- Utiliza tus medicamentos exactamente como fueron prescritos.\n- Pregunta si no entiendes una indicación.")
    with st.expander("Hipertensión arterial"):
        st.write("La hipertensión es la elevación persistente de la presión arterial. Muchas personas no presentan síntomas, por lo que es importante acudir a las mediciones y consultas indicadas.")
        st.markdown("- Acude a controles de presión arterial.\n- Sigue el tratamiento prescrito aunque te sientas bien.\n- Conversa con el personal de salud sobre alimentación, actividad física y consumo de sal.\n- No suspendas medicamentos por cuenta propia.")
    with st.expander("¿Qué hacer si tengo dificultades para continuar?"):
        st.markdown("- Si el medicamento es costoso, comenta la situación con tu clínica o profesional de salud.\n- Si el transporte o el horario laboral dificulta acudir, pregunta por alternativas de seguimiento.\n- Si las indicaciones no son claras, solicita que te las expliquen con palabras sencillas.\n- Informa al equipo de salud si tienes efectos adversos o dudas.")
    st.warning("La información educativa no sustituye una valoración médica. No inicies, suspendas ni cambies medicamentos o dosis sin consultar al profesional tratante.")

elif page == "Panel de seguimiento":
    st.title("📊 Panel de seguimiento del equipo")
    st.caption("Indicadores inspirados en el piloto de cuatro semanas descrito en el cronograma.")
    p1,p2,p3,p4 = st.columns(4)
    p1.metric("Participantes", len(patients))
    p2.metric("Registros de tomas", len(takes))
    p3.metric("Citas registradas", len(appts))
    responded = int(takes["estado"].astype(str).str.lower().isin(["tomado","no tomado"]).sum()) if not takes.empty else 0
    p4.metric("Registros respondidos", responded)
    if not takes.empty:
        st.subheader("Resumen de tomas")
        summary = takes.groupby("estado").size().reset_index(name="registros")
        st.bar_chart(summary.set_index("estado"))
        total = len(takes)
        taken = int(takes["estado"].astype(str).str.lower().eq("tomado").sum())
        st.metric("Proporción de tomas registradas como tomadas", f"{(taken/total*100):.1f}%" if total else "—")
        st.caption("Este porcentaje describe los registros capturados, no demuestra por sí solo adherencia clínica.")
    st.subheader("Registrar barrera o comentario")
    opts = patient_options()
    if opts:
        with st.form("note_form", clear_on_submit=True):
            who = st.selectbox("Participante", list(opts.keys()))
            barrier = st.selectbox("Barrera identificada", ["Costo de medicamentos","Transporte","Horario laboral","No comprende indicaciones","Creencias o desconfianza","Falta de seguimiento","Otra"])
            note = st.text_area("Comentario breve (evita incluir datos clínicos identificables)")
            responsible = st.text_input("Responsable del seguimiento")
            save = st.form_submit_button("Guardar seguimiento", type="primary")
            if save:
                new = pd.DataFrame([{"fecha":str(date.today()),"paciente_id":opts[who],"barrera":barrier,"nota":note,"responsable":responsible}])
                notes = pd.concat([notes,new], ignore_index=True)
                save_csv(notes, NOTES_FILE)
                st.success("Comentario guardado.")
    if not notes.empty:
        st.subheader("Barreras y comentarios registrados")
        view = notes.merge(patients[["id","nombre"]], left_on="paciente_id", right_on="id", how="left")
        st.dataframe(view[["fecha","nombre","barrera","nota","responsable"]], use_container_width=True, hide_index=True)

st.divider()
st.caption("Acompaña Salud · Prototipo académico. No sustituye consultas, diagnósticos ni indicaciones del personal médico. Utiliza datos ficticios para demostraciones.")

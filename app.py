import streamlit as st
import pandas as pd
import os
import re
import random
import calendar
import requests
import json
import zipfile
import io
import hashlib
import unicodedata
from datetime import date, datetime, timedelta
from datetime import timezone as _tz

# Hora de Venezuela (UTC-4, sin horario de verano).
ZONA_VE = _tz(timedelta(hours=-4))
def ahora_ve():
    return datetime.now(ZONA_VE).replace(tzinfo=None)
def hoy_ve():
    return ahora_ve().date()

# ==============================================================================
# 1. CONFIGURACIÓN Y DISEÑO UI/UX
# ==============================================================================
st.set_page_config(page_title="Gestión Streaming Premium", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');
        @import url('https://fonts.googleapis.com/icon?family=Material+Icons');
        
        html, body, p, span, div, label, input, textarea, select, button {
            font-family: 'Inter', sans-serif;
        }
        
        h1, h2, h3, [data-testid="stMetricValue"] {
            font-family: 'Space Grotesk', sans-serif !important;
        }

        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        
        .stApp {
            background: radial-gradient(circle at 50% 0%, #1f1a45 0%, #0a0919 80%) !important;
            color: #f1f1f4 !important;
        }

        [data-testid="stSidebar"] {
            background-color: #0d0c20 !important;
            border-right: 1px solid rgba(255, 255, 255, 0.04) !important;
            box-shadow: 4px 0 24px rgba(0, 0, 0, 0.25) !important;
        }
        
        h1 {
            background: linear-gradient(135deg, #8B5CF6 0%, #3B82F6 100%);
            -webkit-background-clip: text;
            -webkit-background-color: transparent;
            -webkit-text-fill-color: transparent;
            font-weight: 800 !important;
            letter-spacing: -0.5px !important;
            margin-bottom: 1.5rem !important;
        }
        
        h2 { font-weight: 700 !important; color: #ffffff !important; }

        div[data-testid="stForm"] {
            background-color: #17152e !important;
            border: 1px solid rgba(255, 255, 255, 0.05) !important;
            border-radius: 16px !important;
            padding: 1.1rem 1.3rem !important;
            box-shadow: 0 6px 20px rgba(0, 0, 0, 0.22) !important;
            margin-bottom: 0.8rem !important;
        }

        div[data-testid="stMetric"] {
            background: rgba(255, 255, 255, 0.02) !important;
            border: 1px solid rgba(255, 255, 255, 0.05) !important;
            border-radius: 14px !important;
            padding: 0.7rem 1rem !important;
            transition: all 0.3s ease !important;
            border-left: 3px solid #8B5CF6 !important;
        }
        
        div[data-testid="stMetric"]:hover {
            border-color: rgba(139, 92, 246, 0.35) !important;
            background: rgba(255, 255, 255, 0.03) !important;
            transform: translateY(-2px);
        }

        div[data-testid="stMetricLabel"] > div {
            color: #cfd3da !important;
            font-size: 0.78rem !important;
            text-transform: none !important;
            font-weight: 600 !important;
        }

        div[data-testid="stMetricValue"] {
            font-size: 1.45rem !important;
            font-weight: 700 !important;
            color: #ffffff !important;
        }

        .stButton > button {
            border-radius: 10px !important;
            padding: 0.45rem 1.1rem !important;
            font-weight: 600 !important;
            transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
        }
        
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #8B5CF6 0%, #3B82F6 100%) !important;
            color: #ffffff !important;
            border: none !important;
        }
        
        .stButton > button[kind="primary"]:hover {
            box-shadow: 0 0 25px rgba(139, 92, 246, 0.5) !important;
            transform: translateY(-2px) !important;
        }
        
        .stButton > button[kind="secondary"] {
            background-color: #221f40 !important;
            color: #ffffff !important;
            border: 1px solid rgba(255, 255, 255, 0.08) !important;
        }
        
        .stButton > button[kind="secondary"]:hover {
            background-color: #2d2a52 !important;
            border-color: rgba(255, 255, 255, 0.25) !important;
            transform: translateY(-2px) !important;
        }

        .stTextInput > div > div > input, .stTextArea > div > div > textarea,
        .stSelectbox > div > div > div, .stNumberInput > div > div > input {
            border-radius: 10px !important;
            border: 1px solid #2a2750 !important;
            background-color: #17152e !important;
            color: #ffffff !important;
        }
        
        .stTextInput > div > div > input:focus, .stTextArea > div > div > textarea:focus {
            border-color: #8B5CF6 !important; box-shadow: 0 0 0 1px #8B5CF6 !important;
        }

        pre {
            border-radius: 12px !important;
            background-color: #0c0b1c !important;
            border: 1px solid #26234a !important;
            padding: 1.2rem !important;
        }

        div[data-testid="stAlert"] {
            border-radius: 14px !important;
            border: none !important;
            background-color: #1b1932 !important;
        }
        .block-container { padding-top: 2.2rem !important; max-width: 1300px !important; }

        /* Menú lateral tipo app */
        [data-testid="stSidebar"] div[role="radiogroup"] { gap: 4px !important; }
        [data-testid="stSidebar"] div[role="radiogroup"] label {
            padding: 0.7rem 0.9rem !important;
            border-radius: 10px !important;
            width: 100% !important;
            cursor: pointer !important;
            border-left: 3px solid transparent !important;
            transition: background 0.2s ease !important;
        }
        [data-testid="stSidebar"] div[role="radiogroup"] label:hover {
            background: rgba(139, 92, 246, 0.12) !important;
        }
        [data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child { display: none !important; }
        [data-testid="stSidebar"] div[role="radiogroup"] label p { font-weight: 500 !important; font-size: 0.95rem !important; }
        [data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
            background: linear-gradient(135deg, rgba(139, 92, 246, 0.28), rgba(59, 130, 246, 0.18)) !important;
            border-left: 3px solid #8B5CF6 !important;
        }
        [data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p { color: #ffffff !important; font-weight: 600 !important; }

        .marca-lateral { padding: 0.4rem 0.4rem 1.2rem 0.4rem; margin-bottom: 0.8rem; border-bottom: 1px solid rgba(255,255,255,0.06); }
        .marca-lateral .nombre { font-family: 'Space Grotesk', sans-serif; font-size: 1.25rem; font-weight: 700; color: #ffffff; }
        .marca-lateral .sub { font-size: 0.8rem; color: #9a98c0; margin-top: 2px; }
        .caja-tasa { background: rgba(139, 92, 246, 0.1); border: 1px solid rgba(139, 92, 246, 0.25); border-radius: 12px; padding: 0.8rem 1rem; margin: 1rem 0 0.8rem 0; }
        .caja-tasa .et { font-size: 0.75rem; color: #9a98c0; }
        .caja-tasa .val { font-family: 'Space Grotesk', sans-serif; font-size: 1.3rem; font-weight: 700; color: #ffffff; }

        /* Tablas más limpias */
        [data-testid="stTable"] table { border-collapse: collapse !important; width: 100% !important; }
        [data-testid="stTable"] th { background: #17152e !important; color: #a9a7cf !important; font-weight: 600 !important; text-align: left !important; padding: 0.7rem 0.9rem !important; border-bottom: 1px solid #2a2750 !important; }
        [data-testid="stTable"] td { padding: 0.65rem 0.9rem !important; border-bottom: 1px solid rgba(255,255,255,0.04) !important; }
        [data-testid="stTable"] tr:hover td { background: rgba(139, 92, 246, 0.06) !important; }

        hr { border-color: rgba(255, 255, 255, 0.05) !important; margin: 1.1rem 0 !important; }
    
        /* Contraste: texto claro y legible en celular y tablet (también con tema claro del equipo) */
        html { color-scheme: dark; }
        [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] *, .stCaption, small {
            color: #d3d6de !important; opacity: 1 !important;
        }
        [data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label, label, [data-testid="stMetricLabel"], [data-testid="stMetricLabel"] * {
            color: #e4e6ee !important; opacity: 1 !important;
        }
        [data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li, [data-testid="stText"] {
            color: #f1f1f4;
        }
        [data-testid="stExpander"] summary, [data-testid="stExpander"] summary * { color: #f1f1f4 !important; }
        button[role="tab"], button[role="tab"] * { color: #d3d6de !important; }
        button[role="tab"][aria-selected="true"], button[role="tab"][aria-selected="true"] * { color: #ffffff !important; }
        [data-testid="stSidebar"] * { color: #e4e6ee; }
    </style>
""", unsafe_allow_html=True)

# ==============================================================================
# CONTRASEÑA DE ACCESO
# ==============================================================================
def verificar_acceso():
    clave_app = st.secrets.get("APP_PASSWORD", "")
    if not clave_app:
        return
    if st.session_state.get("autenticado"):
        return
    st.title("🔒 Acceso privado")
    with st.form("form_login"):
        pw = st.text_input("Contraseña", type="password")
        if st.form_submit_button("Entrar", type="primary"):
            if pw == clave_app:
                st.session_state.autenticado = True
                st.rerun()
            else:
                st.error("Contraseña incorrecta")
    st.stop()

verificar_acceso()

# ==============================================================================
# 2. SISTEMA DE BASE DE DATOS ULTRA-LIGERO
# ==============================================================================
COLUMNAS_INV = ["Plataforma", "Correo", "Clave", "Perfil_Pantalla", "PIN", "Estado", "Fecha_Pago", "IP_Region", "Costo_Matriz"]
PLAT_CORREO_CLIENTE = ("SPOTIFY", "CANVA")

COLUMNAS_CLI = ["Cliente", "Telefono", "Plataforma", "Correo", "Perfil_Pantalla", "Fecha_Inicio", "Fecha_Corte", "Metodo_Pago", "Monto", "Clave_Spotify", "Estado_Servicio", "Fecha_Congelamiento", "Meses_Contratados"]
COLUMNAS_PRE = ["Plataforma", "Costo_Matriz", "Precio_Venta_Perfil"]
COLUMNAS_PAG = ["Fecha", "Cliente", "Plataforma", "Correo", "Perfil_Pantalla", "Monto", "Metodo_Pago", "Meses", "Tipo"]
COLUMNAS_HIS = ["Correo_Cliente", "Cuenta_Matriz", "Fecha"] # HISTORIAL SPOTIFY
ARCHIVO_PLANTILLAS = "plantillas.json"
COLUMNAS_PLA = ["Clave", "Texto"]

PLANTILLAS_DEFECTO = {
    "cobro": "¡Hola [cliente]! 👋 Paso por acá para recordarte que tus servicios están próximos a vencer:\n\n[servicios]\n*Total a transferir:* $[monto_usd] USD o su equivalente **[monto_bs] Bs**.\n\nMe avisas al realizar el pago para mantener tus pantallas activas sin interrupciones. ¡Muchas gracias! ✨",
    "cotizacion": "¡Hola! Aquí tienes el desglose y la cuenta de tus servicios:\n\n[servicios]\n💰 *Total:* $[monto_usd] USD / *[monto_bs] Bs*\n\n👇 *Puedes realizar tu pago móvil a cualquiera de estas cuentas:* \n\n*Monto a transferir = [monto_bs] bs*",
    "venta": "Plataforma: [plataforma]\n*Correo*: [correo]\n*Clave*: [clave]\n*Perfil*: [perfil] PIN: [pin]\n\n*Vence el*: [fecha_corte]",
    "codigos": "🔑 *Códigos de acceso de [plataformas]*\nPágina: [pagina]\nUsuario: [usuario]\nClave: [clave]",
    "soporte": "¡Hola! Para solucionar tu inconveniente rápidamente y que sigas disfrutando sin pausas, te he migrado a una pantalla nueva limpia. Aquí tienes los datos actualizados:\n\nPlataforma: [plataforma]\n*Correo*: [correo]\n*Clave*: [clave]\n*Perfil*: [perfil] PIN: [pin]\n\n*Nota: Tu fecha de corte mensual se mantiene igual ([fecha_corte]).*"
}

def get_headers():
    key = st.secrets["SUPABASE_KEY"]
    return {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Prefer": "return=minimal"
    }

def get_headers_get():
    key = st.secrets["SUPABASE_KEY"]
    return {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json"
    }

def to_float(val):
    try:
        if pd.isna(val) or val == "" or val is None:
            return 0.0
        return float(str(val).replace(',', '.').replace('$', '').strip())
    except:
        return 0.0

@st.cache_data(ttl=60, show_spinner=False)
def _leer_tabla_cache(tabla, columnas):
    url = f"{st.secrets['SUPABASE_URL']}/rest/v1/{tabla}?select=*"
    res = requests.get(url, headers=get_headers_get(), timeout=10)
    if res.status_code != 200:
        raise Exception("Error leyendo tabla")
    df = pd.DataFrame(res.json())
    if df.empty:
        return pd.DataFrame(columns=columnas).astype(str)
    for col in columnas:
        if col not in df.columns:
            df[col] = ""
    return df[columnas].astype(str).fillna("")

def leer_tabla(tabla, columnas):
    try:
        return _leer_tabla_cache(tabla, columnas)
    except:
        pass
    return pd.DataFrame(columns=columnas).astype(str)

def guardar_tabla(tabla, df, columnas):
    try:
        url_del = f"{st.secrets['SUPABASE_URL']}/rest/v1/{tabla}?{columnas[0]}=not.eq.VALOR_INEXISTENTE"
        r_del = requests.delete(url_del, headers=get_headers(), timeout=10)
        if r_del.status_code >= 300:
            st.error(f"Error al borrar en {tabla}: {r_del.status_code} - {r_del.text}")
            st.cache_data.clear()
            return

        if not df.empty:
            df_clean = df[columnas].fillna("").astype(str)
            records = df_clean.to_dict(orient="records")
            url_ins = f"{st.secrets['SUPABASE_URL']}/rest/v1/{tabla}"
            r_ins = requests.post(url_ins, headers=get_headers(), json=records, timeout=10)
            if r_ins.status_code >= 300:
                st.error(f"Error al guardar en {tabla}: {r_ins.status_code} - {r_ins.text}")
    except Exception as e:
        st.error(f"Error de conexión: {e}")
    st.cache_data.clear()
    if tabla == "clientes":
        _sync_tras_guardar()

def agregar_filas(tabla, df, columnas):
    try:
        if not df.empty:
            df_clean = df[columnas].fillna("").astype(str)
            records = df_clean.to_dict(orient="records")
            url_ins = f"{st.secrets['SUPABASE_URL']}/rest/v1/{tabla}"
            r = requests.post(url_ins, headers=get_headers(), json=records, timeout=10)
            if r.status_code >= 300:
                st.error(f"Error al guardar en {tabla}: {r.status_code} - {r.text}")
                st.cache_data.clear()
                return False
    except Exception as e:
        st.error(f"Error insertando: {e}")
        st.cache_data.clear()
        return False
    st.cache_data.clear()
    if tabla == "clientes":
        _sync_tras_guardar()
    return True

# --- HISTORIAL SPOTIFY (Guardado Silencioso) ---
def registrar_historial_spotify(correo_cliente, cuenta_matriz):
    if not correo_cliente or not cuenta_matriz: 
        return
    df_his = pd.DataFrame([{
        "Correo_Cliente": str(correo_cliente).lower().strip(), 
        "Cuenta_Matriz": str(cuenta_matriz).lower().strip(), 
        "Fecha": str(hoy_ve())
    }])
    try:
        url_ins = f"{st.secrets['SUPABASE_URL']}/rest/v1/historial_spotify"
        requests.post(url_ins, headers=get_headers(), json=df_his.to_dict(orient="records"), timeout=5)
    except:
        pass

def obtener_tasa_binance():
    url = "https://p2p.binance.com/bapi/c2c/v2/friendly/c2c/adv/search"
    headers = {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}
    data = {"asset": "USDT", "fiat": "VES", "merchantCheck": False, "page": 1, "rows": 5, "tradeType": "BUY"}
    try:
        response = requests.post(url, headers=headers, json=data, timeout=5)
        if response.status_code == 200:
            res_json = response.json()
            anuncios = res_json.get("data", [])
            if len(anuncios) >= 4:
                return round(float(anuncios[3]["adv"]["price"]) * 1.01, 2)
    except: pass
    return None

@st.cache_data(ttl=1800, show_spinner=False)
def tasa_binance_cache():
    t = obtener_tasa_binance()
    if t is None:
        raise Exception("Sin tasa") 
    return t

# --- LÓGICA DE TIEMPOS (Meses o Días) ---
DURACIONES_OPCIONES = ["1 Mes", "2 Meses", "3 Meses", "4 Meses", "5 Meses", "6 Meses", "1 Año", "7 Días", "15 Días", "21 Días"]

def sumar_meses(fecha_obj, meses):
    mes = fecha_obj.month - 1 + int(meses)
    anio = fecha_obj.year + mes // 12
    mes = mes % 12 + 1
    dia = min(fecha_obj.day, calendar.monthrange(anio, mes)[1])
    return date(anio, mes, dia)

def obtener_multiplicador_y_fecha(duracion_str, f_base=None):
    if f_base is None: 
        f_base = hoy_ve()
        
    if isinstance(duracion_str, (int, float)):
        return float(duracion_str), sumar_meses(f_base, int(duracion_str) if duracion_str >= 1 else 1)
        
    duracion_str = str(duracion_str)
    if "Mes" in duracion_str or "Año" in duracion_str:
        m_num = 12 if "Año" in duracion_str else int(duracion_str.split()[0])
        return float(m_num), sumar_meses(f_base, m_num)
    elif "Días" in duracion_str:
        d_num = int(duracion_str.split()[0])
        return round(d_num / 30.0, 4), f_base + timedelta(days=d_num)
    return 1.0, sumar_meses(f_base, 1)

def registrar_pagos(lista):
    if not lista:
        return True
    ok = agregar_filas("pagos", pd.DataFrame(lista), COLUMNAS_PAG)
    if not ok:
        st.session_state.error_pagos = "⚠️ La venta se guardó, pero NO se pudo anotar en el historial de pagos."
    return ok
    DIAS_CICLO_MATRIZ = 31
DIAS_AVISO_MATRIZ = 3

def costo_con_extras(df_inv, plataforma, correo, costo_base):
    ext = df_inv[(df_inv["Plataforma"] == plataforma) & (df_inv["IP_Region"] == f"EXTRA de {correo}")].drop_duplicates(subset=["Correo"])
    c_ext = sum([to_float(x) for x in ext["Costo_Matriz"]])
    return to_float(costo_base) + c_ext, c_ext, len(ext)

def clave_nombre(n):
    t = unicodedata.normalize("NFKD", str(n))
    t = "".join(ch for ch in t if not unicodedata.combining(ch))
    return " ".join(t.casefold().split())

def nombre_canonico(df_otros, nuevo):
    nuevo = " ".join(str(nuevo).split())
    if df_otros.empty:
        return nuevo, False
    k = clave_nombre(nuevo)
    coinciden = df_otros[df_otros["Cliente"].apply(clave_nombre) == k]["Cliente"]
    if coinciden.empty:
        return nuevo, False
    if nuevo in coinciden.values:
        return nuevo, True
    return coinciden.value_counts().index[0], True

def telefono_de(df_cli_actual):
    tels = [str(t) for t in df_cli_actual["Telefono"].tolist()]
    for t in tels:
        if sum(ch.isdigit() for ch in t) >= 7:
            return t
    return tels[0] if tels else ""

def enlace_whatsapp(telefono, mensaje):
    d = "".join(ch for ch in str(telefono) if ch.isdigit())
    if d.startswith("00"):
        d = d[2:]
    elif d.startswith("0") and len(d) == 11:
        d = "58" + d[1:]
    if len(d) < 8:
        return ""
    from urllib.parse import quote
    return f"https://wa.me/{d}?text={quote(mensaje)}"

# WA Link en HTML para Crisis Masiva
def link_wa_html(telefono, mensaje, etiqueta="💬 Enviar aviso"):
    url = enlace_whatsapp(telefono, mensaje)
    if not url: return "<span style='color:gray; font-size:12px;'>⚠️ Sin teléfono</span>"
    return f"<a href='{url}' target='_blank' style='background-color:#25D366;color:white;padding:4px 8px;border-radius:6px;text-decoration:none;font-weight:600;font-size:13px;'>{etiqueta}</a>"

def mostrar_envios(clave_estado, etiqueta_btn, key_limpiar, texto_boton):
    """Lista de clientes a avisar. Con teléfono: botón de WhatsApp. Sin teléfono: el mensaje listo para copiar.
    La lista se queda en pantalla hasta que pulses el botón de limpiar (no desaparece al tocar otra cosa)."""
    envios = st.session_state.get(clave_estado) or []
    for n_e, e in enumerate(envios):
        if enlace_whatsapp(e["telefono"], e["msg"]):
            st.markdown(f"• {e['cliente']} " + link_wa_html(e["telefono"], e["msg"], etiqueta_btn), unsafe_allow_html=True)
        else:
            with st.expander(f"• {e['cliente']} ⚠️ sin teléfono: copiar mensaje"):
                st.code(e["msg"], language="markdown")
    if envios:
        st.button(texto_boton, key=key_limpiar, on_click=lambda: st.session_state.pop(clave_estado, None))

def tarjeta():
    try:
        return st.container(border=True)
    except TypeError:
        return st.container()

def etiqueta_cobro(r):
    d = r["dias"]
    ic = "🔴" if d < 0 else ("🟡" if d == 0 else "🔵")
    cuando = f"hace {abs(d)} d" if d < 0 else ("hoy" if d == 0 else f"en {d} d")
    return f"{ic} {r['cli']} · {r['n']} serv. · ${r['total']:.2f} · {cuando}"

def _n(x):
    return " ".join(str(x).split()).casefold()

def buscar_fila_inv(df_inv, fila_cli):
    if df_inv.empty:
        return None
    m = df_inv[df_inv["Plataforma"].map(_n) == _n(fila_cli["Plataforma"])]
    if fila_cli["Plataforma"] in PLAT_CORREO_CLIENTE:
        m = m[m["Perfil_Pantalla"].map(_n) == _n(fila_cli["Perfil_Pantalla"])]
    else:
        m = m[(m["Correo"].map(_n) == _n(fila_cli["Correo"])) & (m["Perfil_Pantalla"].map(_n) == _n(fila_cli["Perfil_Pantalla"]))]
    if m.empty:
        return None
    ocup = m[m["Estado"] == "Ocupado"]
    return (ocup if not ocup.empty else m).index[0]

def pantallas_duplicadas(df_inv):
    grupos = {}
    for i, r in df_inv.iterrows():
        if r["Plataforma"] in PLAT_CORREO_CLIENTE:
            continue
        grupos.setdefault((_n(r["Plataforma"]), _n(r["Correo"]), _n(r["Perfil_Pantalla"])), []).append(i)
    return [v for v in grupos.values() if len(v) > 1]

def limpiar_duplicados(df_inv, df_cli):
    usados = set()
    for _, rc in df_cli.iterrows():
        if rc["Plataforma"] in PLAT_CORREO_CLIENTE:
            continue
        usados.add((_n(rc["Plataforma"]), _n(rc["Correo"]), _n(rc["Perfil_Pantalla"])))
    orden = {"🔴 En Revisión": 0, "Ocupado": 1, "Disponible": 2}
    quitar = []
    for grupo in pantallas_duplicadas(df_inv):
        f0 = df_inv.loc[grupo[0]]
        clave_g = (_n(f0["Plataforma"]), _n(f0["Correo"]), _n(f0["Perfil_Pantalla"]))
        if clave_g in usados:
            ocup = [i for i in grupo if df_inv.at[i, "Estado"] == "Ocupado"]
            quedar = ocup[0] if ocup else grupo[0]
            df_inv.at[quedar, "Estado"] = "Ocupado"
        else:
            quedar = sorted(grupo, key=lambda i: (orden.get(df_inv.at[i, "Estado"], 2), i))[0]
        quitar += [i for i in grupo if i != quedar]
    return df_inv.drop(index=quitar), len(quitar)

def matriz_de_servicio(df_inv, fila_cli):
    plat = fila_cli["Plataforma"]
    if plat in PLAT_CORREO_CLIENTE:
        i = buscar_fila_inv(df_inv, fila_cli)
        return plat, (df_inv.loc[i, "Correo"] if i is not None else None)
    return plat, fila_cli["Correo"]

def pantallas_huerfanas(df_inv, df_cli):
    usados = set()
    for _, r in df_cli.iterrows():
        i = buscar_fila_inv(df_inv, r)
        if i is not None:
            usados.add(i)
    filas, idxs = [], []
    for i, r in df_inv.iterrows():
        est = r["Estado"]
        if est == "Ocupado" and i not in usados:
            motivo = "Está Ocupada pero ningún cliente la tiene"
        elif est not in ("Disponible", "Ocupado", "🔴 En Revisión") and not es_reposo(est):
            motivo = f"Estado raro: '{est}'"
        else:
            continue
        filas.append({"Plataforma": r["Plataforma"], "Correo": r["Correo"], "Perfil_Pantalla": r["Perfil_Pantalla"], "Estado": est, "Motivo": motivo})
        idxs.append(i)
    return pd.DataFrame(filas, index=idxs) if filas else pd.DataFrame()

fragmento = st.fragment if hasattr(st, "fragment") else (lambda f: f)

def costo_catalogo(df_pre, producto):
    if df_pre is None or df_pre.empty:
        return 0.0
    m = df_pre[df_pre["Plataforma"].astype(str).str.upper().str.strip() == str(producto).upper().strip()]
    return to_float(m.iloc[0]["Costo_Matriz"]) if not m.empty else 0.0

def es_paquete(nombre):
    partes = str(nombre).upper().strip().rsplit(" ", 1)
    return len(partes) == 2 and partes[1].endswith("M") and partes[1][:-1].isdigit()

def precio_producto(df_pre, producto):
    if df_pre is None or df_pre.empty:
        return None
    m = df_pre[df_pre["Plataforma"].astype(str).str.upper().str.strip() == str(producto).upper().strip()]
    return to_float(m.iloc[0]["Precio_Venta_Perfil"]) if not m.empty else None

def precio_paquete(df_pre, producto, meses):
    return precio_producto(df_pre, f"{producto} {int(meses)}M")

def es_spotify_con_correo_cliente(fila_cli):
    return fila_cli["Plataforma"] in PLAT_CORREO_CLIENTE and str(fila_cli["Perfil_Pantalla"]) == str(fila_cli["Correo"])

def liberar_al_cortar(df_inv, i_inv, fila_cli):
    # En Spotify/Canva el cupo queda "por limpiar" con el correo del cliente a la vista, hasta que lo saques del plan.
    # Se guarda también la clave del cliente (en el campo PIN, que en Spotify no se usa) para poder entrar a su cuenta y salirlo del plan.
    if es_spotify_con_correo_cliente(fila_cli):
        df_inv.at[i_inv, "PIN"] = str(fila_cli.get("Clave_Spotify", "") or "").strip() or "N/A"
    df_inv.at[i_inv, "Estado"] = "🔴 En Revisión"
    return "revision"

DIAS_REPOSO = 28   # días que reposa una cuenta con geobloqueo antes de volver a "Disponible"

def es_reposo(estado):
    return str(estado).startswith("En Reposo")

def fin_reposo(estado):
    """Fecha en que termina el reposo ('En Reposo hasta 2026-12-28'), o None si no tiene fecha."""
    m = re.search(r"(\d{4}-\d{2}-\d{2})", str(estado))
    if not m:
        return None
    try:
        return datetime.strptime(m.group(1), "%Y-%m-%d").date()
    except ValueError:
        return None

def estado_reposo(dias=DIAS_REPOSO):
    return f"En Reposo hasta {hoy_ve() + timedelta(days=dias)}"

def _filas_de_cuenta(df, i_ref):
    """Índices de todas las pantallas de la misma cuenta (misma plataforma y correo) que la fila i_ref."""
    plat, corr = _n(df.at[i_ref, "Plataforma"]), _n(df.at[i_ref, "Correo"])
    return [i for i in df.index if _n(df.at[i, "Plataforma"]) == plat and _n(df.at[i, "Correo"]) == corr]

def quitar_reposo_cuenta(df, i_ref):
    """Quita el reposo a TODA la cuenta: todas sus pantallas en reposo pasan a Disponible. Devuelve cuántas."""
    n = 0
    for i in _filas_de_cuenta(df, i_ref):
        if es_reposo(df.at[i, "Estado"]):
            df.at[i, "Estado"] = "Disponible"
            n += 1
    return n

def poner_reposo_cuenta(df, i_ref):
    """Manda a reposo TODA la cuenta: sus pantallas Disponibles (y la elegida) quedan en reposo. Las Ocupadas no se tocan."""
    est = estado_reposo()
    n = 0
    for i in _filas_de_cuenta(df, i_ref):
        if i == i_ref or df.at[i, "Estado"] == "Disponible":
            df.at[i, "Estado"] = est
            n += 1
    return n

def tabla_inventario_agrupada(df):
    """Tabla HTML del inventario donde las pantallas de una misma cuenta (plataforma + correo) comparten celdas combinadas:
    plataforma, correo, clave, fecha de pago, región, costo y estado (el estado solo se combina si es igual en toda la cuenta)."""
    import html as _html
    cols = ["Plataforma", "Correo", "Clave", "Perfil_Pantalla", "PIN", "Estado", "Fecha_Pago", "IP_Region", "Costo_Matriz"]
    combinables = {"Plataforma", "Correo", "Clave", "Estado", "Fecha_Pago", "IP_Region", "Costo_Matriz"}
    d = df.copy()
    d["_k"] = d["Plataforma"].map(_n) + "||" + d["Correo"].map(_n)
    filas = []
    for _, g in d.groupby("_k", sort=False):
        n = len(g)
        igual = {c: g[c].astype(str).nunique() == 1 for c in combinables}
        for pos, (_, r) in enumerate(g.iterrows()):
            tds = []
            for c in cols:
                if c in combinables and igual[c]:
                    if pos == 0:
                        tds.append(f'<td class="m" rowspan="{n}">{_html.escape(str(r[c]))}</td>')
                else:
                    tds.append(f"<td>{_html.escape(str(r[c]))}</td>")
            filas.append(f'<tr class="{"ini" if pos == 0 else ""}">' + "".join(tds) + "</tr>")
    cab = "".join(f"<th>{c}</th>" for c in cols)
    return ("""<style>
.inv-wrap{max-height:640px;overflow:auto;border:1px solid rgba(128,128,128,.35);border-radius:8px}
.inv-t{border-collapse:collapse;width:100%;font-size:.88rem}
.inv-t th{position:sticky;top:0;background:#26232f;color:#fff;text-align:left;padding:8px 10px;z-index:1;white-space:nowrap}
.inv-t td{padding:6px 10px;border-bottom:1px solid rgba(128,128,128,.25);white-space:nowrap}
.inv-t td.m{vertical-align:middle;background:rgba(128,128,128,.10);border-right:1px solid rgba(128,128,128,.25)}
.inv-t tr.ini td{border-top:2px solid rgba(128,128,128,.55)}
</style><div class="inv-wrap"><table class="inv-t"><thead><tr>""" + cab + "</tr></thead><tbody>" + "".join(filas) + "</tbody></table></div>")

def liberar_reposos_vencidos():
    """Pasa a 'Disponible' las cuentas cuyo reposo ya terminó. Devuelve cuántas liberó."""
    df = leer_tabla("inventario", COLUMNAS_INV)
    if df.empty:
        return 0
    n = 0
    for i, e in df["Estado"].items():
        f = fin_reposo(e) if es_reposo(e) else None
        if f and f <= hoy_ve():
            df.at[i, "Estado"] = "Disponible"
            n += 1
    if n:
        guardar_tabla("inventario", df, COLUMNAS_INV)
    return n

def meses_a_cobrar(fecha_corte, hoy, plan_meses=1):
    """Meses que debe pagar un servicio: los que su plan trae (1, 3...) o, si está vencido, los mínimos para quedar al día.
    Ej.: plan mensual vencido hace 38 días -> 1 mes lo deja vencido hace 8 días -> son 2 meses."""
    n = 1
    while n < 60 and sumar_meses(fecha_corte, n) <= hoy:
        n += 1
    return max(n, plan_meses)

def _producto_linea(fila, df_inv):
    i_inv = buscar_fila_inv(df_inv, fila)
    es_ext = i_inv is not None and str(df_inv.loc[i_inv, "IP_Region"]).startswith("EXTRA de ")
    return f"{fila['Plataforma']} EXTRA" if es_ext else fila["Plataforma"]

def precio_lista_linea(fila, meses, df_pre, df_inv):
    """Precio normal del catálogo para ese servicio y esos meses (None si no está en el catálogo)."""
    prod = _producto_linea(fila, df_inv)
    p_paq = precio_paquete(df_pre, prod, meses)
    if p_paq is not None:
        return p_paq
    p_base = precio_producto(df_pre, prod)
    return p_base * meses if p_base else None

def monto_linea(fila, meses, df_pre, df_inv):
    """Cuánto sugerir por un servicio durante `meses` meses.
    Si el cliente tiene un precio propio (distinto al del catálogo para su plan, por ejemplo un descuento), se sugiere ese mismo precio.
    Si no, el precio del catálogo."""
    m_plan = max(int(to_float(fila["Meses_Contratados"])), 1)
    guardado = to_float(fila["Monto"])
    tasa_cli = guardado / m_plan
    lista_plan = precio_lista_linea(fila, m_plan, df_pre, df_inv)
    if guardado > 0 and lista_plan is not None and abs(guardado - lista_plan) > 0.01:
        return tasa_cli * meses
    lista = precio_lista_linea(fila, meses, df_pre, df_inv)
    if lista is not None:
        return lista
    return tasa_cli * meses

def reasignar_servicio(df_c, df_inv, idx_c, nuevo_i, correo_cli, ant_revision):
    fila = df_c.loc[idx_c]
    i_old = buscar_fila_inv(df_inv, fila)
    spot_cli = es_spotify_con_correo_cliente(fila)
    if i_old is not None:
        df_inv.at[i_old, "Estado"] = "🔴 En Revisión" if ant_revision else "Disponible"
        if spot_cli:
            df_inv.at[i_old, "Perfil_Pantalla"] = "Cupo libre"
    df_inv.at[nuevo_i, "Estado"] = "Ocupado"
    if spot_cli:
        corr = str(correo_cli).strip() or str(fila["Correo"])
        df_inv.at[nuevo_i, "Perfil_Pantalla"] = corr
        df_c.at[idx_c, "Correo"] = corr
        df_c.at[idx_c, "Perfil_Pantalla"] = corr
    else:
        df_c.at[idx_c, "Correo"] = df_inv.at[nuevo_i, "Correo"]
        df_c.at[idx_c, "Perfil_Pantalla"] = df_inv.at[nuevo_i, "Perfil_Pantalla"]
    return df_c, df_inv

def cambiar_correo_spotify(df_c, df_inv, idx_c, nuevo_correo):
    fila = df_c.loc[idx_c]
    nuevo = str(nuevo_correo).strip()
    if not es_spotify_con_correo_cliente(fila) or not nuevo or nuevo == str(fila["Correo"]):
        return df_c, df_inv
    i_old = buscar_fila_inv(df_inv, fila)
    if i_old is not None:
        df_inv.at[i_old, "Perfil_Pantalla"] = nuevo
    df_c.at[idx_c, "Correo"] = nuevo
    df_c.at[idx_c, "Perfil_Pantalla"] = nuevo
    return df_c, df_inv

def actualizar_fecha_pago(plataforma, correo, nueva_fecha):
    df = leer_tabla("inventario", COLUMNAS_INV)
    df.loc[(df["Plataforma"] == plataforma) & (df["Correo"] == correo), "Fecha_Pago"] = str(nueva_fecha)
    df.loc[(df["Plataforma"] == plataforma) & (df["IP_Region"] == f"EXTRA de {correo}"), "Fecha_Pago"] = str(nueva_fecha)
    guardar_tabla("inventario", df, COLUMNAS_INV)

# Variables de Sesión
if 'pines_azar' not in st.session_state: st.session_state.pines_azar = [str(random.randint(1000, 9999)) for _ in range(50)]
if 'carrito' not in st.session_state: st.session_state.carrito = []
if 'ultima_actualizacion' not in st.session_state: st.session_state.ultima_actualizacion = datetime.min
if 'tasa_cambio' not in st.session_state: st.session_state.tasa_cambio = 40.00

ahora = ahora_ve()
if (ahora - st.session_state.ultima_actualizacion) > timedelta(minutes=30):
    st.session_state.ultima_actualizacion = ahora
    try:
        tasa_nueva = tasa_binance_cache() 
    except:
        tasa_nueva = None
    if tasa_nueva:
        st.session_state.tasa_cambio = tasa_nueva

def inicializar_archivos():
    df_pre = leer_tabla("precios", COLUMNAS_PRE)
    if df_pre.empty:
        df_default = pd.DataFrame([
            {"Plataforma": "NETFLIX", "Costo_Matriz": "9.00", "Precio_Venta_Perfil": "3.00"},
            {"Plataforma": "SPOTIFY", "Costo_Matriz": "5.00", "Precio_Venta_Perfil": "1.50"},
            {"Plataforma": "MAGIS TV", "Costo_Matriz": "8.00", "Precio_Venta_Perfil": "2.50"}
        ]).astype(str)
        agregar_filas("precios", df_default, COLUMNAS_PRE)

def cargar_plantillas_todas():
    res = dict(PLANTILLAS_DEFECTO)
    try:
        with open(ARCHIVO_PLANTILLAS, 'r', encoding='utf-8') as f:
            res.update({k: v for k, v in json.load(f).items() if str(v).strip()})
    except Exception:
        pass
    df_pl = leer_tabla("plantillas", COLUMNAS_PLA)
    for _, r_pl in df_pl.iterrows():
        if str(r_pl["Texto"]).strip():
            res[str(r_pl["Clave"])] = str(r_pl["Texto"])
    return res

def cargar_plantilla(tipo):
    return cargar_plantillas_todas().get(tipo, "")

def armar_mensaje_datos(plataforma, correo, clave, perfil, pin, fecha_corte):
    try:
        fc = pd.to_datetime(fecha_corte).strftime('%d/%m/%Y')
    except:
        fc = str(fecha_corte)
    cuerpo = cargar_plantilla("venta").replace("[plataforma]", str(plataforma)).replace("[correo]", str(correo)).replace("[clave]", str(clave)).replace("[perfil]", str(perfil)).replace("[pin]", str(pin)).replace("[fecha_corte]", fc)
    return "¡Hola! Aquí tienes tus datos de acceso actualizados:\n\n" + cuerpo

# ==============================================================================
# CONEXIÓN CON LA PÁGINA DE CÓDIGOS
# ==============================================================================
try:
    import psycopg2
except Exception:
    psycopg2 = None
import secrets as _secrets

PLAT_CODIGOS = ("NETFLIX", "DISNEY", "AMAZON", "PRIME")

def _cfg(nombre, defecto=""):
    try:
        v = st.secrets[nombre]
        return str(v).strip() if v is not None else defecto
    except Exception:
        return defecto

def codigos_configurado():
    return psycopg2 is not None and bool(_cfg("NEON_URL"))

def _neon():
    return psycopg2.connect(_cfg("NEON_URL"), connect_timeout=8)

def slug_usuario(nombre):
    base = unicodedata.normalize("NFKD", str(nombre))
    base = "".join(ch for ch in base if not unicodedata.combining(ch)).lower()
    base = "".join(ch for ch in base if ch.isalnum())
    return base or "cliente"

def _usuario_libre(base, usados):
    if base.lower() not in usados:
        return base
    n = 2
    while f"{base}{n}".lower() in usados:
        n += 1
    return f"{base}{n}"

def es_plataforma_codigos(plat):
    n = _n(plat)
    return any(k.lower() in n for k in PLAT_CODIGOS)

def calcular_codigos(df_cli):
    res = {}
    if df_cli is None or df_cli.empty:
        return res
    for _, r in df_cli.iterrows():
        if r["Estado_Servicio"] != "Activo" or not es_plataforma_codigos(r["Plataforma"]):
            continue
        correo = str(r["Correo"]).strip().lower()
        ref = clave_nombre(r["Cliente"])
        if "@" not in correo or not ref:
            continue
        d = res.setdefault(ref, {"nombre": str(r["Cliente"]).strip(), "correos": []})
        if correo not in d["correos"]:
            d["correos"].append(correo)
    for d in res.values():
        d["correos"].sort()
    return res

def _id_vendedor(cur):
    cur.execute("SELECT id FROM vendedores WHERE usuario=%s", (_cfg("CODIGOS_VENDEDOR", "juastin"),))
    fila = cur.fetchone()
    return fila[0] if fila else None

def sincronizar_codigos(df_cli, reiniciar=False):
    if not codigos_configurado():
        return False, "La conexión con la página de códigos no está configurada.", {}
    deseado = calcular_codigos(df_cli)
    conn = None
    try:
        conn = _neon()
        cur = conn.cursor()
        cur.execute("ALTER TABLE cuentas ADD COLUMN IF NOT EXISTS cliente_ref TEXT")
        vid = _id_vendedor(cur)
        if vid is None:
            conn.rollback()
            return False, f"No encontré al vendedor «{_cfg('CODIGOS_VENDEDOR', 'juastin')}» en la página de códigos.", {}
        borrados = 0
        if reiniciar:
            cur.execute("DELETE FROM cuentas WHERE vendedor_id=%s", (vid,))
            borrados = cur.rowcount if cur.rowcount and cur.rowcount > 0 else 0
        cur.execute("SELECT id, usuario_cliente, correos_permitidos, estado_pago, cliente_ref, vendedor_id FROM cuentas")
        filas = cur.fetchall()
        usados = {str(f[1]).lower() for f in filas}
        por_ref = {f[4]: f for f in filas if f[4] and f[5] == vid}
        creados = actualizados = suspendidos = 0
        for ref, d in deseado.items():
            correos_txt = ",".join(d["correos"])
            f = por_ref.get(ref)
            if f:
                if str(f[2] or "") != correos_txt or f[3] != 1:
                    cur.execute("UPDATE cuentas SET correos_permitidos=%s, estado_pago=1 WHERE id=%s", (correos_txt, f[0]))
                    actualizados += 1
            else:
                usuario = _usuario_libre(slug_usuario(d["nombre"]), usados)
                usados.add(usuario.lower())
                clave = "".join(str(_secrets.randbelow(10)) for _ in range(6))
                cur.execute(
                    "INSERT INTO cuentas (usuario_cliente, pass_cliente, vendedor_id, estado_pago, correos_permitidos, cliente_ref) VALUES (%s,%s,%s,%s,%s,%s)",
                    (usuario, clave, vid, 1, correos_txt, ref))
                creados += 1
        for ref, f in por_ref.items():
            if ref not in deseado and (str(f[2] or "").strip() or f[3] != 0):
                cur.execute("UPDATE cuentas SET correos_permitidos='', estado_pago=0 WHERE id=%s", (f[0],))
                suspendidos += 1
        conn.commit()
        resumen = {"creados": creados, "actualizados": actualizados, "suspendidos": suspendidos, "borrados": borrados}
        return True, f"Listo: {creados} creado(s), {actualizados} actualizado(s), {suspendidos} suspendido(s)" + (f", {borrados} borrado(s) antes de empezar" if reiniciar else "") + ".", resumen
    except Exception as e:
        try:
            if conn:
                conn.rollback()
        except Exception:
            pass
        return False, f"No pude conectar con la página de códigos: {e}", {}
    finally:
        try:
            if conn:
                conn.close()
        except Exception:
            pass

def _sync_tras_guardar():
    if not codigos_configurado():
        return
    try:
        df = leer_tabla("clientes", COLUMNAS_CLI)
        firma = json.dumps(calcular_codigos(df), sort_keys=True)
        if st.session_state.get("codigos_firma") == firma:
            return
        ok, msg, _ = sincronizar_codigos(df)
        if ok:
            st.session_state["codigos_firma"] = firma
        else:
            st.session_state["aviso_codigos"] = "⚠️ Página de códigos: " + msg + " Tu venta o cambio sí se guardó; usa «Sincronizar ahora» en Configuración."
    except Exception as e:
        st.session_state["aviso_codigos"] = f"⚠️ Página de códigos: {e}"

def codigos_renombrar(nombre_viejo, nombre_nuevo):
    if not codigos_configurado():
        return
    rv, rn = clave_nombre(nombre_viejo), clave_nombre(nombre_nuevo)
    if rv == rn:
        return
    conn = None
    try:
        conn = _neon()
        cur = conn.cursor()
        vid = _id_vendedor(cur)
        if vid is None:
            return
        cur.execute("SELECT 1 FROM cuentas WHERE vendedor_id=%s AND cliente_ref=%s", (vid, rn))
        if cur.fetchone():
            return
        cur.execute("UPDATE cuentas SET cliente_ref=%s WHERE vendedor_id=%s AND cliente_ref=%s", (rn, vid, rv))
        conn.commit()
    except Exception:
        pass
    finally:
        try:
            if conn:
                conn.close()
        except Exception:
            pass

def listar_codigos():
    if not codigos_configurado():
        return None
    conn = None
    try:
        conn = _neon()
        cur = conn.cursor()
        vid = _id_vendedor(cur)
        if vid is None:
            return None
        cur.execute("SELECT cliente_ref, usuario_cliente, pass_cliente, correos_permitidos, estado_pago FROM cuentas WHERE vendedor_id=%s AND cliente_ref IS NOT NULL ORDER BY usuario_cliente", (vid,))
        return cur.fetchall()
    except Exception:
        return None
    finally:
        try:
            if conn:
                conn.close()
        except Exception:
            pass

def credenciales_codigos(nombre_cliente):
    filas = listar_codigos()
    if not filas:
        return None
    ref = clave_nombre(nombre_cliente)
    for f in filas:
        if f[0] == ref:
            return f[1], f[2]
    return None

def nombres_plataformas_codigos(nombre_cliente, df_cli):
    ref = clave_nombre(nombre_cliente)
    orden, vistos = [], set()
    for _, r in df_cli.iterrows():
        if clave_nombre(r["Cliente"]) != ref or r["Estado_Servicio"] != "Activo" or not es_plataforma_codigos(r["Plataforma"]):
            continue
        p = str(r["Plataforma"]).upper()
        n = "Netflix" if "NETFLIX" in p else ("Disney" if "DISNEY" in p else "Amazon Prime")
        if n not in vistos:
            vistos.add(n)
            orden.append(n)
    if len(orden) <= 1:
        return "".join(orden)
    return ", ".join(orden[:-1]) + " y " + orden[-1]

def mensaje_acceso_codigos(nombre_cliente, df_cli=None):
    if not codigos_configurado():
        return ""
    if df_cli is None:
        df_cli = leer_tabla("clientes", COLUMNAS_CLI)
    if clave_nombre(nombre_cliente) not in calcular_codigos(df_cli):
        return ""
    cred = credenciales_codigos(nombre_cliente)
    if not cred:
        return ""
    url = _cfg("CODIGOS_URL")
    return cargar_plantilla("codigos").replace("[plataformas]", nombres_plataformas_codigos(nombre_cliente, df_cli)).replace("[pagina]", url or "").replace("[usuario]", str(cred[0])).replace("[clave]", str(cred[1])).strip()

def datos_acceso_servicio(df_inv, fila_cli):
    if es_spotify_con_correo_cliente(fila_cli):
        return fila_cli["Plataforma"], fila_cli["Correo"], fila_cli["Clave_Spotify"], fila_cli["Perfil_Pantalla"], "N/A"
    i = buscar_fila_inv(df_inv, fila_cli)
    if i is None:
        return None
    d = df_inv.loc[i]
    return d["Plataforma"], d["Correo"], d["Clave"], d["Perfil_Pantalla"], d["PIN"]

def mensaje_accesos_cliente(cli, df_srv, df_cli_all, df_inv):
    """Mensaje con los accesos de todos los servicios de un cliente (el mismo de 'Perdió datos'). Vacío si no hay datos."""
    partes, fechas = [], []
    for _, r in df_srv.iterrows():
        acc = datos_acceso_servicio(df_inv, r)
        if acc is None:
            continue
        try:
            f_txt = pd.to_datetime(r["Fecha_Corte"]).strftime('%d/%m/%Y')
        except Exception:
            f_txt = str(r["Fecha_Corte"])
        fechas.append(f_txt)
        partes.append(cargar_plantilla("venta").replace("[plataforma]", str(acc[0])).replace("[correo]", str(acc[1])).replace("[clave]", str(acc[2])).replace("[perfil]", str(acc[3])).replace("[pin]", str(acc[4])).replace("[fecha_corte]", f_txt).strip())
    if not partes:
        return ""
    if len(partes) > 1 and len(set(fechas)) == 1:
        partes = ["\n".join(ln for ln in p.split("\n") if fechas[0] not in ln).strip() for p in partes]
        partes.append(f"*Vence el*: {fechas[0]} (todos tus servicios)")
    cod = mensaje_acceso_codigos(cli, df_cli_all)
    return "¡Hola! Aquí tienes tus datos de acceso 🙌\n\n" + "\n\n".join(partes) + ("\n\n" + cod if cod else "")

inicializar_archivos()

# ==============================================================================
# 3. NAVEGACIÓN LATERAL
# ==============================================================================
st.sidebar.markdown("""
    <div class="marca-lateral">
        <div class="nombre">📺 Streaming Manager</div>
        <div class="sub">Gestión de cuentas y clientes</div>
    </div>
""", unsafe_allow_html=True)

if st.session_state.get("reposo_chequeo") != str(hoy_ve()):
    try:
        n_lib_rep = liberar_reposos_vencidos()
        st.session_state["reposo_chequeo"] = str(hoy_ve())
        if n_lib_rep:
            st.session_state["aviso_reposo"] = f"🛌 Terminó el reposo de {n_lib_rep} pantalla(s): ya están Disponibles para vender."
    except Exception:
        pass

menu = st.sidebar.radio(
    "Menú Principal", 
    ["📌 Panel Diario", "📦 Registrar Cuentas", "🛒 Vender Perfiles", "🗃️ Base de Datos", "💰 Finanzas", "🛠️ Soportes", "⚙️ Configuración"],
    key="nav_principal",
    label_visibility="collapsed"
)

st.sidebar.markdown(f"""
    <div class="caja-tasa">
        <div class="et">Tasa activa</div>
        <div class="val">{st.session_state.tasa_cambio:,.2f} Bs / USD</div>
    </div>
""", unsafe_allow_html=True)

if st.secrets.get("APP_PASSWORD", ""):
    if st.sidebar.button("🔒 Cerrar sesión", key="btn_logout", type="secondary"):
        st.session_state.autenticado = False
        st.rerun()

st.title("Panel Central de Cuentas")
st.caption(f"Hoy es {hoy_ve().strftime('%d/%m/%Y')} · {ahora_ve().strftime('%I:%M %p')} (hora de Venezuela)")
if "error_pagos" in st.session_state:
    st.error(st.session_state.pop("error_pagos"))

# ==============================================================================
# MÓDULO 0: PANEL DIARIO 
# ==============================================================================
if "aviso_codigos" in st.session_state:
    st.warning(st.session_state.pop("aviso_codigos"))

if menu == "📌 Panel Diario":
    st.header("Lo que tienes que hacer hoy 📝")
    hoy_pd = pd.Timestamp(hoy_ve())
    
    df_clientes_raw = leer_tabla("clientes", COLUMNAS_CLI)

    # CAMBIO: tarjetas de resumen arriba
    df_inv_res = leer_tabla("inventario", COLUMNAS_INV)
    act_res = df_clientes_raw[df_clientes_raw["Estado_Servicio"] == "Activo"].copy()
    if act_res.empty:
        act_res["Dias"] = 0
    else:
        act_res["Dias"] = (pd.to_datetime(act_res["Fecha_Corte"], errors="coerce") - hoy_pd).dt.days
    n_venc = act_res[act_res["Dias"] < 0]["Cliente"].nunique()
    n_hoy = act_res[act_res["Dias"] == 0]["Cliente"].nunique()
    n_prox = act_res[(act_res["Dias"] > 0) & (act_res["Dias"] <= 3)]["Cliente"].nunique()
    por_cobrar = sum([to_float(x) for x in act_res[act_res["Dias"] <= 3]["Monto"]])
    n_mat = 0
    total_mat = 0.0
    avisos_mat = []
    if not df_inv_res.empty:
        c_res = df_inv_res.drop_duplicates(subset=["Correo", "Plataforma"])
        c_res = c_res[~c_res["IP_Region"].str.startswith("EXTRA")].copy()
        c_res["Dias"] = (pd.to_datetime(c_res["Fecha_Pago"], errors="coerce") - hoy_pd).dt.days
        c_urg = c_res[c_res["Dias"] <= DIAS_AVISO_MATRIZ].sort_values("Dias")
        for _, r_m in c_urg.iterrows():
            tot_m, _, _ = costo_con_extras(df_inv_res, r_m["Plataforma"], r_m["Correo"], r_m["Costo_Matriz"])
            total_mat += tot_m
            d_m = int(r_m["Dias"])
            cuando = f"VENCIDA hace {abs(d_m)} días" if d_m < 0 else ("vence HOY" if d_m == 0 else f"vence en {d_m} días")
            avisos_mat.append(f"{r_m['Plataforma']} ({cuando})")
        n_mat = len(c_urg)

    n_pin = int((df_inv_res["Estado"] == "🔴 En Revisión").sum()) if not df_inv_res.empty else 0
    r1, r2, r3, r4, r5, r6 = st.columns(6)
    r1.metric("Clientes vencidos", n_venc)
    r2.metric("Cobran hoy", n_hoy)
    r3.metric("Próximos 3 días", n_prox)
    r4.metric("Por cobrar (USD)", f"${por_cobrar:,.2f}")
    r5.metric("Matrices por pagar", n_mat)
    r6.metric("PINs por cambiar", n_pin)

    if avisos_mat:
        st.warning(
            f"⚠️ **Cuentas matrices por pagar ({len(avisos_mat)}):** " + " · ".join(avisos_mat)
            + f"  \n**Total: ${total_mat:,.2f} | {total_mat * st.session_state.tasa_cambio:,.2f} Bs**"
        )

    if "aviso_corte" in st.session_state:
        st.success(st.session_state.pop("aviso_corte"))
    if "aviso_reposo" in st.session_state:
        st.success(st.session_state.pop("aviso_reposo"))
    cong_top = df_clientes_raw[df_clientes_raw["Estado_Servicio"] == "Congelado"]
    if not cong_top.empty:
        f_c_top = pd.to_datetime(cong_top["Fecha_Congelamiento"], errors="coerce")
        n_28 = int((f_c_top + pd.Timedelta(days=DIAS_REPOSO) <= hoy_pd).sum())
        txt_28 = f" De ellos, **{n_28}** ya cumplieron {DIAS_REPOSO} días esperando: toca reponerles el servicio." if n_28 else ""
        st.warning(f"🧊 Tienes **{len(cong_top)}** servicio(s) en la Sala de Espera (Soportes → Hospital de Cuentas).{txt_28}")
    if not df_inv_res.empty:
        en_rep_top = df_inv_res[df_inv_res["Estado"].map(es_reposo)]
        if not en_rep_top.empty:
            fines = sorted([f for f in (fin_reposo(e) for e in en_rep_top["Estado"]) if f])
            prox = f" La próxima sale del reposo el {fines[0].strftime('%d/%m/%Y')}." if fines else ""
            st.info(f"🛌 Tienes {len(en_rep_top)} pantalla(s) en reposo por geobloqueo (se pueden vender a clientes de países sin bloqueo).{prox}")

    en_rev_top = df_inv_res[df_inv_res["Estado"] == "🔴 En Revisión"] if not df_inv_res.empty else df_inv_res
    if not en_rev_top.empty:
        @fragmento
        def _bloque_limpieza():
            en_rev_ord = en_rev_top.sort_values(["Plataforma", "Correo", "Perfil_Pantalla"])
            conteo_cta = en_rev_ord.groupby(["Plataforma", "Correo"]).size()
            with st.expander(f"🔑 Pantallas por limpiar ({len(en_rev_ord)}) · {len(conteo_cta)} cuenta(s)", expanded=len(en_rev_ord) <= 3):
                st.caption("Cambia el PIN en la plataforma (en Spotify, saca al cliente del plan), anótalo aquí y pulsa Reactivar para ponerla otra vez a la venta.")
                cta_prev = None
                for idx_r, row_r in en_rev_ord.iterrows():
                    cta_act = (row_r["Plataforma"], row_r["Correo"])
                    if cta_act != cta_prev:
                        st.markdown(f"**📦 {row_r['Plataforma']}** · `{row_r['Correo']}` · {conteo_cta[cta_act]} pantalla(s) de esta cuenta")
                        cta_prev = cta_act
                    es_spot_r = row_r["Plataforma"] in PLAT_CORREO_CLIENTE
                    if es_spot_r and "@" in str(row_r["Perfil_Pantalla"]):
                        st.markdown(f"🎵 **{row_r['Plataforma']}: sacar del plan a** `{row_r['Perfil_Pantalla']}`")
                        ca, cb = st.columns(2)
                        ca.caption("👤 Opción 1: entra a la cuenta del cliente y sal del plan familiar")
                        ca.code(str(row_r["Perfil_Pantalla"]), language="markdown")
                        clave_cli_r = str(row_r["PIN"]).strip()
                        if clave_cli_r and clave_cli_r.upper() != "N/A":
                            ca.code(clave_cli_r, language="markdown")
                        else:
                            ca.caption("(no quedó guardada la clave de este cliente)")
                        cb.caption("🏠 Opción 2: entra a la cuenta matriz y quítalo del plan")
                        cb.code(str(row_r["Correo"]), language="markdown")
                        cb.code(str(row_r["Clave"]), language="markdown")
                        cn1, cn2 = st.columns([3, 2])
                        nombre_cupo = cn1.text_input("Nombre del cupo libre", value="Cupo libre" if "@" in str(row_r["Perfil_Pantalla"]) else str(row_r["Perfil_Pantalla"]), key=f"rn_{idx_r}", label_visibility="collapsed", placeholder="Nombre del cupo")
                        if cn2.button("✅ Ya lo saqué", key=f"rbs_{idx_r}", type="primary", use_container_width=True, help="Lo sacaste del plan: el cupo vuelve a quedar Disponible."):
                            df_inv_res.at[idx_r, "Estado"] = "Disponible"
                            df_inv_res.at[idx_r, "Perfil_Pantalla"] = nombre_cupo.strip() or "Cupo libre"
                            df_inv_res.at[idx_r, "PIN"] = "N/A"
                            guardar_tabla("inventario", df_inv_res, COLUMNAS_INV)
                            st.rerun()
                        st.markdown("---")
                        continue
                    cr0, cr1, cr2, cr3, cr4 = st.columns([2, 3, 2, 2, 2])
                    cr0.markdown(f"**{row_r['Plataforma']}**  \n{row_r['Perfil_Pantalla']}")
                    cr1.code(row_r["Correo"], language="markdown")
                    cr2.code(row_r["Clave"], language="markdown")
                    if es_spot_r:
                        nombre_cupo = cr3.text_input("Nombre del cupo libre", value="Cupo libre" if "@" in str(row_r["Perfil_Pantalla"]) else str(row_r["Perfil_Pantalla"]), key=f"rn_{idx_r}", label_visibility="collapsed", placeholder="Nombre del cupo")
                        if cr4.button("✅ Reactivar", key=f"rbs2_{idx_r}", type="primary", use_container_width=True):
                            df_inv_res.at[idx_r, "Estado"] = "Disponible"
                            df_inv_res.at[idx_r, "Perfil_Pantalla"] = nombre_cupo.strip() or "Cupo libre"
                            guardar_tabla("inventario", df_inv_res, COLUMNAS_INV)
                            st.rerun()
                    else:
                        nuevo_pin_r = cr3.text_input("Nuevo PIN", value=str(row_r["PIN"]), key=f"rp_{idx_r}", label_visibility="collapsed", placeholder="Nuevo PIN")
                        if cr4.button("✅ Reactivar", key=f"rb_{idx_r}", type="primary", use_container_width=True):
                            df_inv_res.at[idx_r, "Estado"] = "Disponible"
                            df_inv_res.at[idx_r, "PIN"] = str(nuevo_pin_r)
                            guardar_tabla("inventario", df_inv_res, COLUMNAS_INV)
                            st.rerun()
        _bloque_limpieza()

    pendientes_activacion = df_clientes_raw[df_clientes_raw["Estado_Servicio"] == "Pendiente"]

    if not pendientes_activacion.empty:
        with st.expander(f"⏳ Pendientes por activar ({len(pendientes_activacion)})", expanded=len(pendientes_activacion) <= 3):
            for idx, row in pendientes_activacion.iterrows():
                cp0, cp1, cp2, cp3 = st.columns([2, 3, 2, 2])
                cp0.markdown(f"**{row['Cliente']}**  \n{row['Plataforma']}")
                cp1.code(row['Correo'], language="markdown")
                if row['Plataforma'] == "SPOTIFY" and row['Clave_Spotify'] != "":
                    cp2.code(row['Clave_Spotify'], language="markdown")
                if cp3.button("✅ Activar", key=f"activar_{str(idx)}", type="primary", use_container_width=True):
                    meses = int(to_float(row.get('Meses_Contratados', 1)))
                    df_clientes_raw.at[idx, "Fecha_Inicio"] = str(hoy_ve())
                    df_clientes_raw.at[idx, "Fecha_Corte"] = str(sumar_meses(hoy_ve(), meses if meses > 0 else 1))
                    df_clientes_raw.at[idx, "Estado_Servicio"] = "Activo"
                    guardar_tabla("clientes", df_clientes_raw, COLUMNAS_CLI)
                    st.rerun()

    col_cobros, col_pagos = st.columns([3, 2])

    # ---------------------------------------------------------------- COBROS (un cliente a la vez)
    with col_cobros:
        @fragmento
        def _bloque_cobros():
            st.subheader("🟢 Cobros a clientes")
            activos = df_clientes_raw[df_clientes_raw["Estado_Servicio"] == "Activo"].copy()
            df_vencidos = pd.DataFrame()
            if not activos.empty:
                activos["Fecha_Real"] = pd.to_datetime(activos["Fecha_Corte"], errors="coerce")
                df_vencidos = activos[(activos["Fecha_Real"].notna()) & ((activos["Fecha_Real"] - hoy_pd).dt.days <= 3)]

            if activos.empty:
                st.write("No hay cobros pendientes.")
            else:
                busq_cob = st.text_input("🔎 Buscar cliente (para registrar un pago)", key="busq_cob", placeholder="Escribe el nombre o el teléfono...")
                if busq_cob.strip():
                    q_c = clave_nombre(busq_cob)
                    q_dig = "".join(ch for ch in busq_cob if ch.isdigit())
                    m_busq = activos["Cliente"].apply(lambda x: q_c in clave_nombre(x))
                    if len(q_dig) >= 4:
                        m_busq = m_busq | activos["Telefono"].astype(str).apply(lambda x: q_dig in "".join(ch for ch in x if ch.isdigit()))
                    df_vencidos = activos[m_busq & activos["Fecha_Real"].notna()]
                if df_vencidos.empty:
                    if busq_cob.strip():
                        st.info("No encontré ningún cliente con ese nombre.")
                    else:
                        st.success("¡Todo al día! 😎")
                else:
                    df_pre_cob = leer_tabla("precios", COLUMNAS_PRE)
                    resumen_cli = []
                    for cli_n, g_cli in df_vencidos.groupby("Cliente", sort=False):
                        tot_c, max_m = 0.0, 1
                        for _, r_g in g_cli.iterrows():
                            m_g = meses_a_cobrar(r_g["Fecha_Real"].date(), hoy_ve(), max(int(to_float(r_g["Meses_Contratados"])), 1))
                            tot_c += monto_linea(r_g, m_g, df_pre_cob, df_inv_res)
                            max_m = max(max_m, m_g)
                        resumen_cli.append({
                            "cli": cli_n,
                            "dias": int((g_cli["Fecha_Real"] - hoy_pd).dt.days.min()),
                            "n": len(g_cli),
                            "total": tot_c,
                            "meses": max_m,
                        })
                    resumen_cli.sort(key=lambda r: (r["dias"], str(r["cli"]).lower()))
                    n_v = sum(1 for r in resumen_cli if r["dias"] < 0)
                    n_h = sum(1 for r in resumen_cli if r["dias"] == 0)
                    n_p = sum(1 for r in resumen_cli if r["dias"] > 0)

                    if busq_cob.strip():
                        filtro_cob = "Todos"
                    else:
                        filtro_cob = st.radio(
                            "Mostrar",
                            [f"Todos ({len(resumen_cli)})", f"🔴 Vencidos ({n_v})", f"🟡 Hoy ({n_h})", f"🔵 Próximos ({n_p})"],
                            horizontal=True, label_visibility="collapsed"
                        )
                    if filtro_cob.startswith("🔴"):
                        lista_cob = [r for r in resumen_cli if r["dias"] < 0]
                    elif filtro_cob.startswith("🟡"):
                        lista_cob = [r for r in resumen_cli if r["dias"] == 0]
                    elif filtro_cob.startswith("🔵"):
                        lista_cob = [r for r in resumen_cli if r["dias"] > 0]
                    else:
                        lista_cob = resumen_cli

                    if not lista_cob:
                        st.info("No hay clientes en esta categoría.")
                    else:
                        def _abrir_cobro(nombre):
                            st.session_state["cobro_abierto"] = None if st.session_state.get("cobro_abierto") == nombre else nombre

                        abierto = st.session_state.get("cobro_abierto")
                        for r_c in lista_cob:
                            cli = r_c["cli"]
                            d_c = r_c["dias"]
                            if d_c < 0:
                                ico, txt_d = "🔴", f"hace {abs(d_c)} d"
                            elif d_c == 0:
                                ico, txt_d = "🟡", "hoy"
                            else:
                                ico, txt_d = "🔵", f"en {d_c} d"
                            k_btn = "ab_" + hashlib.md5(str(cli).encode()).hexdigest()[:10]
                            f1, f2, f3 = st.columns([5, 3, 2])
                            extra_f = f" · {r_c['meses']} meses" if r_c["meses"] > 1 else ""
                            f1.markdown(f"{ico} **{cli}**  \n<span style='opacity:.65;font-size:.85rem'>{r_c['n']} serv. · {txt_d}{extra_f}</span>", unsafe_allow_html=True)
                            f2.markdown(f"**${r_c['total']:.2f}**")
                            f3.button("Cerrar" if abierto == cli else "Atender", key=k_btn, on_click=_abrir_cobro, args=(cli,), use_container_width=True,
                                      type="primary" if abierto == cli else "secondary")
                            if abierto == cli:
                                df_cli_actual = df_vencidos[df_vencidos["Cliente"] == cli].sort_values("Fecha_Real")
                                telefono_cli = telefono_de(df_cli_actual)
                                dias_minimos = int((df_cli_actual["Fecha_Real"] - hoy_pd).dt.days.min())
                                if dias_minimos < 0:
                                    estado_cli = f"🔴 Vencido hace {abs(dias_minimos)} d"
                                elif dias_minimos == 0:
                                    estado_cli = "🟡 Cobra hoy"
                                else:
                                    estado_cli = f"🔵 Vence en {dias_minimos} d"

                                hc1, hc2 = st.columns([3, 2])
                                hc1.markdown(f"#### {cli}")
                                hc1.caption(estado_cli)
                                hc2.code(telefono_cli, language="markdown")

                                with st.container():
                                    with st.expander("⚙️ Ajustes: meses a cobrar"):
                                        meses_ren = st.number_input("Meses a cobrar (0 = los que corresponden a cada servicio)", min_value=0, max_value=12, value=0, key=f"mren2_{cli}",
                                                                    help="Con 0, la página usa el plan de cada servicio y, si está vencido, los meses que hacen falta para quedar al día (vencido hace 38 días = 2 meses).")
                                    checklines_seleccionados = []
                                    lineas_cobro = {}
                                    total_usd_combo = 0.0
                                    total_lista = 0.0
                                    txt_serv = ""
                                    detalle_acceso = []

                                    for idx_row, row in df_cli_actual.iterrows():
                                        dias = (row["Fecha_Real"] - hoy_pd).days
                                        txt_venc = f"hace {abs(dias)} d" if dias < 0 else ("hoy" if dias == 0 else f"en {dias} d")
                                        plan_l = max(int(to_float(row["Meses_Contratados"])), 1)
                                        m_i = int(meses_ren) if meses_ren > 0 else meses_a_cobrar(row["Fecha_Real"].date(), hoy_ve(), plan_l)
                                        m_item = monto_linea(row, m_i, df_pre_cob, df_inv_res)
                                        p_lista = precio_lista_linea(row, m_i, df_pre_cob, df_inv_res)
                                        txt_m = f" · {m_i} meses" if m_i > 1 else ""
                                        perfil_corto = "" if es_spotify_con_correo_cliente(row) else f" ({row['Perfil_Pantalla']})"
                                        if st.checkbox(f"{row['Plataforma']}{perfil_corto} · {txt_venc}{txt_m} · ${m_item:.2f}", value=True, key=f"chk_{str(idx_row)}"):
                                            checklines_seleccionados.append(idx_row)
                                            lineas_cobro[idx_row] = (m_i, m_item)
                                            total_usd_combo += m_item
                                            total_lista += p_lista if p_lista is not None else m_item
                                            i_acc = buscar_fila_inv(df_inv_res, row)
                                            clave_acc = df_inv_res.loc[i_acc, "Clave"] if i_acc is not None else ""
                                            pin_acc = df_inv_res.loc[i_acc, "PIN"] if i_acc is not None else ""
                                            if es_spotify_con_correo_cliente(row):
                                                # el cliente entra con su propio correo: nunca se manda la clave de la cuenta matriz
                                                clave_acc = row.get("Clave_Spotify", "")
                                                pin_acc = ""
                                            txt_serv += f"- {row['Plataforma']} · Perfil: {row['Perfil_Pantalla']}\n  Correo: {row['Correo']}\n  Clave: {clave_acc}"
                                            if str(pin_acc).strip():
                                                txt_serv += f"\n  PIN: {pin_acc}"
                                            txt_serv += "\n"
                                            detalle_acceso.append(f"**{row['Plataforma']}**  \n📧 {row['Correo']}  ·  🔑 {clave_acc}" + (f"  ·  PIN {pin_acc}" if str(pin_acc).strip() else ""))

                                    if detalle_acceso:
                                        with st.expander("🔑 Ver datos de acceso"):
                                            for d_a in detalle_acceso:
                                                st.markdown(d_a)

                                    sugerido = round(total_usd_combo, 2)
                                    total_final = st.number_input("💲 Total a cobrar ($) — puedes cambiarlo si das descuento", min_value=0.0, step=0.5, value=float(sugerido),
                                                                  key=f"tot_{cli}_{meses_ren}_{sugerido}")
                                    t_bs = total_final * st.session_state.tasa_cambio
                                    pct_desc = ((total_lista - total_final) / total_lista * 100) if total_lista > 0 else 0.0
                                    txt_pct = f"{pct_desc:.1f}".rstrip("0").rstrip(".")
                                    if pct_desc >= 0.5:
                                        st.success(f"🏷️ Precio normal ${total_lista:.2f} → cobrando ${total_final:.2f} · **descuento de {txt_pct}%** (−${total_lista - total_final:.2f})")
                                    elif pct_desc <= -0.5:
                                        st.info(f"Precio normal ${total_lista:.2f} → cobrando ${total_final:.2f} (${total_final - total_lista:.2f} más que el precio normal)")
                                    st.markdown(f"**{total_final:.2f} USD  |  {t_bs:,.2f} Bs**")

                                    plantilla_cobro = cargar_plantilla("cobro")
                                    txt_desc_msg = f"🎁 Te estoy aplicando un {txt_pct}% de descuento." if pct_desc >= 0.5 else ""
                                    msg_cobro = plantilla_cobro.replace("[cliente]", cli).replace("[servicios]", txt_serv.strip()).replace("[monto_usd]", f"{total_final:.2f}").replace("[monto_bs]", f"{t_bs:,.2f}")
                                    if "[descuento]" in plantilla_cobro:
                                        msg_cobro = msg_cobro.replace("[descuento]", txt_desc_msg)
                                    elif txt_desc_msg:
                                        msg_cobro = msg_cobro.rstrip() + "\n\n" + txt_desc_msg
                                    msg_cobro = msg_cobro.strip()
                                    url_wa = enlace_whatsapp(telefono_cli, msg_cobro)
                                    if url_wa:
                                        st.link_button("💬 Cobrar por WhatsApp", url_wa, use_container_width=True, type="primary")
                                    else:
                                        st.caption("⚠️ Este cliente no tiene un teléfono válido para abrir WhatsApp (edítalo en Editar Cliente).")
                                    with st.expander("📋 Ver mensaje"):
                                        st.code(msg_cobro, language="markdown")

                                    st.markdown("---")
                                    c_r2, c_r3 = st.columns([2, 2])
                                    opc = c_r2.selectbox("Acción:", ["---", "✅ Sí Renovó (Extender)", "❌ No Renovó (Cortar)"], key=f"acc_{cli}")
                                    monto_recibido = c_r3.number_input("Monto recibido ($)", min_value=0.0, step=0.5, value=float(total_final), key=f"mrec_{cli}_{meses_ren}_{total_final}")

                                    if st.button("⚡ Procesar", type="primary", key=f"proc_{cli}"):
                                        if opc == "---":
                                            st.error("⚠️ Elige acción.")
                                        elif not checklines_seleccionados:
                                            st.error("⚠️ Marca pantalla.")
                                        else:
                                            df_full_cli = df_clientes_raw.copy()
                                            df_full_inv = leer_tabla("inventario", COLUMNAS_INV)
                                            if "Sí Renovó" in opc:
                                                pagos_ren = []
                                                for idx_row in checklines_seleccionados:
                                                    f_vieja = datetime.strptime(df_full_cli.loc[idx_row, "Fecha_Corte"], "%Y-%m-%d").date()
                                                    m_l, monto_l = lineas_cobro[idx_row]
                                                    parte = (monto_l / total_usd_combo) if total_usd_combo > 0 else 1 / len(checklines_seleccionados)
                                                    pactado = total_final * parte                      # lo que se acordó cobrar por este servicio
                                                    monto_ren = (monto_recibido * parte) if monto_recibido > 0 else pactado   # lo que realmente entró
                                                    plan_prev = max(int(to_float(df_full_cli.loc[idx_row, "Meses_Contratados"])), 1)
                                                    plan_nuevo = m_l if meses_ren > 0 else plan_prev      # solo cambia el plan si tú fijaste los meses
                                                    df_full_cli.at[idx_row, "Meses_Contratados"] = str(plan_nuevo)
                                                    df_full_cli.at[idx_row, "Fecha_Corte"] = str(sumar_meses(f_vieja, m_l))
                                                    df_full_cli.at[idx_row, "Monto"] = str(round(pactado / m_l * plan_nuevo, 2))   # precio del plan: así se sugiere igual la próxima vez
                                                    pagos_ren.append({
                                                        "Fecha": str(hoy_ve()), "Cliente": df_full_cli.loc[idx_row, "Cliente"],
                                                        "Plataforma": df_full_cli.loc[idx_row, "Plataforma"], "Correo": df_full_cli.loc[idx_row, "Correo"],
                                                        "Perfil_Pantalla": df_full_cli.loc[idx_row, "Perfil_Pantalla"], "Monto": str(round(monto_ren, 2)),
                                                        "Metodo_Pago": df_full_cli.loc[idx_row, "Metodo_Pago"], "Meses": str(m_l), "Tipo": "Renovación"
                                                    })
                                                guardar_tabla("clientes", df_full_cli, COLUMNAS_CLI)
                                                registrar_pagos(pagos_ren)
                                                st.rerun()
                                            elif "No Renovó" in opc:
                                                i_borrar = []
                                                n_rev_corte = 0
                                                for idx_row in checklines_seleccionados:
                                                    r_d = df_full_cli.loc[idx_row]
                                                    i_inv_nr = buscar_fila_inv(df_full_inv, r_d)
                                                    if i_inv_nr is not None:
                                                        liberar_al_cortar(df_full_inv, i_inv_nr, r_d)
                                                        n_rev_corte += 1
                                                    i_borrar.append(idx_row)
                                                guardar_tabla("clientes", df_full_cli.drop(i_borrar), COLUMNAS_CLI)
                                                guardar_tabla("inventario", df_full_inv, COLUMNAS_INV)
                                                msg_corte = f"✂️ Cortaste {len(i_borrar)} servicio(s)."
                                                if n_rev_corte:
                                                    msg_corte += " Revisa arriba '🔑 Pantallas por limpiar': allí está lo que debes hacer (cambiar el PIN, o sacar al cliente del plan de Spotify)."
                                                st.session_state.aviso_corte = msg_corte
                                                st.rerun()
        _bloque_cobros()

    # ---------------------------------------------------------------- PAGOS DE MATRICES
    with col_pagos:
        @fragmento
        def _bloque_matrices():
            st.subheader("🔴 Pagos de cuentas matrices")
            df_inv = df_inv_res
            if not df_inv.empty:
                c_uni = df_inv.drop_duplicates(subset=["Correo", "Plataforma"]).copy()
                c_uni = c_uni[~c_uni["IP_Region"].str.startswith("EXTRA")].copy()
                c_uni["Fecha_Real"] = pd.to_datetime(c_uni["Fecha_Pago"], errors="coerce")
                p_pend = c_uni[(c_uni["Fecha_Real"].notna()) & ((c_uni["Fecha_Real"] - hoy_pd).dt.days <= DIAS_AVISO_MATRIZ)]
                if not p_pend.empty:
                    for idx, row in p_pend.sort_values(by="Fecha_Real").iterrows():
                        dias = (row["Fecha_Real"] - hoy_pd).days
                        est = f"🚨 Vencida hace {abs(dias)} d" if dias < 0 else ("🔥 Pagar hoy" if dias == 0 else f"⏳ En {dias} d")
                        c_mat, c_extra, n_extra = costo_con_extras(df_inv, row["Plataforma"], row["Correo"], row.get("Costo_Matriz", 0.0))
                        txt_extra = f" (incluye ${c_extra:.2f} de {n_extra} extra)" if c_extra > 0 else ""
                        with tarjeta():
                            regs_cta = df_inv[(df_inv["Plataforma"] == row["Plataforma"]) & (df_inv["Correo"] == row["Correo"])]["IP_Region"].astype(str).str.strip()
                            regs_cta = [r_ for r_ in regs_cta if r_ and not r_.upper().startswith("EXTRA")]
                            reg_m = regs_cta[0] if regs_cta else ""
                            st.markdown(f"**{row['Plataforma']}** · " + (f"🌎 **{reg_m}**" if reg_m else "🌎 _sin región (anótala en Finanzas)_") + f" · {est}")
                            st.caption(f"{row['Correo']}  \n💸 ${c_mat:.2f}{txt_extra} · {c_mat * st.session_state.tasa_cambio:,.2f} Bs")
                            nueva_31 = sumar_meses(row["Fecha_Real"].date(), 1)   # mismo día del mes siguiente, aunque pagues tarde
                            if st.button(f"✅ Ya pagué → próximo pago {nueva_31.strftime('%d/%m/%Y')}", key=f"bp31_{str(idx)}", type="primary", use_container_width=True):
                                actualizar_fecha_pago(row["Plataforma"], row["Correo"], nueva_31)
                                st.rerun()
                            with st.expander("Credenciales y otra fecha"):
                                st.code(row["Correo"], language="markdown")
                                st.code(row["Clave"], language="markdown")
                                n_f = st.date_input("Próximo pago:", value=row["Fecha_Real"].date(), key=f"fm_{str(idx)}")
                                if st.button("💾 Guardar fecha", key=f"bm_{str(idx)}"):
                                    actualizar_fecha_pago(row["Plataforma"], row["Correo"], n_f)
                                    st.rerun()
                else:
                    st.success("¡Sin pagos! 🥳")
        _bloque_matrices()


# ==============================================================================
# MÓDULO 1: REGISTRAR CUENTAS 
# ==============================================================================
elif menu == "📦 Registrar Cuentas":
    st.subheader("Ingresar nueva cuenta al inventario")
    
    # Aseguramos que la variable exista aquí para evitar el NameError
    DIAS_CICLO_MATRIZ = 31
    
    df_precios_act = leer_tabla("precios", COLUMNAS_PRE)
    lista_plataformas = [p for p in df_precios_act["Plataforma"].astype(str).unique().tolist() if not p.endswith(" EXTRA") and not es_paquete(p)]
    if not lista_plataformas:
        lista_plataformas = ["NETFLIX", "SPOTIFY"]
        
    col1, col2 = st.columns(2)
    matriz_padre = None
    fecha_padre = hoy_ve()
    with col1:
        plataforma = st.selectbox("Plataforma (Se añaden desde Finanzas)", lista_plataformas, key="reg_plat")
        
        # CAMBIO: perfil extra y cuenta en reposo
        es_extra = st.checkbox("➕ Es un perfil extra (se paga junto a otra cuenta matriz)", key="reg_extra")
        en_reposo = st.checkbox("🛌 Mandar a reposo temporal por geobloqueo (Ej. Netflix Egipto)", key="reg_reposo", help="Si lo marcas, la cuenta queda 'En Reposo' durante 28 días y después pasa sola a 'Disponible'. Mientras tanto puedes venderla desde Ventas a clientes en países sin bloqueo.")
        
        if es_extra:
            df_inv_reg = leer_tabla("inventario", COLUMNAS_INV)
            mats_reg = df_inv_reg[(df_inv_reg["Plataforma"] == plataforma) & (~df_inv_reg["IP_Region"].str.startswith("EXTRA"))].drop_duplicates(subset=["Correo"])
            opciones_padre = mats_reg["Correo"].tolist()
            if opciones_padre:
                matriz_padre = st.selectbox("Cuenta matriz que lo paga", opciones_padre, key="reg_padre")
                try:
                    fecha_padre = pd.to_datetime(mats_reg[mats_reg["Correo"] == matriz_padre].iloc[0]["Fecha_Pago"]).date()
                except:
                    fecha_padre = hoy_ve()
            else:
                st.warning(f"Primero registra la cuenta matriz de {plataforma}.")
        
        correo = st.text_input("Correo del perfil extra" if es_extra else "Correo de la cuenta principal", key="reg_correo")
        clave = st.text_input("Clave de la cuenta", key="reg_clave")
        if es_extra:
            costo_matriz_input = st.number_input("Costo del extra ($)", min_value=0.0, step=0.5, value=float(costo_catalogo(df_precios_act, f"{plataforma} EXTRA")), key=f"reg_costo_extra_{plataforma}", help="Lo que cuesta este extra en la factura de la matriz. Viene de Finanzas (producto EXTRA), y lo puedes cambiar.")
            st.caption("💡 Este costo se suma al pago de la cuenta matriz en el Panel Diario.")
        else:
            costo_matriz_input = st.number_input("Costo de esta cuenta ($)", min_value=0.0, step=0.5, value=float(costo_catalogo(df_precios_act, plataforma)), key=f"reg_costo_{plataforma}", help="Viene del costo que pusiste en Finanzas para esta plataforma. Cámbialo si esta cuenta costó distinto (0 si es autopagable).")
    with col2:
        if es_extra:
            st.info("➕ **Perfil extra:** se registra 1 perfil, con la fecha de pago de su matriz y su propio costo.")
            cantidad_perfiles = 1
            fecha_pago_cuenta = st.date_input("Día de próximo pago (el de la matriz)", value=fecha_padre, disabled=True, key="reg_fecha_extra")
            ip_region = f"EXTRA de {matriz_padre}" if matriz_padre else "EXTRA"
            st.text_input("IP / Región", value=ip_region, disabled=True, key="reg_ip_extra")
        else:
            if plataforma == "SPOTIFY":
                st.info("🎵 **Plan Familiar:** Se reservarán exactamente 6 cupos automáticamente.")
                cantidad_perfiles = 6
            elif plataforma == "CANVA":
                st.info("🎨 **Canva:** el cliente usa su propio correo (lo invitas al equipo). Al cortarlo no hay que cambiar claves.")
                cantidad_perfiles = st.number_input("Cupos del equipo (invitaciones)", min_value=1, max_value=100, value=10, key="reg_cant_canva")
            else:
                cantidad_perfiles = st.number_input("Perfiles a vender", min_value=1, max_value=15, value=5, key="reg_cant")
            fecha_pago_cuenta = st.date_input("Día de próximo pago al proveedor", value=hoy_ve() + timedelta(days=DIAS_CICLO_MATRIZ), key="reg_fecha")
            ip_region = st.text_input("IP / Región (Ej: USA, Autopagable)", key="reg_ip")
        
    st.markdown("---")
    st.markdown(f"**Configuración rápida de los perfiles:**")
    perfiles_a_guardar = []
    
    for i in range(1, int(cantidad_perfiles) + 1):
        c1, c2 = st.columns(2)
        if plataforma == "SPOTIFY":
            n_def = "Principal" if i == 1 else f"Cupo {i-1}"
            with c1:
                nom = st.text_input(f"Perfil {i}", value=n_def, disabled=True, key=f"nom_spot_{i}")
            with c2:
                pin = "N/A"
        elif plataforma == "CANVA":
            with c1:
                nom = st.text_input(f"Cupo {i}", value=f"Cupo {i}", disabled=True, key=f"nom_canva_{i}")
            with c2:
                pin = "N/A"
        else:
            with c1:
                nom = st.text_input(f"Nombre {i}", value=f"Perfil {i}", key=f"nom_gen_{i}")
            with c2:
                pin = st.text_input(f"PIN {i}", value=st.session_state.pines_azar[i], key=f"pin_gen_{i}")
        perfiles_a_guardar.append({"nombre": nom, "pin": pin})
        
    if st.button("💾 Guardar Cuenta Matriz", type="primary", key="btn_guardar_matriz"):
        if es_extra and not matriz_padre:
            st.error("⚠️ Elige la cuenta matriz que paga este perfil extra.")
        elif correo and clave:
            n_perf = []
            for item in perfiles_a_guardar:
                n_perf.append({
                    "Plataforma": plataforma, "Correo": correo, "Clave": clave, 
                    "Perfil_Pantalla": item["nombre"], "PIN": str(item["pin"]), 
                    "Estado": estado_reposo() if en_reposo else "Disponible", 
                    "Fecha_Pago": str(fecha_pago_cuenta), "IP_Region": ip_region,
                    "Costo_Matriz": str(costo_matriz_input)
                })
            df_exist_reg = leer_tabla("inventario", COLUMNAS_INV)
            nota_dup = ""
            if not df_exist_reg.empty and plataforma not in PLAT_CORREO_CLIENTE:
                mismos = df_exist_reg[(df_exist_reg["Plataforma"].map(_n) == _n(plataforma)) & (df_exist_reg["Correo"].map(_n) == _n(correo))]
                if not mismos.empty:
                    ya_estan = set(mismos["Perfil_Pantalla"].map(_n))
                    base_cta = mismos.iloc[0]
                    nuevos_ok = []
                    for fila_np in n_perf:
                        if _n(fila_np["Perfil_Pantalla"]) in ya_estan:
                            continue
                        # el perfil nuevo hereda los datos de la cuenta que ya existía
                        fila_np.update({"Clave": base_cta["Clave"], "Fecha_Pago": base_cta["Fecha_Pago"], "IP_Region": base_cta["IP_Region"], "Costo_Matriz": base_cta["Costo_Matriz"]})
                        nuevos_ok.append(fila_np)
                    nota_dup = f" Esa cuenta ya existía: no dupliqué {len(n_perf) - len(nuevos_ok)} perfil(es) que ya estaban."
                    n_perf = nuevos_ok
            if not n_perf:
                st.warning("⚠️ Todos esos perfiles ya existen en esa cuenta. No agregué nada." )
            else:
                ok = agregar_filas("inventario", pd.DataFrame(n_perf), COLUMNAS_INV)
                if ok:
                    st.success("¡Cuenta guardada exitosamente en la Base de Datos de la nube!" + nota_dup)
                    st.session_state.pines_azar = [str(random.randint(1000, 9999)) for _ in range(50)]

# ==============================================================================
# MÓDULO 2: VENTAS 
# ==============================================================================
elif menu == "🛒 Vender Perfiles":
    st.subheader("🛍️ Armar Combo de Ventas")
    
    if "m_exito" in st.session_state:
        st.success(st.session_state.m_exito)
        st.code(st.session_state.m_copia, language="markdown")
        del st.session_state.m_exito
        del st.session_state.m_copia
    if "m_cotiza" in st.session_state:
        st.info("📋 **Cotización:**")
        st.code(st.session_state.m_cotiza, language="markdown")
        del st.session_state.m_cotiza

    df_inv_actual = leer_tabla("inventario", COLUMNAS_INV)
    df_pre = leer_tabla("precios", COLUMNAS_PRE)
    
    st.markdown("#### 📊 Pantallas Disponibles en Stock (Incluyendo En Reposo)")
    lp = df_inv_actual["Plataforma"].dropna().astype(str).unique().tolist()
    
    # CAMBIO: Ahora incluimos las cuentas "En Reposo" para que puedas venderlas manualmente
    df_disp_tot = df_inv_actual[(df_inv_actual["Estado"] == "Disponible") | df_inv_actual["Estado"].map(es_reposo)]
    
    cs1 = st.columns(min(5, len(lp)) if len(lp) > 0 else 1)
    for i, plat in enumerate(lp[:5]):
        cs1[i].metric(label=plat, value=len(df_disp_tot[df_disp_tot["Plataforma"] == plat]))
        
    if len(lp) > 5:
        cs2 = st.columns(len(lp[5:10]))
        for i, plat in enumerate(lp[5:10]):
            cs2[i].metric(label=plat, value=len(df_disp_tot[df_disp_tot["Plataforma"] == plat]))
            
    st.markdown("---")
    
    idx_cart = [item["index_original"] for item in st.session_state.carrito]
    disp = df_disp_tot[~df_disp_tot.index.isin(idx_cart)]
    
    if disp.empty and not st.session_state.carrito:
        st.warning("No tienes perfiles disponibles en el inventario.")
    else:
        cp1, cp2 = st.columns(2)
        with cp1:
            plat_opts = disp["Plataforma"].unique().tolist() if not disp.empty else ["Sin Stock"]
            plat_v = st.selectbox("1. Plataforma:", plat_opts, key="vta_plat")
            
            o_disp = disp[disp["Plataforma"] == plat_v] if plat_v != "Sin Stock" else pd.DataFrame()
            
            # CAMBIO: Mostramos si está "En Reposo" en el menú desplegable para que sepas cuáles son
            def formato_perfil(r):
                if es_reposo(r['Estado']):
                    f_r = fin_reposo(r['Estado'])
                    hasta_r = f" (hasta {f_r.strftime('%d/%m')})" if f_r else ""
                    return f"🛌 EN REPOSO{hasta_r} - {r['Correo']} - {r['Perfil_Pantalla']}"
                return f"{r['Correo']} - {r['Perfil_Pantalla']}"
                
            l_perf = o_disp.apply(formato_perfil, axis=1).tolist() if not o_disp.empty else ["Agotado"]
            p_sel = st.selectbox("2. Perfil / Cupo:", l_perf, key="vta_perf")
            
            if p_sel and p_sel != "Agotado" and p_sel.startswith("🛌 EN REPOSO"):
                st.info("💡 **Nota:** Esta cuenta está en reposo por geobloqueo. Si completas la venta, pasará a estar 'Ocupada' normalmente. Se libera sola cuando termina el reposo.")
                i_rep_q = o_disp.index[l_perf.index(p_sel)]
                if st.button("✅ Quitar el reposo a toda la cuenta (todas sus pantallas quedan Disponibles)", key=f"quitar_rep_{i_rep_q}"):
                    quitar_reposo_cuenta(df_inv_actual, i_rep_q)
                    guardar_tabla("inventario", df_inv_actual, COLUMNAS_INV)
                    st.rerun()
        
        if p_sel and p_sel != "Agotado":
            i_sel = o_disp.index[l_perf.index(p_sel)]
            d_p = df_inv_actual.loc[i_sel]
            
            with cp2:
                if plat_v in PLAT_CORREO_CLIENTE:
                    c_cli_in = st.text_input("📧 Correo del Cliente (Invitación)", placeholder="ejemplo@gmail.com", key=f"vta_corr_spot_{str(i_sel)}")
                    if plat_v == "SPOTIFY":
                        cl_cli_in = st.text_input("🔑 Contraseña del Cliente", type="password", key=f"vta_pass_spot_{str(i_sel)}")
                    else:
                        cl_cli_in = ""
                        
                    # REGLA DE 12 MESES SPOTIFY
                    if plat_v == "SPOTIFY" and c_cli_in.strip():
                        try:
                            df_his = leer_tabla("historial_spotify", COLUMNAS_HIS)
                            if not df_his.empty:
                                historial_cli = df_his[df_his["Correo_Cliente"] == c_cli_in.strip().lower()]
                                if not historial_cli.empty:
                                    matriz_previa = historial_cli.iloc[-1]["Cuenta_Matriz"]
                                    matriz_actual = str(d_p["Correo"]).lower().strip()
                                    if matriz_previa != matriz_actual:
                                        st.warning(f"⚠️ **¡Regla de 12 meses de Spotify!** Este cliente pertenecía a la familia `{matriz_previa}`. Si lo metes en la matriz actual (`{matriz_actual}`), Spotify lo bloqueará. Véndele un cupo en su familia original.")
                        except:
                            pass # Falla silenciosa si la tabla no existe
                            
                    n_fin = c_cli_in if c_cli_in.strip() else str(d_p["Perfil_Pantalla"])
                    pin_asig = "N/A"
                else:
                    n_fin = st.text_input("Nombre en pantalla", value=str(d_p["Perfil_Pantalla"]), key=f"vta_nom_gen_{str(i_sel)}")
                    pin_asig = st.text_input("PIN", value=str(d_p["PIN"]), key=f"vta_pin_gen_{str(i_sel)}")
                    c_cli_in = ""
                    cl_cli_in = ""
                
                duracion_vta = st.selectbox("Tiempo a contratar", DURACIONES_OPCIONES, key=f"vta_meses_{str(i_sel)}")
                mult_t, _ = obtener_multiplicador_y_fecha(duracion_vta)
                
                es_extra_venta = str(d_p.get("IP_Region", "")).startswith("EXTRA de ")
                producto_precio = f"{plat_v} EXTRA" if es_extra_venta else plat_v
                mt = df_pre[df_pre["Plataforma"].astype(str).str.upper() == producto_precio.upper()]
                p_base = to_float(mt.iloc[0]["Precio_Venta_Perfil"]) if not mt.empty else (4.0 if es_extra_venta else 0.0)
                tipo_producto = "Perfil extra" if es_extra_venta else "Perfil normal"
                st.caption(f"Producto: **{tipo_producto}**")
                
                p_mes = st.number_input("💰 Precio por Mes ($ - Editable)", min_value=0.0, value=float(p_base), step=0.5, key=f"vta_pmes_{str(i_sel)}")
                
                sug_total = p_mes * mult_t
                if "Mes" in duracion_vta or "Año" in duracion_vta:
                    p_paq = precio_paquete(df_pre, producto_precio, mult_t)
                    if p_paq is not None and abs(p_mes - p_base) < 0.001:
                        sug_total = p_paq
                        st.caption(f"📦 Paquete de {int(mult_t)} mes(es): precio fijo ${p_paq:.2f}")
                st.markdown(f"**Total Sugerido: ${sug_total:.2f}**")
                
                usar_desc = st.checkbox("💸 Aplicar Precio Personalizado / Descuento al total", key=f"vta_chk_desc_{str(i_sel)}")
                if usar_desc:
                    p_final = st.number_input("Nuevo Total Final ($)", min_value=0.0, value=float(sug_total), step=0.5, key=f"vta_ptot_{str(i_sel)}")
                else:
                    p_final = sug_total
                
            item_nuevo = {
                "index_original": i_sel, "Plataforma": plat_v, "Correo_Matriz": str(d_p["Correo"]), 
                "Clave_Matriz": str(d_p["Clave"]), "Perfil_Pantalla": n_fin, "PIN": pin_asig, 
                "Meses": mult_t, "Duracion_Str": duracion_vta, "Precio_Calculado": p_final, 
                "Correo_Cliente": c_cli_in, "Clave_Cliente": cl_cli_in
            }
            cb_a, cb_b = st.columns(2)
            if cb_a.button("➕ Añadir al Combo", type="secondary", key=f"btn_add_{str(i_sel)}"):
                st.session_state.carrito.append(item_nuevo)
                st.rerun()
            if cb_b.button("🚀 Venta (solo este perfil)", type="primary", key=f"btn_venta_{str(i_sel)}"):
                st.session_state.carrito = [item_nuevo]
                st.session_state.aviso_venta = True
                st.rerun()

        if st.session_state.carrito:
            st.markdown("---")
            if st.session_state.pop("aviso_venta", False):
                st.success("✅ Perfil listo. Baja y completa los datos del cliente en el formulario para confirmar la venta.")
            st.subheader("🛒 Carrito Actual")
            st.table(pd.DataFrame(st.session_state.carrito)[["Plataforma", "Perfil_Pantalla", "Duracion_Str", "Precio_Calculado"]])
            if st.button("❌ Vaciar Carrito", type="secondary", key="btn_vaciar_cart"):
                st.session_state.carrito = []
                st.rerun()
            
            sug_usd = sum([item["Precio_Calculado"] for item in st.session_state.carrito])
            cart_len = len(st.session_state.carrito)
            
            st.markdown("---")
            with st.form("f_final"):
                c1, c2, c3, c4 = st.columns(4)
                with c1:
                    cli = st.text_input("Nombre Cliente", key=f"frm_cli_{cart_len}")
                with c2:
                    tel = st.text_input("WhatsApp", value="+58", key=f"frm_tel_{cart_len}")
                with c3:
                    met = st.selectbox("Método de Pago", ["Binance Pay (USDT)", "Pago Móvil", "Zelle", "Efectivo"], key=f"frm_met_{cart_len}")
                with c4:
                    m_tot = st.number_input("Cobro Total Combo ($)", value=float(sug_usd), key=f"frm_mtot_{cart_len}")
                
                st.info("⏱️ **Control de Tiempos:**")
                act_ya = st.checkbox("✅ ¿Servicio activado y entregado al instante?", value=True, key=f"frm_act_{cart_len}")
                
                usar_fecha_manual = st.checkbox("📅 Cliente que ya tenía el servicio: poner la fecha de corte a mano", value=False, key=f"frm_usar_fecha_{cart_len}")
                fecha_corte_manual = st.date_input("Fecha de corte (solo se usa si marcaste la casilla de arriba)", value=hoy_ve(), key=f"frm_fecha_corte_{cart_len}")
                st.caption("Si marcas la casilla, la fecha de inicio se calcula hacia atrás según el tiempo contratado, y el pago queda anotado en esa fecha (no en el mes de hoy).")
                
                cb1, cb2 = st.columns(2)
                b_conf = cb1.form_submit_button("🚀 Confirmar Venta", type="primary")
                b_cot = cb2.form_submit_button("📋 Solo Cotizar Cuenta", type="secondary")
                
                if b_cot:
                    t_s = ""
                    for i in st.session_state.carrito:
                        t_s += f"- {i['Plataforma']} ({i['Duracion_Str']})\n"
                    st.session_state.m_cotiza = cargar_plantilla("cotizacion").replace("[servicios]", t_s.strip()).replace("[monto_usd]", f"{m_tot:.2f}").replace("[monto_bs]", f"{m_tot * st.session_state.tasa_cambio:,.2f}")
                    st.rerun()
                
                if b_conf:
                    if not cli.strip():
                        st.error("⚠️ Faltan datos.")
                    else:
                        m_div = round(m_tot / len(st.session_state.carrito), 2)
                        m_uni = ""
                        f_nuevas = []
                        p_nuevos = []
                        e_ini = "Activo" if act_ya else "Pendiente"
                        r_ven = cargar_plantilla("venta")
                        f_base = hoy_ve()
                        
                        for i in st.session_state.carrito:
                            if usar_fecha_manual and act_ya:
                                f_c = fecha_corte_manual
                                f_ini = f_c - timedelta(days=int(30 * i["Meses"]))
                                tipo_pago = "Importado"
                            else:
                                _, f_c = obtener_multiplicador_y_fecha(i["Duracion_Str"], f_base)
                                f_ini = f_base
                                tipo_pago = "Venta"
                            f_nuevas.append({
                                "Cliente": cli, "Telefono": tel, "Plataforma": i["Plataforma"], 
                                "Correo": i["Correo_Matriz"] if not i["Correo_Cliente"] else i["Correo_Cliente"], 
                                "Perfil_Pantalla": i["Perfil_Pantalla"], "Fecha_Inicio": str(f_ini), "Fecha_Corte": str(f_c), 
                                "Metodo_Pago": met, "Monto": str(m_div), "Clave_Spotify": i["Clave_Cliente"], 
                                "Estado_Servicio": e_ini, "Fecha_Congelamiento": "", "Meses_Contratados": str(i["Meses"])
                            })
                            
                            p_nuevos.append({
                                "Fecha": str(f_ini), "Cliente": cli, "Plataforma": i["Plataforma"],
                                "Correo": i["Correo_Matriz"] if not i["Correo_Cliente"] else i["Correo_Cliente"],
                                "Perfil_Pantalla": i["Perfil_Pantalla"], "Monto": str(m_div),
                                "Metodo_Pago": met, "Meses": str(i["Meses"]), "Tipo": tipo_pago
                            })
                            
                            idx = i["index_original"]
                            # CAMBIO: Sin importar si estaba Disponible o En Reposo, al venderse pasa a Ocupado
                            df_inv_actual.at[idx, "Estado"] = "Ocupado"
                            df_inv_actual.at[idx, "PIN"] = i["PIN"]
                            df_inv_actual.at[idx, "Perfil_Pantalla"] = i["Perfil_Pantalla"]
                            
                            c_imp = i["Correo_Cliente"] if i["Correo_Cliente"] else i["Correo_Matriz"]
                            m_uni += r_ven.replace("[plataforma]", i["Plataforma"]).replace("[correo]", c_imp).replace("[clave]", i["Clave_Matriz"]).replace("[perfil]", i["Perfil_Pantalla"]).replace("[pin]", i["PIN"]).replace("[fecha_corte]", "En Pausa" if not act_ya else f_c.strftime('%d/%m/%Y')) + "\n\n"
                        
                        agregar_filas("clientes", pd.DataFrame(f_nuevas), COLUMNAS_CLI)
                        guardar_tabla("inventario", df_inv_actual, COLUMNAS_INV)
                        registrar_pagos(p_nuevos)
                        bloque_cod = mensaje_acceso_codigos(cli)
                        if bloque_cod:
                            m_uni += bloque_cod + "\n\n"
                        st.session_state.m_exito = "¡Venta Guardada!"
                        st.session_state.m_copia = m_uni.strip()
                        st.session_state.carrito = []
                        st.rerun()

# ==============================================================================
# MÓDULO 3: BASE DE DATOS
# ==============================================================================
elif menu == "🗃️ Base de Datos":
    st.header("🗃️ Gestor de Bases de Datos")
    if "aviso_bd" in st.session_state:
        st.success(st.session_state.pop("aviso_bd"))
    
    opcion_bd = st.radio("Selecciona la Base de Datos a visualizar:", ["👥 Base de Clientes Activos", "📦 Inventario Completo de Cuentas", "⚡ Editor Rápido por Matriz (Modo Excel)"], horizontal=True, label_visibility="collapsed", key="bd_radio")
    st.markdown("---")
    
    # --- MODO EXCEL POR MATRIZ ---
    if opcion_bd == "⚡ Editor Rápido por Matriz (Modo Excel)":
        st.subheader("⚡ Editor Rápido (Cuentas Matrices y Clientes)")
        st.info("Selecciona una cuenta matriz. Edita el correo, la clave del cliente de Spotify, o el PIN directamente en la tabla y presiona Guardar. Todos los cambios se sincronizan al instante en clientes e inventario.")
        
        df_i_ed = leer_tabla("inventario", COLUMNAS_INV)
        df_c_ed = leer_tabla("clientes", COLUMNAS_CLI)
        
        if not df_i_ed.empty:
            mats = df_i_ed[~df_i_ed["IP_Region"].str.startswith("EXTRA")].drop_duplicates(subset=["Plataforma", "Correo"])
            opciones_mat = mats.apply(lambda r: f"{r['Plataforma']} | {r['Correo']}", axis=1).tolist()
            sel_mat = st.selectbox("1. Selecciona la Cuenta Matriz:", ["--- Seleccione ---"] + opciones_mat)
            
            if sel_mat != "--- Seleccione ---":
                plat_sel, corr_sel = sel_mat.split(" | ")
                inv_mat = df_i_ed[(df_i_ed["Plataforma"] == plat_sel) & (df_i_ed["Correo"] == corr_sel)].copy()
                
                filas_excel = []
                for idx_i, r_i in inv_mat.iterrows():
                    # Vincular inventario con cliente
                    if plat_sel in PLAT_CORREO_CLIENTE:
                        m_cli = df_c_ed[(df_c_ed["Plataforma"] == plat_sel) & (df_c_ed["Perfil_Pantalla"] == r_i["Perfil_Pantalla"])]
                    else:
                        m_cli = df_c_ed[(df_c_ed["Plataforma"] == plat_sel) & (df_c_ed["Correo"] == r_i["Correo"]) & (df_c_ed["Perfil_Pantalla"] == r_i["Perfil_Pantalla"])]
                    
                    c_nombre, c_correo, c_clave, idx_c = "", "", "", None
                    if not m_cli.empty:
                        cli_act = m_cli[m_cli["Estado_Servicio"] != "Pendiente"]
                        c_f = cli_act.iloc[0] if not cli_act.empty else m_cli.iloc[0]
                        c_nombre = c_f["Cliente"]
                        c_correo = c_f["Correo"] if plat_sel in PLAT_CORREO_CLIENTE else ""
                        c_clave = c_f["Clave_Spotify"] if plat_sel in PLAT_CORREO_CLIENTE else ""
                        idx_c = c_f.name
                    
                    filas_excel.append({
                        "_id_inv": idx_i, "_id_cli": idx_c,
                        "Perfil (Inv)": r_i["Perfil_Pantalla"],
                        "PIN": r_i["PIN"],
                        "Estado Inv": r_i["Estado"],
                        "Cliente": c_nombre,
                        "Correo (Spot/Canva)": c_correo,
                        "Clave (Spot)": c_clave
                    })
                
                df_excel = pd.DataFrame(filas_excel)
                editado = st.data_editor(
                    df_excel, 
                    disabled=["_id_inv", "_id_cli", "Estado Inv", "Cliente", "Perfil (Inv)" if plat_sel not in PLAT_CORREO_CLIENTE else ""],
                    hide_index=True,
                    column_config={
                        "_id_inv": None, "_id_cli": None,
                        "Correo (Spot/Canva)": st.column_config.TextColumn("Correo (editable)" if plat_sel in PLAT_CORREO_CLIENTE else "No aplica", disabled=plat_sel not in PLAT_CORREO_CLIENTE),
                        "Clave (Spot)": st.column_config.TextColumn("Clave Spot (editable)" if plat_sel == "SPOTIFY" else "No aplica", disabled=plat_sel != "SPOTIFY"),
                        "PIN": st.column_config.TextColumn("PIN (editable)" if plat_sel not in PLAT_CORREO_CLIENTE else "No aplica", disabled=plat_sel in PLAT_CORREO_CLIENTE, width="small"),
                        "Perfil (Inv)": st.column_config.TextColumn("Perfil/Cupo (editable)" if plat_sel in PLAT_CORREO_CLIENTE else "Perfil (Inv)")
                    },
                    key="data_ed_matriz"
                )
                
                if st.button("💾 Guardar Cambios Rápidos", type="primary"):
                    hubo_inv = hubo_cli = False
                    for i_f in range(len(df_excel)):
                        row_old, row_new = df_excel.iloc[i_f], editado.iloc[i_f]
                        id_i, id_c = row_old["_id_inv"], row_old["_id_cli"]
                        
                        # PIN
                        if str(row_new["PIN"]) != str(row_old["PIN"]):
                            df_i_ed.at[id_i, "PIN"] = str(row_new["PIN"])
                            hubo_inv = True
                        
                        # Correo / Nombre Perfil para Spotify
                        if plat_sel in PLAT_CORREO_CLIENTE:
                            if str(row_new["Perfil (Inv)"]) != str(row_old["Perfil (Inv)"]) or str(row_new["Correo (Spot/Canva)"]) != str(row_old["Correo (Spot/Canva)"]):
                                val_n = str(row_new["Correo (Spot/Canva)"]).strip() or str(row_new["Perfil (Inv)"]).strip()
                                df_i_ed.at[id_i, "Perfil_Pantalla"] = val_n
                                hubo_inv = True
                                if pd.notna(id_c):
                                    df_c_ed.at[id_c, "Correo"] = val_n; df_c_ed.at[id_c, "Perfil_Pantalla"] = val_n
                                    hubo_cli = True
                            
                            if str(row_new["Clave (Spot)"]) != str(row_old["Clave (Spot)"]) and pd.notna(id_c):
                                df_c_ed.at[id_c, "Clave_Spotify"] = str(row_new["Clave (Spot)"])
                                hubo_cli = True
                    
                    if hubo_inv: guardar_tabla("inventario", df_i_ed, COLUMNAS_INV)
                    if hubo_cli: guardar_tabla("clientes", df_c_ed, COLUMNAS_CLI)
                    if hubo_inv or hubo_cli:
                        st.success("¡Cambios guardados en ambos lados!")
                        st.rerun()
                    else: st.info("No se modificó nada.")

    elif opcion_bd == "👥 Base de Clientes Activos":
        st.subheader("Clientes y Fechas")
        df_c = leer_tabla("clientes", COLUMNAS_CLI)
        
        if "sel_cli_forzado" in st.session_state:
            st.session_state["busq_cli"] = ""
            st.session_state["edit_cli_sel"] = st.session_state.pop("sel_cli_forzado")
            st.session_state.pop("edit_cli_pant", None)
        if st.session_state.pop("reset_edit_cli", False):
            st.session_state.pop("edit_cli_sel", None)
            st.session_state.pop("edit_cli_pant", None)

        if not df_c.empty:
            busq_cli = st.text_input("🔍 Buscar (nombre, teléfono, correo, plataforma, perfil...)", key="busq_cli", placeholder="Escribe y la lista se filtra")
            if busq_cli.strip():
                _t = busq_cli.strip().lower()
                df_vista_c = df_c[df_c.apply(lambda r: _t in " ".join(r.astype(str)).lower(), axis=1)]
            else:
                df_vista_c = df_c
            st.caption(f"Mostrando {len(df_vista_c)} de {len(df_c)} servicios")
            st.dataframe(df_vista_c, hide_index=True)
            
            grupos_dup = {}
            for n_c in df_c["Cliente"].unique().tolist():
                grupos_dup.setdefault(clave_nombre(n_c), []).append(n_c)
            grupos_dup = {k: v for k, v in grupos_dup.items() if len(v) > 1}
            if grupos_dup:
                with st.expander(f"🧹 Clientes duplicados ({len(grupos_dup)}): el mismo nombre escrito distinto", expanded=False):
                    st.caption("Son el mismo nombre con otra mayúscula, tilde o espacio. Elige cómo quieres que quede y pulsa Unir: todos sus servicios pasan a ese nombre y el Panel Diario los cobra juntos.")
                    for k_g, variantes in sorted(grupos_dup.items()):
                        conteo_v = df_c[df_c["Cliente"].isin(variantes)]["Cliente"].value_counts()
                        variantes_ord = conteo_v.index.tolist()
                        id_g = hashlib.md5(k_g.encode("utf-8")).hexdigest()[:10]
                        dg1, dg2 = st.columns([4, 1])
                        destino = dg1.selectbox(
                            "Quedará como: " + "  /  ".join(f"{v} ({conteo_v[v]})" for v in variantes_ord),
                            variantes_ord, key=f"dup_dest_{id_g}"
                        )
                        if dg2.button("🔗 Unir", key=f"dup_btn_{id_g}", type="primary", use_container_width=True):
                            n_afect = int(df_c["Cliente"].isin(variantes).sum())
                            df_c.loc[df_c["Cliente"].isin(variantes), "Cliente"] = destino
                            guardar_tabla("clientes", df_c, COLUMNAS_CLI)
                            st.session_state.aviso_bd = f"¡Unidos! {n_afect} servicio(s) quedaron como «{destino}»."
                            st.session_state.reset_edit_cli = True
                            st.rerun()
                    if len(grupos_dup) > 1:
                        st.markdown("---")
                        if st.button("🔗 Unir todos con el nombre más usado de cada uno", key="dup_todos"):
                            n_tot = 0
                            for k_g, variantes in grupos_dup.items():
                                mejor = df_c[df_c["Cliente"].isin(variantes)]["Cliente"].value_counts().index[0]
                                n_tot += int(df_c["Cliente"].isin(variantes).sum())
                                df_c.loc[df_c["Cliente"].isin(variantes), "Cliente"] = mejor
                            guardar_tabla("clientes", df_c, COLUMNAS_CLI)
                            st.session_state.aviso_bd = f"¡Unidos! Se arreglaron {len(grupos_dup)} cliente(s) duplicado(s) ({n_tot} servicios)."
                            st.session_state.reset_edit_cli = True
                            st.rerun()

            st.markdown("---")
            st.subheader("✏️ Editar o Eliminar Cliente")
            
            clientes_vista = sorted(df_vista_c["Cliente"].unique().tolist())
            cli_a_editar = st.selectbox("1. Selecciona el cliente:", ["---"] + clientes_vista, index=1 if len(clientes_vista) == 1 else 0, key="edit_cli_sel")
            
            if cli_a_editar != "---":
                filas_cli = df_c[df_c["Cliente"] == cli_a_editar]
                opciones_pantalla = filas_cli.apply(lambda r: f"{r['Plataforma']} - {r['Correo']} ({r['Perfil_Pantalla']})", axis=1).tolist()
                
                pantalla_a_editar = st.selectbox("2. Selecciona el servicio a editar:", opciones_pantalla, key="edit_cli_pant")
                
                if pantalla_a_editar:
                    filtro_busqueda = filas_cli.apply(lambda r: f"{r['Plataforma']} - {r['Correo']} ({r['Perfil_Pantalla']})", axis=1) == pantalla_a_editar
                    idx_real = filas_cli.index[filtro_busqueda].tolist()[0]
                    datos_fila = df_c.loc[idx_real]
                    kf = hashlib.md5(("|".join([str(idx_real)] + [str(v) for v in datos_fila.tolist()])).encode("utf-8")).hexdigest()[:10]
                    
                    df_inv_ed = leer_tabla("inventario", COLUMNAS_INV)
                    with st.form(f"form_edit_cli_{kf}"):
                        n_nombre = st.text_input("Nombre del cliente", value=str(datos_fila["Cliente"]), key=f"ec_nom_{kf}")
                        n_todos = st.checkbox("Cambiar el nombre en todos los servicios de este cliente", value=True, key=f"ec_todos_{kf}")
                        st.caption("Si escribes el nombre de un cliente que ya existe (aunque cambien mayúsculas, tildes o espacios), este cliente queda unido a él.")
                        c1, c2, c3 = st.columns(3)
                        n_tel = c1.text_input("Teléfono", value=str(datos_fila["Telefono"]), key=f"ec_tel_{kf}")
                        
                        try:
                            fecha_actual = pd.to_datetime(datos_fila["Fecha_Corte"]).date()
                        except:
                            fecha_actual = hoy_ve()
                            
                        n_f_corte = c2.date_input("Fecha de Corte", value=fecha_actual, key=f"ec_fc_{kf}")
                        
                        opciones_estado = ["Activo", "Pendiente", "Congelado"]
                        idx_estado = opciones_estado.index(datos_fila["Estado_Servicio"]) if datos_fila["Estado_Servicio"] in opciones_estado else 0
                        n_est = c3.selectbox("Estado del Servicio", opciones_estado, index=idx_estado, key=f"ec_est_{kf}")
                        
                        st.markdown("**🔑 Datos de acceso y pantalla**")
                        spot_cli_e = es_spotify_con_correo_cliente(datos_fila)
                        if spot_cli_e:
                            ea1, ea2 = st.columns(2)
                            n_corr_cli = ea1.text_input("Correo del cliente", value=str(datos_fila["Correo"]), key=f"ec_corr_{kf}")
                            n_clave_cli = ea2.text_input("Contraseña del cliente (si aplica)", value=str(datos_fila["Clave_Spotify"]), key=f"ec_clave_{kf}")
                        else:
                            n_corr_cli = str(datos_fila["Correo"])
                            n_clave_cli = str(datos_fila["Clave_Spotify"])
                            st.caption(f"Está en la pantalla: **{datos_fila['Correo']}** | Perfil: **{datos_fila['Perfil_Pantalla']}**. El correo y la clave de esa cuenta se cambian en Soportes > Actualizar Credenciales. Si lo registraste en la pantalla equivocada, muévelo aquí abajo.")
                        i_pin_e = None if spot_cli_e else buscar_fila_inv(df_inv_ed, datos_fila)
                        if i_pin_e is not None:
                            n_pin_e = st.text_input("PIN del perfil", value=str(df_inv_ed.loc[i_pin_e, "PIN"]), key=f"ec_pin_{kf}", help="Es el PIN de esta pantalla en el inventario. Si lo cambias aquí, también cambia allá. Si mueves al cliente a otra pantalla, se ignora.")
                        else:
                            n_pin_e = None
                        monto_original = float(to_float(datos_fila["Monto"]))
                        n_monto = st.number_input("Monto del servicio ($)", min_value=0.0, step=0.5, value=monto_original, key=f"ec_monto_{kf}")
                        disp_e = df_inv_ed[(df_inv_ed["Plataforma"] == datos_fila["Plataforma"]) & (df_inv_ed["Estado"] == "Disponible")]
                        opc_reasig = {"(Dejarlo en su pantalla actual)": None}
                        for i_d, r_d in disp_e.iterrows():
                            opc_reasig[f"{r_d['Correo']} - {r_d['Perfil_Pantalla']}"] = i_d
                        sel_reasig = st.selectbox("Mover a otra pantalla libre (si lo registraste en la equivocada)", list(opc_reasig.keys()), key=f"ec_reasig_{kf}")
                        ant_revision = st.checkbox("Si lo muevo: la pantalla anterior queda 🔴 En Revisión (marca esto solo si el cliente sí la llegó a usar). Si no, vuelve a Disponible.", value=False, key=f"ec_antrev_{kf}")
                        
                        liberar_pant = st.checkbox("Al eliminar, liberar su pantalla (queda 🔴 En Revisión para cambiar el PIN)", value=True, key=f"ec_lib_{kf}")
                        col_btn1, col_btn2 = st.columns(2)
                        if col_btn1.form_submit_button("💾 Guardar Cambios", type="primary"):
                            nombre_final = " ".join(str(n_nombre).split())
                            if nombre_final == "":
                                st.error("⚠️ El nombre no puede estar vacío.")
                            else:
                                nombre_actual = str(datos_fila["Cliente"])
                                nota_nombre = ""
                                if nombre_final != nombre_actual:
                                    filas_ren = df_c.index[df_c["Cliente"] == nombre_actual].tolist() if n_todos else [idx_real]
                                    nombre_final, se_unio = nombre_canonico(df_c.drop(index=filas_ren), nombre_final)
                                    df_c.loc[filas_ren, "Cliente"] = nombre_final
                                    if n_todos:
                                        codigos_renombrar(nombre_actual, nombre_final)
                                    nota_nombre = f" Nombre: «{nombre_actual}» → «{nombre_final}» ({len(filas_ren)} servicio(s))" + (", unido al cliente que ya existía." if se_unio else ".")
                                df_c.at[idx_real, "Telefono"] = str(n_tel)
                                df_c.at[idx_real, "Fecha_Corte"] = str(n_f_corte)
                                df_c.at[idx_real, "Estado_Servicio"] = str(n_est)
                                if abs(float(n_monto) - monto_original) > 0.001:
                                    df_c.at[idx_real, "Monto"] = str(round(n_monto, 2))
                                inv_cambio = False
                                nuevo_i_sel = opc_reasig[sel_reasig]
                                if nuevo_i_sel is not None:
                                    # HISTORIAL SPOTIFY (Si lo mueves a otra pantalla, registrar a donde estaba)
                                    if spot_cli_e and i_pin_e is not None:
                                        registrar_historial_spotify(datos_fila["Correo"], df_inv_ed.loc[i_pin_e, "Correo"])
                                        
                                    df_c, df_inv_ed = reasignar_servicio(df_c, df_inv_ed, idx_real, nuevo_i_sel, n_corr_cli if spot_cli_e else "", ant_revision)
                                    inv_cambio = True
                                elif spot_cli_e:
                                    df_c, df_inv_ed = cambiar_correo_spotify(df_c, df_inv_ed, idx_real, n_corr_cli)
                                    inv_cambio = True
                                if n_pin_e is not None and nuevo_i_sel is None and str(n_pin_e).strip() != str(df_inv_ed.loc[i_pin_e, "PIN"]):
                                    df_inv_ed.at[i_pin_e, "PIN"] = str(n_pin_e).strip()
                                    inv_cambio = True
                                if spot_cli_e:
                                    df_c.at[idx_real, "Clave_Spotify"] = str(n_clave_cli)
                                guardar_tabla("clientes", df_c, COLUMNAS_CLI)
                                if inv_cambio:
                                    guardar_tabla("inventario", df_inv_ed, COLUMNAS_INV)
                                tels_cli = {"".join(ch for ch in str(t) if ch.isdigit()) for t in df_c[df_c["Cliente"] == nombre_final]["Telefono"]}
                                tels_cli.discard("")
                                tels_cli.discard("58")
                                nota_tel = " ⚠️ Este cliente tiene teléfonos distintos en sus servicios; revísalos." if len(tels_cli) > 1 else ""
                                st.session_state.aviso_bd = "¡Cliente actualizado en la nube!" + (" Cambié también su pantalla en el inventario." if nuevo_i_sel is not None else "") + nota_nombre + nota_tel
                                if nombre_final != nombre_actual:
                                    st.session_state.sel_cli_forzado = nombre_final
                                st.rerun()

                        if col_btn2.form_submit_button("🗑️ Eliminar Registro de la Nube"): 
                            if liberar_pant:
                                df_inv_lib = leer_tabla("inventario", COLUMNAS_INV)
                                i_lib = buscar_fila_inv(df_inv_lib, datos_fila)
                                if i_lib is not None:
                                    liberar_al_cortar(df_inv_lib, i_lib, datos_fila)
                                    guardar_tabla("inventario", df_inv_lib, COLUMNAS_INV)
                                    # HISTORIAL SPOTIFY
                                    if datos_fila["Plataforma"] == "SPOTIFY":
                                        registrar_historial_spotify(datos_fila["Correo"], df_inv_lib.loc[i_lib, "Correo"])
                                        
                            df_c = df_c.drop(idx_real)
                            guardar_tabla("clientes", df_c, COLUMNAS_CLI)
                            st.session_state.reset_edit_cli = True
                            st.warning("¡Registro borrado para siempre!")
                            st.rerun()
        else:
            st.info("La Base de Datos de Clientes está completamente vacía.")
            
    elif opcion_bd == "📦 Inventario Completo de Cuentas":
        st.subheader("Todas las Matrices y Perfiles")
        df_i = leer_tabla("inventario", COLUMNAS_INV)
        
        if not df_i.empty:
            df_c_orf = leer_tabla("clientes", COLUMNAS_CLI)
            grupos_dup_inv = pantallas_duplicadas(df_i)
            if grupos_dup_inv:
                filas_dup_inv = [i for g in grupos_dup_inv for i in g]
                st.error(f"⚠️ Hay {len(grupos_dup_inv)} pantalla(s) REPETIDAS en el inventario (misma cuenta y mismo perfil, {len(filas_dup_inv)} filas). Por eso una puede salir 'Disponible' aunque ya la vendiste, o 'sin cliente'.")
                st.dataframe(df_i.loc[filas_dup_inv, ["Plataforma", "Correo", "Perfil_Pantalla", "Estado", "PIN", "Fecha_Pago"]].sort_values(["Plataforma", "Correo", "Perfil_Pantalla"]), hide_index=True)
                st.caption("Al unirlas queda una sola por cada grupo: Ocupada si algún cliente la tiene. Descarga una copia de seguridad en Configuración antes, por si acaso.")
                if st.button("🧹 Unir pantallas repetidas", key="btn_unir_dup_inv", type="primary"):
                    df_i_ok, n_quit = limpiar_duplicados(df_i.copy(), df_c_orf)
                    guardar_tabla("inventario", df_i_ok, COLUMNAS_INV)
                    st.session_state.aviso_bd = f"¡Listo! Quité {n_quit} pantalla(s) repetida(s)."
                    st.rerun()
            df_orf = pantallas_huerfanas(df_i, df_c_orf)
            n_rev_i = int((df_i["Estado"] == "🔴 En Revisión").sum())
            if not df_orf.empty:
                st.warning(f"🔎 Encontré {len(df_orf)} pantalla(s) que no te salen para vender y que ningún cliente tiene:")
                st.dataframe(df_orf, hide_index=True)
                if st.button("🔓 Liberar estas pantallas (pasan a Disponible)", key="btn_liberar_orf", type="primary"):
                    df_i.loc[df_orf.index, "Estado"] = "Disponible"
                    guardar_tabla("inventario", df_i, COLUMNAS_INV)
                    st.session_state.aviso_bd = f"¡Listo! {len(df_orf)} pantalla(s) volvieron a Disponible."
                    st.rerun()
            else:
                st.success("✅ Todas las pantallas Ocupadas tienen un cliente asignado.")
            if n_rev_i:
                st.caption(f"Además hay {n_rev_i} pantalla(s) en 🔴 En Revisión: no salen para vender hasta que las reactives en el Panel Diario.")
            busq_inv = st.text_input("🔍 Buscar (plataforma, correo, perfil, región, estado...)", key="busq_inv", placeholder="Escribe y la lista se filtra")
            if busq_inv.strip():
                _ti = busq_inv.strip().lower()
                df_vista_i = df_i[df_i.apply(lambda r: _ti in " ".join(r.astype(str)).lower(), axis=1)]
            else:
                df_vista_i = df_i
            st.caption(f"Mostrando {len(df_vista_i)} de {len(df_i)} pantallas")
            if df_vista_i.empty:
                st.info("No hay pantallas que coincidan con la búsqueda.")
            else:
                st.markdown(tabla_inventario_agrupada(df_vista_i), unsafe_allow_html=True)
            with st.expander("Ver como tabla normal (para ordenar o copiar)"):
                st.dataframe(df_vista_i, hide_index=True)
            
            st.markdown("---")
            st.subheader("✏️ Editar Inventario")
            
            opciones_inv = [f"{r['Plataforma']} | {r['Correo']} - Perfil: {r['Perfil_Pantalla']}" for _, r in df_vista_i.iterrows()]
            inv_a_editar = st.selectbox("Selecciona la pantalla exacta a modificar:", ["---"] + opciones_inv, index=1 if len(opciones_inv) == 1 else 0, key="edit_inv_sel")
            
            if inv_a_editar != "---":
                filtro_busqueda_i = df_i.apply(lambda r: f"{r['Plataforma']} | {r['Correo']} - Perfil: {r['Perfil_Pantalla']}", axis=1) == inv_a_editar
                idx_real_i = df_i.index[filtro_busqueda_i].tolist()[0]
                datos_fila_i = df_i.loc[idx_real_i]
                
                with st.form("form_edit_inv"):
                    ci1, ci2, ci3, ci4 = st.columns(4)
                    
                    opc_est_inv = ["Disponible", "Ocupado", "🔴 En Revisión", "En Reposo"]
                    est_act_i = "En Reposo" if es_reposo(datos_fila_i["Estado"]) else datos_fila_i["Estado"]
                    idx_est_inv = opc_est_inv.index(est_act_i) if est_act_i in opc_est_inv else 0
                    ni_est = ci1.selectbox("Estado", opc_est_inv, index=idx_est_inv)
                    if es_reposo(datos_fila_i["Estado"]):
                        f_fin_i = fin_reposo(datos_fila_i["Estado"])
                        ci1.caption(f"🛌 Reposo hasta {f_fin_i.strftime('%d/%m/%Y')}. Elige 'Disponible' para quitarlo de TODA la cuenta." if f_fin_i else "🛌 En reposo sin fecha. Elige 'Disponible' para quitarlo de TODA la cuenta.")
                    
                    ni_pin = ci2.text_input("PIN", value=str(datos_fila_i["PIN"]))
                    
                    ni_costo = ci3.text_input("Costo ($)", value=str(datos_fila_i.get("Costo_Matriz", "0.0")))
                    
                    try:
                        fecha_pago_act = pd.to_datetime(datos_fila_i["Fecha_Pago"]).date()
                    except:
                        fecha_pago_act = hoy_ve()
                        
                    ni_f_pago = ci4.date_input("Próximo Pago", value=fecha_pago_act)
                    
                    col_btn1_i, col_btn2_i = st.columns(2)
                    
                    if col_btn1_i.form_submit_button("💾 Guardar Cambios", type="primary"):
                        if ni_est == "En Reposo":
                            if not es_reposo(datos_fila_i["Estado"]):
                                poner_reposo_cuenta(df_i, idx_real_i)      # reposa toda la cuenta
                        elif ni_est == "Disponible" and es_reposo(datos_fila_i["Estado"]):
                            quitar_reposo_cuenta(df_i, idx_real_i)         # se levanta a toda la cuenta
                        else:
                            df_i.at[idx_real_i, "Estado"] = str(ni_est)
                        df_i.at[idx_real_i, "PIN"] = str(ni_pin)
                        df_i.at[idx_real_i, "Costo_Matriz"] = str(ni_costo)
                        df_i.at[idx_real_i, "Fecha_Pago"] = str(ni_f_pago)
                        guardar_tabla("inventario", df_i, COLUMNAS_INV)
                        st.success("¡Inventario actualizado en la nube!")
                        st.rerun()
                        
                    if col_btn2_i.form_submit_button("🗑️ Eliminar esta pantalla"):
                        df_i = df_i.drop(idx_real_i)
                        guardar_tabla("inventario", df_i, COLUMNAS_INV)
                        st.warning("¡Pantalla individual eliminada para siempre!")
                        st.rerun()
                        

            st.markdown("---")
            st.subheader("🗑️ Eliminar una cuenta completa")
            st.caption("Borra la cuenta con todos sus perfiles de una sola vez. Antes de hacerlo, descarga una copia de seguridad en Configuración.")
            mats_del = df_i[~df_i["IP_Region"].str.startswith("EXTRA")].drop_duplicates(subset=["Plataforma", "Correo"])
            opc_del = mats_del.apply(lambda r: f"{r['Plataforma']} | {r['Correo']}", axis=1).tolist()
            cta_del = st.selectbox("Selecciona la cuenta matriz a eliminar:", ["--- Seleccione ---"] + opc_del, key="del_cta_sel")

            if cta_del != "--- Seleccione ---":
                plat_del, corr_del = cta_del.split(" | ", 1)
                n_perf_del = len(df_i[(df_i["Plataforma"] == plat_del) & (df_i["Correo"] == corr_del)])
                extras_del = df_i[(df_i["Plataforma"] == plat_del) & (df_i["IP_Region"] == f"EXTRA de {corr_del}")]
                df_c_del = leer_tabla("clientes", COLUMNAS_CLI)
                cli_del = df_c_del[(df_c_del["Plataforma"] == plat_del) & (df_c_del["Correo"] == corr_del)]
                st.info(f"Esta cuenta tiene **{n_perf_del} perfiles**, **{len(extras_del)} perfil(es) extra** vinculados y **{cli_del['Cliente'].nunique()} cliente(s)** ({len(cli_del)} servicios).")

                accion_cli = st.radio("¿Qué hacemos con los clientes de esta cuenta?", ["Conservar a los clientes (solo se borra la cuenta)", "Eliminar también a sus clientes"], key="del_cta_cli")
                if plat_del in PLAT_CORREO_CLIENTE:
                    st.caption("En Spotify y Canva los clientes se registran con su propio correo, así que no se eliminan automáticamente. Búscalos en la base de clientes.")

                borrar_extras = False
                if len(extras_del) > 0:
                    borrar_extras = st.checkbox(f"Eliminar también sus {len(extras_del)} perfil(es) extra (si no, quedan como cuentas independientes)", value=True, key="del_cta_ext")

                conf_del = st.checkbox("Entiendo que esto no se puede deshacer", key="del_cta_conf")
                if st.button("🗑️ Eliminar cuenta completa", type="primary", key="btn_del_cta"):
                    if not conf_del:
                        st.error("⚠️ Marca la casilla de confirmación.")
                    else:
                        mask_cta = (df_i["Plataforma"] == plat_del) & (df_i["Correo"] == corr_del)
                        mask_ext = (df_i["Plataforma"] == plat_del) & (df_i["IP_Region"] == f"EXTRA de {corr_del}")
                        a_borrar = (mask_cta | mask_ext) if borrar_extras else mask_cta
                        if not borrar_extras:
                            df_i.loc[mask_ext, "IP_Region"] = "Independiente"
                        guardar_tabla("inventario", df_i[~a_borrar], COLUMNAS_INV)

                        if "Eliminar también" in accion_cli:
                            correos_cli = [corr_del] + (extras_del["Correo"].unique().tolist() if borrar_extras else [])
                            mask_cl = (df_c_del["Plataforma"] == plat_del) & (df_c_del["Correo"].isin(correos_cli))
                            guardar_tabla("clientes", df_c_del[~mask_cl], COLUMNAS_CLI)
                        st.success("¡Cuenta eliminada!")
                        st.rerun()
        else:
            st.info("El Inventario está completamente vacío.")

# ==============================================================================
# MÓDULO 4: FINANZAS 
# ==============================================================================
elif menu == "💰 Finanzas":
    st.header("Centro de Precios y Contabilidad 📊")
    
    st.markdown("### 💱 Tasa de Cambio Oficial")
    c_tasa1, c_tasa2 = st.columns([2, 1])
    with c_tasa1:
        t_man = st.number_input("Tasa Activa (Bs / USD)", min_value=0.01, value=to_float(st.session_state.tasa_cambio), step=0.01, key="fin_tasa")
        if t_man != st.session_state.tasa_cambio:
             st.session_state.tasa_cambio = t_man
             st.session_state.ultima_actualizacion = ahora_ve()
    with c_tasa2:
        st.write(" ")
        st.write(" ")
        if st.button("🔄 Consulta Binance P2P", type="secondary", key="fin_btn_bin"):
            t_n = obtener_tasa_binance()
            if t_n:
                st.session_state.tasa_cambio = t_n
                st.session_state.ultima_actualizacion = ahora_ve()
                st.success(f"¡Conectado! Tasa: **{t_n} Bs**")
                st.rerun()

    st.markdown("### 📋 Catálogo de Venta al Público")
    df_pre = leer_tabla("precios", COLUMNAS_PRE)

    # No recrear automáticamente productos que el usuario haya eliminado.
    # Los productos EXTRA faltantes se pueden volver a crear manualmente desde el formulario.
    st.caption("Los productos terminados en EXTRA son precios independientes de venta; no representan cuentas ni plataformas adicionales en el inventario.")
    st.table(df_pre[["Plataforma", "Costo_Matriz", "Precio_Venta_Perfil"]])

    st.markdown("#### ✏️ Agregar, editar o eliminar un producto del catálogo")
    st.caption("Elige un producto para editar su precio de venta y el costo de su cuenta matriz, o elige «Producto nuevo». Ejemplos de nombre: NETFLIX, NETFLIX EXTRA, AMAZON 3M (paquete de 3 meses: el precio es el total).")
    NUEVO_PROD = "➕ Producto nuevo"
    prod_sel = st.selectbox("Producto", [NUEVO_PROD] + df_pre["Plataforma"].astype(str).tolist(), key="fin_prod_sel")
    if prod_sel == NUEVO_PROD:
        p_nom = st.text_input("Nombre del producto", key="fin_prod_nuevo")
        p_vent0, p_cost0 = 0.0, 0.0
    else:
        p_nom = prod_sel
        fila_p = df_pre[df_pre["Plataforma"].astype(str) == prod_sel].iloc[0]
        p_vent0, p_cost0 = to_float(fila_p["Precio_Venta_Perfil"]), to_float(fila_p["Costo_Matriz"])
    kp = hashlib.md5(f"{prod_sel}|{p_vent0}|{p_cost0}".encode("utf-8")).hexdigest()[:10]
    pc1, pc2 = st.columns(2)
    p_vent = pc1.number_input("Precio de venta ($)", min_value=0.0, step=0.5, value=float(p_vent0), key=f"fin_pv_{kp}")
    p_cost = pc2.number_input("Costo de la cuenta matriz ($)", min_value=0.0, step=0.5, value=float(p_cost0), key=f"fin_pc_{kp}",
                              help="Lo que te cuesta la cuenta de esta plataforma. Se sugiere solo al registrar cuentas nuevas.")
    if st.button("💾 Guardar producto", type="primary", key="fin_prod_guardar"):
        nom_up = str(p_nom).upper().strip()
        if nom_up == "":
            st.error("⚠️ Escribe un nombre para el producto.")
        else:
            if not df_pre.empty and nom_up in df_pre["Plataforma"].astype(str).values:
                df_pre.loc[df_pre["Plataforma"].astype(str) == nom_up, ["Precio_Venta_Perfil", "Costo_Matriz"]] = [str(p_vent), str(p_cost)]
            else:
                nueva_fila = pd.DataFrame([{"Plataforma": nom_up, "Costo_Matriz": str(p_cost), "Precio_Venta_Perfil": str(p_vent)}])
                df_pre = pd.concat([df_pre, nueva_fila], ignore_index=True)
            guardar_tabla("precios", df_pre, COLUMNAS_PRE)
            st.success("¡Catálogo actualizado!")
            st.rerun()
    if prod_sel != NUEVO_PROD:
        with st.expander(f"🗑️ Eliminar «{prod_sel}» del catálogo"):
            st.warning("Esto solo quita el producto de la tabla de precios. No borra clientes, inventario ni pagos.")
            conf_prod = st.checkbox(f"Confirmo que quiero eliminar {prod_sel}", key=f"fin_conf_del_{kp}")
            if st.button("🗑️ Borrar producto", disabled=not conf_prod, key=f"fin_del_prod_{kp}"):
                guardar_tabla("precios", df_pre[df_pre["Plataforma"].astype(str) != str(prod_sel)].copy(), COLUMNAS_PRE)
                st.success(f"Se eliminó {prod_sel} del catálogo.")
                st.rerun()

    st.markdown("---")
    df_inv = leer_tabla("inventario", COLUMNAS_INV)
    df_cli = leer_tabla("clientes", COLUMNAS_CLI)
    df_pag = leer_tabla("pagos", COLUMNAS_PAG)

    # ---------- CUENTAS: costo, región y ganancia mensual esperada ----------
    st.markdown("### 💼 Tus cuentas: costo, región y ganancia mensual")
    st.info("💡 **Ingreso mensual** = lo que pagan hoy tus clientes activos, llevado a 1 mes (si alguien pagó 3 meses, se divide entre 3). **Costo** = lo que pagas por la cuenta más sus perfiles extra cada 31 días. Edita la **Región** o el **Costo** directamente en la tabla y pulsa Guardar.")

    inv_padre = {}
    for _, r_i in df_inv.iterrows():
        ip_i = str(r_i["IP_Region"])
        inv_padre[(r_i["Plataforma"], r_i["Correo"])] = ip_i[len("EXTRA de "):] if ip_i.startswith("EXTRA de ") else r_i["Correo"]

    ing_cuenta = {}
    ing_plat_mes = {}
    for _, r_c in df_cli[df_cli["Estado_Servicio"].isin(["Activo", "Congelado"])].iterrows():
        meses_c = max(to_float(r_c["Meses_Contratados"]), 1.0)
        mensual_c = to_float(r_c["Monto"]) / meses_c
        plat_c, corr_c = matriz_de_servicio(df_inv, r_c)
        ing_plat_mes[plat_c] = ing_plat_mes.get(plat_c, 0.0) + mensual_c
        if corr_c is not None:
            k_c = (plat_c, inv_padre.get((plat_c, corr_c), corr_c))
            ing_cuenta[k_c] = ing_cuenta.get(k_c, 0.0) + mensual_c

    filas_cta = []
    if not df_inv.empty:
        mats_f = df_inv[~df_inv["IP_Region"].str.startswith("EXTRA")].drop_duplicates(subset=["Plataforma", "Correo"])
        for _, r_m in mats_f.iterrows():
            plat_m, corr_m = r_m["Plataforma"], r_m["Correo"]
            perf_m = df_inv[(df_inv["Plataforma"] == plat_m) & (df_inv["Correo"] == corr_m)]
            c_base = to_float(r_m["Costo_Matriz"])
            c_tot, c_ext, n_ext = costo_con_extras(df_inv, plat_m, corr_m, c_base)
            ing_m = ing_cuenta.get((plat_m, corr_m), 0.0)
            _fp = pd.to_datetime(r_m["Fecha_Pago"], errors="coerce")
            if pd.isna(_fp):
                f_pago_m, txt_vence = pd.NaT, "Sin fecha"
            else:
                f_pago_m = _fp.normalize()
                d_pago = (f_pago_m.date() - hoy_ve()).days
                txt_vence = f"Vencida hace {abs(d_pago)} d" if d_pago < 0 else ("Hoy" if d_pago == 0 else f"En {d_pago} d")
            filas_cta.append({
                "Plataforma": plat_m, "Correo": corr_m, "Región": r_m["IP_Region"], "Fecha de pago": f_pago_m, "Vence": txt_vence,
                "Costo cuenta ($)": float(c_base), "Extras": int(n_ext), "Costo extras ($)": float(c_ext),
                "Costo total ($)": round(c_tot, 2), "Vendidos": f"{int((perf_m['Estado'] == 'Ocupado').sum())}/{len(perf_m)}",
                "Ingreso mensual ($)": round(ing_m, 2), "Ganancia mensual ($)": round(ing_m - c_tot, 2)
            })

    if filas_cta:
        df_cuentas = pd.DataFrame(filas_cta)
        df_cuentas["Fecha de pago"] = pd.to_datetime(df_cuentas["Fecha de pago"], errors="coerce")
        ediciones = []
        for plat_x in df_cuentas["Plataforma"].unique().tolist():
            sub_o = df_cuentas[df_cuentas["Plataforma"] == plat_x].reset_index(drop=True)
            ing_x = float(sub_o["Ingreso mensual ($)"].sum())
            cos_x = float(sub_o["Costo total ($)"].sum())
            titulo_x = f"📺 {plat_x}  ·  {len(sub_o)} cuenta(s)  ·  Ingreso ${ing_x:,.2f}  ·  Costo ${cos_x:,.2f}  ·  Ganancia ${ing_x - cos_x:,.2f}"
            with st.expander(titulo_x, expanded=False):
                sub_n = st.data_editor(
                    sub_o, key=f"ed_cuentas_{plat_x}", hide_index=True,
                    disabled=[c for c in sub_o.columns if c not in ("Región", "Fecha de pago", "Costo cuenta ($)")],
                    column_config={
                        "Plataforma": None,
                        "Región": st.column_config.TextColumn("Región (editable)"),
                        "Fecha de pago": st.column_config.DateColumn("Fecha de pago (editable)", format="DD/MM/YYYY"),
                        "Costo cuenta ($)": st.column_config.NumberColumn("Costo cuenta ($) (editable)", min_value=0.0, step=0.5, format="%.2f"),
                    }
                )
            ediciones.append((sub_o, sub_n))

        if st.button("💾 Guardar cambios de cuentas", type="primary", key="btn_guardar_cuentas"):
            df_inv_g = df_inv.copy()
            hubo = False
            region_mala = False
            for sub_o, sub_n in ediciones:
                for pos in range(len(sub_o)):
                    orig = sub_o.iloc[pos]
                    nuevo = sub_n.iloc[pos]
                    n_costo = to_float(nuevo["Costo cuenta ($)"])
                    n_reg = "" if pd.isna(nuevo["Región"]) else str(nuevo["Región"]).strip()
                    if n_reg.upper().startswith("EXTRA"):
                        region_mala = True
                        continue
                    m_g = (df_inv_g["Plataforma"] == orig["Plataforma"]) & (df_inv_g["Correo"] == orig["Correo"])
                    m_ext_g = (df_inv_g["Plataforma"] == orig["Plataforma"]) & (df_inv_g["IP_Region"] == f"EXTRA de {orig['Correo']}")
                    if abs(n_costo - float(orig["Costo cuenta ($)"])) > 1e-9 or n_reg != str(orig["Región"]):
                        df_inv_g.loc[m_g, "Costo_Matriz"] = str(n_costo)
                        df_inv_g.loc[m_g, "IP_Region"] = n_reg
                        hubo = True
                    n_fecha = pd.to_datetime(nuevo["Fecha de pago"], errors="coerce")
                    o_fecha = pd.to_datetime(orig["Fecha de pago"], errors="coerce")
                    if (not pd.isna(n_fecha)) and (pd.isna(o_fecha) or n_fecha.date() != o_fecha.date()):
                        df_inv_g.loc[m_g | m_ext_g, "Fecha_Pago"] = str(n_fecha.date())
                        hubo = True
            if region_mala:
                st.error("⚠️ La región no puede empezar con la palabra EXTRA (esa palabra se usa para los perfiles extra).")
            elif hubo:
                guardar_tabla("inventario", df_inv_g, COLUMNAS_INV)
                st.success("¡Cuentas actualizadas!")
                st.rerun()
            else:
                st.info("No hiciste ningún cambio.")
    else:
        st.info("Todavía no hay cuentas registradas.")

    if not df_inv.empty:
        extras_f = df_inv[df_inv["IP_Region"].str.startswith("EXTRA de ")].drop_duplicates(subset=["Plataforma", "Correo"])
        if not extras_f.empty:
            with st.expander(f"➕ Perfiles extra ({len(extras_f)}): editar su costo"):
                df_extras = pd.DataFrame([{
                    "Plataforma": r_x["Plataforma"], "Correo": r_x["Correo"],
                    "Lo paga la matriz": str(r_x["IP_Region"])[len("EXTRA de "):], "Costo extra ($)": float(to_float(r_x["Costo_Matriz"]))
                } for _, r_x in extras_f.iterrows()])
                df_ex_ed = st.data_editor(
                    df_extras, key="ed_extras", hide_index=True,
                    disabled=["Plataforma", "Correo", "Lo paga la matriz"],
                    column_config={"Costo extra ($)": st.column_config.NumberColumn("Costo extra ($) (editable)", min_value=0.0, step=0.5, format="%.2f")}
                )
                if st.button("💾 Guardar costos de extras", key="btn_guardar_extras"):
                    df_inv_x = df_inv.copy()
                    hubo_x = False
                    for pos in range(len(df_extras)):
                        orig_x = df_extras.iloc[pos]
                        n_c = to_float(df_ex_ed.iloc[pos]["Costo extra ($)"])
                        if abs(n_c - float(orig_x["Costo extra ($)"])) > 1e-9:
                            m_x = (df_inv_x["Plataforma"] == orig_x["Plataforma"]) & (df_inv_x["Correo"] == orig_x["Correo"])
                            df_inv_x.loc[m_x, "Costo_Matriz"] = str(n_c)
                            hubo_x = True
                    if hubo_x:
                        guardar_tabla("inventario", df_inv_x, COLUMNAS_INV)
                        st.success("¡Costos de extras actualizados!")
                        st.rerun()
                    else:
                        st.info("No hiciste ningún cambio.")

    # Resumen mensual esperado (por plataforma y global)
    ingreso_rec = float(sum(ing_plat_mes.values()))
    costo_rec = float(sum([to_float(x) for x in df_inv.drop_duplicates(subset=["Plataforma", "Correo"])["Costo_Matriz"]])) if not df_inv.empty else 0.0
    ganancia_rec = ingreso_rec - costo_rec
    ts_rec = st.session_state.tasa_cambio

    st.markdown("### 📈 Ganancia mensual esperada (con tus clientes activos de hoy)")
    q1, q2, q3 = st.columns(3)
    q1.metric("💵 Ingreso mensual", f"${ingreso_rec:,.2f}")
    q2.metric("💵 Costo mensual", f"${costo_rec:,.2f}")
    q3.metric("💵 Ganancia mensual", f"${ganancia_rec:,.2f}")
    qb1, qb2, qb3 = st.columns(3)
    qb1.metric("🇻🇪 Ingreso Bs", f"{ingreso_rec * ts_rec:,.2f} Bs")
    qb2.metric("🇻🇪 Costo Bs", f"{costo_rec * ts_rec:,.2f} Bs")
    qb3.metric("🇻🇪 Ganancia Bs", f"{ganancia_rec * ts_rec:,.2f} Bs")

    filas_plat = []
    plats_todas = sorted(set(list(ing_plat_mes.keys()) + (df_inv["Plataforma"].unique().tolist() if not df_inv.empty else [])))
    for plat_r in plats_todas:
        costo_p = float(sum([to_float(x) for x in df_inv[df_inv["Plataforma"] == plat_r].drop_duplicates(subset=["Correo"])["Costo_Matriz"]])) if not df_inv.empty else 0.0
        ing_p = ing_plat_mes.get(plat_r, 0.0)
        if costo_p > 0 or ing_p > 0:
            filas_plat.append({"Plataforma": plat_r, "Ingreso mensual": f"${ing_p:.2f}", "Costo mensual": f"${costo_p:.2f}", "Ganancia mensual": f"${ing_p - costo_p:.2f}"})
    if filas_plat:
        st.table(pd.DataFrame(filas_plat))

    st.markdown("---")
    st.markdown("## 🧾 Lo cobrado realmente (historial de pagos)")
    st.caption("Esto suma los pagos anotados en cada mes. Los clientes que registraste con fecha antigua cuentan en su mes original, por eso este número puede verse bajo aunque tu ganancia mensual esperada (arriba) sea positiva.")

    with st.expander("📥 Importar ventas actuales al historial (hazlo una sola vez)"):
        st.caption("Copia tus clientes actuales al historial de pagos, para que no empiecen en cero. No duplica lo que ya esté anotado.")
        if st.button("📥 Importar ahora", key="btn_imp_pagos", type="secondary"):
            base_imp = df_cli[df_cli["Estado_Servicio"] != "Pendiente"]
            existentes = set(zip(df_pag["Cliente"], df_pag["Plataforma"], df_pag["Perfil_Pantalla"], df_pag["Fecha"]))
            nuevos_imp = []
            for _, r_c in base_imp.iterrows():
                if (r_c["Cliente"], r_c["Plataforma"], r_c["Perfil_Pantalla"], r_c["Fecha_Inicio"]) in existentes:
                    continue
                nuevos_imp.append({
                    "Fecha": r_c["Fecha_Inicio"], "Cliente": r_c["Cliente"], "Plataforma": r_c["Plataforma"],
                    "Correo": r_c["Correo"], "Perfil_Pantalla": r_c["Perfil_Pantalla"], "Monto": r_c["Monto"],
                    "Metodo_Pago": r_c["Metodo_Pago"], "Meses": r_c["Meses_Contratados"], "Tipo": "Importado"
                })
            if nuevos_imp:
                if agregar_filas("pagos", pd.DataFrame(nuevos_imp), COLUMNAS_PAG):
                    st.success(f"¡Listo! Se importaron {len(nuevos_imp)} pagos.")
                    st.rerun()
            else:
                st.info("No hay nada nuevo que importar.")

    # Mes a revisar
    df_pag["Fecha_Real"] = pd.to_datetime(df_pag["Fecha"], errors="coerce")
    df_pag["Mes"] = df_pag["Fecha_Real"].dt.strftime("%Y-%m")
    df_pag["Monto_f"] = df_pag["Monto"].apply(to_float).astype(float)
    meses_disp = sorted([m for m in df_pag["Mes"].dropna().unique().tolist()], reverse=True)
    mes_actual = hoy_ve().strftime("%Y-%m")
    if mes_actual not in meses_disp:
        meses_disp.insert(0, mes_actual)
    mes_sel = st.selectbox("📅 Mes a revisar", meses_disp, key="fin_mes")
    df_mes = df_pag[df_pag["Mes"] == mes_sel]

    st.markdown("### 📊 Cobrado por plataforma en el mes elegido")
    st.caption("Ingresos: pagos recibidos en el mes elegido. Costos: lo que cuestan hoy tus cuentas por mes (31 días).")
    datos_finanzas = []
    
    for plat in df_pre["Plataforma"].unique():
        if es_paquete(plat):
            continue
        ing_plat = float(df_mes[df_mes["Plataforma"] == plat]["Monto_f"].sum())
        
        if not df_inv.empty:
            matrices_unicas = df_inv[df_inv["Plataforma"] == plat].drop_duplicates(subset=["Correo"])
            cost_plat = sum([to_float(x.get("Costo_Matriz", 0.0)) for _, x in matrices_unicas.iterrows()])
        else:
            cost_plat = 0.0
            
        if cost_plat > 0 or ing_plat > 0:
            datos_finanzas.append({
                "Plataforma": plat, 
                "Ingresos del mes": f"${ing_plat:.2f}", 
                "Costos Proveedor": f"${cost_plat:.2f}", 
                "Ganancia Neta": f"${ing_plat - cost_plat:.2f}"
            })
            
    if datos_finanzas:
        st.table(pd.DataFrame(datos_finanzas))
    else:
        st.info("Aún no hay movimientos financieros registrados.")

    st.markdown("---")
    
    ingresos_t = float(df_mes["Monto_f"].sum())
    
    if not df_inv.empty:
        matrices_todas = df_inv.drop_duplicates(subset=["Correo", "Plataforma"])
        costos_t = sum([to_float(x.get("Costo_Matriz", 0.0)) for _, x in matrices_todas.iterrows()])
    else:
        costos_t = 0.0
        
    ganancia_t = ingresos_t - costos_t
    ts = st.session_state.tasa_cambio
    
    st.markdown(f"### 💰 Flujo de caja del mes ({mes_sel}): cobrado vs. costos")
    m1, m2, m3 = st.columns(3)
    m1.metric("💵 Ingresos USD", f"${ingresos_t:,.2f}")
    m2.metric("💵 Costos USD", f"${costos_t:,.2f}")
    m3.metric("💵 Ganancia Neta USD", f"${ganancia_t:,.2f}")
    
    mb1, mb2, mb3 = st.columns(3)
    mb1.metric("🇻🇪 Ingresos Bs", f"{ingresos_t * ts:,.2f} Bs")
    mb2.metric("🇻🇪 Costos Bs", f"{costos_t * ts:,.2f} Bs")
    mb3.metric("🇻🇪 Ganancia Neta Bs", f"{ganancia_t * ts:,.2f} Bs")

    if not df_pag.empty:
        st.markdown("### 🗓️ Ingresos por mes")
        res_mes = df_pag.dropna(subset=["Mes"]).groupby("Mes")["Monto_f"].sum().reset_index().sort_values("Mes", ascending=False).head(12)
        res_mes["Monto_f"] = res_mes["Monto_f"].apply(lambda v: f"${v:,.2f}")
        res_mes.columns = ["Mes", "Ingresos"]
        st.table(res_mes)

    with st.expander(f"🧾 Ver los pagos de {mes_sel}"):
        if df_mes.empty:
            st.write("No hay pagos anotados en este mes.")
        else:
            st.table(df_mes.sort_values("Fecha_Real", ascending=False)[["Fecha", "Cliente", "Plataforma", "Perfil_Pantalla", "Monto", "Tipo"]])

# ==============================================================================
# MÓDULO 5: SOPORTES
# ==============================================================================
elif menu == "🛠️ Soportes":
    st.header("Soporte Técnico 🛠️")
    
    opcion_soporte = st.radio(
        "Selecciona la herramienta a utilizar:", 
        ["🏥 Hospital de Cuentas (Caídas)", "📨 Enviar accesos a varios", "🔄 Cambio Rápido Individual", "🔑 Actualizar Credenciales Matrices", "🩺 Atender Reporte"],
        horizontal=True,
        label_visibility="collapsed",
        key="sop_radio"
    )
    st.markdown("---")

    if opcion_soporte == "🏥 Hospital de Cuentas (Caídas)":
        st.subheader("🏥 Hospital de Cuentas (Sala de Espera y Reasignación)")
        st.info("Si una cuenta matriz se cae, pausa a sus clientes: quedan en la Sala de Espera sin perder días y la cuenta se elimina del inventario. Allí decides cliente por cliente: a quien no quiere esperar le asignas una pantalla nueva; a quien sí quiere esperar lo dejas en espera (la página te avisa cuando cumpla 28 días).")
        
        df_cli_m = leer_tabla("clientes", COLUMNAS_CLI)
        df_inv_m = leer_tabla("inventario", COLUMNAS_INV)
        
        c1, c2 = st.columns([1, 2])
        
        with c1:
            st.markdown("### 1. 🧊 Mandar a Reposo")
            if not df_inv_m.empty:
                mat_activas = df_inv_m[df_inv_m["Estado"].isin(["Ocupado", "🔴 En Revisión"])][["Plataforma", "Correo"]].drop_duplicates()
                sel_caida = st.selectbox("Selecciona la cuenta matriz afectada:", ["--- Seleccione ---"] + mat_activas.apply(lambda r: f"{r['Plataforma']} | {r['Correo']}", axis=1).tolist())
                
                if sel_caida != "--- Seleccione ---":
                    p_cai, c_cai = sel_caida.split(" | ")
                    afectados = df_cli_m[(df_cli_m["Plataforma"] == p_cai) & (df_cli_m["Correo"] == c_cai) & (df_cli_m["Estado_Servicio"] != "Pendiente")]
                    
                    st.write(f"👥 **{len(afectados)} cliente(s)** activos en esta cuenta.")
                    
                    dar_baja = st.checkbox("🗑️ Eliminar esta cuenta del inventario (no la voy a reactivar)", value=True, key="hosp_baja",
                                           help="Si la desmarcas, la cuenta queda 'En Revisión' como antes. Si la reactivas algún día, la registras de nuevo.")
                    if st.button("🧊 Pausar a todos (Congelar)", type="primary", use_container_width=True):
                        msg_freeze = f"¡Hola! Tenemos una falla temporal con tu cuenta de {p_cai}. Ya lo estamos solucionando. Tus días de servicio están pausados para que no pierdas dinero 🙏"
                        enlaces_html = [{"cliente": row["Cliente"], "telefono": row["Telefono"], "msg": msg_freeze} for _, row in afectados.iterrows()]
                            
                        df_cli_m.loc[afectados.index, "Estado_Servicio"] = "Congelado"
                        df_cli_m.loc[afectados.index, "Fecha_Congelamiento"] = str(hoy_ve())
                        m_cuenta = (df_inv_m["Plataforma"] == p_cai) & (df_inv_m["Correo"] == c_cai)
                        if dar_baja:
                            df_inv_m = df_inv_m[~m_cuenta]
                        else:
                            df_inv_m.loc[m_cuenta, "Estado"] = "🔴 En Revisión"
                        
                        guardar_tabla("clientes", df_cli_m, COLUMNAS_CLI)
                        guardar_tabla("inventario", df_inv_m, COLUMNAS_INV)
                        
                        st.session_state.m_hospital_freeze = enlaces_html
                        st.rerun()

                if st.session_state.get("m_hospital_freeze"):
                    st.success("✅ Clientes congelados. Avisa a los afectados:")
                    mostrar_envios("m_hospital_freeze", "💬 Enviar aviso", "limpiar_avisos", "Limpiar avisos")
                    
        with c2:
            st.markdown("### 2. 📋 Sala de Espera (Dar de Alta)")
            cong = df_cli_m[df_cli_m["Estado_Servicio"] == "Congelado"].copy()
            
            if cong.empty:
                st.success("No hay nadie en la sala de espera. ¡Todo al día! 😎")
            else:
                st.caption("Elige una pantalla nueva para cada cliente (puedes dejarlos en '---' si aún no tienes stock para todos). Al procesar, se les sumarán los días de compensación automáticamente.")
                
                disp = df_inv_m[df_inv_m["Estado"] == "Disponible"]
                proponer = st.checkbox("✨ Proponer pantallas libres automáticamente (puedes cambiarlas o dejarlas en espera)", key="hosp_proponer")
                usadas_prop = set()
                
                filas_ed = []
                for idx, r in cong.iterrows():
                    opc_disp = disp[disp["Plataforma"] == r["Plataforma"]]
                    lista_opc = ["--- (Dejar esperando)"] + [f"{rd['Correo']} - {rd['Perfil_Pantalla']} (ID:{_id})" for _id, rd in opc_disp.iterrows()]
                    
                    try:
                        f_cong = datetime.strptime(str(r["Fecha_Congelamiento"]), "%Y-%m-%d").date()
                    except ValueError:
                        f_cong = hoy_ve()
                    esp_hasta = f_cong + timedelta(days=DIAS_REPOSO)
                    
                    pre = "--- (Dejar esperando)"
                    if proponer:
                        for opt in lista_opc[1:]:
                            if opt not in usadas_prop:
                                pre = opt
                                usadas_prop.add(opt)
                                break
                    
                    filas_ed.append({
                        "_id": idx,
                        "Cliente": r["Cliente"],
                        "Plataforma": r["Plataforma"],
                        "Espera desde": f_cong.strftime("%d/%m"),
                        "28 días": ("✅ cumplidos" if esp_hasta <= hoy_ve() else esp_hasta.strftime("%d/%m")),
                        "Días Extra (Regalo)": 1,
                        "Nueva Pantalla": pre,
                        "_lista_opciones": lista_opc
                    })
                
                df_ed = pd.DataFrame(filas_ed)
                
                editado = st.data_editor(
                    df_ed,
                    hide_index=True,
                    disabled=["_id", "Cliente", "Plataforma", "Espera desde", "28 días", "_lista_opciones"],
                    column_config={
                        "_id": None,
                        "_lista_opciones": None,
                        "Días Extra (Regalo)": st.column_config.NumberColumn(min_value=0, max_value=30, width="small"),
                        "Nueva Pantalla": st.column_config.SelectboxColumn(
                            "Asignar Nueva Pantalla",
                            options=df_ed["_lista_opciones"].sum() if not df_ed.empty else [], 
                            width="large"
                        )
                    },
                    key="ed_hospital"
                )
                
                if st.button("🚀 Ejecutar Altas Médicas", type="primary"):
                    hubo_cambios = False
                    mensajes_react = []
                    
                    for i_f in range(len(df_ed)):
                        id_cli = df_ed.iloc[i_f]["_id"]
                        n_pant = str(editado.iloc[i_f]["Nueva Pantalla"])
                        d_extra = int(editado.iloc[i_f]["Días Extra (Regalo)"])
                        
                        if n_pant != "--- (Dejar esperando)" and "(ID:" in n_pant:
                            id_inv_new = int(n_pant.split("(ID:")[1].replace(")", ""))
                            cli_r = df_cli_m.loc[id_cli]
                            inv_n = df_inv_m.loc[id_inv_new]
                            
                            if df_inv_m.at[id_inv_new, "Estado"] == "Ocupado":
                                st.error(f"⚠️ Intentaste asignar la misma pantalla a dos clientes distintos. Revisa las asignaciones.")
                                st.stop()
                            
                            old_i = buscar_fila_inv(df_inv_m, cli_r)
                            if old_i is not None:
                                df_inv_m.at[old_i, "Estado"] = "🔴 En Revisión"
                            
                            df_cli_m.at[id_cli, "Correo"] = inv_n["Correo"]
                            df_cli_m.at[id_cli, "Perfil_Pantalla"] = inv_n["Perfil_Pantalla"]
                            df_cli_m.at[id_cli, "Clave_Spotify"] = ""
                            df_cli_m.at[id_cli, "Estado_Servicio"] = "Activo"
                            
                            try:
                                fc_congelada = datetime.strptime(cli_r["Fecha_Congelamiento"], "%Y-%m-%d").date()
                            except:
                                fc_congelada = hoy_ve()
                            dias_pausado = max(0, (hoy_ve() - fc_congelada).days)
                            
                            try:
                                fc_original = datetime.strptime(cli_r["Fecha_Corte"], "%Y-%m-%d").date()
                            except:
                                fc_original = hoy_ve()
                            
                            nueva_fc = fc_original + timedelta(days=dias_pausado + d_extra)
                            df_cli_m.at[id_cli, "Fecha_Corte"] = str(nueva_fc)
                            df_cli_m.at[id_cli, "Fecha_Congelamiento"] = ""
                            
                            df_inv_m.at[id_inv_new, "Estado"] = "Ocupado"
                            hubo_cambios = True
                            
                            plantilla_dat = cargar_plantilla("soporte")
                            cuerpo = plantilla_dat.replace("[plataforma]", cli_r["Plataforma"]).replace("[correo]", inv_n["Correo"]).replace("[clave]", inv_n["Clave"]).replace("[perfil]", inv_n["Perfil_Pantalla"]).replace("[pin]", inv_n["PIN"]).replace("[fecha_corte]", nueva_fc.strftime('%d/%m/%Y'))
                            
                            msg_react = f"¡Hola {cli_r['Cliente']}! Tu servicio ya está reactivado y te sumamos {d_extra} día(s) por el inconveniente 🙌\n\n{cuerpo}"
                            mensajes_react.append({"cliente": cli_r["Cliente"], "telefono": cli_r["Telefono"], "msg": msg_react})
                            
                    if hubo_cambios:
                        guardar_tabla("clientes", df_cli_m, COLUMNAS_CLI)
                        guardar_tabla("inventario", df_inv_m, COLUMNAS_INV)
                        st.session_state.m_hospital_react = mensajes_react
                        st.rerun()
                    else:
                        st.info("No seleccionaste ninguna pantalla nueva.")
                        
                if st.session_state.get("m_hospital_react"):
                    st.success("✅ Clientes reactivados y pantallas mudadas con éxito. Envíales sus accesos nuevos:")
                    mostrar_envios("m_hospital_react", "💬 Enviar accesos", "limpiar_react", "Limpiar lista")

    elif opcion_soporte == "📨 Enviar accesos a varios":
        st.info("Elige a los clientes (escribe para buscar) y te armo el mensaje con TODOS sus accesos actuales. Con teléfono: botón de WhatsApp. Sin teléfono: el mensaje para copiar. Útil si perdiste la lista después de reubicar clientes.")
        df_cli_env, df_inv_env = leer_tabla("clientes", COLUMNAS_CLI), leer_tabla("inventario", COLUMNAS_INV)
        df_act_env = df_cli_env[df_cli_env["Estado_Servicio"] == "Activo"]
        nombres_env = sorted(df_act_env["Cliente"].unique(), key=lambda x: str(x).lower())
        sel_env = st.multiselect("Clientes:", nombres_env, key="envio_multi")
        if sel_env:
            st.button("Limpiar selección", key="limpiar_envio_multi", on_click=lambda: st.session_state.update(envio_multi=[]))
        for cli_e in sel_env:
            g_env = df_act_env[df_act_env["Cliente"] == cli_e]
            msg_e = mensaje_accesos_cliente(cli_e, g_env, df_cli_env, df_inv_env)
            tel_e = telefono_de(g_env)
            if not msg_e:
                st.markdown(f"• **{cli_e}** ⚠️ no encontré los datos de sus pantallas en el inventario.")
                continue
            if enlace_whatsapp(tel_e, msg_e):
                st.markdown(f"• **{cli_e}** " + link_wa_html(tel_e, msg_e, "💬 Enviar accesos"), unsafe_allow_html=True)
                with st.expander(f"📋 Ver mensaje de {cli_e}"):
                    st.code(msg_e, language="markdown")
            else:
                with st.expander(f"• {cli_e} ⚠️ sin teléfono: copiar mensaje"):
                    st.code(msg_e, language="markdown")

    elif opcion_soporte == "🔄 Cambio Rápido Individual":
        df_cli, df_inv = leer_tabla("clientes", COLUMNAS_CLI), leer_tabla("inventario", COLUMNAS_INV)
        if not df_cli.empty:
            cli_sop = st.selectbox("1. Cliente:", ["---"] + sorted(df_cli["Cliente"].unique()))
            if cli_sop != "---":
                df_f = df_cli[(df_cli["Cliente"] == cli_sop) & (df_cli["Estado_Servicio"] != "Pendiente")]
                serv_af = st.selectbox("2. Servicio:", [""] + [f"{r['Plataforma']} | 📧 {r['Correo']} | Perfil: {r['Perfil_Pantalla']} (ID:{idx})" for idx, r in df_f.iterrows()])
                if serv_af:
                    idx_cli = int(serv_af.split("(ID:")[1].replace(")", "")); d_viejo = df_cli.loc[idx_cli]; plat_af = d_viejo["Plataforma"]
                    disp = df_inv[(df_inv["Estado"] == "Disponible") & (df_inv["Plataforma"] == plat_af)]
                    if disp.empty: st.error("⚠️ No hay libres.")
                    else:
                        p_n = st.selectbox("3. Pantalla Nueva:", disp.apply(lambda r: f"{r['Correo']} - {r['Perfil_Pantalla']}", axis=1).tolist())
                        if st.button("🚀 Intercambiar", type="primary"):
                            idx_n = disp.index[disp.apply(lambda r: f"{r['Correo']} - {r['Perfil_Pantalla']}", axis=1) == p_n].tolist()[0]
                            d_n = df_inv.loc[idx_n]
                            if not (m_v := df_inv[(df_inv["Correo"] == d_viejo["Correo"]) & (df_inv["Perfil_Pantalla"] == d_viejo["Perfil_Pantalla"])]).empty: df_inv.at[m_v.index[0], "Estado"] = "🔴 En Revisión"
                            df_inv.at[idx_n, "Estado"] = "Ocupado"; df_cli.at[idx_cli, "Correo"] = d_n["Correo"]; df_cli.at[idx_cli, "Perfil_Pantalla"] = d_n["Perfil_Pantalla"]; df_cli.at[idx_cli, "Clave_Spotify"] = ""
                            guardar_tabla("inventario", df_inv, COLUMNAS_INV); guardar_tabla("clientes", df_cli, COLUMNAS_CLI)
                            try: fc_obj = pd.to_datetime(d_viejo['Fecha_Corte']).strftime('%d/%m/%Y')
                            except: fc_obj = d_viejo['Fecha_Corte']
                            msg = cargar_plantilla("soporte").replace("[plataforma]", plat_af).replace("[correo]", d_n['Correo']).replace("[clave]", d_n['Clave']).replace("[perfil]", d_n['Perfil_Pantalla']).replace("[pin]", d_n['PIN']).replace("[fecha_corte]", fc_obj)
                            st.success("¡Listo!"); st.code(msg, language="markdown")

    elif opcion_soporte == "🔑 Actualizar Credenciales Matrices":
        st.info("🔑 Actualiza el correo, contraseña o el costo de inversión de la cuenta.")
        df_inv_cred, df_cli_cred = leer_tabla("inventario", COLUMNAS_INV), leer_tabla("clientes", COLUMNAS_CLI)
        if not df_inv_cred.empty:
            matriz_a_editar = st.selectbox("Cuenta matriz:", ["---"] + df_inv_cred[["Plataforma", "Correo"]].drop_duplicates().apply(lambda r: f"{r['Plataforma']} | {r['Correo']}", axis=1).tolist())
            if matriz_a_editar != "---":
                plat_sel, corr_sel = matriz_a_editar.split(" | ")
                datos_act = df_inv_cred[(df_inv_cred["Plataforma"] == plat_sel) & (df_inv_cred["Correo"] == corr_sel)].iloc[0]
                nuevo_correo = st.text_input("Correo", value=datos_act["Correo"])
                nueva_clave = st.text_input("Contraseña", value=datos_act["Clave"])
                cost_act = to_float(datos_act.get("Costo_Matriz", 0.0))
                nuevo_costo = st.number_input("Costo de la Cuenta ($)", min_value=0.0, value=float(cost_act), step=0.5)
                if st.button("💾 Actualizar Cuenta", type="primary"):
                    mask_inv = (df_inv_cred["Plataforma"] == plat_sel) & (df_inv_cred["Correo"] == corr_sel)
                    df_inv_cred.loc[mask_inv, "Correo"] = nuevo_correo; df_inv_cred.loc[mask_inv, "Clave"] = nueva_clave; df_inv_cred.loc[mask_inv, "Costo_Matriz"] = str(nuevo_costo)
                    df_inv_cred.loc[(df_inv_cred["Plataforma"] == plat_sel) & (df_inv_cred["IP_Region"] == f"EXTRA de {corr_sel}"), "IP_Region"] = f"EXTRA de {nuevo_correo}"
                    df_cli_cred.loc[(df_cli_cred["Plataforma"] == plat_sel) & (df_cli_cred["Correo"] == corr_sel), "Correo"] = nuevo_correo
                    guardar_tabla("inventario", df_inv_cred, COLUMNAS_INV); guardar_tabla("clientes", df_cli_cred, COLUMNAS_CLI); st.rerun()

    elif opcion_soporte == "🩺 Atender Reporte":
        st.info("🩺 Un cliente te reporta un problema leve que no requiere cambiarle la pantalla.")
        df_cli_rep, df_inv_rep = leer_tabla("clientes", COLUMNAS_CLI), leer_tabla("inventario", COLUMNAS_INV)
        cli_rep = st.selectbox("1. Cliente:", ["---"] + sorted(df_cli_rep["Cliente"].unique())) if not df_cli_rep.empty else "---"
        if cli_rep != "---":
            df_f_rep = df_cli_rep[(df_cli_rep["Cliente"] == cli_rep) & (df_cli_rep["Estado_Servicio"] != "Pendiente")]
            serv_rep = st.selectbox("2. Servicio:", [""] + [f"{r['Plataforma']} | 📧 {r['Correo']} | Perfil: {r['Perfil_Pantalla']} (ID:{idx})" for idx, r in df_f_rep.iterrows()])
            if serv_rep:
                idx_rep = int(serv_rep.split("(ID:")[1].replace(")", "")); d_rep = df_cli_rep.loc[idx_rep]
                tipo_rep = st.selectbox("3. Falla:", ["---", "⏳ Caída / tardé en responder (agregar días)", "📩 Perdió datos (reenviar)", "🔢 PIN no coincide", "🔑 El correo o la clave no funcionan", "💳 La cuenta matriz sale sin pago", "📺 La pantalla falla o no abre"])
                
                m_inv_rep = df_inv_rep[(df_inv_rep["Plataforma"] == d_rep["Plataforma"]) & (df_inv_rep["Correo"] == d_rep["Correo"]) & (df_inv_rep["Perfil_Pantalla"] == d_rep["Perfil_Pantalla"])]
                
                if tipo_rep == "⏳ Caída / tardé en responder (agregar días)":
                    try: fc_rep = pd.to_datetime(d_rep["Fecha_Corte"]).date()
                    except Exception: fc_rep = None
                    if fc_rep is None:
                        st.error("Este servicio no tiene una fecha de corte válida. Corrígela en Base de Datos.")
                    else:
                        st.markdown(f"**Fecha de corte actual:** {fc_rep.strftime('%d/%m/%Y')}")
                        desde_rep = st.date_input("📅 ¿Desde qué día dejaste de contestar?", value=hoy_ve(), max_value=hoy_ve(), key=f"rep_desde_{idx_rep}")
                        dias_auto = max((hoy_ve() - desde_rep).days, 1)
                        manual_dias = st.checkbox("Ajustar los días a mano", value=False, key=f"rep_manual_{idx_rep}")
                        if manual_dias:
                            dias_perd = st.number_input("Días a agregar (1 a 31)", min_value=1, max_value=31, value=min(dias_auto, 31), step=1, key=f"rep_dias_{idx_rep}")
                        else:
                            dias_perd = dias_auto
                        if dias_perd > 31:
                            st.warning(f"⚠️ Son {dias_perd} días, más de lo normal. Revisa la fecha o ajústalos a mano.")
                        todos_serv = st.checkbox("Aplicar a todos los servicios de este cliente", value=False, key=f"rep_todos_{idx_rep}")
                        st.info(f"Sin respuesta desde **{desde_rep.strftime('%d/%m/%Y')}** → **{int(dias_perd)} día(s)** → nueva fecha de corte: **{(fc_rep + timedelta(days=int(dias_perd))).strftime('%d/%m/%Y')}**")
                        if st.button("➕ Agregar días y generar mensaje", type="primary", key=f"btn_rep_dias_{idx_rep}"):
                            for i_d in (df_f_rep.index.tolist() if todos_serv else [idx_rep]):
                                try: f_v = pd.to_datetime(df_cli_rep.at[i_d, "Fecha_Corte"]).date()
                                except Exception: continue
                                df_cli_rep.at[i_d, "Fecha_Corte"] = str(f_v + timedelta(days=int(dias_perd)))
                            guardar_tabla("clientes", df_cli_rep, COLUMNAS_CLI)
                            nueva_fc = (fc_rep + timedelta(days=int(dias_perd))).strftime('%d/%m/%Y')
                            cuenta_serv = "tus servicios" if todos_serv else f"tu servicio de {d_rep['Plataforma']}"
                            st.session_state.m_rep_dias = {"msg": f"¡Hola! Disculpa la demora y el inconveniente 🙏 Te agregué {int(dias_perd)} día(s) a {cuenta_serv} por el tiempo perdido. Tu nueva fecha de corte es el {nueva_fc}.", "tel": telefono_de(df_f_rep)}
                            st.rerun()
                    if st.session_state.get("m_rep_dias"):
                        st.success("¡Listo! Días agregados. Mensaje para el cliente:")
                        _m = st.session_state.m_rep_dias
                        if enlace_whatsapp(_m["tel"], _m["msg"]):
                            st.markdown(link_wa_html(_m["tel"], _m["msg"], "💬 Enviar por WhatsApp"), unsafe_allow_html=True)
                        st.code(_m["msg"], language="markdown")
                        st.button("Limpiar mensaje", key="limpiar_rep_dias", on_click=lambda: st.session_state.pop("m_rep_dias", None))
                elif tipo_rep == "📺 La pantalla falla o no abre":
                    st.info("Para este caso usa **🔄 Cambio Rápido Individual**: le asigna una pantalla nueva y deja la vieja en revisión. Si le pasa a varios clientes de la misma cuenta, usa **🏥 Hospital de Cuentas**.")
                elif tipo_rep == "🔑 El correo o la clave no funcionan":
                    if m_inv_rep.empty:
                        st.warning("No encontré esta pantalla en el inventario. Revísala en Base de Datos.")
                    else:
                        i_inv = m_inv_rep.index[0]; d_inv = df_inv_rep.loc[i_inv]
                        st.markdown("**Datos guardados en tu sistema:**")
                        st.code(str(d_inv["Correo"]), language="markdown"); st.code(str(d_inv["Clave"]), language="markdown")
                        nueva_clave_rep = st.text_input("Clave correcta (cámbiala solo si cambió en la plataforma):", value=str(d_inv["Clave"]), key=f"rep_clave_{idx_rep}")
                        st.caption("Si lo que cambió fue el correo de la cuenta, usa **🔑 Actualizar Credenciales Matrices**.")
                        if st.button("💾 Guardar clave y generar mensaje", type="primary", key=f"btn_rep_clave_{idx_rep}"):
                            if nueva_clave_rep.strip() == "":
                                st.error("⚠️ La clave no puede estar vacía.")
                            else:
                                if nueva_clave_rep.strip() != str(d_inv["Clave"]):
                                    mask_cl = (df_inv_rep["Plataforma"] == d_inv["Plataforma"]) & (df_inv_rep["Correo"] == d_inv["Correo"])
                                    df_inv_rep.loc[mask_cl, "Clave"] = nueva_clave_rep.strip()
                                    guardar_tabla("inventario", df_inv_rep, COLUMNAS_INV)
                                st.success("Datos al día. Mensaje listo:")
                                st.code(armar_mensaje_datos(d_inv["Plataforma"], d_inv["Correo"], nueva_clave_rep.strip(), d_inv["Perfil_Pantalla"], d_inv["PIN"], d_rep["Fecha_Corte"]), language="markdown")
                elif tipo_rep == "📩 Perdió datos (reenviar)":
                    partes_dat, fechas_dat = [], []
                    for i_dat in (df_f_rep.index.tolist() if st.checkbox("Reenviar todos sus servicios", value=True) else [idx_rep]):
                        acc = datos_acceso_servicio(df_inv_rep, df_cli_rep.loc[i_dat])
                        if acc is not None:
                            try: f_txt = pd.to_datetime(df_cli_rep.loc[i_dat]["Fecha_Corte"]).strftime('%d/%m/%Y')
                            except: f_txt = str(df_cli_rep.loc[i_dat]["Fecha_Corte"])
                            fechas_dat.append(f_txt); partes_dat.append(cargar_plantilla("venta").replace("[plataforma]", str(acc[0])).replace("[correo]", str(acc[1])).replace("[clave]", str(acc[2])).replace("[perfil]", str(acc[3])).replace("[pin]", str(acc[4])).replace("[fecha_corte]", f_txt).strip())
                    if len(partes_dat) > 1 and len(set(fechas_dat)) == 1:
                        partes_dat = ["\n".join(ln for ln in p.split("\n") if fechas_dat[0] not in ln).strip() for p in partes_dat]
                        partes_dat.append(f"*Vence el*: {fechas_dat[0]} (todos tus servicios)")
                    if partes_dat: st.code("¡Hola! Aquí tienes tus datos de acceso 🙌\n\n" + "\n\n".join(partes_dat) + ("\n\n" + mensaje_acceso_codigos(cli_rep, df_cli_rep) if mensaje_acceso_codigos(cli_rep, df_cli_rep) else ""), language="markdown")
                elif tipo_rep == "🔢 PIN no coincide":
                    if not m_inv_rep.empty:
                        i_inv = m_inv_rep.index[0]; d_inv = df_inv_rep.loc[i_inv]
                        nuevo_pin = st.text_input("PIN correcto:", value=str(d_inv["PIN"]))
                        if st.button("💾 Guardar PIN y generar mensaje", type="primary"):
                            df_inv_rep.at[i_inv, "PIN"] = nuevo_pin.strip(); guardar_tabla("inventario", df_inv_rep, COLUMNAS_INV)
                            st.success("Mensaje listo:"); st.code(armar_mensaje_datos(d_inv["Plataforma"], d_inv["Correo"], d_inv["Clave"], d_inv["Perfil_Pantalla"], nuevo_pin.strip(), d_rep["Fecha_Corte"]), language="markdown")
                elif tipo_rep == "💳 La cuenta matriz sale sin pago":
                    if not m_inv_rep.empty:
                        d_inv = df_inv_rep.loc[m_inv_rep.index[0]]
                        corr_pago = str(d_inv["IP_Region"])[len("EXTRA de "):] if str(d_inv["IP_Region"]).startswith("EXTRA de ") else d_inv["Correo"]
                        mat_pago = df_inv_rep[(df_inv_rep["Plataforma"] == d_inv["Plataforma"]) & (df_inv_rep["Correo"] == corr_pago)]
                        if not mat_pago.empty:
                            fila_mat = mat_pago.iloc[0]
                            st.markdown(f"**Matriz:** {d_inv['Plataforma']} | `{corr_pago}`\n**Próximo pago registrado:** {fila_mat['Fecha_Pago']}")
                            if st.button("🚨 Marcar como POR PAGAR HOY", type="primary"):
                                actualizar_fecha_pago(d_inv["Plataforma"], corr_pago, hoy_ve())
                                st.success("Marcada para hoy en el Panel Diario. Aviso para el cliente:")
                                st.code("¡Hola! Ya estamos reactivando tu cuenta, te aviso apenas quede lista 🙏", language="markdown")

# ==============================================================================
# MÓDULO 6: CONFIGURACIÓN Y BACKUPS
# ==============================================================================
elif menu == "⚙️ Configuración":
    st.header("⚙️ Editor Maestro de Mensajes")
    plantillas = cargar_plantillas_todas()
    with st.form("form_plantillas"):
        t_cobro = st.text_area("🟢 Cobro Diario", value=plantillas.get("cobro", ""))
        t_cot = st.text_area("📋 Cotización (Pago Móvil)", value=plantillas.get("cotizacion", ""))
        t_ven = st.text_area("🛒 Venta Exitosa", value=plantillas.get("venta", ""))
        t_sop = st.text_area("🛠️ Soporte Técnico", value=plantillas.get("soporte", ""))
        t_cod = st.text_area("🔑 Acceso Códigos", value=plantillas.get("codigos", ""))
        if st.form_submit_button("💾 Guardar Plantillas", type="primary"):
            guardar_tabla("plantillas", pd.DataFrame([{"Clave": "cobro", "Texto": t_cobro}, {"Clave": "cotizacion", "Texto": t_cot}, {"Clave": "venta", "Texto": t_ven}, {"Clave": "soporte", "Texto": t_sop}, {"Clave": "codigos", "Texto": t_cod}]), COLUMNAS_PLA); st.rerun()

    st.markdown("---")
    st.subheader("💽 Backups")
    if st.button("🗂️ Preparar Copia de Seguridad", type="secondary"):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as zip_file:
            zip_file.writestr("inventario.csv", leer_tabla("inventario", COLUMNAS_INV).to_csv(index=False))
            zip_file.writestr("clientes.csv", leer_tabla("clientes", COLUMNAS_CLI).to_csv(index=False))
            zip_file.writestr("precios.csv", leer_tabla("precios", COLUMNAS_PRE).to_csv(index=False))
            zip_file.writestr("pagos.csv", leer_tabla("pagos", COLUMNAS_PAG).to_csv(index=False))
            zip_file.writestr("plantillas.json", json.dumps(cargar_plantillas_todas(), ensure_ascii=False, indent=2))
        st.session_state.backup_zip = buffer.getvalue()
    if "backup_zip" in st.session_state: st.download_button("📦 Descargar ZIP", data=st.session_state.backup_zip, file_name=f"Backup_Streaming_{hoy_ve()}.zip", mime="application/zip", type="primary")

    st.markdown("---")
    st.subheader("🔗 Página de códigos (Netflix, Disney y Amazon)")
    if not codigos_configurado():
        st.info("Todavía no está conectada. Para conectarla: 1) agrega la línea `psycopg2-binary` en tu archivo requirements.txt, 2) en los Secrets de Streamlit agrega `NEON_URL = \"...\"` (la dirección de la base de datos de tu página de códigos), `CODIGOS_VENDEDOR = \"juastin\"` y, si quieres que salga en los mensajes, `CODIGOS_URL = \"https://...\"`.")
    else:
        df_cli_cfg = leer_tabla("clientes", COLUMNAS_CLI)
        deseado_cfg = calcular_codigos(df_cli_cfg)
        st.success(f"Conectada. Hay {len(deseado_cfg)} cliente(s) con Netflix, Disney o Amazon activos. Cada vez que vendes, editas, cortas o cambias a un cliente, la página de códigos se actualiza sola.")
        if st.button("🔄 Sincronizar ahora", key="btn_sync_cod"):
            ok_s, msg_s, _ = sincronizar_codigos(df_cli_cfg)
            if ok_s:
                st.session_state["codigos_firma"] = json.dumps(deseado_cfg, sort_keys=True)
                st.success(msg_s)
            else:
                st.error(msg_s)
        with st.expander("🧨 Borrar a todos los clientes de la página de códigos y crearlos de nuevo"):
            st.warning("Esto borra TODOS los clientes que hay hoy en la página de códigos (también los que creaste a mano allá) y crea de nuevo a tus clientes activos de Netflix, Disney y Amazon con usuario y clave nuevos. Después tendrás que enviarles sus accesos nuevos.")
            conf_reset = st.checkbox("Entiendo que los accesos actuales dejarán de funcionar", key="chk_reset_cod")
            if st.button("🧨 Borrar y crear de nuevo", disabled=not conf_reset, key="btn_reset_cod"):
                ok_r, msg_r, _ = sincronizar_codigos(df_cli_cfg, reiniciar=True)
                if ok_r:
                    st.session_state["codigos_firma"] = json.dumps(deseado_cfg, sort_keys=True)
                    st.success(msg_r)
                else:
                    st.error(msg_r)
        filas_cod = listar_codigos()
        if filas_cod:
            nombres_ref = {k: v["nombre"] for k, v in deseado_cfg.items()}
            for _, rr in df_cli_cfg.iterrows():
                nombres_ref.setdefault(clave_nombre(rr["Cliente"]), str(rr["Cliente"]))
            tabla_cod = pd.DataFrame([{
                "Cliente": nombres_ref.get(f[0], f[0]), "Usuario": f[1], "Clave": f[2],
                "Correos permitidos": f[3] or "", "Estado": "🟢 Activo" if f[4] == 1 else "🔴 Suspendido"} for f in filas_cod])
            st.dataframe(tabla_cod, hide_index=True)
            cli_msg = st.selectbox("Mensaje de acceso para:", ["--- Seleccione ---"] + sorted(tabla_cod["Cliente"].tolist()), key="cfg_cod_cli")
            if cli_msg != "--- Seleccione ---":
                msg_acc = mensaje_acceso_codigos(cli_msg, df_cli_cfg)
                if msg_acc:
                    st.code(msg_acc, language="markdown")
                else:
                    st.info("Este cliente no tiene Netflix, Disney ni Amazon activos.")
        elif filas_cod is not None:
            st.info("Aún no hay clientes en la página de códigos. Pulsa «Sincronizar ahora» para crearlos.")

import streamlit as st
import requests

st.set_page_config(page_title="Arena Legends", page_icon="⚔️", layout="wide")
st.title("⚔️ ARENA LEGENDS — Trading Control")
st.caption("Binance + MT5 | Analyse de marché, actualités et contrôle du risque")
api = st.sidebar.text_input("API URL", "http://localhost:8000")
symbol = st.sidebar.text_input("Symbole Binance", "BTC/USDT")
timeframe = st.sidebar.selectbox("Unité de temps", ["1m", "5m", "15m", "1h", "4h"], index=0)

try:
    health = requests.get(f"{api}/health", timeout=4).json()
    st.sidebar.success(f"API : {health['status']}")
    st.sidebar.warning(f"Mode : {health['mode']} — {health['execution']}")
    st.sidebar.info("Le trading réel est verrouillé dans cette version.")
except Exception:
    health = None
    st.sidebar.error("API non joignable. Lancez uvicorn arena.api:app --reload")

c1, c2, c3 = st.columns(3)
c1.metric("Plateformes", "Binance + MT5", "Connecteurs en préparation")
c2.metric("Exécution", "PAPER", "Aucun ordre réel")
c3.metric("Indicateurs techniques", "Désactivés", "Prix / flux / carnet / actualités")

if st.button("Analyser le marché", type="primary", disabled=health is None):
    with st.spinner("Collecte des données et analyse..."):
        try:
            result = requests.post(f"{api}/analyze", json={"symbol": symbol, "timeframe": timeframe}, timeout=30).json()
            st.subheader("Décision du moteur")
            d = result["decision"]
            st.metric("Décision", d["action"], f"Confiance : {d['confidence']:.1%}")
            st.write("Motifs :", d["reasons"])
            st.subheader("Marché")
            st.json(result["snapshot"])
            st.json(result["price_action"])
            st.subheader("Actualités")
            st.json(result["news"])
        except Exception as e:
            st.error(f"Analyse impossible : {e}")

st.divider()
st.subheader("Contrôle opérateur")
st.warning("Avant toute activation automatique réelle : backtests, simulation prolongée, testnet Binance, compte démo MT5, vérification des coûts et validation humaine des limites.")
st.write("Arrêt d'urgence côté API :")
if st.button("ACTIVER L'ARRÊT D'URGENCE", type="secondary"):
    try:
        requests.post(f"{api}/control/kill-switch", params={"enabled": "true"}, timeout=5).raise_for_status()
        st.error("Arrêt d'urgence activé côté API.")
    except Exception as e:
        st.error(f"Impossible d'activer le verrou : {e}")
if st.button("Désactiver l'arrêt d'urgence"):
    try:
        requests.post(f"{api}/control/kill-switch", params={"enabled": "false"}, timeout=5).raise_for_status()
        st.success("Verrou d'urgence désactivé. Le mode reste PAPER.")
    except Exception as e:
        st.error(f"Impossible de modifier le verrou : {e}")
try:
    st.json(requests.get(f"{api}/control/status", timeout=4).json())
except Exception:
    st.caption("État du contrôle indisponible.")

"""
Bharat Climate Sentinel — Streamlit Dashboard

Interactive web dashboard for satellite image analysis, district risk assessment,
and climate hazard advisory generation.
"""

import io
import logging
import os
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image

# Add project root to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import setup_logging

setup_logging()
logger = logging.getLogger(__name__)

from dip.image_processor import (
    detect_cyclone,
    detect_drought,
    detect_flood,
    detect_heatwave,
)
from rag.vector_store import VectorStore
from utils.enso import get_current_enso
from utils.geospatial_new import (
    get_all_states,
    get_cities_for_state,
    get_state_coordinates,
    get_state_risk_profile,
)
from utils.decision_engine import generate_advisory
from data.historical_disasters import search_disasters_by_state, search_disasters_by_hazard
from dashboard.interactive_map import (
    create_risk_heatmap_card,
    create_alert_banner,
    create_hazard_indicator,
)

# ─── Page Configuration ────────────────────────────────────────────────────
st.set_page_config(
    page_title="Bharat Climate Sentinel",
    page_icon="🌩️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CSS Styling ───────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    body { background: #0f1419; color: #e0e0e0; }
    .main-title {
        font-size: 2rem;
        font-weight: 700;
        color: #1e88e5;
        text-align: center;
        padding: 0.5rem 0;
    }
    .tagline {
        font-size: 0.9rem;
        color: #90caf9;
        text-align: center;
        margin-bottom: 1rem;
    }
    .risk-card {
        background: #1a237e;
        border: 1px solid #1e88e5;
        border-radius: 8px;
        padding: 1.2rem;
        margin: 0.5rem 0;
    }
    .risk-critical { border-left: 4px solid #d32f2f; }
    .risk-high { border-left: 4px solid #f57c00; }
    .risk-moderate { border-left: 4px solid #fbc02d; }
    .risk-low { border-left: 4px solid #388e3c; }
    .result-metric {
        text-align: center;
        padding: 1rem;
        background: #263238;
        border-radius: 6px;
        margin: 0.5rem 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ─── Header ────────────────────────────────────────────────────────────────
st.markdown('<div class="main-title">🇮🇳 BHARAT CLIMATE SENTINEL</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="tagline">AI-Powered Climate Hazard Detection & Risk Intelligence</div>',
    unsafe_allow_html=True,
)
st.divider()


# ─── Cached Resources ──────────────────────────────────────────────────────
@st.cache_resource(show_spinner="Loading RAG vector store...")
def get_vector_store() -> VectorStore:
    """Load and cache the RAG VectorStore with document ingestion."""
    vs = VectorStore()
    if vs.collection_count() == 0:
        vs.ingest_documents(os.getenv("REPORTS_DIR", "data/reports"))
    return vs


@st.cache_data(ttl=3600, show_spinner="Loading ENSO data...")
def get_enso_cached() -> dict:
    """Load and cache ENSO phase data."""
    return get_current_enso()


@st.cache_data(show_spinner="Loading locations...")
def get_states_cached() -> list[str]:
    """Load and cache available states."""
    return get_all_states()


@st.cache_data(show_spinner="Loading cities...")
def get_cities_cached(state: str) -> list[str]:
    """Load and cache cities for a state."""
    return get_cities_for_state(state)


# ─── Sidebar ───────────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/en/thumb/4/41/Flag_of_India.svg/320px-Flag_of_India.svg.png", width=80)
    st.markdown("### ⚙️ Location & Hazard")
    st.divider()

    # State selector
    states = get_states_cached()
    selected_state = st.selectbox(
        "🗺️ Select State",
        options=states,
        index=0,
        help="Choose the state for analysis.",
    )

    # City selector (dynamic based on state)
    cities = get_cities_cached(selected_state)
    selected_city = st.selectbox(
        "🏙️ Select City",
        options=cities if cities else ["No cities found"],
        help="Choose the city for detailed analysis.",
    )

    # Hazard selector
    hazard_type = st.selectbox(
        "⚠️ Hazard Type",
        options=["heatwave", "drought", "flood", "cyclone"],
        format_func=lambda x: {
            "heatwave": "🌡️ Heatwave",
            "drought": "🏜️ Drought",
            "flood": "🌊 Flood",
            "cyclone": "🌀 Cyclone",
        }[x],
        help="Select the type of climate hazard to analyse.",
    )

    st.divider()
    st.markdown("### 📡 ENSO Status")
    try:
        enso = get_current_enso()
        enso_phase = enso.get("phase", "NORMAL")
        enso_color = {"EL_NINO": "🔴", "LA_NINA": "🔵", "NORMAL": "🟢"}.get(enso_phase, "⚪")
        st.metric(
            label=f"{enso_color} ENSO Phase",
            value=enso_phase.replace("_", " "),
            delta=f"ONI: {enso.get('oni_value', 0.0):.2f}°C",
        )
        with st.expander("ENSO Details"):
            st.caption(enso.get("description", "Climate analysis based on ENSO phase"))
            st.caption(f"**Monsoon Impact:** {enso.get('monsoon_impact', 'Impact analysis pending')}")
    except Exception as e:
        st.warning(f"ENSO status unavailable: {type(e).__name__}")
        logger.warning("ENSO data load failed: %s", e)

    st.divider()
    st.markdown("### 📊 State Risk Profile")
    try:
        risk_profile = get_state_risk_profile(selected_state, hazard_type)
        if risk_profile:
            st.metric("Risk Level", risk_profile.get("risk_level", "UNKNOWN"))
            st.metric("Historical Events", risk_profile.get("total_events", 0))
            if risk_profile.get("recent_event"):
                recent = risk_profile["recent_event"]
                st.caption(f"**Latest:** {recent.get('event_type', '?')} ({recent.get('year', '?')})")
    except Exception as e:
        logger.debug(f"Risk profile unavailable: {e}")

    st.divider()
    st.markdown("### 🗄️ Vector Store")
    try:
        vs = get_vector_store()
        st.success(f"✅ {vs.collection_count()} document chunks indexed")
    except Exception as e:
        st.error(f"Vector store error: {e}")


# ─── Helper Functions ──────────────────────────────────────────────────────
def _generate_demo_image(hazard_type: str, output_dir: Path) -> str:
    """Generate a synthetic satellite-like image for the specified hazard type.

    Args:
        hazard_type: Type of hazard (heatwave, drought, flood, cyclone).
        output_dir: Directory to save the generated image.

    Returns:
        Full path to saved image file.
    """
    try:
        output_dir.mkdir(exist_ok=True)
        img_array = np.zeros((512, 512, 3), dtype=np.uint8)

        if hazard_type == "heatwave":
            # Thermal gradient: red/orange heat signature
            for i in range(512):
                for j in range(512):
                    dist = np.sqrt((i - 256) ** 2 + (j - 256) ** 2)
                    intensity = int(255 * (1 - dist / 400))
                    img_array[i, j] = [
                        max(0, intensity + 100),
                        max(0, intensity // 2),
                        max(0, intensity // 3),
                    ]
            # Add noise for texture
            noise = np.random.randint(-20, 20, (512, 512, 3))
            img_array = np.clip(img_array + noise, 0, 255).astype(np.uint8)

        elif hazard_type == "drought":
            # Cracked terrain: brown with fracture patterns
            img_array[:, :] = [100, 120, 60]
            # Add cracking pattern
            for _ in range(30):
                x1, y1 = np.random.randint(0, 512), np.random.randint(0, 512)
                x2, y2 = np.random.randint(0, 512), np.random.randint(0, 512)
                cv2.line(img_array, (x1, y1), (x2, y2), (60, 80, 40), 2)
            # Add dust effect
            noise = np.random.randint(-15, 15, (512, 512, 3))
            img_array = np.clip(img_array + noise, 0, 255).astype(np.uint8)

        elif hazard_type == "flood":
            # Water spread with land patches
            img_array[:, :] = [30, 100, 150]  # Water base
            # Add land patches
            for _ in range(5):
                cx, cy = np.random.randint(50, 460), np.random.randint(50, 460)
                cv2.circle(img_array, (cx, cy), np.random.randint(30, 80), (120, 140, 80), -1)
            # Add water ripple effect
            for i in range(0, 512, 40):
                cv2.circle(img_array, (256, 256), i, (50, 120, 170), 2)
            # Add turbulence noise
            noise = np.random.randint(-10, 10, (512, 512, 3))
            img_array = np.clip(img_array + noise, 0, 255).astype(np.uint8)

        elif hazard_type == "cyclone":
            # Spiral cloud pattern with dark eye
            img_array[:, :] = [80, 100, 120]  # Sky base
            # Draw spiral arms
            center = (256, 256)
            for angle in np.linspace(0, 4 * np.pi, 100):
                radius = 150 + angle * 20
                x = int(256 + radius * np.cos(angle))
                y = int(256 + radius * np.sin(angle))
                if 0 <= x < 512 and 0 <= y < 512:
                    cv2.circle(img_array, (x, y), 15, (200, 210, 220), -1)
            # Draw cyclone bands
            for r in range(50, 200, 30):
                cv2.circle(img_array, center, r, (180, 190, 200), 8)
            # Dark eye
            cv2.circle(img_array, center, 30, (40, 50, 80), -1)

        img = Image.fromarray(img_array.astype(np.uint8))
        timestamp = int(time.time() * 1000) % 1000000
        output_path = output_dir / f"demo_{hazard_type}_{timestamp}.png"
        img.save(str(output_path))
        logger.info(f"Generated demo image: {output_path}")
        return str(output_path)

    except Exception as e:
        logger.error(f"Failed to generate demo image: {e}", exc_info=True)
        return ""


# ─── Main Content ──────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(
    ["🛰️ Image Analysis", "📚 Historical Events", "🗺️ Hotspot Map", "📋 Advisory Report"]
)


# ─── Tab 1: Image Analysis ─────────────────────────────────────────────────
with tab1:
    st.markdown("### 🛰️ Satellite Image Analysis")
    st.markdown(f"**Location:** {selected_state} → {selected_city} | **Hazard:** {hazard_type.upper()}")

    # Control row
    col_upload, col_demo, col_run = st.columns([2, 1, 1])

    with col_upload:
        uploaded_file = st.file_uploader(
            "📤 Upload satellite image",
            type=["jpg", "jpeg", "png", "tiff", "tif"],
        )

    with col_demo:
        use_demo = st.checkbox("Use demo", help="Generate synthetic image")

    with col_run:
        run_analysis = st.button(
            "▶ Analyze",
            type="primary",
            use_container_width=True,
            disabled=(uploaded_file is None and not use_demo),
        )

    if run_analysis:
        tmp_dir = Path("reports")
        tmp_dir.mkdir(exist_ok=True)

        if uploaded_file is not None:
            tmp_path = tmp_dir / f"upload_{int(time.time())}_{uploaded_file.name}"
            tmp_path.write_bytes(uploaded_file.getvalue())
            image_path = str(tmp_path)
        else:
            progress_bar = st.progress(0, text="Generating satellite image...")
            image_path = _generate_demo_image(hazard_type, tmp_dir)
            if not image_path:
                st.warning("⚠️ Demo generation failed. Please upload an image.")
                st.stop()
            progress_bar.progress(100)

        with st.spinner(f"Running {hazard_type} detection..."):
            try:
                dip_fn_map = {
                    "heatwave": detect_heatwave,
                    "drought": detect_drought,
                    "flood": detect_flood,
                    "cyclone": detect_cyclone,
                }
                result = dip_fn_map[hazard_type](image_path)
                st.session_state["dip_result"] = result
                st.session_state["image_path"] = image_path
                st.session_state["selected_state"] = selected_state
                st.session_state["selected_city"] = selected_city

                # Results grid with interactive components
                col1, col2 = st.columns([1, 1])
                
                hazard_name = result.get("classification", "UNKNOWN")
                confidence = result.get("confidence", 0.0)
                risk_score = result.get("risk_score", 0.0)
                
                with col1:
                    # Use HTML component for hazard indicator
                    hazard_html = create_hazard_indicator(hazard_type, confidence, risk_score)
                    st.components.v1.html(hazard_html, height=300)
                
                with col2:
                    # Text-based metrics
                    st.markdown("#### Analysis Summary")
                    st.metric("🎯 Hazard", hazard_name)
                    st.metric("📊 Confidence", f"{confidence:.0%}")
                    st.metric("⚠️ Risk", f"{risk_score:.0f}/100")

                # Image comparison
                col_input, col_output = st.columns(2)
                with col_input:
                    st.markdown("**Input Image**")
                    try:
                        input_img = Image.open(image_path)
                        st.image(input_img, width=300)
                    except Exception as e:
                        st.caption(f"Could not display: {type(e).__name__}")

                with col_output:
                    st.markdown("**Analysis Result**")
                    out_path = result.get("output_image_path", "")
                    if out_path and Path(out_path).exists():
                        try:
                            out_img = Image.open(out_path)
                            st.image(out_img, width=300)
                        except Exception as e:
                            st.caption(f"Could not display: {type(e).__name__}")
                    else:
                        st.caption("Output image not available")

                # Metrics table
                analysis = result.get("analysis", {})
                if analysis:
                    with st.expander("📊 Detailed Metrics"):
                        metrics_df = pd.DataFrame(
                            [(k, str(v)) for k, v in analysis.items()],
                            columns=["Metric", "Value"],
                        )
                        st.dataframe(metrics_df, use_container_width=True)

            except Exception as e:
                st.warning(f"⚠️ Analysis encountered an issue: {type(e).__name__}")
                logger.error("Dashboard DIP analysis error: %s", e, exc_info=True)


# ─── Tab 2: Historical Events ──────────────────────────────────────────────
with tab2:
    st.markdown("### 📚 Historical Climate Event Retrieval (RAG)")
    st.info(
        "Semantically search the historical climate event database using natural language. "
        "Results are ranked by semantic similarity."
    )

    query = st.text_input(
        "🔍 Search Query",
        value=f"{hazard_type} India casualties relief operations",
        placeholder="e.g., flood casualties in Assam 2020",
    )

    col_filter, col_n = st.columns([2, 1])
    with col_filter:
        event_filter = st.selectbox(
            "Event Type Filter",
            options=["All", "Heatwave", "Flood", "Drought", "Cyclone"],
        )
    with col_n:
        n_results = st.slider("Number of Results", min_value=1, max_value=10, value=3)

    if st.button("🔎 Search Historical Events", type="primary"):
        try:
            vs = get_vector_store()
            filter_val = None if event_filter == "All" else event_filter
            results = vs.search(query, n_results=n_results, event_type_filter=filter_val)

            if not results:
                st.warning("No results found. Try a different query or check that documents are ingested.")
            else:
                st.success(f"Found {len(results)} relevant historical events.")
                for i, res in enumerate(results, 1):
                    meta = res.get("metadata", {})
                    sim = res.get("similarity", 0.0)
                    with st.expander(
                        f"📄 Result {i}: {meta.get('event_type', 'Unknown')} — "
                        f"{meta.get('region', 'Unknown')} ({meta.get('year', '?')}) "
                        f"| Similarity: {sim:.2%}"
                    ):
                        st.caption(
                            f"**Severity:** {meta.get('severity', '?')} | "
                            f"**Year:** {meta.get('year', '?')} | "
                            f"**Region:** {meta.get('region', '?')}"
                        )
                        st.write(res.get("text", ""))
                        st.progress(sim, text=f"Similarity: {sim:.2%}")
        except Exception as e:
            st.error(f"Search failed: {e}")


# ─── Tab 3: Hotspot Map ────────────────────────────────────────────────────
with tab3:
    st.markdown("### 🗺️ State Hotspot Analysis")
    st.info(
        "View state-level risk assessment for the selected hazard type based on historical disasters. "
        "Select a state to see detailed risk profile and historical events."
    )

    col_map1, col_map2 = st.columns([1, 2])

    with col_map1:
        all_states = get_states_cached()
        selected_hotspot_state = st.selectbox(
            "🗺️ Select State",
            options=all_states,
            key="hotspot_state_selector",
            index=0,
        )
        show_hotspots = st.button("🔥 Analyze State Risk", type="primary")

    if show_hotspots:
        try:
            with col_map2:
                # Get state risk profile
                state_risk = get_state_risk_profile(selected_hotspot_state, hazard_type)
                
                if state_risk:
                    st.markdown(f"#### {selected_hotspot_state} - {hazard_type.upper()}")
                    
                    # Calculate risk score from historical data
                    risk_score = min(100, state_risk.get("total_events", 0) * 15)
                    
                    # Use HTML component for risk heatmap
                    risk_html = create_risk_heatmap_card(
                        selected_hotspot_state,
                        hazard_type,
                        risk_score
                    )
                    st.components.v1.html(risk_html, height=200)
                    
                    # Risk metrics
                    col_m1, col_m2, col_m3 = st.columns(3)
                    with col_m1:
                        st.metric(
                            "Risk Level",
                            state_risk.get("risk_level", "UNKNOWN"),
                            help="Based on historical event frequency"
                        )
                    with col_m2:
                        st.metric(
                            "Historical Events",
                            state_risk.get("total_events", 0),
                            help=f"Total {hazard_type} events recorded"
                        )
                    with col_m3:
                        avg_casualties = state_risk.get("avg_casualties", 0)
                        st.metric(
                            "Avg Casualties",
                            f"{avg_casualties:.0f}",
                            help="Average per event"
                        )
                    
                    # Historical events for this state and hazard
                    filtered_events = state_risk.get("filtered_events", [])
                    if filtered_events:
                        st.markdown(f"**Recent {hazard_type} Events:**")
                        events_df = pd.DataFrame([
                            {
                                "Year": e.get("year", "?"),
                                "Location": e.get("location", "?"),
                                "Casualties": e.get("casualties", 0),
                                "Damage (USD M)": f"${e.get('damage_usd', 0):.0f}M"
                            }
                            for e in filtered_events[:5]
                        ])
                        st.dataframe(events_df, use_container_width=True)
                    else:
                        st.caption(f"No {hazard_type} events found in database for {selected_hotspot_state}")
                        
                else:
                    st.warning(f"Risk profile unavailable for {selected_hotspot_state}")

        except Exception as e:
            st.error(f"State analysis failed: {e}")
            logger.error("Hotspot analysis error: %s", e, exc_info=True)

    # State-to-state comparison
    st.divider()
    st.markdown("#### 📊 State Risk Comparison")
    
    compare_states = st.multiselect(
        "Select states to compare",
        options=get_states_cached(),
        default=[selected_state, selected_hotspot_state] if selected_state != selected_hotspot_state else [selected_state],
        max_selections=5,
    )
    
    if compare_states and st.button("Compare States"):
        try:
            comparison_data = []
            for state in compare_states:
                risk_profile = get_state_risk_profile(state, hazard_type)
                if risk_profile:
                    comparison_data.append({
                        "State": state,
                        "Risk Level": risk_profile.get("risk_level", "UNKNOWN"),
                        "Events": risk_profile.get("total_events", 0),
                        "Avg Casualties": risk_profile.get("avg_casualties", 0),
                    })
            
            if comparison_data:
                comp_df = pd.DataFrame(comparison_data)
                st.dataframe(comp_df, use_container_width=True)
                
                # Chart
                st.bar_chart(comp_df.set_index("State")[["Events", "Avg Casualties"]])
        except Exception as e:
            st.error(f"State comparison failed: {e}")
            logger.error("Comparison error: %s", e, exc_info=True)


# ─── Tab 4: Advisory Report ────────────────────────────────────────────────
with tab4:
    st.markdown("### 📋 Full Advisory Report")
    st.info(
        "Generate a comprehensive multi-source advisory fusing DIP analysis, "
        "ENSO phase, geospatial risk, and historical RAG retrieval."
    )

    advisory_query = st.text_input(
        "RAG Context Query (optional)",
        value=f"{hazard_type} {selected_state} {selected_city} India relief operations",
        placeholder="Custom query for historical context retrieval",
    )

    col_adv1, col_adv2 = st.columns(2)
    with col_adv1:
        st.markdown(f"**Location:** {selected_state} → {selected_city}")
        st.markdown(f"**Hazard:** {hazard_type.upper()}")
    with col_adv2:
        try:
            enso = get_current_enso()
            st.markdown(f"**ENSO Phase:** {enso.get('phase', 'NORMAL').replace('_', ' ')}")
            st.markdown(f"**ONI Value:** {enso.get('oni_value', 0.0):.2f}°C")
        except Exception:
            st.markdown("ENSO data unavailable.")

    has_dip = "dip_result" in st.session_state and "image_path" in st.session_state
    generate_btn = st.button(
        "📊 Generate Full Advisory",
        type="primary",
        disabled=not has_dip,
        help="Run image analysis in the Image Analysis tab first.",
    )

    if not has_dip:
        st.warning("⚠️ Please run image analysis in the 🛰️ Image Analysis tab first.")

    if generate_btn and has_dip:
        with st.spinner("Generating full advisory report..."):
            try:
                dip_result = st.session_state.get("dip_result", {})

                # ENSO
                enso_raw = get_current_enso()

                # Geospatial - build from state risk profile
                state_risk = get_state_risk_profile(selected_state, hazard_type)
                geo_raw = {
                    "vulnerability_score": state_risk.get("total_events", 0) * 15 if state_risk else 50,
                    "risk_level": state_risk.get("risk_level", "MODERATE") if state_risk else "MODERATE",
                    "historical_frequency": state_risk.get("total_events", 0) / 10 if state_risk else 0.0
                }

                # RAG - search for state-specific events
                vs = get_vector_store()
                history_raw = vs.search(advisory_query, n_results=3)
                
                # Also add state-specific disasters from our database
                state_disasters = search_disasters_by_state(selected_state)
                hazard_disasters = [d for d in state_disasters if d.get("event_type", "").lower() == hazard_type.lower()]

                # Decision Engine
                advisory_raw = generate_advisory(
                    dip_result=dip_result,
                    enso_result=enso_raw,
                    geo_result=geo_raw,
                    hazard_type=hazard_type,
                    district=f"{selected_state}, {selected_city}",
                    historical_events=history_raw + hazard_disasters[:2],
                )

                alert_level = advisory_raw.get("alert_level", "GREEN")
                composite = advisory_raw.get("risk_score_composite", 0.0)
                advisory_text = advisory_raw.get("advisory_text", "Assessment complete")

                # Alert banner with HTML component
                alert_html = create_alert_banner(
                    alert_level,
                    advisory_text[:80] + "..." if len(advisory_text) > 80 else advisory_text,
                    composite
                )
                st.components.v1.html(alert_html, height=120)

                # Advisory text
                st.markdown("#### 📢 Advisory")
                st.write(advisory_raw.get("advisory_text", "Advisory text unavailable"))

                # Recommended actions
                actions = advisory_raw.get("recommended_actions", [])
                if actions:
                    st.markdown("#### ✅ Recommended Actions")
                    for i, action in enumerate(actions, 1):
                        st.markdown(f"{i}. {action}")

                # Component scores
                scores = advisory_raw.get("component_scores", {})
                if scores:
                    st.markdown("#### 📊 Component Risk Scores")
                    score_df = pd.DataFrame(
                        {
                            "Component": ["DIP Image Risk", "Geospatial Risk", "ENSO Modifier", "Historical Risk"],
                            "Score": [
                                scores.get("dip_risk", 0),
                                scores.get("geo_risk", 0),
                                scores.get("enso_modifier", 0),
                                scores.get("history_risk", 0),
                            ],
                        }
                    )
                    st.bar_chart(score_df.set_index("Component"))

                # Historical context
                st.markdown("#### 📚 Historical Context")
                col_rag, col_disasters = st.columns(2)
                
                with col_rag:
                    st.markdown("**RAG Search Results**")
                    if history_raw and len(history_raw) > 0:
                        for i, event in enumerate(history_raw[:3], 1):
                            meta = event.get("metadata", {})
                            event_type = meta.get('event_type', '?')
                            year = meta.get('year', '?')
                            region = meta.get('region', '?')
                            with st.expander(f"{i}. {event_type} ({year}) — {region}"):
                                st.write(event.get("text", "No details"))
                    else:
                        st.caption("No RAG results found")
                
                with col_disasters:
                    st.markdown(f"**Disasters in {selected_state}**")
                    if hazard_disasters:
                        for i, disaster in enumerate(hazard_disasters[:3], 1):
                            year = disaster.get("year", "?")
                            event_type = disaster.get("event_type", "?")
                            casualties = disaster.get("casualties", 0)
                            with st.expander(f"{i}. {event_type} ({year}) — {casualties} casualties"):
                                st.write(f"**Location:** {disaster.get('location', '?')}")
                                st.write(f"**Casualties:** {casualties}")
                                st.write(f"**Displaced:** {disaster.get('displaced', 0):,}")
                                st.write(f"**Damage (USD):** ${disaster.get('damage_usd', 0):,.0f}M")
                                st.write(f"**Description:** {disaster.get('description', 'No details')}")
                    else:
                        st.caption(f"No {hazard_type} disasters found in database for {selected_state}")

                # ENSO details
                st.markdown("#### 🌊 ENSO Context")
                enso_phase = enso_raw.get('phase', 'NORMAL').replace('_', ' ')
                st.write(f"**Phase:** {enso_phase}")
                st.write(enso_raw.get("monsoon_impact", "Impact analysis pending"))

                # Geospatial details
                st.markdown("#### 🗺️ Geospatial Risk")
                geo_vuln = geo_raw.get("vulnerability_score", 50)
                geo_risk_level = geo_raw.get("risk_level", "MEDIUM")
                geo_freq = geo_raw.get("historical_frequency", 0.0)
                
                col_geo1, col_geo2 = st.columns(2)
                with col_geo1:
                    st.metric("Vulnerability Score", f"{geo_vuln:.0f}/100")
                with col_geo2:
                    st.metric("Risk Level", geo_risk_level)
                st.caption(f"Historical Frequency: {geo_freq:.1f} events/decade")

            except Exception as e:
                st.warning(f"⚠️ Advisory generation encountered an issue: {type(e).__name__}")
                logger.error("Dashboard advisory error: %s", e, exc_info=True)

# ─── Footer ────────────────────────────────────────────────────────────────
st.divider()
st.caption(
    "🇮🇳 Bharat Climate Sentinel v1.0 | AI-Powered Climate Hazard Intelligence"
)
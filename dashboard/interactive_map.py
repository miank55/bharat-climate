"""
Interactive HTML/CSS/JavaScript components for production UI.
Provides state selector map, risk visualization, and tooltips.
"""

import json
from pathlib import Path


def create_state_selector_map() -> str:
    """
    Create an interactive HTML5 map of Indian states with click-to-select.
    Returns HTML string for use with st.components.v1.html()
    """
    html = """
    <style>
        .india-map-container {
            width: 100%;
            max-width: 600px;
            background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
            border-radius: 12px;
            padding: 2rem;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        
        .map-title {
            text-align: center;
            color: #fff;
            margin-bottom: 1.5rem;
            font-size: 18px;
            font-weight: 600;
        }
        
        .state-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 10px;
            margin-top: 1rem;
        }
        
        .state-button {
            padding: 12px 8px;
            border: 2px solid #3498db;
            background: rgba(52, 152, 219, 0.1);
            color: #ecf0f1;
            border-radius: 6px;
            cursor: pointer;
            font-size: 12px;
            font-weight: 500;
            transition: all 0.3s ease;
            text-align: center;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }
        
        .state-button:hover {
            background: rgba(52, 152, 219, 0.3);
            border-color: #2ecc71;
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(46, 204, 113, 0.2);
        }
        
        .state-button.selected {
            background: linear-gradient(135deg, #2ecc71 0%, #27ae60 100%);
            border-color: #27ae60;
            color: #fff;
            box-shadow: 0 8px 20px rgba(46, 204, 113, 0.3);
        }
        
        .risk-badge {
            display: inline-block;
            padding: 2px 6px;
            border-radius: 3px;
            font-size: 10px;
            font-weight: 700;
            margin-top: 4px;
        }
        
        .risk-low { background: #2ecc71; }
        .risk-moderate { background: #f39c12; }
        .risk-high { background: #e74c3c; }
    </style>
    
    <div class="india-map-container">
        <div class="map-title">🇮🇳 Select State for Analysis</div>
        <div class="state-grid">
            <button class="state-button" onclick="selectState(this)">Andhra Pradesh</button>
            <button class="state-button" onclick="selectState(this)">Arunachal Pradesh</button>
            <button class="state-button" onclick="selectState(this)">Assam</button>
            <button class="state-button" onclick="selectState(this)">Bihar</button>
            <button class="state-button" onclick="selectState(this)">Chhattisgarh</button>
            <button class="state-button" onclick="selectState(this)">Goa</button>
            <button class="state-button" onclick="selectState(this)">Gujarat</button>
            <button class="state-button" onclick="selectState(this)">Haryana</button>
            <button class="state-button" onclick="selectState(this)">Himachal Pradesh</button>
            <button class="state-button" onclick="selectState(this)">Jharkhand</button>
            <button class="state-button" onclick="selectState(this)">Karnataka</button>
            <button class="state-button" onclick="selectState(this)">Kerala</button>
            <button class="state-button" onclick="selectState(this)">Madhya Pradesh</button>
            <button class="state-button" onclick="selectState(this)">Maharashtra</button>
            <button class="state-button" onclick="selectState(this)">Manipur</button>
            <button class="state-button" onclick="selectState(this)">Meghalaya</button>
            <button class="state-button" onclick="selectState(this)">Mizoram</button>
            <button class="state-button" onclick="selectState(this)">Nagaland</button>
            <button class="state-button" onclick="selectState(this)">Odisha</button>
            <button class="state-button" onclick="selectState(this)">Punjab</button>
            <button class="state-button" onclick="selectState(this)">Rajasthan</button>
            <button class="state-button" onclick="selectState(this)">Sikkim</button>
            <button class="state-button" onclick="selectState(this)">Tamil Nadu</button>
            <button class="state-button" onclick="selectState(this)">Telangana</button>
            <button class="state-button" onclick="selectState(this)">Tripura</button>
            <button class="state-button" onclick="selectState(this)">Uttar Pradesh</button>
            <button class="state-button" onclick="selectState(this)">Uttarakhand</button>
            <button class="state-button" onclick="selectState(this)">West Bengal</button>
            <button class="state-button" onclick="selectState(this)">Andaman & Nicobar</button>
            <button class="state-button" onclick="selectState(this)">Chandigarh</button>
            <button class="state-button" onclick="selectState(this)">Dadra & Nagar Haveli</button>
            <button class="state-button" onclick="selectState(this)">Delhi</button>
            <button class="state-button" onclick="selectState(this)">Lakshadweep</button>
            <button class="state-button" onclick="selectState(this)">Puducherry</button>
            <button class="state-button" onclick="selectState(this)">Ladakh</button>
            <button class="state-button" onclick="selectState(this)">Jammu & Kashmir</button>
        </div>
    </div>
    
    <script>
        function selectState(button) {
            // Remove selection from all buttons
            document.querySelectorAll('.state-button').forEach(btn => {
                btn.classList.remove('selected');
            });
            // Add selection to clicked button
            button.classList.add('selected');
            // Send data to parent
            window.parent.postMessage({
                type: 'state_selected',
                state: button.textContent.trim()
            }, '*');
        }
    </script>
    """
    return html


def create_risk_heatmap_card(state: str, hazard: str, risk_score: float) -> str:
    """
    Create a risk visualization card showing hazard risk for a state.
    
    Args:
        state: State name
        hazard: Hazard type (heatwave, drought, flood, cyclone)
        risk_score: Risk score 0-100
    
    Returns:
        HTML string for risk card
    """
    risk_level = "LOW" if risk_score < 30 else "MODERATE" if risk_score < 60 else "HIGH"
    risk_color = "#2ecc71" if risk_score < 30 else "#f39c12" if risk_score < 60 else "#e74c3c"
    hazard_emoji = {
        "heatwave": "🌡️",
        "drought": "🏜️",
        "flood": "🌊",
        "cyclone": "🌀"
    }.get(hazard.lower(), "⚠️")
    
    html = f"""
    <style>
        .risk-card {{
            background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
            border-left: 4px solid {risk_color};
            border-radius: 8px;
            padding: 1.5rem;
            margin: 1rem 0;
            box-shadow: 0 4px 12px rgba(0,0,0,0.2);
            color: #ecf0f1;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }}
        
        .risk-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1rem;
        }}
        
        .risk-title {{
            font-size: 18px;
            font-weight: 600;
            color: #fff;
        }}
        
        .risk-badge {{
            background: {risk_color};
            color: white;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 700;
        }}
        
        .risk-gauge {{
            width: 100%;
            height: 24px;
            background: rgba(0,0,0,0.2);
            border-radius: 12px;
            overflow: hidden;
            margin: 1rem 0;
        }}
        
        .risk-gauge-fill {{
            height: 100%;
            width: {risk_score}%;
            background: linear-gradient(90deg, #2ecc71 0%, #f39c12 50%, #e74c3c 100%);
            transition: width 0.3s ease;
        }}
        
        .risk-score {{
            text-align: center;
            font-size: 28px;
            font-weight: 700;
            color: {risk_color};
            margin-top: 0.5rem;
        }}
    </style>
    
    <div class="risk-card">
        <div class="risk-header">
            <div class="risk-title">{hazard_emoji} {state}</div>
            <div class="risk-badge">{risk_level}</div>
        </div>
        <div class="risk-gauge">
            <div class="risk-gauge-fill"></div>
        </div>
        <div class="risk-score">{risk_score:.0f}/100</div>
    </div>
    """
    return html


def create_alert_banner(alert_level: str, message: str, composite_risk: float) -> str:
    """
    Create a prominent alert banner showing current threat level.
    
    Args:
        alert_level: Alert level (RED, ORANGE, YELLOW, GREEN)
        message: Alert message
        composite_risk: Composite risk score
    
    Returns:
        HTML string for alert banner
    """
    colors = {
        "RED": {"bg": "#c0392b", "icon": "🚨"},
        "ORANGE": {"bg": "#e67e22", "icon": "⚠️"},
        "YELLOW": {"bg": "#f1c40f", "icon": "⚡"},
        "GREEN": {"bg": "#27ae60", "icon": "✅"}
    }
    color_info = colors.get(alert_level, colors["GREEN"])
    
    html = f"""
    <style>
        .alert-banner {{
            background: linear-gradient(135deg, {color_info['bg']} 0%, {color_info['bg']}cc 100%);
            color: white;
            padding: 1.5rem;
            border-radius: 8px;
            margin: 1rem 0;
            box-shadow: 0 8px 24px rgba(0,0,0,0.25);
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            animation: slideIn 0.5s ease;
        }}
        
        @keyframes slideIn {{
            from {{
                opacity: 0;
                transform: translateY(-10px);
            }}
            to {{
                opacity: 1;
                transform: translateY(0);
            }}
        }}
        
        .alert-content {{
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        
        .alert-icon {{
            font-size: 32px;
            margin-right: 1rem;
        }}
        
        .alert-text {{
            flex: 1;
        }}
        
        .alert-level {{
            font-size: 14px;
            font-weight: 700;
            opacity: 0.9;
            margin-bottom: 0.25rem;
        }}
        
        .alert-message {{
            font-size: 16px;
            font-weight: 500;
        }}
        
        .alert-risk {{
            text-align: right;
            font-size: 18px;
            font-weight: 700;
        }}
    </style>
    
    <div class="alert-banner">
        <div class="alert-content">
            <div style="display: flex; align-items: center;">
                <div class="alert-icon">{color_info['icon']}</div>
                <div class="alert-text">
                    <div class="alert-level">ALERT LEVEL: {alert_level}</div>
                    <div class="alert-message">{message}</div>
                </div>
            </div>
            <div class="alert-risk">
                Risk: {composite_risk:.0f}/100
            </div>
        </div>
    </div>
    """
    return html


def create_hazard_indicator(hazard_type: str, confidence: float, risk_score: float) -> str:
    """
    Create a visual hazard indicator showing detection confidence and risk.
    
    Args:
        hazard_type: Type of hazard
        confidence: Confidence score 0-1
        risk_score: Risk score 0-100
    
    Returns:
        HTML string for hazard indicator
    """
    hazard_icons = {
        "heatwave": ("🌡️", "#ff6b6b"),
        "drought": ("🏜️", "#ffa500"),
        "flood": ("🌊", "#1e90ff"),
        "cyclone": ("🌀", "#9b59b6")
    }
    icon, color = hazard_icons.get(hazard_type.lower(), ("⚠️", "#95a5a6"))
    
    html = f"""
    <style>
        .hazard-indicator {{
            background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
            border-radius: 12px;
            padding: 2rem;
            text-align: center;
            color: #ecf0f1;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            box-shadow: 0 8px 24px rgba(0,0,0,0.2);
        }}
        
        .hazard-icon {{
            font-size: 48px;
            margin-bottom: 1rem;
            animation: float 3s ease-in-out infinite;
        }}
        
        @keyframes float {{
            0%, 100% {{ transform: translateY(0px); }}
            50% {{ transform: translateY(-10px); }}
        }}
        
        .hazard-type {{
            font-size: 20px;
            font-weight: 600;
            margin-bottom: 1rem;
            text-transform: uppercase;
            letter-spacing: 1px;
            color: {color};
        }}
        
        .meter {{
            margin: 1.5rem 0;
        }}
        
        .meter-label {{
            font-size: 12px;
            font-weight: 600;
            margin-bottom: 0.5rem;
            text-transform: uppercase;
            opacity: 0.8;
        }}
        
        .meter-bar {{
            width: 100%;
            height: 8px;
            background: rgba(0,0,0,0.2);
            border-radius: 4px;
            overflow: hidden;
        }}
        
        .meter-fill {{
            height: 100%;
            background: {color};
            border-radius: 4px;
            transition: width 0.3s ease;
        }}
        
        .meter-value {{
            margin-top: 0.5rem;
            font-size: 14px;
            font-weight: 700;
            color: {color};
        }}
    </style>
    
    <div class="hazard-indicator">
        <div class="hazard-icon">{icon}</div>
        <div class="hazard-type">{hazard_type}</div>
        
        <div class="meter">
            <div class="meter-label">Confidence</div>
            <div class="meter-bar">
                <div class="meter-fill" style="width: {confidence*100}%"></div>
            </div>
            <div class="meter-value">{confidence*100:.0f}%</div>
        </div>
        
        <div class="meter">
            <div class="meter-label">Risk Score</div>
            <div class="meter-bar">
                <div class="meter-fill" style="width: {risk_score}%"></div>
            </div>
            <div class="meter-value">{risk_score:.0f}/100</div>
        </div>
    </div>
    """
    return html

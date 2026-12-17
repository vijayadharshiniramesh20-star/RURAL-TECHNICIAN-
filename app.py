import sqlite3
from datetime import date
from flask import Flask, render_template, request, redirect

app = Flask(__name__)
DB = "fieldmate.db"

# ==========================================
# GENERAL KNOWLEDGE
# ==========================================

knowledge = {
    "solar": "Solar panels convert sunlight into electrical energy.",
    "motor": "An electric motor converts electrical energy into mechanical energy.",
    "agriculture": "Agriculture involves crop cultivation and soil management.",
    "computer": "A computer processes data and produces information.",
    "water": "Water purification removes unwanted substances from water.",
    "battery": "A battery stores and supplies electrical energy.",
    "electricity": "Electricity is the flow of electric charge."
}

# ==========================================
# 200 RURAL TECHNICIAN FAULT PROBLEMS
# 20 CATEGORIES x 10 FAULTS
# ==========================================

FAULT_CATALOG = {
    "resistor": [
        "Resistor burnt",
        "Resistor open circuit",
        "Resistor short circuit",
        "Resistance value increased",
        "Resistance value decreased",
        "Resistor overheating",
        "Resistor cracked",
        "Resistor discoloration",
        "Wrong resistor rating",
        "Loose resistor solder joint"
    ],

    "capacitor": [
        "Capacitor bulging",
        "Capacitor leakage",
        "Capacitor dried out",
        "Capacitor short circuit",
        "Capacitor open circuit",
        "Capacitance reduced",
        "Capacitor overheating",
        "Capacitor polarity reversed",
        "Capacitor terminal corrosion",
        "Capacitor damaged due to overvoltage"
    ],

    "diode": [
        "Diode open circuit",
        "Diode short circuit",
        "Reverse leakage",
        "Diode overheating",
        "Zener voltage failure",
        "Incorrect diode polarity",
        "Damaged diode junction",
        "Loose diode connection",
        "Rectifier diode failure",
        "Diode physical damage"
    ],

    "transistor": [
        "Collector-emitter short",
        "Collector-emitter open",
        "Base-emitter junction failure",
        "MOSFET gate damage",
        "MOSFET drain-source short",
        "MOSFET overheating",
        "Incorrect pin connection",
        "Switching failure",
        "Gate leakage",
        "Transistor gain reduction"
    ],

    "inductor": [
        "Winding open circuit",
        "Winding short circuit",
        "Coil overheating",
        "Insulation breakdown",
        "Core damage",
        "Loose winding",
        "Excessive vibration",
        "Inductance value changed",
        "Terminal corrosion",
        "Physical coil damage"
    ],

    "transformer": [
        "Primary winding open",
        "Secondary winding open",
        "Winding short circuit",
        "Transformer overheating",
        "Insulation failure",
        "Abnormal humming",
        "Oil leakage",
        "Loose terminals",
        "Low output voltage",
        "Burnt winding"
    ],

    "relay": [
        "Relay coil open",
        "Relay coil short",
        "Contact burning",
        "Relay not switching",
        "Stuck contacts",
        "Relay clicking continuously",
        "Contact resistance high",
        "Coil overheating",
        "Loose relay terminals",
        "Incorrect relay voltage"
    ],

    "fuse_mcb": [
        "Fuse blown",
        "Fuse holder damaged",
        "Wrong fuse rating",
        "Fuse contact corrosion",
        "MCB frequent tripping",
        "MCB not resetting",
        "MCB overheating",
        "MCB mechanical failure",
        "Loose MCB terminal",
        "Earth leakage tripping"
    ],

    "motor": [
        "Motor not starting",
        "Motor overheating",
        "Motor humming",
        "Motor excessive vibration",
        "Bearing failure",
        "Winding insulation failure",
        "Low motor speed",
        "Motor overload",
        "Abnormal motor noise",
        "Motor shaft jammed"
    ],

    "water_pump": [
        "Pump not starting",
        "Low water discharge",
        "No water delivery",
        "Pump losing prime",
        "Water leakage",
        "Pump overheating",
        "Impeller blockage",
        "Bearing damage",
        "Excessive vibration",
        "Pressure not building"
    ],

    "solar_panel": [
        "Low power generation",
        "Panel glass crack",
        "Dust accumulation",
        "Hotspot formation",
        "Loose solar connector",
        "Junction box damage",
        "Bypass diode failure",
        "Solar cable insulation damage",
        "Panel shading problem",
        "Reduced panel efficiency"
    ],

    "charge_controller": [
        "Battery not charging",
        "Incorrect battery voltage detection",
        "Controller overheating",
        "Display not working",
        "Solar input not detected",
        "Reverse polarity connection",
        "Charging current too low",
        "Load output failure",
        "Controller error indication",
        "Damaged charging circuit"
    ],

    "inverter": [
        "Inverter not turning ON",
        "No AC output",
        "Low output voltage",
        "Overload indication",
        "Battery low warning",
        "Inverter overheating",
        "Continuous alarm sound",
        "Cooling fan failure",
        "Charging circuit failure",
        "Inverter automatic shutdown"
    ],

    "battery": [
        "Battery not charging",
        "Battery swelling",
        "Low backup time",
        "Battery terminal corrosion",
        "Battery voltage dropping",
        "Battery overheating",
        "Electrolyte leakage",
        "Internal cell failure",
        "Battery self-discharge",
        "Battery capacity reduction"
    ],

    "led_lighting": [
        "LED not glowing",
        "LED flickering",
        "LED dim light",
        "LED overheating",
        "Driver circuit failure",
        "LED open circuit",
        "LED short circuit",
        "Loose lamp holder",
        "Incorrect polarity",
        "LED colour changing"
    ],

    "switch_wiring": [
        "Switch not working",
        "Switch contact burning",
        "Loose wire connection",
        "Broken wire",
        "Insulation damage",
        "Wire overheating",
        "Connector corrosion",
        "Incorrect wiring connection",
        "Neutral connection failure",
        "Earthing continuity failure"
    ],

    "fan": [
        "Fan not rotating",
        "Fan running slowly",
        "Fan making noise",
        "Fan capacitor failure",
        "Fan bearing damage",
        "Fan wobbling",
        "Fan overheating",
        "Fan winding failure",
        "Fan regulator failure",
        "Fan starting intermittently"
    ],

    "starter_contactor": [
        "Starter not operating",
        "Contactor coil failure",
        "Contactor contacts burnt",
        "Overload relay tripping",
        "Starter humming",
        "Contactor not holding",
        "Incorrect overload setting",
        "Loose control wiring",
        "Auxiliary contact failure",
        "Starter overheating"
    ],

    "sensors": [
        "Temperature sensor failure",
        "Humidity sensor incorrect reading",
        "Water-level sensor failure",
        "Pressure sensor malfunction",
        "Proximity sensor not detecting",
        "IR sensor failure",
        "Soil moisture sensor incorrect reading",
        "Sensor output fluctuating",
        "Sensor calibration error",
        "Sensor communication failure"
    ],

    "pcb_controller": [
        "Burnt PCB track",
        "Dry solder joint",
        "PCB corrosion",
        "IC overheating",
        "Loose component connection",
        "Damaged connector pin",
        "Power supply section failure",
        "Microcontroller not responding",
        "PCB short circuit",
        "Firmware or configuration error"
    ]
}

# ==========================================
# CATEGORY-SPECIFIC GUIDANCE
# ==========================================

CATEGORY_GUIDANCE = {
    "resistor": "Inspect resistor markings, resistance value, solder joints and power rating.",
    "capacitor": "Inspect capacitance, polarity, swelling and leakage. Stored charge must be safely discharged by a qualified person.",
    "diode": "Check diode polarity and forward/reverse behaviour using an appropriate multimeter test.",
    "transistor": "Identify the exact transistor type and pinout. Check junctions and switching behaviour against its datasheet.",
    "inductor": "Inspect coil winding, continuity, insulation and magnetic core.",
    "transformer": "Check transformer ratings and winding condition. Primary-side and mains tests require qualified personnel.",
    "relay": "Check coil specification, contact condition and switching operation with power isolated.",
    "fuse_mcb": "Check protection device rating and investigate the cause of tripping. Never bypass a protection device.",
    "motor": "Check motor nameplate, load, ventilation, shaft movement and winding condition with proper isolation.",
    "water_pump": "Inspect water supply, impeller, suction line, discharge pressure and pump condition.",
    "solar_panel": "Inspect panel surface, shading, connectors and output according to manufacturer specifications.",
    "charge_controller": "Check battery type, PV input, polarity, charging settings and controller ratings.",
    "inverter": "Check error indications, battery condition, load and ventilation. Follow manufacturer isolation procedures.",
    "battery": "Check battery condition, rated voltage, terminals and charging system. Do not handle swollen or leaking batteries.",
    "led_lighting": "Inspect LED polarity, driver, supply rating and lamp connections.",
    "switch_wiring": "Inspect wiring condition, insulation, terminal connections and earthing. Mains work requires a qualified electrician.",
    "fan": "Check fan blades, bearings, capacitor and motor winding with power isolated.",
    "starter_contactor": "Check contactor, coil, overload relay, control wiring and motor ratings.",
    "sensors": "Check sensor supply, ground, output, calibration and communication.",
    "pcb_controller": "Inspect PCB tracks, solder joints, connectors, ICs and supply sections with power isolated."
}

# ==========================================
# GENERATE KNOWLEDGE AND FAULT DATABASE
# ==========================================

FAULTS = {
    "capacitor_bulge": {
        "name": "Capacitor bulge",
        "ask": "Motor humming sound varudha, start aaga kashtapadudha?",
        "part": "Capacitor",
        "steps": [
            "Main supply OFF pannunga",
            "Capacitor-ah safe-ah discharge pannunga",
            "Wire position-ah photo edunga",
            "Same µF, same voltage capacitor maathunga",
            "Cover pottu test pannunga"
        ]
    },

    "burnt_terminal": {
        "name": "Burnt terminal",
        "ask": "Terminal karuppaagi, urugi irukka?",
        "part": "Terminal block / lug",
        "steps": [
            "Main supply OFF pannunga",
            "Wire position-ah photo edunga",
            "Burnt terminal-ah maathunga",
            "Wire-ah clean panni tight-ah connect pannunga"
        ]
    },

    "loose_wire": {
        "name": "Loose wire",
        "ask": "Wire kazhandro, aruntho irukka?",
        "part": "Wire / connector",
        "steps": [
            "Main supply OFF pannunga",
            "Damaged wire-ah inspect pannunga",
            "Correct rated replacement use pannunga",
            "Insulation and connection check pannunga"
        ]
    },

    "rusted_fan": {
        "name": "Rusted / damaged fan",
        "ask": "Fan odanjo, thuru pudichu urasudha?",
        "part": "Cooling fan",
        "steps": [
            "Main supply OFF pannunga",
            "Fan cover inspect pannunga",
            "Damaged fan replace pannunga",
            "Guard and mounting check pannunga"
        ]
    }
}

# Generate 200 faults
for category, problems in FAULT_CATALOG.items():

    for index, problem in enumerate(problems, start=1):

        fault_id = f"{category}_fault_{index:02d}"

        cause = (
            "Possible causes include component ageing, "
            "electrical stress, incorrect ratings, poor connections "
            "or environmental conditions. Verify the actual cause."
        )

        solution = CATEGORY_GUIDANCE[category]

        FAULTS[fault_id] = {
            "name": problem,
            "ask": "Are you experiencing this problem: " + problem + "?",
            "part": category.replace("_", " ").title(),
            "steps": [
                "Switch OFF and isolate the equipment safely.",
                "Reported problem: " + problem,
                "Possible cause: " + cause,
                "Inspection guidance: " + solution,
                "Compare component ratings with manufacturer specifications.",
                "Replace damaged parts only with approved equivalents.",
                "Qualified technician must verify the repair before reuse."
            ]
        }

        # Add the same problem to chatbot knowledge
        knowledge[f"{category}_fault_{index:02d}"] = (
            "Component: " + category.replace("_", " ").title()
            + ". Fault: " + problem
            + ". Possible causes: " + cause
            + ". Troubleshooting: " + solution
            + " Safety: Isolate power before inspection. "
            "Never touch exposed live conductors."
        )

# ==========================================
# TOTAL COUNT
# ==========================================

print("200 Component Faults Added")
print("Total Generated Faults:", sum(len(v) for v in FAULT_CATALOG.values()))
print("Total Diagnose Entries:", len(FAULTS))
print("Total Knowledge Entries:", len(knowledge))

# ==========================================
# DATABASE
# ==========================================

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


with db() as con:
    con.execute("""
        CREATE TABLE IF NOT EXISTS spare_part (
            motor TEXT,
            fault TEXT,
            rating TEXT,
            PRIMARY KEY (motor, fault)
        )
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY,
            repair_date TEXT,
            customer TEXT,
            motor TEXT,
            fault TEXT,
            part TEXT,
            notes TEXT
        )
    """)

# ==========================================
# HOME
# ==========================================

@app.route("/")
def home():
    return render_template("index.html", answer=None)

# ==========================================
# CHATBOT
# ==========================================

@app.route("/ask", methods=["POST"])
def ask():

    question = request.form.get("question", "").strip().lower()

    answer = "This topic is not available in the current demo."

    # Match component fault names first
    matched = []

    for fault_id, fault in FAULTS.items():

        if fault_id in question:
            matched.append(fault_id)
            continue

        name_words = fault["name"].lower().split()

        if name_words and all(word in question for word in name_words):
            matched.append(fault_id)

    if matched:
        fault = FAULTS[matched[0]]
        answer = (
            "Fault: " + fault["name"]
            + ". Component: " + fault["part"]
            + ". Troubleshooting: "
            + " ".join(fault["steps"])
        )

    else:
        # Search general knowledge, longest keywords first
        for keyword, information in sorted(
            knowledge.items(),
            key=lambda item: len(item[0]),
            reverse=True
        ):

            if keyword.replace("_", " ") in question:
                answer = information
                break

    return render_template("index.html", answer=answer)

# ==========================================
# DIAGNOSE
# ==========================================

@app.route("/diagnose")
def diagnose():
    return render_template("diagnose.html", faults=FAULTS)

# ==========================================
# SPARE PART
# ==========================================

@app.route("/part")
def part():

    with db() as con:

        row = con.execute(
            "SELECT rating FROM spare_part WHERE motor=? AND fault=?",
            (
                request.args.get("motor", "").strip().lower(),
                request.args.get("fault", "")
            )
        ).fetchone()

    return {"rating": row["rating"] if row else ""}

# ==========================================
# SAVE REPAIR
# ==========================================

@app.route("/save", methods=["POST"])
def save():

    f = {k: v.strip() for k, v in request.form.items()}

    fault = FAULTS.get(f.get("fault"))
    motor = f.get("motor", "")

    if not fault or not motor:
        return "Motor name and fault venum", 400

    rating = f.get("rating", "")

    with db() as con:

        if rating:
            con.execute(
                "INSERT OR REPLACE INTO spare_part VALUES (?,?,?)",
                (motor.lower(), f["fault"], rating)
            )

        con.execute(
            """
            INSERT INTO history
            (repair_date, customer, motor, fault, part, notes)
            VALUES (?,?,?,?,?,?)
            """,
            (
                date.today().isoformat(),
                f.get("customer", ""),
                motor,
                fault["name"],
                f"{fault['part']} {rating}".strip(),
                f.get("notes", "")
            )
        )

    return redirect("/history")

# ==========================================
# HISTORY
# ==========================================

@app.route("/history")
def history():

    q = request.args.get("q", "").strip()

    with db() as con:

        rows = con.execute(
            """
            SELECT * FROM history
            WHERE motor LIKE ? OR customer LIKE ?
            ORDER BY id DESC
            """,
            (f"%{q}%", f"%{q}%")
        ).fetchall()

    return render_template("history.html", rows=rows, q=q)

# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    print("Rural Technician System Started")
    print("Total Faults Available:", len(FAULTS))

    app.run(host="0.0.0.0", port=5000, debug=True)
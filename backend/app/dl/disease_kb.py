"""
Curated Plant Leaf Disease Information Knowledge Base.

Provides structured educational guidance (symptoms, possible causes, prevention,
and non-prescriptive management practices) without generating unsupported chemical
treatment recommendations or claiming definitive diagnosis from an image alone.
"""

from __future__ import annotations

from typing import Any

LOW_CONFIDENCE_THRESHOLD = 0.70

DIAGNOSTIC_DISCLAIMER = (
    "Advisory Screening Only: Computer-vision leaf classification cannot serve as a "
    "definitive laboratory diagnosis. Confirm symptoms in the field and consult a local "
    "agronomic extension specialist before applying any chemical inputs."
)

DISEASE_KNOWLEDGE_BASE: dict[str, dict[str, Any]] = {
    "Tomato___Early_blight": {
        "display_name": "Tomato — Early Blight",
        "crop": "Tomato",
        "pathogen_type": "Fungal (Alternaria solani)",
        "is_healthy": False,
        "symptoms": [
            "Dark brown concentric rings ('target-spot' lesions) on older lower leaves.",
            "Yellowing halo surrounding expanding leaf spots, leading to premature leaf drop.",
        ],
        "possible_causes": [
            "Warm, humid weather with frequent leaf wetness or overhead irrigation.",
            "Pathogen survival in infected crop residue or solanaceous weeds from prior seasons.",
        ],
        "prevention_methods": [
            "Rotate away from tomatoes, potatoes, and peppers for at least 2–3 seasons.",
            "Use drip or furrow irrigation at the soil line rather than overhead sprinklers.",
            "Mulch soil surface to reduce rain-splash of soil-borne spores onto lower leaves.",
        ],
        "management_recommendations": [
            "Prune and remove heavily affected lower leaves away from the field (do not compost diseased foliage).",
            "Maintain adequate spacing and staking to promote canopy airflow and faster leaf drying.",
            "Consult local agricultural extension services for regionally approved protective options if spread threatens yield.",
        ],
    },
    "Tomato___Late_blight": {
        "display_name": "Tomato — Late Blight",
        "crop": "Tomato",
        "pathogen_type": "Oomycete (Phytophthora infestans)",
        "is_healthy": False,
        "symptoms": [
            "Irregular, water-soaked pale green to dark brown lesions on leaves and stems.",
            "White fuzzy sporangial growth sometimes visible on leaf undersides during cool, wet mornings.",
        ],
        "possible_causes": [
            "Cool nights, high relative humidity, fog, or prolonged rainy periods.",
            "Wind-borne sporangia arriving from nearby infected tomato or potato fields.",
        ],
        "prevention_methods": [
            "Plant certified disease-free seedlings and resistant tomato cultivars where available.",
            "Avoid dense plantings and eliminate volunteer potato/tomato plants nearby.",
        ],
        "management_recommendations": [
            "Inspect fields immediately after cool, wet weather events for rapid lesion expansion.",
            "Remove and safely destroy isolated infected plants early to limit airborne spread.",
            "Contact local plant protection specialists promptly due to late blight's fast progression.",
        ],
    },
    "Tomato___Septoria_leaf_spot": {
        "display_name": "Tomato — Septoria Leaf Spot",
        "crop": "Tomato",
        "pathogen_type": "Fungal (Septoria lycopersici)",
        "is_healthy": False,
        "symptoms": [
            "Numerous small circular spots (2–3 mm) with dark borders and tan/grey centers.",
            "Typically begins on lower foliage after fruit set and progresses upward.",
        ],
        "possible_causes": [
            "Splashing water during rain or overhead watering transferring spores from soil debris.",
            "Extended warm and humid canopy microclimates.",
        ],
        "prevention_methods": [
            "Practice crop rotation and clean up tomato debris thoroughly after harvest.",
            "Stake plants and mulch beneath the canopy to block soil splash.",
        ],
        "management_recommendations": [
            "Remove affected lower leaves during dry weather using sanitized tools.",
            "Avoid working in wet foliage to prevent mechanical spread between plants.",
        ],
    },
    "Tomato___Bacterial_spot": {
        "display_name": "Tomato — Bacterial Spot",
        "crop": "Tomato",
        "pathogen_type": "Bacterial (Xanthomonas spp.)",
        "is_healthy": False,
        "symptoms": [
            "Small, dark water-soaked circular spots on leaves that may turn greasy or shot-holed.",
            "Raised scabby lesions can also develop on green fruit under wet conditions.",
        ],
        "possible_causes": [
            "Contaminated seed/transplants or wind-driven rain spreading bacteria.",
            "Warm temperatures combined with persistent surface moisture.",
        ],
        "prevention_methods": [
            "Source inspected, pathogen-tested seed and healthy transplants.",
            "Sanitize pruning tools, stakes, and greenhouse benches between batches.",
        ],
        "management_recommendations": [
            "Avoid handling or pruning plants while leaves are wet.",
            "Seek local agronomic extension verification to distinguish bacterial vs. fungal leaf spots.",
        ],
    },
    "Tomato___healthy": {
        "display_name": "Tomato — Healthy Leaf",
        "crop": "Tomato",
        "pathogen_type": "None detected",
        "is_healthy": True,
        "symptoms": [
            "Uniform green coloration without necrotic spots, water-soaked margins, or chlorotic halos."
        ],
        "possible_causes": ["Balanced nutrition, adequate airflow, and low pathogen pressure."],
        "prevention_methods": [
            "Continue routine weekly scouting on both upper and lower leaf surfaces.",
            "Maintain consistent soil moisture and balanced fertilization.",
        ],
        "management_recommendations": [
            "No disease intervention indicated from this image; continue standard preventive care."
        ],
    },
    "Potato___Early_blight": {
        "display_name": "Potato — Early Blight",
        "crop": "Potato",
        "pathogen_type": "Fungal (Alternaria solani)",
        "is_healthy": False,
        "symptoms": [
            "Dry, dark brown concentric-ring spots often bounded by leaf veins.",
            "More severe on aging or nutrient-stressed foliage.",
        ],
        "possible_causes": [
            "Alternating wet/dry cycles, warm temperatures, and nitrogen or potassium stress.",
        ],
        "prevention_methods": [
            "Maintain balanced NPK fertility to avoid early senescence stress.",
            "Rotate potatoes out of solanaceous fields for 2–3 years.",
        ],
        "management_recommendations": [
            "Avoid excessive irrigation stress and ensure clean post-harvest tuber/haulm disposal.",
            "Consult local extension guidance if foliar defoliation exceeds local thresholds.",
        ],
    },
    "Potato___Late_blight": {
        "display_name": "Potato — Late Blight",
        "crop": "Potato",
        "pathogen_type": "Oomycete (Phytophthora infestans)",
        "is_healthy": False,
        "symptoms": [
            "Dark brown/black water-soaked blotches on leaf margins and tips with pale halos.",
            "Rapid collapse of stems and leaves under cool, damp weather.",
        ],
        "possible_causes": [
            "Infected seed tubers, cull piles, or cool, wet weather favouring sporangia.",
        ],
        "prevention_methods": [
            "Use certified disease-free seed tubers and destroy cull piles before planting.",
            "Ensure good field drainage and hill soil properly around tubers.",
        ],
        "management_recommendations": [
            "Monitor closely during cool humid spells and remove isolated foci early.",
            "Contact local agricultural extension officers promptly for regional late-blight advisories.",
        ],
    },
    "Potato___healthy": {
        "display_name": "Potato — Healthy Leaf",
        "crop": "Potato",
        "pathogen_type": "None detected",
        "is_healthy": True,
        "symptoms": ["Vigorous, clean foliage without necrotic lesions or blight blotches."],
        "possible_causes": ["Healthy seed stock and favourable growing conditions."],
        "prevention_methods": ["Keep hilling soil well-drained and scout regularly after rain."],
        "management_recommendations": ["Continue routine crop monitoring and irrigation hygiene."],
    },
    "Corn_(maize)___Common_rust_": {
        "display_name": "Maize (Corn) — Common Rust",
        "crop": "Maize",
        "pathogen_type": "Fungal (Puccinia sorghi)",
        "is_healthy": False,
        "symptoms": [
            "Small, elongated cinnamon-brown pustules scattered across both upper and lower leaf surfaces.",
            "Pustules rupture the epidermis and release powdery rust-colored spores.",
        ],
        "possible_causes": [
            "Cool-to-moderate temperatures (16–23°C) with high humidity or heavy dew.",
        ],
        "prevention_methods": [
            "Select maize hybrids with genetic resistance to common rust.",
            "Plant within recommended regional windows to avoid peak spore arrival.",
        ],
        "management_recommendations": [
            "Scout upper canopy leaves around tasseling; minor lower-leaf rust rarely warrants intervention on resistant hybrids.",
            "Consult local maize agronomists if severe infection threatens ear-leaf photosynthesis.",
        ],
    },
    "Corn_(maize)___healthy": {
        "display_name": "Maize (Corn) — Healthy Leaf",
        "crop": "Maize",
        "pathogen_type": "None detected",
        "is_healthy": True,
        "symptoms": ["Clean green leaf blade free of rust pustules or blight lesions."],
        "possible_causes": ["Good hybrid vigor and low foliar stress."],
        "prevention_methods": ["Continue scouting around silking and grain-fill stages."],
        "management_recommendations": ["No disease action required based on this scan."],
    },
}


def get_disease_advisory(label: str) -> dict[str, Any]:
    """Return curated advisory details for a predicted PlantVillage class label."""
    entry = DISEASE_KNOWLEDGE_BASE.get(label)
    if entry is not None:
        return {**entry, "disclaimer": DIAGNOSTIC_DISCLAIMER}

    return {
        "display_name": label.replace("___", " — ").replace("_", " "),
        "crop": label.split("___")[0].replace("_", " "),
        "pathogen_type": "See local extension reference",
        "is_healthy": "healthy" in label.lower(),
        "symptoms": ["Refer to visual inspection of leaf lesions, margins, and undersides."],
        "possible_causes": ["Environmental stress or foliar pathogen pressure."],
        "prevention_methods": ["Maintain crop rotation, clean seed, and proper canopy airflow."],
        "management_recommendations": [
            "Consult a local agricultural extension specialist for accurate field confirmation."
        ],
        "disclaimer": DIAGNOSTIC_DISCLAIMER,
    }

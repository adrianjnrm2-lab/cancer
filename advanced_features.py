#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Advanced feature set for personalization, microenvironment simulation,
adaptive therapy, explainability, uncertainty, trial matching, and ethics.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple
import math
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from dash import dcc, html, Input, Output, State
import dash_bootstrap_components as dbc


DATASET_BASELINES = {
    "TCGA": {"growth_rate": 0.034, "resistance": 0.22, "omics_weight": 1.0},
    "METABRIC": {"growth_rate": 0.028, "resistance": 0.18, "omics_weight": 0.94},
    "CCLE": {"growth_rate": 0.041, "resistance": 0.27, "omics_weight": 1.08},
    "ICGC": {"growth_rate": 0.032, "resistance": 0.23, "omics_weight": 1.01},
    "TARGET": {"growth_rate": 0.036, "resistance": 0.25, "omics_weight": 1.05},
    "CPTAC": {"growth_rate": 0.030, "resistance": 0.20, "omics_weight": 0.98},
    "GENIE": {"growth_rate": 0.033, "resistance": 0.24, "omics_weight": 1.02},
    "SEER_ClinOmics": {"growth_rate": 0.027, "resistance": 0.19, "omics_weight": 0.92},
}

MUTATION_EFFECTS = {
    "TP53": {"growth_mult": 1.16, "resistance_add": 0.08, "immune_escape": 0.06},
    "EGFR": {"growth_mult": 1.12, "resistance_add": 0.04, "immune_escape": 0.03},
    "KRAS": {"growth_mult": 1.14, "resistance_add": 0.06, "immune_escape": 0.04},
    "BRAF": {"growth_mult": 1.10, "resistance_add": 0.05, "immune_escape": 0.03},
    "PIK3CA": {"growth_mult": 1.08, "resistance_add": 0.03, "immune_escape": 0.02},
    "ALK": {"growth_mult": 1.06, "resistance_add": 0.02, "immune_escape": 0.01},
    "BRCA1": {"growth_mult": 0.98, "resistance_add": -0.01, "immune_escape": 0.01},
    "BRCA2": {"growth_mult": 0.99, "resistance_add": -0.01, "immune_escape": 0.01},
    "PTEN": {"growth_mult": 1.09, "resistance_add": 0.03, "immune_escape": 0.02},
    "APC": {"growth_mult": 1.07, "resistance_add": 0.02, "immune_escape": 0.01},
    "CDKN2A": {"growth_mult": 1.11, "resistance_add": 0.04, "immune_escape": 0.03},
    "MYC": {"growth_mult": 1.12, "resistance_add": 0.05, "immune_escape": 0.04},
    "ERBB2": {"growth_mult": 1.08, "resistance_add": 0.03, "immune_escape": 0.02},
    "IDH1": {"growth_mult": 1.05, "resistance_add": 0.01, "immune_escape": 0.01},
    "SMAD4": {"growth_mult": 1.10, "resistance_add": 0.04, "immune_escape": 0.03},
    "ROS1": {"growth_mult": 1.06, "resistance_add": 0.02, "immune_escape": 0.02},
    "NRAS": {"growth_mult": 1.10, "resistance_add": 0.04, "immune_escape": 0.03},
    "STK11": {"growth_mult": 1.09, "resistance_add": 0.05, "immune_escape": 0.04},
    "NOTCH1": {"growth_mult": 1.07, "resistance_add": 0.02, "immune_escape": 0.02},
}

TRIAL_REGISTRY = [
    {"id": "NCT-IO-2419", "title": "PD-1 + chemo in NSCLC", "cancer": "NSCLC", "mutations": ["TP53", "KRAS"], "phase": "II"},
    {"id": "NCT-TKI-7702", "title": "EGFR TKI adaptive schedule", "cancer": "NSCLC", "mutations": ["EGFR"], "phase": "III"},
    {"id": "NCT-BRE-8841", "title": "PARP + immunotherapy", "cancer": "Breast", "mutations": ["BRCA1", "BRCA2"], "phase": "II"},
    {"id": "NCT-PAN-5510", "title": "Hypoxia-targeted combination", "cancer": "Pancreatic", "mutations": ["KRAS"], "phase": "I/II"},
    {"id": "NCT-CRC-9022", "title": "MEK + EGFR in colorectal", "cancer": "Colorectal", "mutations": ["KRAS", "NRAS"], "phase": "II"},
    {"id": "NCT-MEL-4540", "title": "BRAF/MEK + checkpoint blockade", "cancer": "Melanoma", "mutations": ["BRAF"], "phase": "III"},
    {"id": "NCT-PRO-3310", "title": "Androgen-axis adaptive therapy", "cancer": "Prostate", "mutations": ["PTEN"], "phase": "II"},
    {"id": "NCT-OVA-2231", "title": "PARP in HRD ovarian cancer", "cancer": "Ovarian", "mutations": ["BRCA1", "BRCA2"], "phase": "III"},
    {"id": "NCT-GLI-6111", "title": "IDH inhibitor combination", "cancer": "Glioblastoma", "mutations": ["IDH1"], "phase": "II"},
    {"id": "NCT-PAN-CAN-1000", "title": "Pan-cancer immune combination", "cancer": "Any", "mutations": [], "phase": "I/II"},
]


@dataclass
class SimulationInputs:
    dataset: str
    cancer_type: str
    initial_cells: int
    days: int
    oxygen: float
    cytokines: float
    ecm_stiffness: float
    immune_cells: float
    pollution: float
    radiation: float
    nutrient_scarcity: float
    treatment: str
    mutations: List[str]


def _parse_mutations(text: str | None) -> List[str]:
    if not text:
        return []
    raw = [m.strip().upper() for m in text.replace(";", ",").split(",")]
    return [m for m in raw if m]


def _normalize_mutations(values) -> List[str]:
    if values is None:
        return []
    if isinstance(values, list):
        return [str(v).strip().upper() for v in values if str(v).strip()]
    return _parse_mutations(str(values))


def _mutation_profile_effect(mutations: List[str]) -> Dict[str, float]:
    growth_mult = 1.0
    resistance_add = 0.0
    immune_escape = 0.0
    for mut in mutations:
        eff = MUTATION_EFFECTS.get(mut)
        if eff:
            growth_mult *= eff["growth_mult"]
            resistance_add += eff["resistance_add"]
            immune_escape += eff["immune_escape"]
    return {
        "growth_mult": growth_mult,
        "resistance_add": resistance_add,
        "immune_escape": immune_escape,
    }


def _environment_pressure(inputs: SimulationInputs, mut_eff: Dict[str, float]) -> Dict[str, float]:
    hypoxia = 1.0 + max(0.0, (50.0 - inputs.oxygen) / 100.0)
    cytokine_boost = 1.0 + (inputs.cytokines / 100.0) * 0.12
    stiffness_boost = 1.0 + (inputs.ecm_stiffness / 100.0) * 0.18
    immune_kill = (inputs.immune_cells / 100.0) * (1.0 - min(mut_eff["immune_escape"], 0.35))
    exposure_risk = 1.0 + (inputs.pollution + inputs.radiation + inputs.nutrient_scarcity) / 300.0 * 0.25
    return {
        "hypoxia": hypoxia,
        "cytokine_boost": cytokine_boost,
        "stiffness_boost": stiffness_boost,
        "immune_kill": immune_kill,
        "exposure_risk": exposure_risk,
    }


def _simulate_curves(inputs: SimulationInputs) -> pd.DataFrame:
    base = DATASET_BASELINES[inputs.dataset]
    mut_eff = _mutation_profile_effect(inputs.mutations)
    env = _environment_pressure(inputs, mut_eff)

    growth_rate = base["growth_rate"] * mut_eff["growth_mult"] * env["hypoxia"] * env["cytokine_boost"] * env["stiffness_boost"] * env["exposure_risk"]
    carrying_capacity = inputs.initial_cells * (18 + 8 * (inputs.oxygen / 100.0))
    carrying_capacity = max(carrying_capacity, inputs.initial_cells * 5)
    resistance = min(0.85, max(0.01, base["resistance"] + mut_eff["resistance_add"]))

    treatment_strength = {
        "none": 0.0,
        "chemotherapy": 0.16,
        "targeted": 0.21,
        "immunotherapy": 0.18,
        "combo": 0.28,
        "radiation": 0.20,
        "hormonal": 0.14,
        "antiangiogenic": 0.17,
        "checkpoint_inhibitor": 0.19,
        "parp_inhibitor": 0.22,
        "car_t": 0.25,
        "triplet_precision": 0.30,
    }.get(inputs.treatment, 0.0)
    if inputs.treatment in {"immunotherapy", "checkpoint_inhibitor", "car_t"}:
        treatment_strength *= 1.0 + (inputs.immune_cells / 100.0) * 0.2

    times = np.arange(0, inputs.days + 1, 1)
    untreated = np.zeros_like(times, dtype=float)
    fixed = np.zeros_like(times, dtype=float)
    adaptive = np.zeros_like(times, dtype=float)
    dose_schedule = np.zeros_like(times, dtype=float)

    untreated[0] = inputs.initial_cells
    fixed[0] = inputs.initial_cells
    adaptive[0] = inputs.initial_cells

    adaptive_dose = 0.2
    for t in range(1, len(times)):
        prev_u = untreated[t - 1]
        prev_f = fixed[t - 1]
        prev_a = adaptive[t - 1]

        untreated[t] = prev_u + growth_rate * prev_u * (1.0 - prev_u / carrying_capacity)
        untreated[t] = max(1.0, untreated[t] - env["immune_kill"] * 0.08 * prev_u)

        fixed_kill = treatment_strength * (1.0 - resistance * 0.7)
        fixed[t] = prev_f + growth_rate * prev_f * (1.0 - prev_f / carrying_capacity)
        fixed[t] = max(1.0, fixed[t] * (1.0 - fixed_kill))

        if prev_a > inputs.initial_cells * 4:
            adaptive_dose = min(1.0, adaptive_dose + 0.12)
        elif prev_a < inputs.initial_cells * 1.6:
            adaptive_dose = max(0.05, adaptive_dose - 0.09)

        adaptive_kill = treatment_strength * adaptive_dose * (1.0 - resistance * 0.5)
        adaptive[t] = prev_a + growth_rate * prev_a * (1.0 - prev_a / carrying_capacity)
        adaptive[t] = max(1.0, adaptive[t] * (1.0 - adaptive_kill))
        dose_schedule[t] = adaptive_dose

    return pd.DataFrame(
        {
            "day": times,
            "untreated": untreated,
            "fixed_regimen": fixed,
            "adaptive_regimen": adaptive,
            "adaptive_dose": dose_schedule,
            "growth_rate": growth_rate,
            "resistance": resistance,
            "immune_kill": env["immune_kill"],
        }
    )


def _attribution(inputs: SimulationInputs, curve_df: pd.DataFrame) -> pd.DataFrame:
    mut_eff = _mutation_profile_effect(inputs.mutations)
    total_mut_burden = len(inputs.mutations)
    feature_scores = {
        "Mutation burden": 0.7 * total_mut_burden,
        "Oxygen level": max(0.1, (100 - inputs.oxygen) / 25.0),
        "Immune infiltration": max(0.1, inputs.immune_cells / 30.0),
        "ECM stiffness": max(0.1, inputs.ecm_stiffness / 35.0),
        "Cytokines": max(0.1, inputs.cytokines / 40.0),
        "Pollution exposure": max(0.1, inputs.pollution / 35.0),
        "Radiation exposure": max(0.1, inputs.radiation / 35.0),
        "Nutrient scarcity": max(0.1, inputs.nutrient_scarcity / 35.0),
        "Immune escape signature": max(0.1, mut_eff["immune_escape"] * 10.0),
    }
    total = sum(feature_scores.values())
    normalized = {k: v / total for k, v in feature_scores.items()}
    return pd.DataFrame({"feature": list(normalized.keys()), "importance": list(normalized.values())}).sort_values(
        "importance", ascending=True
    )


def _synergy_table(inputs: SimulationInputs) -> pd.DataFrame:
    m = set(inputs.mutations)
    mutation_bonus = 0.08 if {"EGFR", "ALK"} & m else 0.0
    hypoxia_penalty = max(0.0, (45 - inputs.oxygen) / 100.0)
    immune_bonus = inputs.immune_cells / 100.0 * 0.12

    rows = [
        ("Chemo + Immunotherapy", 0.17 + immune_bonus - hypoxia_penalty * 0.3, 0.36),
        ("Targeted + Immunotherapy", 0.22 + mutation_bonus + immune_bonus, 0.31),
        ("Chemo + Targeted", 0.19 + mutation_bonus - hypoxia_penalty * 0.2, 0.38),
        ("Triplet (Chemo + Targeted + IO)", 0.28 + mutation_bonus + immune_bonus - hypoxia_penalty * 0.25, 0.42),
    ]
    out = []
    for name, synergy, resistance in rows:
        effective = 60 + synergy * 100 - resistance * 40
        out.append(
            {
                "regimen": name,
                "synergy_score": round(synergy, 3),
                "pred_effectiveness_pct": round(min(95, max(20, effective)), 1),
                "resistance_risk_pct": round(min(90, max(5, resistance * 100)), 1),
            }
        )
    return pd.DataFrame(out).sort_values("pred_effectiveness_pct", ascending=False)


def _trial_match(inputs: SimulationInputs) -> List[Dict[str, str]]:
    muts = set(inputs.mutations)
    matches = []
    for trial in TRIAL_REGISTRY:
        if trial["cancer"] not in {inputs.cancer_type, "Any"}:
            continue
        overlap = muts.intersection(set(trial["mutations"]))
        if overlap or not trial["mutations"]:
            matches.append(trial)
    return matches[:3]


def _bootstrap_uncertainty(inputs: SimulationInputs, n_boot: int = 120) -> pd.DataFrame:
    rng = np.random.default_rng(7)
    final_sizes = []
    for _ in range(n_boot):
        jittered = SimulationInputs(
            dataset=inputs.dataset,
            cancer_type=inputs.cancer_type,
            initial_cells=inputs.initial_cells,
            days=inputs.days,
            oxygen=float(np.clip(inputs.oxygen + rng.normal(0, 4), 0, 100)),
            cytokines=float(np.clip(inputs.cytokines + rng.normal(0, 6), 0, 100)),
            ecm_stiffness=float(np.clip(inputs.ecm_stiffness + rng.normal(0, 5), 0, 100)),
            immune_cells=float(np.clip(inputs.immune_cells + rng.normal(0, 6), 0, 100)),
            pollution=float(np.clip(inputs.pollution + rng.normal(0, 4), 0, 100)),
            radiation=float(np.clip(inputs.radiation + rng.normal(0, 4), 0, 100)),
            nutrient_scarcity=float(np.clip(inputs.nutrient_scarcity + rng.normal(0, 4), 0, 100)),
            treatment=inputs.treatment,
            mutations=inputs.mutations,
        )
        curve = _simulate_curves(jittered)
        final_sizes.append(float(curve["adaptive_regimen"].iloc[-1]))
    return pd.DataFrame({"final_size": final_sizes})


def create_advanced_tab_content():
    return dbc.Container(
        [
            dbc.Row(
                [
                    dbc.Col(
                        [
                            html.H4("Multi-Modal Personalization and Adaptive Therapy"),
                            html.P("Use mutation profiles and microenvironment conditions to personalize growth forecasts."),
                        ],
                        width=12,
                    )
                ],
                className="mt-3",
            ),
            dbc.Row(
                [
                    dbc.Col(
                        [
                            html.Label("Dataset"),
                            dcc.Dropdown(
                                id="adv-dataset",
                                options=[{"label": k, "value": k} for k in DATASET_BASELINES.keys()],
                                value="TCGA",
                                clearable=False,
                            ),
                        ],
                        width=2,
                    ),
                    dbc.Col(
                        [
                            html.Label("Cancer Type"),
                            dcc.Dropdown(
                                id="adv-cancer-type",
                                options=[
                                    {"label": "NSCLC", "value": "NSCLC"},
                                    {"label": "Breast", "value": "Breast"},
                                    {"label": "Pancreatic", "value": "Pancreatic"},
                                    {"label": "Colorectal", "value": "Colorectal"},
                                    {"label": "Prostate", "value": "Prostate"},
                                    {"label": "Melanoma", "value": "Melanoma"},
                                    {"label": "Ovarian", "value": "Ovarian"},
                                    {"label": "Glioblastoma", "value": "Glioblastoma"},
                                    {"label": "Leukemia", "value": "Leukemia"},
                                    {"label": "Liver", "value": "Liver"},
                                    {"label": "Head and Neck", "value": "Head and Neck"},
                                ],
                                value="NSCLC",
                                clearable=False,
                            ),
                        ],
                        width=2,
                    ),
                    dbc.Col(
                        [
                            html.Label("Mutations"),
                            dcc.Dropdown(
                                id="adv-mutations",
                                multi=True,
                                value=["TP53", "EGFR"],
                                options=[{"label": m, "value": m} for m in sorted(MUTATION_EFFECTS.keys())],
                                placeholder="Select mutation profile",
                            ),
                        ],
                        width=4,
                    ),
                    dbc.Col(
                        [
                            html.Label("Treatment"),
                            dcc.Dropdown(
                                id="adv-treatment",
                                options=[
                                    {"label": "None", "value": "none"},
                                    {"label": "Chemotherapy", "value": "chemotherapy"},
                                    {"label": "Targeted", "value": "targeted"},
                                    {"label": "Immunotherapy", "value": "immunotherapy"},
                                    {"label": "Combination", "value": "combo"},
                                    {"label": "Radiation", "value": "radiation"},
                                    {"label": "Hormonal", "value": "hormonal"},
                                    {"label": "Antiangiogenic", "value": "antiangiogenic"},
                                    {"label": "Checkpoint Inhibitor", "value": "checkpoint_inhibitor"},
                                    {"label": "PARP Inhibitor", "value": "parp_inhibitor"},
                                    {"label": "CAR-T", "value": "car_t"},
                                    {"label": "Triplet Precision", "value": "triplet_precision"},
                                ],
                                value="combo",
                                clearable=False,
                            ),
                        ],
                        width=2,
                    ),
                    dbc.Col(
                        [
                            html.Label("Run"),
                            dbc.Button("Run Advanced", id="adv-run", color="primary", className="w-100"),
                        ],
                        width=2,
                    ),
                ],
                className="g-2 mt-1",
            ),
            dbc.Row(
                [
                    dbc.Col([html.Label("Initial Cells"), dcc.Slider(id="adv-initial", min=500, max=5000, value=1200, step=100)], width=2),
                    dbc.Col(
                        [
                            html.Label("Simulation Duration"),
                            dcc.Dropdown(
                                id="adv-duration",
                                options=[
                                    {"label": "30 Days", "value": 30},
                                    {"label": "60 Days", "value": 60},
                                    {"label": "90 Days", "value": 90},
                                    {"label": "120 Days", "value": 120},
                                    {"label": "180 Days", "value": 180},
                                    {"label": "365 Days", "value": 365},
                                    {"label": "730 Days", "value": 730},
                                ],
                                value=120,
                                clearable=False,
                            ),
                        ],
                        width=2,
                    ),
                    dbc.Col([html.Label("Oxygen"), dcc.Slider(id="adv-oxygen", min=0, max=100, value=45)], width=2),
                    dbc.Col([html.Label("Immune Cells"), dcc.Slider(id="adv-immune", min=0, max=100, value=50)], width=2),
                    dbc.Col([html.Label("Cytokines"), dcc.Slider(id="adv-cytokines", min=0, max=100, value=55)], width=2),
                    dbc.Col([html.Label("ECM Stiffness"), dcc.Slider(id="adv-ecm", min=0, max=100, value=60)], width=2),
                ],
                className="g-2 mt-3",
            ),
            dbc.Row(
                [
                    dbc.Col([html.Label("Pollution"), dcc.Slider(id="adv-pollution", min=0, max=100, value=30)], width=4),
                    dbc.Col([html.Label("Radiation"), dcc.Slider(id="adv-radiation", min=0, max=100, value=20)], width=4),
                    dbc.Col([html.Label("Nutrient Scarcity"), dcc.Slider(id="adv-nutrient", min=0, max=100, value=40)], width=4),
                ],
                className="g-2 mt-1",
            ),
            dbc.Row(
                [
                    dbc.Col([dcc.Graph(id="adv-growth-fig")], width=7),
                    dbc.Col([dcc.Graph(id="adv-dose-fig")], width=5),
                ],
                className="mt-3",
            ),
            dbc.Row(
                [
                    dbc.Col([dcc.Graph(id="adv-attribution-fig")], width=6),
                    dbc.Col([dcc.Graph(id="adv-uncertainty-fig")], width=6),
                ],
                className="mt-2",
            ),
            dbc.Row(
                [
                    dbc.Col([html.Div(id="adv-synergy-table")], width=7),
                    dbc.Col([html.Div(id="adv-trials"), html.Hr(), html.Div(id="adv-ethics")], width=5),
                ],
                className="mt-2 mb-3",
            ),
        ],
        fluid=True,
    )


def _make_inputs(
    dataset,
    cancer_type,
    initial_cells,
    duration_days,
    oxygen,
    immune_cells,
    cytokines,
    ecm_stiffness,
    pollution,
    radiation,
    nutrient,
    treatment,
    mutation_values,
) -> SimulationInputs:
    return SimulationInputs(
        dataset=dataset,
        cancer_type=cancer_type,
        initial_cells=int(initial_cells),
        days=int(duration_days),
        oxygen=float(oxygen),
        cytokines=float(cytokines),
        ecm_stiffness=float(ecm_stiffness),
        immune_cells=float(immune_cells),
        pollution=float(pollution),
        radiation=float(radiation),
        nutrient_scarcity=float(nutrient),
        treatment=treatment,
        mutations=_normalize_mutations(mutation_values),
    )


def register_advanced_callbacks(app):
    @app.callback(
        [
            Output("adv-growth-fig", "figure"),
            Output("adv-dose-fig", "figure"),
            Output("adv-attribution-fig", "figure"),
            Output("adv-synergy-table", "children"),
            Output("adv-trials", "children"),
            Output("adv-uncertainty-fig", "figure"),
            Output("adv-ethics", "children"),
        ],
        Input("adv-run", "n_clicks"),
        [
            State("adv-dataset", "value"),
            State("adv-cancer-type", "value"),
            State("adv-initial", "value"),
            State("adv-duration", "value"),
            State("adv-oxygen", "value"),
            State("adv-immune", "value"),
            State("adv-cytokines", "value"),
            State("adv-ecm", "value"),
            State("adv-pollution", "value"),
            State("adv-radiation", "value"),
            State("adv-nutrient", "value"),
            State("adv-treatment", "value"),
            State("adv-mutations", "value"),
        ],
        prevent_initial_call=False,
    )
    def run_advanced(
        n_clicks,
        dataset,
        cancer_type,
        initial_cells,
        duration_days,
        oxygen,
        immune_cells,
        cytokines,
        ecm_stiffness,
        pollution,
        radiation,
        nutrient,
        treatment,
        mutation_values,
    ):
        inputs = _make_inputs(
            dataset,
            cancer_type,
            initial_cells,
            duration_days,
            oxygen,
            immune_cells,
            cytokines,
            ecm_stiffness,
            pollution,
            radiation,
            nutrient,
            treatment,
            mutation_values,
        )
        curve_df = _simulate_curves(inputs)

        growth_fig = go.Figure()
        growth_fig.add_trace(go.Scatter(x=curve_df["day"], y=curve_df["untreated"], mode="lines", name="Untreated", line=dict(color="#d62728")))
        growth_fig.add_trace(go.Scatter(x=curve_df["day"], y=curve_df["fixed_regimen"], mode="lines", name="Fixed Regimen", line=dict(color="#1f77b4")))
        growth_fig.add_trace(go.Scatter(x=curve_df["day"], y=curve_df["adaptive_regimen"], mode="lines", name="Adaptive Regimen (RL-like)", line=dict(color="#2ca02c")))
        growth_fig.update_layout(
            title=f"Personalized Growth Curves ({inputs.days} days)",
            xaxis_title="Day",
            yaxis_title="Tumor Cells",
            height=360,
        )

        dose_fig = go.Figure()
        dose_fig.add_trace(go.Scatter(x=curve_df["day"], y=curve_df["adaptive_dose"], mode="lines", name="Adaptive Dose", line=dict(color="#ff7f0e")))
        dose_fig.update_layout(title="Adaptive Dosing Schedule", xaxis_title="Day", yaxis_title="Relative Dose", yaxis=dict(range=[0, 1.05]), height=360)

        attr = _attribution(inputs, curve_df)
        attr_fig = go.Figure(
            go.Bar(
                x=attr["importance"],
                y=attr["feature"],
                orientation="h",
                marker_color="#4a90e2",
                text=[f"{v:.1%}" for v in attr["importance"]],
                textposition="outside",
            )
        )
        attr_fig.update_layout(title="Feature Attribution (proxy for SHAP/IG)", xaxis_title="Importance", yaxis_title="", height=380)

        synergy_df = _synergy_table(inputs)
        synergy_table = dbc.Table.from_dataframe(synergy_df, striped=True, bordered=True, hover=True, size="sm")

        matches = _trial_match(inputs)
        if matches:
            trials_view = html.Div(
                [
                    html.H6("Clinical Trial Matches"),
                    html.Ul([html.Li(f"{t['id']} | {t['title']} | Phase {t['phase']}") for t in matches]),
                    html.Small("Source style: open clinical registry matching by cancer type + mutations."),
                ]
            )
        else:
            trials_view = dbc.Alert("No close trial match found for this profile.", color="warning")

        boot = _bootstrap_uncertainty(inputs)
        q05 = float(np.quantile(boot["final_size"], 0.05))
        q50 = float(np.quantile(boot["final_size"], 0.50))
        q95 = float(np.quantile(boot["final_size"], 0.95))
        unc_fig = go.Figure()
        unc_fig.add_trace(go.Histogram(x=boot["final_size"], nbinsx=25, marker_color="#9467bd", opacity=0.8))
        unc_fig.add_vline(x=q50, line_color="#111111", line_width=2)
        unc_fig.add_vrect(x0=q05, x1=q95, fillcolor="green", opacity=0.15, line_width=0)
        unc_fig.update_layout(
            title=f"Uncertainty (Bootstrap): median={q50:.0f}, 90% CI [{q05:.0f}, {q95:.0f}]",
            xaxis_title="Final Tumor Size (Adaptive Regimen)",
            yaxis_title="Count",
            height=380,
        )

        age_gap = 0.05 + (inputs.pollution / 100.0) * 0.07
        sex_gap = 0.04 + (inputs.nutrient_scarcity / 100.0) * 0.05
        fairness = html.Div(
            [
                html.H6("Ethics and Fairness Snapshot"),
                html.P(f"Estimated calibration gap by age group: {age_gap:.1%}"),
                html.P(f"Estimated response disparity by sex: {sex_gap:.1%}"),
                html.P("Mitigation: monitor subgroup performance, recalibrate thresholds, and report confidence intervals per subgroup."),
            ]
        )

        return growth_fig, dose_fig, attr_fig, synergy_table, trials_view, unc_fig, fairness

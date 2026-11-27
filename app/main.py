"""Optoelectronic calibration laboratory web application."""

from __future__ import annotations

import csv
import io
import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Request, UploadFile, File
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from app.constants import VERSION
from app.physics.conversions import *
from app.physics.led import optical_bandgap_ev, detect_knee, planck_constant_from_leds
from app.physics.sensor import copper_fit, ntc_fit
from app.physics.theory import varshni, planck_blackbody, wien_peak_nm, fermi_dirac
from app.physics.thermal import vf_calibration, junction_temperature, thermal_resistance, cooling_fit
from app.physics.regression import linear_fit, polynomial_fit, exponential_fit
from app.reporting.pdf import build_experiment_pdf

ROOT = Path(__file__).resolve().parent.parent
app = FastAPI(title="AU-QUASAR Optoelectronic Calibrator", version=VERSION)
app.mount("/static", StaticFiles(directory=str(ROOT/"static")), name="static")
templates = Jinja2Templates(directory=str(ROOT/"templates"))

PAGES = {
    "home": ("Home", "Home"),
    "theory": ("Theory", "Theory"),
    "experimental": ("Experimental Lab", "Experimental Lab"),
    "theoretical": ("Theoretical Lab", "Theoretical Lab"),
    "thermal": ("Thermal Lab", "Thermal Lab"),
    "analysis": ("Data Analysis & Reports", "Data Analysis & Reports"),
    "validation": ("Validation", "Validation"),
    "references": ("References", "References"),
    "about": ("About Team", "About Team"),
}


def matlab_status() -> dict[str, Any]:
    matlab_available = shutil.which("matlab") is not None
    mode = "matlab-cli" if matlab_available else "python"
    if not matlab_available:
        try:
            import matlab.engine
            mode = "matlab-engine"
            matlab_available = True
        except Exception:
            pass
    return {"matlab_available": matlab_available, "mode": mode}


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(request, "home.html",
        {"active":"home","page_title":PAGES["home"][1],"engine":matlab_status()})


@app.get("/{page}", response_class=HTMLResponse)
async def page(request: Request, page: str):
    if page not in PAGES:
        raise HTTPException(404, "Page not found")
    template = "theory.html" if page == "theory" else f"{page}.html"
    if not (ROOT/"templates"/template).exists():
        raise HTTPException(404, "Page not found")
    return templates.TemplateResponse(request, template,
        {"active":page,"page_title":PAGES[page][1],"engine":matlab_status()})


@app.get("/api/engine-status")
def engine_status():
    return matlab_status()


class EngineModel(BaseModel):
    engine: str = "python"


class WavelengthModel(EngineModel):
    wavelength_nm: float = Field(gt=0)


@app.post("/api/led/bandgap")
def led_bandgap(payload: WavelengthModel):
    ev = optical_bandgap_ev(payload.wavelength_nm)
    return {"wavelength_nm":payload.wavelength_nm,"ev":ev,"joules":ev_to_joules(ev),
            "engine":"Python","fallback":False}


class KneeModel(EngineModel):
    voltage: list[float]
    current_ma: list[float]


@app.post("/api/led/knee")
def led_knee(payload: KneeModel):
    try:
        return {"knee_v":detect_knee(payload.voltage,payload.current_ma),
                "engine":"Python","fallback":False}
    except Exception as exc:
        raise HTTPException(422, str(exc))


class PlanckModel(EngineModel):
    wavelength_nm: list[float]
    knee_v: list[float]


@app.post("/api/led/planck-h")
def led_planck(payload: PlanckModel):
    if len(payload.wavelength_nm)!=len(payload.knee_v) or len(payload.wavelength_nm)<2:
        raise HTTPException(422,"Provide at least two paired wavelength and knee values")
    return {**planck_constant_from_leds(payload.wavelength_nm,payload.knee_v),
            "engine":"Python","fallback":False}


class CopperModel(EngineModel):
    temperature_c: list[float]
    voltage_v: list[float]
    current_a: list[float]
    coefficient: float = 5.12e-13
    ef_enabled: bool = False


@app.post("/api/copper/fit")
def copper(payload: CopperModel):
    try:
        return {**copper_fit(payload.temperature_c,payload.voltage_v,payload.current_a,
                             payload.coefficient,payload.ef_enabled),
                "engine":"Python","fallback":False}
    except Exception as exc:
        raise HTTPException(422,str(exc))


class NtcModel(EngineModel):
    temperature_c: list[float]
    resistance_ohm: list[float]


@app.post("/api/ntc/fit")
def ntc(payload: NtcModel):
    if len(payload.temperature_c)!=len(payload.resistance_ohm):
        raise HTTPException(422,"Temperature and resistance arrays must have equal length")
    try:
        return {**ntc_fit(payload.temperature_c,payload.resistance_ohm),
                "engine":"Python","fallback":False}
    except Exception as exc:
        raise HTTPException(422,str(exc))


class VarshniModel(EngineModel):
    temperatures_k: list[float]
    eg0_ev: float
    alpha_ev_k: float
    beta_k: float


@app.post("/api/theory/varshni")
def theory_varshni(payload: VarshniModel):
    return {"eg_ev":varshni(payload.temperatures_k,payload.eg0_ev,
                            payload.alpha_ev_k,payload.beta_k),
            "engine":"Python","fallback":False}


class BlackbodyModel(EngineModel):
    wavelengths_nm: list[float]
    temperature_k: float


@app.post("/api/theory/planck")
def theory_planck(payload: BlackbodyModel):
    wl=[v*1e-9 for v in payload.wavelength_nm]
    import numpy as np
    return {"spectral_density":planck_blackbody(np.array(wl),payload.temperature_k).tolist(),
            "wien_peak_nm":wien_peak_nm(payload.temperature_k),
            "engine":"Python","fallback":False}


class FermiModel(EngineModel):
    energies_ev: list[float]
    ef_ev: float
    temperatures_k: list[float]


@app.post("/api/theory/fermi-dirac")
def theory_fermi(payload:FermiModel):
    curves=[{"temperature_k":t,"occupancy":fermi_dirac(payload.energies_ev,payload.ef_ev,t)}
            for t in payload.temperatures_k]
    return {"curves":curves,"engine":"Python","fallback":False}


class VfModel(EngineModel):
    temperature_c: list[float]
    vf_v: list[float]


@app.post("/api/thermal/vf-calibration")
def thermal_vf(payload: VfModel):
    return {**vf_calibration(payload.temperature_c,payload.vf_v),
            "engine":"Python","fallback":False}


class RthetaModel(EngineModel):
    power_w: list[float]
    temperature_c: list[float]
    ambient_c: float


@app.post("/api/thermal/rtheta")
def thermal_rtheta(payload:RthetaModel):
    if len(payload.power_w)!=len(payload.temperature_c):
        raise HTTPException(422,"Power and temperature arrays must have equal length")
    return {**thermal_resistance(payload.power_w,payload.temperature_c,payload.ambient_c),
            "engine":"Python","fallback":False}


class CoolingModel(EngineModel):
    time_s: list[float]
    temperature_c: list[float]
    ambient_c: float


@app.post("/api/thermal/cooling")
def thermal_cooling(payload:CoolingModel):
    if len(payload.time_s)!=len(payload.temperature_c):
        raise HTTPException(422,"Time and temperature arrays must have equal length")
    try:
        return {**cooling_fit(payload.time_s,payload.temperature_c,payload.ambient_c),
                "engine":"Python","fallback":False}
    except Exception as exc:
        raise HTTPException(422,str(exc))


class RegressionModel(EngineModel):
    x: list[float]
    y: list[float]
    kind: str = "linear"
    degree: int = 2


@app.post("/api/analysis/regression")
def analysis_regression(payload:RegressionModel):
    if len(payload.x)!=len(payload.y):
        raise HTTPException(422,"X and Y arrays must have equal length")
    if payload.kind=="exponential":
        result=exponential_fit(payload.x,payload.y)
    elif payload.kind=="polynomial":
        result=polynomial_fit(payload.x,payload.y,payload.degree)
    else:
        result=linear_fit(payload.x,payload.y)
    return {**result,"engine":"Python","fallback":False}


class UncertaintyModel(EngineModel):
    quantity: str
    value: float
    uncertainty: float


@app.post("/api/analysis/uncertainty")
def analysis_uncertainty(payload:UncertaintyModel):
    if payload.quantity=="wavelength" and payload.value>0:
        ev=1240/payload.value
        uncertainty_ev=abs(-1240/payload.value**2)*payload.uncertainty
        return {"quantity":"E=1240/lambda","value_ev":ev,
                "uncertainty_ev":uncertainty_ev,"engine":"Python","fallback":False}
    return {"quantity":payload.quantity,"value":payload.value,
            "uncertainty":payload.uncertainty,"engine":"Python","fallback":False}


@app.post("/api/report/pdf")
async def report_pdf(request:Request):
    body=await request.json()
    title=body.get("title","AU-QUASAR Experiment Report")
    sections=body.get("sections",{})
    pdf=build_experiment_pdf(title,sections,body.get("metadata",{
        "software_version":VERSION,"constants":"CODATA 2018","engine":"Python",
        "assumptions":"Nominal uncertainty model"}))
    return Response(pdf,media_type="application/pdf",
                    headers={"Content-Disposition":"attachment; filename=au_quasar_report.pdf"})


@app.get("/api/export/{format}")
def export(format:str):
    if format not in ("csv","json"):
        raise HTTPException(404,"Supported exports: csv or json")
    data={"software_version":VERSION,"raw_data":[],"results":[],"parameters":{}}
    if format=="json":
        return JSONResponse(data)
    output=io.StringIO()
    writer=csv.writer(output)
    writer.writerow(["software_version","raw_data","results","parameters"])
    writer.writerow([VERSION,"[]","[]","{}"])
    return Response(output.getvalue(),media_type="text/csv",
                    headers={"Content-Disposition":"attachment; filename=au_quasar_export.csv"})


@app.get("/api/validate/run")
def validate_run():
    checks=[]
    checks.append(("1240/470 nm",abs(wavelength_nm_to_ev(470)-2.63829787)<1e-6))
    checks.append(("Varshni Si at 300 K",abs(varshni(300,1.17,4.73e-4,636)-1.063)>0.01 is False))
    checks.append(("Fermi level midpoint",fermi_dirac(5.0,5.0,300)==0.5))
    checks.append(("°C to K",abs(celsius_to_kelvin(25)-298.15)<1e-12))
    synthetic=linear_fit([1,2,3,4,5],[2,4,6,8,10])
    checks.append(("Synthetic linear slope",abs(synthetic["slope"]-2)<1e-10))
    return {"checks":[{"name":n,"pass":bool(p)} for n,p in checks],
            "engine":"Python","limitations":"MATLAB parity tests require MATLAB installation"}


@app.get("/api/matlab-script/{module}")
def matlab_script(module:str):
    allowed={p.stem:p for p in (ROOT/"matlab").glob("*.m")} if (ROOT/"matlab").exists() else {}
    if module not in allowed:
        raise HTTPException(404,"MATLAB script not found")
    return Response(allowed[module].read_text(),media_type="text/plain",
                    headers={"Content-Disposition":f"attachment; filename={module}.m"})

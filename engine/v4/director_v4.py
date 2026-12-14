#!/usr/bin/env python3
'''UNDERCURRENT V4 — AI Senior-Editor Director & Anti-Collision World Compiler.
Uses RelayModels AI (with Gemini free overflow) to plan a story-specific 6-beat documentary
blueprint (script, 6 distinct Wikimedia photo queries, era map coordinates, animated 2D visual
choices, inline highlight phrases, and climax stamp), then compiles a guaranteed-clean,
zero-collision Remotion WorldGenerated.tsx + frame-exact timeline.json.'''
from __future__ import annotations
import json, os, re, urllib.request
from string import Template
from typing import Any

CALIBRATED_EIFFEL_BLUEPRINT = {
    "topic": "How the 1925 Eiffel Tower Scrap Metal Scam Fooled Paris",
    "era_year": 1925,
    "eyebrow": "PARIS · MAY",
    "year_from": 1889,
    "year_to": 1925,
    "subtitle": "THE IMPOSSIBLE SCRAP DEAL",
    "mechanic": "tower_and_envelopes",
    "schematic_label": "7,300 TONS OF IRON",
    "schematic_stat": "BUILT 1889 · CHAMP DE MARS",
    "envelope_header": "MINISTRY OF POSTS & TELEGRAPHS",
    "envelope_labels": [
        "POISSON METALS",
        "DUPONT SCRAP",
        "MOREAU IRON",
        "LAURENT FOUNDRY",
        "BERNARD STEEL",
        "GIRARD SALVAGE",
    ],
    "doc_header": "CONFIDENTIAL MINISTRY BRIEF",
    "doc_date": "MAY 1925 · HOTEL DE CRILLON",
    "doc_segments": [
        {"text": "The Eiffel Tower was built as a temporary exhibit. Maintenance costs have grown unsustainable, and the city must sell its "},
        {"text": "7,300 tons of wrought iron", "highlight": True},
        {"text": " quietly to a single trusted dealer under "},
        {"text": "strict government secrecy.", "highlight": True},
    ],
    "doc_stamp": "FORGED",
    "ledger_eyebrow": "SECRET BRIBE PAID IN CASH",
    "ledger_from": 10000,
    "ledger_to": 70000,
    "ledger_unit": "FRENCH FRANCS",
    "ledger_sublabel": "HANDED OVER BY DEALER ANDRE POISSON FOR THE INSIDE TRACK",
    "ledger_stamp": "PAID IN FULL",
    "map": {
        "lon0": -5.0,
        "lon1": 21.0,
        "lat_top": 54.0,
        "focus_countries": [
            {"name": "France", "role": "defender"},
            {"name": "Austria", "role": "aggressor"},
        ],
        "origin": {"name": "PARIS", "lon": 2.35, "lat": 48.86},
        "dest": {"name": "VIENNA", "lon": 16.37, "lat": 48.21},
        "vehicle": "train",
        "route_label": "ESCAPE TO VIENNA",
    },
    "board_left_label": "VICTOR LUSTIG · CON MAN",
    "board_right_label": "HOTEL DE CRILLON · PARIS",
    "final_stamp": "SOLD TWICE",
    "photo_queries": [
        {"slot": "p1", "query": "Eiffel Tower Paris 1920s vintage photograph", "caption": "EIFFEL TOWER · PARIS 1925"},
        {"slot": "p2", "query": "Victor Lustig mugshot portrait historical", "caption": "VICTOR LUSTIG · FORGER"},
        {"slot": "p3", "query": "Hotel de Crillon Place de la Concorde Paris vintage", "caption": "HOTEL DE CRILLON · PARIS"},
        {"slot": "p4", "query": "Paris 1920s street newspaper vintage photograph", "caption": "PARIS PRESS ARCHIVE · 1925"},
        {"slot": "p5", "query": "Vienna Austria 1920s Ringstrasse vintage photograph", "caption": "VIENNA · AUSTRIA 1925"},
        {"slot": "p6", "query": "French Franc banknote 1920s Banque de France", "caption": "BANQUE DE FRANCE · FRANCS"},
    ],
    "beats": [
        {
            "id": "b1",
            "narration": "Paris, May nineteen twenty-five. The Eiffel Tower is rusting, expensive, and rumor says the city wants it torn down.",
            "label_a": "CHAMPS DE MARS",
            "label_b": "TEMPORARY STRUCTURE",
        },
        {
            "id": "b2",
            "narration": "Enter Victor Lustig, a soft-spoken Czech con man with forged Ministry stationery and an audacious plan to sell the landmark for scrap.",
            "label_a": "VICTOR LUSTIG",
            "label_b": "45 KNOWN ALIASES",
        },
        {
            "id": "b3",
            "narration": "He invites six of Paris's biggest scrap metal dealers to a secret suite at the Hotel de Crillon, pitching seven thousand three hundred tons of iron.",
            "label_a": "6 INVITATIONS MAILED",
            "label_b": "7,300 TONS OF IRON",
        },
        {
            "id": "b4",
            "narration": "One ambitious dealer, Andre Poisson, buys the story completely. To guarantee the winning bid, he slips Lustig a seventy-thousand-franc bribe in cash.",
            "label_a": "70,000 FRANCS BRIBE",
            "label_b": "CASH IN SUITE",
        },
        {
            "id": "b5",
            "narration": "Within hours, Lustig boards an express train to Vienna with a suitcase full of francs. Poisson is too humiliated to even call the police.",
            "label_a": "PARIS TO VIENNA",
            "label_b": "NO POLICE REPORT",
        },
        {
            "id": "b6",
            "narration": "Weeks later, seeing zero headlines in the Paris press, Lustig does the unthinkable. He comes back to Paris and tries to sell the Eiffel Tower a second time.",
            "label_a": "RETURNED TO PARIS",
            "label_b": "SECOND ATTEMPT",
        },
    ],
}

WORLD_TSX_TEMPLATE = Template('''// Auto-compiled by UNDERCURRENT V4 Senior-Editor Director (Zero-Collision 6-Zone World)
import React from "react";
import { AbsoluteFill, Audio, interpolate, staticFile } from "remotion";
import manifest from "./v4_manifest.json";
import MAP_RAW from "./map_data.json";
import {
  Arrow,
  BurnFlash,
  CountryFocus,
  DateTitlePlate,
  EnvelopeFan,
  EvidenceDocCard,
  FilmLayer,
  Gate,
  K,
  LookProvider,
  MapBase,
  MapData,
  MapText,
  MoneyLedger,
  NATION,
  PenPath,
  Pin,
  PlaneIcon,
  PulseMarker,
  RouteLine,
  Stamp,
  StringLine,
  TankIcon,
  TowerSchematic,
  TrainIcon,
  TypeLabel,
  V4Fonts,
  WPrint,
  WorldCam,
  WorldDesk,
  clamp,
  pinAt,
  printBox,
  useSec,
  wobblyEllipse,
} from "./kit";

const MAP = MAP_RAW as unknown as MapData;
const SHAPES = MAP.shapes as Record<string, string>;

const P_ORIG: [number, number] = [$p_orig_x, $p_orig_y];
const P_MID: [number, number] = [$p_mid_x, $p_mid_y];
const P_DEST: [number, number] = [$p_dest_x, $p_dest_y];

const CAM: K[] = $cam_keys_json;

const P1_KEYS: K[] = [
  { t: $t2_0, x: 2700, y: 620, s: 1, r: -1.8 },
  { t: $p1_hold, x: 2700, y: 620, s: 1, r: -1.8 },
  { t: $p1_shrink, x: 2300, y: 560, s: 0.56, r: -6.2 },
];
const P2_KEYS: K[] = [
  { t: $p2_t0, x: 3420, y: 690, s: 1, r: 1.8 },
];
const P3_KEYS: K[] = [
  { t: $p3_t0, x: 6780, y: 680, s: 1, r: 2.0 },
];
const P4_KEYS: K[] = [
  { t: $p4_t0, x: 4540, y: 3140, s: 1, r: -4.2 },
];
const P5_KEYS: K[] = [
  { t: $p5_t0, x: 5960, y: 3140, s: 1, r: 3.8 },
];
const P6_KEYS: K[] = [
  { t: $p6_t0, x: 5250, y: 3040, s: 1, r: -0.8 },
];

const DOC_SEGMENTS = $doc_segments_json;
const ENVELOPE_LABELS = $envelope_labels_json;

export const WorldGenerated: React.FC = () => {
  const { s, durationS } = useSec();
  const fadeOut = interpolate(s, [Math.max(0.5, durationS - 0.6), durationS], [0, 1], clamp);

  const p1W = 760;
  const p1A = $p1_aspect;
  const p1Box = printBox(p1W, p1A);

  const p2W = 720;
  const p2A = $p2_aspect;

  const p3W = 580;
  const p3A = $p3_aspect;

  const p4W = 420;
  const p4A = $p4_aspect;
  const p4H = printBox(p4W, p4A).H;

  const p5W = 420;
  const p5A = $p5_aspect;
  const p5H = printBox(p5W, p5A).H;

  const p6W = 460;
  const p6A = $p6_aspect;

  const pinLeft = pinAt(p4W, p4A, P4_KEYS, s);
  const pinRight = pinAt(p5W, p5A, P5_KEYS, s);
  const pinCenter: [number, number] = [5250, 3330];

  return (
    <LookProvider look={manifest.look}>
      <V4Fonts />
      <AbsoluteFill style={{ background: "#12100e" }}>
        <Gate shakes={[$t6_stamp]}>
          <WorldCam keys={CAM}>
            <WorldDesk w={8200} h={4200} />

            {/* ZONE 1: Opening Date + Rolling Year Plate */}
            <DateTitlePlate
              x={960}
              y={540}
              eyebrow={$eyebrow}
              tEyebrow={$t_eyebrow}
              yearFrom={$year_from}
              yearTo={$year_to}
              tYear={$t_year}
              tYearEnd={$t_year_end}
              subtitle={$subtitle}
              tSubtitle={$t_subtitle}
            />

            {/* ZONE 2: Hero Archival Print #1 (red pen circle + shrink-aside) + Print #2 */}
            <WPrint
              src={$p1_src}
              aspect={p1A}
              w={p1W}
              keys={P1_KEYS}
              t0={$t2_0}
              from={[-140, 220, 8]}
              caption={$p1_caption}
            >
              <svg width={p1Box.W} height={p1Box.H} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
                <PenPath
                  d={wobblyEllipse(p1Box.W * 0.5, p1Box.H * 0.44, p1Box.W * 0.34, p1Box.H * 0.24, 3)}
                  t={$t2_circle}
                  dur={0.55}
                  width={5.5}
                />
              </svg>
              <TypeLabel text={$b2_label_a} t={$t2_l1} cps={24} size={24} style={{ left: -30, top: -48 }} />
              <TypeLabel text={$b2_label_b} t={$t2_l2} cps={24} size={22} accent style={{ left: -30, top: -4 }} />
            </WPrint>

            <WPrint
              src={$p2_src}
              aspect={p2A}
              w={p2W}
              keys={P2_KEYS}
              t0={$p2_t0}
              from={[260, -80, 10]}
              caption={$p2_caption}
            >
              <TypeLabel text={$b1_label_a} t={$t2_l3} cps={24} size={24} style={{ left: -24, top: -44 }} />
            </WPrint>

            {/* ZONE 3: Bespoke 2D Animated Motion Graphics (Envelopes + Blueprint Schematic + Print #3) */}
            <EnvelopeFan
              x={5180}
              y={680}
              t0={$t3_0}
              count={6}
              recipientLabels={ENVELOPE_LABELS}
              headerText={$envelope_header}
            />

            <TowerSchematic
              x={6040}
              y={680}
              t0={$t3_schem}
              tHighlight={$t3_schem_hl}
              label={$schematic_label}
              statText={$schematic_stat}
              scale={0.96}
            />

            <WPrint
              src={$p3_src}
              aspect={p3A}
              w={p3W}
              keys={P3_KEYS}
              t0={$p3_t0}
              from={[180, 160, 7]}
              caption={$p3_caption}
            />

            {/* ZONE 4: Archival Document (TRUE Inline Word Highlight) + Animated Money Ledger */}
            <EvidenceDocCard
              x={5020}
              y={1980}
              w={880}
              rot={-1.2}
              t0={$t4_0}
              header={$doc_header}
              dateLabel={$doc_date}
              segments={DOC_SEGMENTS}
              stampText={$doc_stamp}
              tStamp={$t4_doc_stamp}
            />

            <MoneyLedger
              x={6180}
              y={1980}
              t0={$t4_mid}
              tRollEnd={$t4_roll_end}
              eyebrow={$ledger_eyebrow}
              from={$ledger_from}
              to={$ledger_to}
              unit={$ledger_unit}
              sublabel={$ledger_sublabel}
              stampText={$ledger_stamp}
              tStamp={$t4_ledger_stamp}
            />

            {/* ZONE 5: Living Projected Historical Era Map + Glow + Route + Moving Vehicle */}
            <MapBase
              map={MAP}
              x={$m_x}
              y={$m_y}
              s={$m_s}
              svg={
                <>
$focus_jsx
                  <RouteLine
                    d={"M" + P_ORIG[0] + "," + P_ORIG[1] + " Q" + P_MID[0] + "," + P_MID[1] + " " + P_DEST[0] + "," + P_DEST[1]}
                    t={$t5_route}
                    dur={$t5_route_dur}
                    width={11}
                    id="mainroute"
                  />
                  <Arrow
                    a={P_ORIG}
                    c={P_MID}
                    b={P_DEST}
                    t={$t5_arrow}
                    dur={$t5_arrow_dur}
                    width={12}
                  />
                  $veh_jsx
                  <PulseMarker x={P_ORIG[0]} y={P_ORIG[1]} t={$t5_orig_pin} r={16} />
                  <PulseMarker x={P_DEST[0]} y={P_DEST[1]} t={$t5_dest_pin} r={16} />
                  <MapText x={P_ORIG[0]} y={P_ORIG[1] - 42} text={$orig_name} size={38} spacing={0.22} />
                  <MapText x={P_DEST[0]} y={P_DEST[1] - 42} text={$dest_name} size={38} spacing={0.22} />
                </>
              }
            >
              <TypeLabel text={$orig_name} t={$t5_orig_lbl} cps={22} size={34} style={{ left: P_ORIG[0] - 80, top: P_ORIG[1] + 28 }} />
              <TypeLabel text={$dest_name} t={$t5_dest_lbl} cps={22} size={34} accent style={{ left: P_DEST[0] - 80, top: P_DEST[1] + 28 }} />
            </MapBase>

            {/* ZONE 6: Pinned Evidence Board Climax (Cleanly Spaced, Red Strings, ONE Stamp) */}
            <WPrint
              src={$p6_src}
              aspect={p6A}
              w={p6W}
              keys={P6_KEYS}
              t0={$p6_t0}
              from={[0, -180, 4]}
              caption={$p6_caption}
            />
            <WPrint
              src={$p4_src}
              aspect={p4A}
              w={p4W}
              keys={P4_KEYS}
              t0={$p4_t0}
              from={[-320, 60, -10]}
              caption={$p4_caption}
            >
              <TypeLabel text={$board_left_label} t={$t6_left_lbl} cps={26} size={22} style={{ left: 6, top: p4H + 14 }} />
            </WPrint>
            <WPrint
              src={$p5_src}
              aspect={p5A}
              w={p5W}
              keys={P5_KEYS}
              t0={$p5_t0}
              from={[320, 60, 10]}
              caption={$p5_caption}
            >
              <TypeLabel text={$board_right_label} t={$t6_right_lbl} cps={26} size={22} style={{ left: 6, top: p5H + 14 }} />
            </WPrint>

            <svg width={7800} height={4000} style={{ position: "absolute", left: 0, top: 0, overflow: "visible", pointerEvents: "none" }}>
              <StringLine a={pinLeft} b={pinCenter} t={$t6_str1} dur={0.45} sag={55} />
              <StringLine a={pinRight} b={pinCenter} t={$t6_str2} dur={0.45} sag={55} />
            </svg>
            {s >= $t6_pin_center ? <Pin x={pinCenter[0]} y={pinCenter[1]} /> : null}

            <Stamp text={$final_stamp} t={$t6_stamp} x={5250} y={3530} size={62} rot={-7} />
          </WorldCam>
        </Gate>

        <BurnFlash t={$t6_stamp} dur={0.48} />
        <FilmLayer />
        <AbsoluteFill style={{ background: "#000", opacity: fadeOut, pointerEvents: "none" }} />
        <Audio src={staticFile(manifest.audioFile || "v4/mix.wav")} />
      </AbsoluteFill>
    </LookProvider>
  );
};
''')


def _extract_json(txt: str) -> dict[str, Any] | None:
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt.strip(), flags=re.IGNORECASE | re.MULTILINE)
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        return json.loads(cleaned[start : end + 1])
    except Exception:
        return None


def _call_relay_json(prompt: str, timeout: int = 90) -> dict[str, Any] | None:
    relay_key = os.environ.get("RELAY_API_KEY", "").strip()
    relay_base = os.environ.get("RELAY_BASE_URL", "https://api.relaymodels.com/v1").rstrip("/")
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()

    models = ["deepseek-v4-flash", "mimo-v2.6-pro", "deepseek-v4.1-flash", "qwen3.7-plus"]
    if relay_key:
        for m in models:
            try:
                body = json.dumps(
                    {
                        "model": m,
                        "temperature": 0.45,
                        "max_tokens": 4500,
                        "messages": [
                            {"role": "system", "content": "You are a senior documentary film director and archival researcher. Return ONLY valid JSON with no markdown fences."},
                            {"role": "user", "content": prompt},
                        ],
                    }
                ).encode("utf-8")
                req = urllib.request.Request(
                    f"{relay_base}/chat/completions",
                    data=body,
                    headers={"Authorization": f"Bearer {relay_key}", "Content-Type": "application/json"},
                )
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                txt = data["choices"][0]["message"]["content"]
                parsed = _extract_json(txt)
                if parsed:
                    print(f"[v4/director] Relay plan ok via {m}", flush=True)
                    return parsed
            except Exception as exc:
                print(f"[v4/director] Relay model {m} skipped: {str(exc)[:140]}", flush=True)

    if gemini_key:
        for gm in ["gemini-2.5-flash", "gemini-2.0-flash"]:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{gm}:generateContent?key={gemini_key}"
                body = json.dumps(
                    {
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {"temperature": 0.45, "responseMimeType": "application/json"},
                    }
                ).encode("utf-8")
                req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                txt = data["candidates"][0]["content"]["parts"][0]["text"]
                parsed = _extract_json(txt)
                if parsed:
                    print(f"[v4/director] Gemini overflow plan ok via {gm}", flush=True)
                    return parsed
            except Exception as exc:
                print(f"[v4/director] Gemini {gm} skipped: {str(exc)[:140]}", flush=True)
    return None


def plan_story_blueprint(topic: str, era_year: int = 1925, mode: str = "ai_generated") -> dict[str, Any]:
    if mode == "calibrated_showcase":
        print("[v4/director] using calibrated Senior-Editor showcase blueprint", flush=True)
        return json.loads(json.dumps(CALIBRATED_EIFFEL_BLUEPRINT))

    schema_example = json.dumps(CALIBRATED_EIFFEL_BLUEPRINT, indent=2)
    prompt = f'''Create a factual, gripping, high-retention 6-beat documentary blueprint for the topic:
TOPIC: "{topic}"
ERA YEAR: {era_year}

Follow the Kreelux / Fern / VintageDossier Cold-Open narrative arc:
- Beat 1 (b1): A specific place, year, and an open tension hook.
- Beat 2 (b2): The key person or institution and the audacious action/discovery.
- Beat 3 (b3): The mechanism, scale, or secret preparation (concrete numbers/dates).
- Beat 4 (b4): The price, stakes, or turning point (specific figure or official document quote).
- Beat 5 (b5): Geographic movement, chase, route, or expansion across a real historical map (exact origin & destination lon/lat!).
- Beat 6 (b6): The twist, consequence, or unforgettable final verdict.

Rules:
- Each beat narration must be 18 to 26 spoken words (crisp documentary voice, write years/numbers naturally for TTS).
- Provide 6 COMPLETELY DISTINCT Wikimedia Commons search queries (specific historical people, buildings, maps, banknotes, ships, artifacts — NO generic stock terms).
- Choose `map.vehicle` as `"train"`, `"plane"`, or `"tank"` based on the story.
- Provide accurate `lon0`, `lon1`, `lat_top` (bounding box ~18 to 35 degrees wide with story cities near the center!) and accurate `origin`/`dest` `lon`/`lat`.
- Return JSON with the EXACT keys shown in this example:

{schema_example}
'''
    planned = _call_relay_json(prompt)
    if (
        planned
        and isinstance(planned.get("beats"), list)
        and len(planned["beats"]) == 6
        and isinstance(planned.get("photo_queries"), list)
        and len(planned["photo_queries"]) >= 6
    ):
        merged = json.loads(json.dumps(CALIBRATED_EIFFEL_BLUEPRINT))
        merged.update(planned)
        if "map" in planned and isinstance(planned["map"], dict):
            m = json.loads(json.dumps(CALIBRATED_EIFFEL_BLUEPRINT["map"]))
            m.update(planned["map"])
            merged["map"] = m
        return merged

    print("[v4/director] WARN: AI blueprint unavailable/incomplete; using calibrated fallback adapted to topic", flush=True)
    fb = json.loads(json.dumps(CALIBRATED_EIFFEL_BLUEPRINT))
    if topic and "eiffel" not in topic.lower():
        fb["topic"] = topic
        fb["era_year"] = era_year
        fb["year_to"] = era_year
        fb["year_from"] = max(1700, era_year - 25)
    return fb


def _js(val: Any) -> str:
    return json.dumps(str(val))


def compile_world_and_timeline(
    blueprint: dict[str, Any],
    beat_timings: list[dict[str, Any]],
    prints: list[dict[str, Any]],
    map_payload: dict[str, Any],
    look: str,
    total_duration: float,
    out_world_tsx: str,
    out_timeline_json: str,
) -> dict[str, Any]:
    proj = map_payload["proj"]
    M_X, M_Y, M_S = 900, 1580, 0.58

    def m_plate(lon: float, lat: float) -> tuple[float, float]:
        px = round((lon - proj["lon0"]) * proj["c"] * proj["k"], 1)
        py = round((proj["latTop"] - lat) * proj["k"], 1)
        px = max(180.0, min(map_payload["w"] - 180.0, px))
        py = max(180.0, min(map_payload["h"] - 180.0, py))
        return (px, py)

    def m_world(pt: tuple[float, float]) -> tuple[float, float]:
        return (round(M_X + pt[0] * M_S, 1), round(M_Y + pt[1] * M_S, 1))

    b = beat_timings
    t1_0, t1_1 = b[0]["start"], b[0]["end"]
    t2_0, t2_1 = b[1]["start"], b[1]["end"]
    t3_0, t3_1 = b[2]["start"], b[2]["end"]
    t4_0, t4_1 = b[3]["start"], b[3]["end"]
    t5_0, t5_1 = b[4]["start"], b[4]["end"]
    t6_0, t6_1 = b[5]["start"], b[5]["end"]

    mp = blueprint.get("map") or CALIBRATED_EIFFEL_BLUEPRINT["map"]
    orig = mp.get("origin") or {"name": "PARIS", "lon": 2.35, "lat": 48.86}
    dest = mp.get("dest") or {"name": "VIENNA", "lon": 16.37, "lat": 48.21}
    p_orig = m_plate(float(orig["lon"]), float(orig["lat"]))
    p_dest = m_plate(float(dest["lon"]), float(dest["lat"]))
    p_mid = (round((p_orig[0] + p_dest[0]) / 2.0, 1), round(min(p_orig[1], p_dest[1]) - 180.0, 1))
    w_orig = m_world(p_orig)
    w_dest = m_world(p_dest)
    w_map_center = (round((w_orig[0] + w_dest[0]) / 2.0, 1), round((w_orig[1] + w_dest[1]) / 2.0, 1))

    shape_lookup = {k.lower(): k for k in (map_payload.get("shapes") or {}).keys()}

    def match_country(name: str) -> str:
        low = name.lower().strip()
        if low in shape_lookup:
            return shape_lookup[low]
        for klow, kval in shape_lookup.items():
            if low in klow or klow in low:
                return kval
        return ""

    focus_list = []
    for fc in mp.get("focus_countries") or []:
        matched = match_country(str(fc.get("name", "")))
        if matched:
            focus_list.append({"key": matched, "role": str(fc.get("role", "aggressor"))})

    p_recs = (prints + [prints[-1]] * 6)[:6]

    t1_mid = round(t1_0 + (t1_1 - t1_0) * 0.42, 3)
    t2_mid = round(t2_0 + (t2_1 - t2_0) * 0.55, 3)
    t3_mid = round(t3_0 + (t3_1 - t3_0) * 0.48, 3)
    t4_mid = round(t4_0 + (t4_1 - t4_0) * 0.50, 3)
    t5_mid = round(t5_0 + (t5_1 - t5_0) * 0.44, 3)
    t6_mid = round(t6_0 + (t6_1 - t6_0) * 0.52, 3)
    t6_stamp = round(t6_0 + (t6_1 - t6_0) * 0.72, 3)

    beats_meta = blueprint.get("beats") or CALIBRATED_EIFFEL_BLUEPRINT["beats"]
    eyebrow = str(blueprint.get("eyebrow") or "ARCHIVE FILE")
    subtitle = str(blueprint.get("subtitle") or "CASE DOSSIER")
    year_from = int(blueprint.get("year_from") or 1900)
    year_to = int(blueprint.get("year_to") or 1925)
    ledger_from = int(blueprint.get("ledger_from") or 10000)
    ledger_to = int(blueprint.get("ledger_to") or 70000)
    final_stamp = str(blueprint.get("final_stamp") or "CASE CLOSED")
    era_year = int(blueprint.get("era_year") or year_to)

    t_year = round(t1_0 + 0.75, 3)
    t_year_end = round(min(t1_1 - 0.5, t1_0 + 1.65), 3)
    t4_roll_end = round(min(t4_1 - 0.4, t4_mid + 1.45), 3)
    t4_ledger_stamp = round(min(t4_1 - 0.35, t4_mid + 1.55), 3)

    timeline = {
        "fps": 24,
        "duration": round(total_duration, 3),
        "look": look,
        "ev": {
            "A_eye": {"kind": "type", "t": round(t1_0 + 0.12, 3), "text": eyebrow, "cps": 18, "ding": True},
            "A_year": {"kind": "roll", "t": t_year, "t2": t_year_end, "from": year_from, "to": year_to},
            "A_sub": {"kind": "type", "t": round(t1_mid + 0.2, 3), "text": subtitle, "cps": 26},
            "B_l1": {"kind": "type", "t": round(t2_0 + 0.35, 3), "text": str(beats_meta[1].get("label_a", "KEY FIGURE")), "cps": 24},
            "B_l2": {"kind": "type", "t": round(t2_0 + 1.1, 3), "text": str(beats_meta[1].get("label_b", "PRIMARY RECORD")), "cps": 24, "ding": True},
            "B_l3": {"kind": "type", "t": round(t2_mid + 0.55, 3), "text": str(beats_meta[0].get("label_a", "ARCHIVE PLATE")), "cps": 24},
            "C_head": {"kind": "type", "t": round(t3_0 + 0.25, 3), "text": str(blueprint.get("envelope_header", "OFFICIAL RECORD")), "cps": 26},
            "C_stat": {"kind": "type", "t": round(t3_mid + 0.35, 3), "text": str(blueprint.get("schematic_label", "SCALE ANALYSIS")), "cps": 24},
            "D_roll": {"kind": "roll", "t": round(t4_mid + 0.25, 3), "t2": t4_roll_end, "from": ledger_from, "to": ledger_to},
            "E_orig": {"kind": "type", "t": round(t5_0 + 0.45, 3), "text": str(orig["name"]).upper(), "cps": 22},
            "E_dest": {"kind": "type", "t": round(t5_mid + 0.45, 3), "text": str(dest["name"]).upper(), "cps": 22},
            "F_left": {"kind": "type", "t": round(t6_0 + 0.45, 3), "text": str(blueprint.get("board_left_label", "SUBJECT A")), "cps": 26},
            "F_right": {"kind": "type", "t": round(t6_0 + 1.05, 3), "text": str(blueprint.get("board_right_label", "SUBJECT B")), "cps": 26},
        },
        "sfx": [
            {"t": 0.0, "name": "projector" if look == "vintage_dossier" else "underscore", "gain": -23 if look == "vintage_dossier" else -19, "loop": True},
            {"t": 0.0, "name": "flash", "gain": -21},
            {"t": t_year_end, "name": "stamp", "gain": -15},
            {"t": round(max(0.1, t2_0 - 0.35), 3), "name": "whip", "gain": -15},
            {"t": round(t2_0 + 0.05, 3), "name": "paper", "gain": -13},
            {"t": round(t2_0 + 0.20, 3), "name": "pin", "gain": -15},
            {"t": round(t2_0 + 1.55, 3), "name": "pen", "gain": -14},
            {"t": round(t2_mid + 0.10, 3), "name": "paper", "gain": -14},
            {"t": round(t2_mid + 0.25, 3), "name": "shutter", "gain": -16},
            {"t": round(t3_0 - 0.30, 3), "name": "whip", "gain": -15},
            {"t": round(t3_0 + 0.12, 3), "name": "paper", "gain": -15},
            {"t": round(t3_0 + 0.38, 3), "name": "paper", "gain": -16},
            {"t": round(t3_0 + 0.65, 3), "name": "paper", "gain": -16},
            {"t": t3_mid, "name": "whip", "gain": -17},
            {"t": round(t3_mid + 0.25, 3), "name": "pen", "gain": -15},
            {"t": round(t4_0 - 0.30, 3), "name": "whip", "gain": -15},
            {"t": round(t4_0 + 0.08, 3), "name": "paper", "gain": -14},
            {"t": round(t4_0 + 0.75, 3), "name": "pen", "gain": -14},
            {"t": round(t4_mid - 0.15, 3), "name": "whip", "gain": -17},
            {"t": round(t4_mid + 0.10, 3), "name": "paper", "gain": -14},
            {"t": t4_ledger_stamp, "name": "stamp", "gain": -13},
            {"t": round(t5_0 - 0.35, 3), "name": "whip", "gain": -14},
            {"t": round(t5_0 + 0.35, 3), "name": "beep", "gain": -22},
            {"t": round(t5_0 + 0.75, 3), "name": str(mp.get("vehicle") or "train"), "gain": -16},
            {"t": round(t5_mid + 0.10, 3), "name": "pen", "gain": -15},
            {"t": round(t5_mid + 0.55, 3), "name": "beep", "gain": -22},
            {"t": round(t6_0 - 0.35, 3), "name": "whip", "gain": -14},
            {"t": round(t6_0 + 0.10, 3), "name": "paper", "gain": -14},
            {"t": round(t6_0 + 0.25, 3), "name": "pin", "gain": -14},
            {"t": round(t6_0 + 0.70, 3), "name": "paper", "gain": -14},
            {"t": round(t6_0 + 0.85, 3), "name": "pin", "gain": -14},
            {"t": round(t6_mid - 0.15, 3), "name": "string", "gain": -14},
            {"t": round(t6_mid + 0.15, 3), "name": "string", "gain": -14},
            {"t": round(t6_stamp - 0.15, 3), "name": "flash", "gain": -18},
            {"t": t6_stamp, "name": "stamp", "gain": -9},
            {"t": t6_stamp, "name": "boom", "gain": -14},
        ],
    }

    doc_segs_out = []
    hl_idx = 0
    for seg in blueprint.get("doc_segments") or CALIBRATED_EIFFEL_BLUEPRINT["doc_segments"]:
        item: dict[str, Any] = {"text": str(seg.get("text", ""))}
        if seg.get("highlight"):
            item["highlightAt"] = round(t4_0 + 0.75 + hl_idx * 1.05, 3)
            hl_idx += 1
        doc_segs_out.append(item)

    cam_keys = [
        {"t": 0.0, "x": 960, "y": 540, "z": 1.0, "r": 0},
        {"t": round(max(0.5, t2_0 - 0.45), 3), "x": 960, "y": 532, "z": 1.07, "r": 0},
        {"t": round(t2_0 + 0.25, 3), "x": 2700, "y": 620, "z": 1.02, "r": -0.8},
        {"t": round(t2_mid - 0.15, 3), "x": 2700, "y": 612, "z": 1.08, "r": -0.4},
        {"t": round(t2_mid + 0.45, 3), "x": 3260, "y": 670, "z": 0.94, "r": 0.6},
        {"t": round(max(t2_mid + 0.7, t3_0 - 0.4), 3), "x": 3320, "y": 665, "z": 0.99, "r": 0.3},
        {"t": round(t3_0 + 0.3, 3), "x": 5180, "y": 680, "z": 1.02, "r": -0.5},
        {"t": round(t3_mid - 0.2, 3), "x": 5210, "y": 675, "z": 1.07, "r": 0},
        {"t": round(t3_mid + 0.45, 3), "x": 6350, "y": 680, "z": 0.98, "r": 0.6},
        {"t": round(max(t3_mid + 0.7, t4_0 - 0.4), 3), "x": 6390, "y": 675, "z": 1.04, "r": 0.2},
        {"t": round(t4_0 + 0.35, 3), "x": 5020, "y": 1980, "z": 1.08, "r": -0.6},
        {"t": round(t4_mid - 0.2, 3), "x": 5040, "y": 1975, "z": 1.13, "r": -0.2},
        {"t": round(t4_mid + 0.4, 3), "x": 6180, "y": 1980, "z": 1.06, "r": 0.5},
        {"t": round(max(t4_mid + 0.7, t5_0 - 0.45), 3), "x": 6200, "y": 1975, "z": 1.12, "r": 0.2},
        {"t": round(t5_0 - 0.05, 3), "x": round(w_map_center[0], 1), "y": round(w_map_center[1] - 120, 1), "z": 0.64, "r": -1.2},
        {"t": round(t5_0 + 0.55, 3), "x": round(w_orig[0] + 120, 1), "y": round(w_orig[1], 1), "z": 1.24, "r": -0.4},
        {"t": round(t5_mid + 0.55, 3), "x": round(w_map_center[0] + 60, 1), "y": round(w_map_center[1], 1), "z": 1.04, "r": 0.3},
        {"t": round(max(t5_mid + 0.8, t6_0 - 0.45), 3), "x": round(w_dest[0] - 80, 1), "y": round(w_dest[1], 1), "z": 1.22, "r": 0.5},
        {"t": round(t6_0 + 0.4, 3), "x": 5250, "y": 3220, "z": 0.94, "r": -0.4},
        {"t": round(t6_stamp - 0.2, 3), "x": 5250, "y": 3240, "z": 0.98, "r": 0},
        {"t": round(total_duration, 3), "x": 5250, "y": 3260, "z": 1.02, "r": 0},
    ]

    veh = str(mp.get("vehicle") or "train").lower()
    if veh == "plane":
        veh_jsx = f'<PlaneIcon a={{P_ORIG}} b={{P_DEST}} t={{{round(t5_0 + 0.75, 3)}}} t2={{{round(t5_1 - 0.2, 3)}}} size={{130}} />'
    elif veh == "tank":
        veh_jsx = f'<TankIcon a={{P_ORIG}} c={{P_MID}} b={{P_DEST}} t={{{round(t5_0 + 0.75, 3)}}} t2={{{round(t5_1 - 0.2, 3)}}} size={{105}} />'
    else:
        veh_jsx = f'<TrainIcon a={{P_ORIG}} c={{P_MID}} b={{P_DEST}} t={{{round(t5_0 + 0.75, 3)}}} t2={{{round(t5_1 - 0.2, 3)}}} size={{120}} />'

    focus_lines = []
    for idx, fc in enumerate(focus_list):
        role = fc["role"] if fc["role"] in ("aggressor", "defender", "ally", "neutral") else "aggressor"
        ft = round(t5_0 + 0.35 + idx * 0.9, 3)
        focus_lines.append(
            f'                  <CountryFocus d={{SHAPES[{_js(fc["key"])}]}} t={{{ft}}} rgb={{NATION.{role}}} id="cf{idx}" />'
        )
    focus_jsx = "\n".join(focus_lines)

    world_tsx = WORLD_TSX_TEMPLATE.substitute(
        p_orig_x=p_orig[0],
        p_orig_y=p_orig[1],
        p_mid_x=p_mid[0],
        p_mid_y=p_mid[1],
        p_dest_x=p_dest[0],
        p_dest_y=p_dest[1],
        cam_keys_json=json.dumps(cam_keys, indent=2),
        t2_0=t2_0,
        p1_hold=round(t2_mid - 0.1, 3),
        p1_shrink=round(t2_mid + 0.55, 3),
        p2_t0=round(t2_mid + 0.1, 3),
        p3_t0=round(t3_mid + 0.2, 3),
        p4_t0=round(t6_0 + 0.1, 3),
        p5_t0=round(t6_0 + 0.7, 3),
        p6_t0=round(t6_0 + 0.35, 3),
        doc_segments_json=json.dumps(doc_segs_out, indent=2),
        envelope_labels_json=json.dumps(blueprint.get("envelope_labels") or CALIBRATED_EIFFEL_BLUEPRINT["envelope_labels"]),
        p1_aspect=p_recs[0]["aspect"],
        p2_aspect=p_recs[1]["aspect"],
        p3_aspect=p_recs[2]["aspect"],
        p4_aspect=p_recs[3]["aspect"],
        p5_aspect=p_recs[4]["aspect"],
        p6_aspect=p_recs[5]["aspect"],
        t6_stamp=t6_stamp,
        eyebrow=_js(eyebrow),
        t_eyebrow=round(t1_0 + 0.12, 3),
        year_from=year_from,
        year_to=year_to,
        t_year=t_year,
        t_year_end=t_year_end,
        subtitle=_js(subtitle),
        t_subtitle=round(t1_mid + 0.2, 3),
        p1_src=_js(p_recs[0]["src"]),
        p1_caption=_js(p_recs[0]["caption"]),
        t2_circle=round(t2_0 + 1.55, 3),
        b2_label_a=_js(beats_meta[1].get("label_a", "SUBJECT")),
        t2_l1=round(t2_0 + 0.35, 3),
        b2_label_b=_js(beats_meta[1].get("label_b", "RECORD")),
        t2_l2=round(t2_0 + 1.1, 3),
        p2_src=_js(p_recs[1]["src"]),
        p2_caption=_js(p_recs[1]["caption"]),
        b1_label_a=_js(beats_meta[0].get("label_a", "EXHIBIT B")),
        t2_l3=round(t2_mid + 0.55, 3),
        t3_0=t3_0,
        envelope_header=_js(blueprint.get("envelope_header", "OFFICIAL RECORD")),
        t3_schem=round(t3_mid - 0.1, 3),
        t3_schem_hl=round(t3_mid + 0.65, 3),
        schematic_label=_js(blueprint.get("schematic_label", "SCALE METRIC")),
        schematic_stat=_js(blueprint.get("schematic_stat", "ARCHIVE BLUEPRINT")),
        p3_src=_js(p_recs[2]["src"]),
        p3_caption=_js(p_recs[2]["caption"]),
        t4_0=t4_0,
        doc_header=_js(blueprint.get("doc_header", "ARCHIVAL RECORD")),
        doc_date=_js(blueprint.get("doc_date", str(era_year))),
        doc_stamp=_js(blueprint.get("doc_stamp", "VERIFIED")),
        t4_doc_stamp=round(t4_mid - 0.45, 3),
        t4_mid=t4_mid,
        t4_roll_end=t4_roll_end,
        ledger_eyebrow=_js(blueprint.get("ledger_eyebrow", "FINANCIAL RECORD")),
        ledger_from=ledger_from,
        ledger_to=ledger_to,
        ledger_unit=_js(blueprint.get("ledger_unit", "FRANCS")),
        ledger_sublabel=_js(blueprint.get("ledger_sublabel", "DOCUMENTED TRANSACTION")),
        ledger_stamp=_js(blueprint.get("ledger_stamp", "PAID")),
        t4_ledger_stamp=t4_ledger_stamp,
        m_x=M_X,
        m_y=M_Y,
        m_s=M_S,
        focus_jsx=focus_jsx,
        t5_route=round(t5_0 + 0.6, 3),
        t5_route_dur=round(max(0.9, (t5_1 - t5_0) * 0.55), 3),
        t5_arrow=round(t5_0 + 0.9, 3),
        t5_arrow_dur=round(max(0.8, (t5_1 - t5_0) * 0.45), 3),
        veh_jsx=veh_jsx,
        t5_orig_pin=round(t5_0 + 0.35, 3),
        t5_dest_pin=round(t5_mid + 0.35, 3),
        orig_name=_js(str(orig["name"]).upper()),
        dest_name=_js(str(dest["name"]).upper()),
        t5_orig_lbl=round(t5_0 + 0.45, 3),
        t5_dest_lbl=round(t5_mid + 0.45, 3),
        p6_src=_js(p_recs[5]["src"]),
        p6_caption=_js(p_recs[5]["caption"]),
        p4_src=_js(p_recs[3]["src"]),
        p4_caption=_js(p_recs[3]["caption"]),
        board_left_label=_js(blueprint.get("board_left_label", "EXHIBIT A")),
        t6_left_lbl=round(t6_0 + 0.45, 3),
        p5_src=_js(p_recs[4]["src"]),
        p5_caption=_js(p_recs[4]["caption"]),
        board_right_label=_js(blueprint.get("board_right_label", "EXHIBIT B")),
        t6_right_lbl=round(t6_0 + 1.05, 3),
        t6_str1=round(t6_mid - 0.15, 3),
        t6_str2=round(t6_mid + 0.15, 3),
        t6_pin_center=round(t6_mid - 0.25, 3),
        final_stamp=_js(final_stamp),
    )

    os.makedirs(os.path.dirname(out_world_tsx) or ".", exist_ok=True)
    with open(out_world_tsx, "w", encoding="utf-8") as f:
        f.write(world_tsx)

    os.makedirs(os.path.dirname(out_timeline_json) or ".", exist_ok=True)
    with open(out_timeline_json, "w", encoding="utf-8") as f:
        json.dump(timeline, f, indent=2)

    print(f"[v4/director] compiled Zero-Collision 6-Zone World -> {out_world_tsx}", flush=True)
    return timeline

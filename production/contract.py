"""Project contract shared by validation, editor completion and the renderer."""

from pathlib import Path
import json, math
from jsonschema import Draft202012Validator
from studio.glyphs import missing
from .envelopes import tracks as audio_tracks

ROOT = Path(__file__).resolve().parent


def obj(fields, required=""):
    return dict(
        type="object",
        properties=fields,
        required=required.split(),
        additionalProperties=False,
    )


def arr(items, n=0, limit=None):
    return dict(
        type="array", items=items, minItems=n, **({"maxItems": limit} if limit else {})
    )


def enum(values):
    return dict(enum=values.split())


def num(low, high):
    return dict(type="number", minimum=low, maximum=high)


S = dict(type="string", pattern=r"\S")
B = dict(type="boolean")
C = dict(type="string", pattern="^#[0-9a-fA-F]{6}([0-9a-fA-F]{2})?$")
T = num(0, 3600)
N = num(-100000, 100000)
ID = dict(type="string", pattern="^[A-Za-z][A-Za-z0-9_-]*$")
TIME = dict(anyOf=[T, ID])
asset = dict(type="string", pattern=r"^[^/\\]+$")
pair = arr(N, 2, 2)


def prop(value):
    key = dict(
        type="array",
        prefixItems=[
            TIME,
            value,
            enum("linear smooth in out spring bounce anticipate hold"),
        ],
        minItems=2,
        maxItems=3,
    )
    return dict(anyOf=[value, arr(key, 1)])


def tracks(names, schema=N):
    return {k: prop(schema) for k in names.split()}


trans = {
    **tracks("x y rotate depth tilt"),
    **tracks("scale sx sy", num(0, 100)),
    **tracks("opacity reveal progress", num(0, 1)),
    **tracks("blur glow shadow radius stroke", num(0, 2000)),
}
camera = obj(
    {**tracks("x y shake focus"), **tracks("zoom", num(0.01, 100)), "follow": ID}
)
layer = obj(
    dict(
        id=ID,
        kind=enum("text rect ellipse path image video cursor field"),
        form=enum("threads rings shell dust"),
        count=dict(type="integer", minimum=1, maximum=1600),
        seed=dict(type="integer", minimum=0, maximum=2147483647),
        **tracks("amount spread", num(0, 1)),
        **tracks("phase twist", num(-1000, 1000)),
        **tracks("bloom", num(0, 2)),
        parent=ID,
        start=TIME,
        end=TIME,
        **trans,
        **tracks("w h size", num(0.01, 20000)),
        **tracks("weight", num(1, 1000)),
        **tracks("tracking"),
        fill=prop(C),
        gradient=C,
        radial=B,
        outline=C,
        blend=enum("source-over screen multiply lighter overlay"),
        text=prop(S),
        font=S,
        align=enum("left center right"),
        direction=enum("ltr rtl"),
        unit=enum("word character"),
        stagger=T,
        points=arr(pair, 2),
        morph=arr(pair, 2),
        closed=B,
        src=asset,
        offset=T,
        clip=arr(N, 4, 4),
        intentionalCrop=B,
        locked=B,
        role=enum("hero label decoration control result"),
        state=ID,
        bind=dict(
            type="object",
            propertyNames=enum(
                "x y w h scale sx sy opacity progress rotate text amount spread twist phase bloom blur glow tracking stroke"
            ),
            additionalProperties=obj(
                dict(signal=ID, factor=N, bias=N, suffix=S), "signal"
            ),
        ),
    ),
    "id kind",
)
concept = obj(
    dict(
        idea=S, evidence=S, scores=arr(dict(type="integer", minimum=1, maximum=5), 4, 4)
    ),
    "idea evidence scores",
)
beat = obj(
    dict(at=T, subject=ID, action=S, purpose=S, handoff=S),
    "at subject action purpose handoff",
)
docs = {
    "brief": obj(
        dict(
            goal=S,
            seconds=num(0.1, 3600),
            width=dict(type="integer", minimum=64, maximum=4096, multipleOf=2),
            height=dict(type="integer", minimum=64, maximum=4096, multipleOf=2),
            fps=dict(enum=[24, 25, 30, 50, 60]),
            sound=B,
            locked=B,
            claims=arr(S),
            assets=arr(asset),
            constraints=arr(S),
        ),
        "goal seconds width height fps sound",
    ),
    "direction": obj(
        dict(
            signature=S,
            concepts=arr(concept, 3, 3),
            choice=dict(enum=[0, 1, 2]),
            rationale=S,
            look=S,
            motion=S,
            proof=S,
        ),
        "signature concepts choice rationale look motion proof",
    ),
    "storyboard": obj(dict(beats=arr(beat, 1), hero=T), "beats hero"),
    "timeline": obj(
        dict(
            background=prop(C),
            camera=camera,
            signals=dict(type="object", propertyNames=ID, additionalProperties=prop(N)),
            events=dict(type="object", propertyNames=ID, additionalProperties=T),
            layers=arr(layer, 1),
            grain=num(0, 1),
            shutter=num(0, 1),
            audio=arr(
                obj(dict(src=asset, at=TIME, gain=num(-80, 12), react=ID), "src at")
            ),
        ),
        "background layers",
    ),
}
blank = {
    "brief": dict(
        goal="",
        seconds=10,
        width=1920,
        height=1080,
        fps=60,
        sound=False,
        assets=[],
        claims=[],
        constraints=[],
    ),
    "direction": dict(
        signature="",
        concepts=[dict(idea="", evidence="", scores=[1] * 4) for _ in range(3)],
        choice=0,
        rationale="",
        look="",
        motion="",
        proof="",
    ),
    "storyboard": dict(beats=[], hero=0),
    "timeline": dict(background="#000000", layers=[], events={}),
}


def save(path, data):
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    )


def need(ok, message):
    if not ok:
        raise ValueError(message)


def read(p):
    data = {}
    for name, schema in docs.items():
        try:
            d = json.loads((p / (name + ".json")).read_text())
        except json.JSONDecodeError as e:
            raise ValueError(f"{name}.json: {e}") from e
        for err in Draft202012Validator(schema).iter_errors(d):
            raise ValueError(f"{name}{err.json_path[1:]}: {err.message[:240]}")
        json.dumps(d, allow_nan=False)
        data[name] = d
    return data


def asset_path(p, name):
    f = p / "assets" / name
    need(
        f.is_file() and f.resolve().parent == p.resolve() / "assets",
        f"Supply local assets/{name}",
    )
    return f


def resolve(p, d):
    b, dr, s, t = (d[n] for n in docs)
    end = b["seconds"]
    need(
        math.isclose(end * b["fps"], round(end * b["fps"]), rel_tol=0, abs_tol=1e-6),
        "Use a whole number of frames",
    )
    need(
        len({c["idea"].strip().casefold() for c in dr["concepts"]}) == 3,
        "Develop three distinct ideas",
    )
    scores = [sum(c["scores"]) for c in dr["concepts"]]
    need(scores[dr["choice"]] == max(scores), "Select the highest scoring direction")
    assets = b.get("assets", [])
    for name in assets:
        asset_path(p, name)
    events = t.get("events", {})

    def time(v):
        if isinstance(v, str):
            need(v in events, f"Define event {v}")
            v = events[v]
        need(v <= end, f"Time {v} outside {end}s")
        return v

    for v in events.values():
        time(v)

    def keys(l):
        for k, r in l.items():
            if k in ("points", "morph", "clip") or not isinstance(r, list):
                continue
            last = -1
            for key in r:
                key[0] = time(key[0])
                need(
                    key[0] > last,
                    f"{l.get('id','camera')}.{k}: order keys by increasing time",
                )
                last = key[0]

    for name, track in t.get("signals", {}).items():
        keys(dict(signal=track))
    keys(t.get("camera", {}))
    if isinstance(t["background"], list):
        keys(dict(background=t["background"]))
    ids = {}
    fonts = {f.stem: f for f in (ROOT / "fonts").glob("*.ttf")}
    fonts.update(
        {a: asset_path(p, a) for a in assets if a.lower().endswith((".ttf", ".otf"))}
    )
    warnings = []
    need(b["sound"] == bool(t.get("audio")), "Match brief.sound to supplied audio cues")
    for cue in t.get("audio", []):
        need(cue["src"] in assets and time(cue["at"]) < end, "Check cue asset and time")
        cue["at"] = time(cue["at"])
        if "react" in cue:
            signals = t.setdefault("signals", {})
            derived = audio_tracks(asset_path(p, cue["src"]), cue, end, b["fps"])
            for name, points in derived.items():
                need(
                    name not in signals,
                    f"Signal {name} already exists. Choose a unique react prefix.",
                )
                signals[name] = points
                if max(v[1] for v in points) < 0.01:
                    warnings.append(
                        f"{name} has negligible energy. Check the cue before binding."
                    )
    copy = []
    for l in t["layers"]:
        name, k = l["id"], l["kind"]
        need(name not in ids, f"Duplicate layer {name}")
        if "parent" in l:
            need(l["parent"] in ids, f"{name}: put parent before child")
            parent = ids[l["parent"]]
            l.setdefault("start", parent["start"])
            l.setdefault("end", parent["end"])
            need(
                parent["start"] <= time(l["start"]) < time(l["end"]) <= parent["end"],
                f"{name}: keep child lifetime inside parent",
            )
        ids[name] = l
        l["start"], l["end"] = time(l.get("start", 0)), time(l.get("end", end))
        need(l["start"] < l["end"], f"{name}: invalid life span")
        keys(l)
        if "state" in l:
            time(l["state"])
        for attr, spec in l.get("bind", {}).items():
            need(
                spec["signal"] in t.get("signals", {}),
                f"{name}: define signal {spec['signal']}",
            )
            if attr == "text":
                need(
                    k == "text" and isinstance(l.get("text"), str),
                    f"{name}: bind text on a static text layer",
                )
        field_keys = {"form", "count", "seed", "amount", "spread", "phase", "twist"}
        if k != "field":
            need(
                not field_keys.intersection(set(l) | set(l.get("bind", {}))),
                f"{name}: field controls require kind field",
            )
        elif l.get("form") != "dust":
            need(l.get("count", 1) <= 240, f"{name}: use at most 240 strands")
        for attr in dict(
            field=["form", "w", "h"],
            text=["text"],
            path=["points"],
            image=["src", "w", "h"],
            video=["src", "w", "h"],
            ellipse=["w", "h"],
            rect=["w", "h"],
        ).get(k, []):
            need(attr in l, f"{name}: add {attr}")
        if "src" in l:
            need(
                k in ("video", "image") and l["src"] in assets,
                f"{name}: use declared src on image or video",
            )
        if "text" in l:
            need(k == "text", f"{name}: text requires kind text")
        if "morph" in l:
            need(
                len(l["morph"]) == len(l.get("points", [])),
                f"{name}: match point counts",
            )
        if k == "text":
            strings = (
                [l["text"]] if isinstance(l["text"], str) else [x[1] for x in l["text"]]
            )
            copy.extend(strings)
            f = l.get("font", "Inter")
            need(f in fonts, f"{name}: choose from {list(fonts)}")
            text = "".join(strings)
            if "text" in l.get("bind", {}):
                text += "0123456789-" + l["bind"]["text"].get("suffix", "")
            need(
                "\n" not in text and "\r" not in text,
                f"{name}: use a separate layer per line",
            )
            bad = missing(fonts[f], text)
            if bad:
                alt = next(
                    (key for key, path in fonts.items() if not missing(path, text)),
                    None,
                )
                msg = f"{name}: {f} missing {bad[0]} U+{ord(bad[0]):04X}"
                need(
                    alt and not (b.get("locked") or l.get("locked")),
                    msg
                    + f". Set font to {alt or 'a supplied TTF/OTF covering this script'}",
                )
                l["font"] = alt
                warnings.append(msg + f". Using {alt}")
    if "follow" in t.get("camera", {}):
        target = ids.get(t["camera"]["follow"])
        need(target and "parent" not in target, "Choose a root camera target")
    beats = s["beats"]
    last = -1
    for beat in beats:
        at = time(beat["at"])
        target = ids.get(beat["subject"])
        need(
            target and target["start"] <= at < target["end"] and last < at,
            "Order beats and reference a live subject at each time",
        )
        last = at
    need(
        beats[0]["at"] == 0 and s["hero"] < end,
        "Start at zero and place hero inside duration",
    )
    for claim in b.get("claims", []):
        need(claim in " ".join(copy), f"Missing exact copy {claim!r}")
    return fonts, warnings

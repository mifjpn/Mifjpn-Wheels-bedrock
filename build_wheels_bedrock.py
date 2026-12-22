#!/usr/bin/env python3
import os, shutil, json, uuid, wave, zipfile
import numpy as np
from PIL import Image, ImageDraw

SR = 24000
u5 = lambda s: str(uuid.uuid5(uuid.NAMESPACE_DNS, s))

def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)

def save_wav(path, sig):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pk = float(np.max(np.abs(sig)))
    if pk > 1e-6:
        sig = sig / pk * 0.85
    pcm = np.clip(sig * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())

def pack_zip(bdir, out):
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for r, _, fs in os.walk(bdir):
            for fn in sorted(fs):
                fp = os.path.join(r, fn)
                zf.write(fp, os.path.relpath(fp, bdir).replace(os.sep, "/"))
    shutil.rmtree(os.path.dirname(bdir), ignore_errors=True)

def build():
    root = os.path.dirname(os.path.abspath(__file__))
    bdir = os.path.join(root, "_tmp", "whl")
    td = os.path.join(bdir, "textures", "entity", "mifjpn_wheel")
    os.makedirs(td, exist_ok=True)
    col = Image.new("RGBA", (128, 128), (122, 84, 48, 255))
    mer = Image.new("RGBA", (128, 128), (0, 0, 172, 255))
    ImageDraw.Draw(col).rectangle([0, 0, 127, 31], fill=(82, 86, 94, 255))
    ImageDraw.Draw(mer).rectangle([0, 0, 127, 31], fill=(235, 0, 68, 255))
    ImageDraw.Draw(col).rectangle([0, 96, 127, 127], fill=(198, 156, 76, 255))
    ImageDraw.Draw(mer).rectangle([0, 96, 127, 127], fill=(242, 0, 56, 255))
    col.save(os.path.join(td, "cartwheel.png"))
    mer.save(os.path.join(td, "cartwheel_mer.png"))
    write_json(os.path.join(td, "cartwheel.texture_set.json"), {"format_version": "1.21.30", "minecraft:texture_set": {"color": "cartwheel", "metalness_emissive_roughness": "cartwheel_mer"}})
    cubes = [
        {"origin":[-2,-2,-2],"size":[4,4,3],"uv":[0,96]},
        {"origin":[-8,-1,-1],"size":[16,2,2],"uv":[0,48]},
        {"origin":[-1,-8,-1],"size":[2,16,2],"uv":[0,48]},
        {"origin":[-6,6,-1.5],"size":[12,2,3],"uv":[0,0]},
        {"origin":[-6,-8,-1.5],"size":[12,2,3],"uv":[0,0]},
        {"origin":[6,-6,-1.5],"size":[2,12,3],"uv":[0,0]},
        {"origin":[-8,-6,-1.5],"size":[2,12,3],"uv":[0,0]}
    ]
    write_json(os.path.join(bdir, "models", "entity", "mifjpn_cartwheel.geo.json"), {
        "format_version": "1.16.0",
        "minecraft:geometry": [{
            "description": {"identifier": "geometry.mifjpn.cartwheel_shield", "texture_width": 128, "texture_height": 128, "visible_bounds_width": 3, "visible_bounds_height": 3, "visible_bounds_offset": [0, 0.5, 0]},
            "bones": [{"name": "root_item", "pivot": [0,0,0]}, {"name": "wheel_spin", "parent": "root_item", "pivot": [0,0,0], "cubes": cubes}]
        }]
    })
    write_json(os.path.join(bdir, "animations", "mifjpn_cartwheel.animation.json"), {
        "format_version": "1.10.0",
        "animations": {"animation.mifjpn.cartwheel.wield": {"loop": True, "bones": {"root_item": {"position": [0, 4, -2], "rotation": [0, 90, 0]}, "wheel_spin": {"rotation": [0, 0, "query.modified_distance_moved * 40.0"]}}}}
    })
    write_json(os.path.join(bdir, "attachables", "shield.entity.json"), {
        "format_version": "1.10.0",
        "minecraft:attachable": {"description": {
            "identifier": "minecraft:shield",
            "materials": {"default": "entity_alphatest", "enchanted": "entity_alphatest_glint"},
            "textures": {"default": "textures/entity/mifjpn_wheel/cartwheel", "enchanted": "textures/misc/enchanted_item_glint"},
            "geometry": {"default": "geometry.mifjpn.cartwheel_shield"},
            "animations": {"wield": "animation.mifjpn.cartwheel.wield"},
            "scripts": {"animate": ["wield"]},
            "render_controllers": ["controller.render.item_default"]
        }}
    })
    write_json(os.path.join(bdir, "manifest.json"), {
        "format_version": 2,
        "header": {"name": "Mifjpn 3D Spoked Wheels", "description": "3D Spoked Wheel Shield & 128x PBR (MIT)", "uuid": u5("mifjpn.whl.h"), "version": [1,0,0], "min_engine_version": [1,26,0]},
        "modules": [{"type": "resources", "description": "3D Wheels", "uuid": u5("mifjpn.whl.r"), "version": [1,0,0]}],
        "capabilities": ["pbr"]
    })
    ic = Image.new("RGBA", (128, 128), (30, 24, 18, 255))
    d = ImageDraw.Draw(ic)
    d.rectangle([4, 4, 123, 123], outline=(210, 165, 92, 235), width=3)
    d.ellipse([20, 20, 108, 108], outline=(190, 198, 210, 255), width=7)
    d.ellipse([54, 54, 74, 74], fill=(220, 178, 86, 255))
    ic.save(os.path.join(bdir, "pack_icon.png"))
    pack_zip(bdir, os.path.join(root, "Mifjpn-Wheels-Bedrock.mcpack"))

if __name__ == "__main__":
    build()

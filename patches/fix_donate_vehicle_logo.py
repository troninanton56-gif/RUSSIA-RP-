from pathlib import Path

APP = Path("client-source/сурсы/app/src/main")
java = APP / "java/com/multirium/mobile/gui/network/DonateGui.java"
text = java.read_text(encoding="utf-8")

# Infer vehicle previews from GTA model IDs even when the server omitted
# vehicleModel/previewKind in its catalog response.
old = 'if(CAR[id]>=400&&CAR[id]<=611){MODEL[id]=CAR[id];KIND[id]=1;}'
new = 'if(CAR[id]>=400&&CAR[id]<=611){MODEL[id]=CAR[id];KIND[id]=1;}else if(CAT[id]==2&&MODEL[id]>=400&&MODEL[id]<=611){KIND[id]=1;}'
if old not in text:
    raise SystemExit("DonateGui catalog vehicle mapping anchor missing")
text = text.replace(old, new, 1)

old = 'ImageView im=KIND[id]==1?ModelPreview.product(a,MODEL[id],1,0,false,true):ModelPreview.image(a,MODEL[id],KIND[id],res);if(custom!=null&&KIND[id]!=1)im.setImageBitmap(custom);im.setPadding(dp(KIND[id]==1?4:12),dp(2),dp(KIND[id]==1?4:12),dp(2));'
new = 'boolean vehiclePreview=CAR[id]>0||KIND[id]==1||(CAT[id]==2&&MODEL[id]>=400&&MODEL[id]<=611);ImageView im=vehiclePreview?ModelPreview.product(a,MODEL[id],1,0,false,true):ModelPreview.image(a,MODEL[id],KIND[id],res);if(custom!=null&&!vehiclePreview)im.setImageBitmap(custom);im.setPadding(dp(vehiclePreview?4:12),dp(2),dp(vehiclePreview?4:12),dp(2));'
if old in text:
    text = text.replace(old, new, 1)
elif 'boolean vehiclePreview=KIND[id]==1||CAR[id]>0;' in text:
    text = text.replace(
        'boolean vehiclePreview=KIND[id]==1||CAR[id]>0;',
        'boolean vehiclePreview=KIND[id]==1||CAR[id]>0||(CAT[id]==2&&MODEL[id]>=400&&MODEL[id]<=611);',
        1,
    )
else:
    raise SystemExit("DonateGui product preview anchor missing")

old = 'if(MODEL[id]>0){ImageView im=KIND[id]==1?ModelPreview.product(a,MODEL[id],1,0,true,true):ModelPreview.rotatable(a,MODEL[id],KIND[id],iconRes(id));android.graphics.Bitmap custom=localIcon(id);if(custom!=null&&KIND[id]!=1)im.setImageBitmap(custom);add(c,im,-1,dp(94),0);}'
new = 'if(MODEL[id]>0){boolean vehiclePreview=CAR[id]>0||KIND[id]==1||(CAT[id]==2&&MODEL[id]>=400&&MODEL[id]<=611);ImageView im=vehiclePreview?ModelPreview.product(a,MODEL[id],1,0,true,true):ModelPreview.rotatable(a,MODEL[id],KIND[id],iconRes(id));android.graphics.Bitmap custom=localIcon(id);if(custom!=null&&!vehiclePreview)im.setImageBitmap(custom);add(c,im,-1,dp(94),0);}'
if old not in text:
    raise SystemExit("DonateGui product info preview anchor missing")
text = text.replace(old, new, 1)
java.write_text(text, encoding="utf-8")

# Use the RUSSIA RP emblem for the in-game server brand badge.
brand = APP / "java/com/multirium/mobile/gui/hud/ServerBrandView.java"
brand_text = brand.read_text(encoding="utf-8")
old_logo = "setLogo(R.drawable.russia_rp_logo);"
if old_logo not in brand_text:
    old_logo = "setLogo(R.drawable.lr_game_hud_overlays_server_logo);"
if old_logo not in brand_text:
    raise SystemExit("ServerBrandView logo assignment anchor missing")
brand_text = brand_text.replace(old_logo, "setLogo(R.drawable.russia_rp_logo);", 1)
brand.write_text(brand_text, encoding="utf-8")

print("Applied vehicle preview-kind fallback and installed RUSSIA RP logo in server HUD.")

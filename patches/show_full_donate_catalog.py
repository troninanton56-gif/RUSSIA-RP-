from pathlib import Path

path = Path("client-source/сурсы/app/src/main/java/com/multirium/mobile/gui/network/DonateGui.java")
text = path.read_text(encoding="utf-8")

old_cap = "private static final int CAP=1025, PAGE_SIZE=18;"
new_cap = "private static final int CAP=4097, PAGE_SIZE=18;"
if new_cap not in text:
    if text.count(old_cap) != 1:
        raise SystemExit("Donation catalog capacity anchor mismatch; no changes made")
    text = text.replace(old_cap, new_cap, 1)

# Display every item supplied by the server catalog, including entries marked
# hidden/unavailable in the catalog metadata. Purchase eligibility and prices
# remain server-authoritative; this patch does not grant items or bypass payment.
old_filter = "&&VISIBLE[i]&&"
if old_filter in text:
    text = text.replace(old_filter, "&&", 1)
elif "N[i]!=null&&(category==0" not in text:
    raise SystemExit("Donation visibility filter anchor mismatch; no changes made")

path.write_text(text, encoding="utf-8")
print("Expanded donation catalog display. Server-side purchase checks remain unchanged.")

"""Contact sheets of the pilot renders (preview, close-up, topology)."""
import os
from PIL import Image
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "renders"); ids = "A05 B04 C01 D04 E04 F03".split()
for out, pat in (("ST001_Stage04_Pilot_Overview.jpg", "ST001_{}_preview.jpg"), ("ST001_Stage04_Pilot_Closeups.jpg", "closeups/ST001_{}_closeup.jpg"),
                 ("ST001_Stage04_Pilot_Topology.jpg", "topology/ST001_{}_wire.jpg")):
    s = Image.new("RGB", (2400, 1360))
    for i, a in enumerate(ids): s.paste(Image.open(f"{R}/{pat.format(a)}"), (i % 3 * 800, i // 3 * 680))
    s.save(f"{R}/{out}", quality=90)

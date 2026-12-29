"""Optional WMS re-extraction. Input is an indexed geospatial layer, not basemap artwork."""

from routes import *
import hashlib
from PIL import Image

url = "https://bhuvan-ras2.nrsc.gov.in/cgi-bin/mapserv.exe?map=/ms4w/apps/mapfiles/disaster_hyd.map&SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1&LAYERS=low_lying_bengaluru_09092022&STYLES=&SRS=EPSG:4326&BBOX=77.43,12.82,77.79,13.15&WIDTH=1800&HEIGHT=1650&FORMAT=image/png&TRANSPARENT=TRUE"
f = Path(sys.argv[1])
im = Image.open(f)
assert im.size == (1800, 1650)
a = np.asarray(im.convert("RGBA"))
mask = (a == [255, 122, 255, 255]).all(2)
assert mask.any()
records = []
for i in Problem().index:
    s = S.iloc[i]
    x = (s.lon - 77.43) / 0.0002
    y = (13.15 - s.lat) / 0.0002
    assert 14 < x < 1786 and 14 < y < 1636
    row, col = np.mgrid[int(y) - 13 : int(y) + 14, int(x) - 13 : int(x) + 14]
    px = pd.DataFrame(
        dict(lat=13.15 - (row.ravel() + 0.5) * 0.0002, lon=77.43 + (col.ravel() + 0.5) * 0.0002)
    )
    d = distance(S.iloc[[i]], px)[0]
    pink = mask[row, col].ravel()
    records.append(
        dict(
            id=s.id,
            pink=int(sum(pink & (d <= 250))),
            pixels=int(sum(d <= 250)),
            at_stop=bool(mask[int(y), int(x)]),
        )
    )
pd.DataFrame(records).to_csv(out / "terrain.csv", index=False)
(out / "terrain_source.json").write_text(
    json.dumps(
        dict(
            url=url,
            sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
            size=im.size,
            legend="https://bhuvan-app1.nrsc.gov.in/disaster/usrtasks/flood/img/bng_fld.png",
            low_lying=[255, 122, 255, 255],
        ),
        indent=2,
    )
    + "\n"
)

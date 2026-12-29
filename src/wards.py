from routes import *
import xml.etree.ElementTree as ET, re, difflib


def norm(x):
    return re.sub("[^a-z]", "", x.lower())


def parse(f):
    return ET.parse(out / (f + ".kml")).findall(".//{*}Placemark")


def coords(v):
    return np.array([[float(x) for x in pt.split(",")[:2]] for pt in v.text.split()])


def spatial():
    lon = S.lon.to_numpy()
    lat = S.lat.to_numpy()
    assigned = np.zeros(len(S), int)
    names = {}
    for w in parse("wards_2015"):
        num = int(w.findtext("{*}name").split()[-1])
        names[num] = w.findtext('.//{*}Data[@name="Ward Name"]/{*}value')
        for poly in w.findall(".//{*}Polygon"):
            xy = coords(poly.find(".//{*}coordinates"))
            ids = np.flatnonzero(
                (lon >= min(xy[:, 0]))
                & (lon <= max(xy[:, 0]))
                & (lat >= min(xy[:, 1]))
                & (lat <= max(xy[:, 1]))
            )
            if not len(ids):
                continue
            x = lon[ids, None]
            y = lat[ids, None]
            a, b = xy[:-1].T
            c, d = xy[1:].T
            assert np.all(xy[0] == xy[-1])
            inside = (
                ((b > y) != (d > y)) & (x < (c - a) * (y - b) / np.where(d == b, 1, d - b) + a)
            ).sum(1) % 2 == 1
            assert not assigned[ids[inside]].any()
            assigned[ids[inside]] = num
    return names, assigned


g = pd.read_csv(out / "grievances.csv")
names, ward = spatial()
lookup = {norm(k): k for k in g["Ward Name"].unique()}
if __name__ == "__main__":
    print("main", [(S.name[j], ward[j], names.get(ward[j])) for j in indices])
    t = Problem()
    print("unmapped stops", sum(ward[t.index] == 0))
    print({i: k for i, k in names.items() if norm(k) not in lookup})
    print(sorted(set(lookup.values()) - {lookup.get(norm(k)) for k in names.values()}))
    print("unique", len(names), len(set(names.values())), len(lookup))

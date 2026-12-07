"""Descarrega ruas, escadas e rampas de Cacilhas e Almada centro do OpenStreetMap (Overpass API)
e grava data/osm.json. Precisa de internet:  python3 fetch_osm.py  (demora 1 a 3 minutos por causa das altitudes)
Depois reinicia o server.py: ele usa osm.json se existir (apaga o ficheiro para voltar ao exemplo).
Os atributos vêm das etiquetas do OSM: o que não estiver etiquetado aparece como 'sem obstáculos',
por isso a recolha a pé da equipa continua a ser essencial."""
import json, os, re, time, urllib.error, urllib.parse, urllib.request
from graph import haversine

# Zona coberta (sul, oeste, norte, este): Cacilhas, Ginjal, Almada Velha e Almada centro
# (Praça S. João Baptista, Câmara, Rua Cândido dos Reis, Av. D. Nuno Álvares Pereira). Cerca de 2,1 km x 2,1 km.
# Para mudar a zona basta alterar estes 4 números e voltar a correr o script.
BBOX = "38.6750,-9.1660,38.6935,-9.1420"
# Fora: lugares de estacionamento, entradas de garagem e caminhos privados (ninguém faz um percurso por lá).
FILTRO = '["service"!~"^(parking_aisle|driveway|drive-through)$"]["access"!~"^(private|no)$"]'
Q = f"""[out:json][timeout:180];
(way["highway"~"^(footway|pedestrian|steps|path|living_street|residential|service|tertiary|tertiary_link|secondary|secondary_link|primary|primary_link|unclassified|elevator)$"]{FILTRO}({BBOX}););
out body;>;out skel qt;
(node["highway"="elevator"]({BBOX});node["amenity"="ferry_terminal"]({BBOX});node["highway"="bus_stop"]["name"]({BBOX});
 node["railway"~"station|tram_stop"]({BBOX});node["public_transport"="station"]({BBOX}););out;
(nwr["shop"]["name"]({BBOX});nwr["amenity"~"^(cafe|restaurant|fast_food|bar|pharmacy|bank|atm|hospital|clinic|doctors|dentist|toilets|post_office|police|library|school|kindergarten|community_centre|place_of_worship|townhall|marketplace)$"]["name"]({BBOX});
 nwr["tourism"~"^(museum|attraction|viewpoint|hotel|hostel|guest_house|information)$"]["name"]({BBOX});nwr["leisure"~"^(park|playground|sports_centre|fitness_centre)$"]["name"]({BBOX}););out center;"""

PRIO = {"ferry": 0, "metro": 1, "comboio": 1, "autocarro": 2}

CATEGORIAS = [("saude", ("pharmacy", "hospital", "clinic", "doctors", "dentist")), ("comer", ("cafe", "restaurant", "fast_food", "bar")),
              ("servicos", ("bank", "atm", "post_office", "police", "townhall", "toilets", "library", "community_centre")),
              ("educacao", ("school", "kindergarten")), ("lazer", ("park", "playground", "sports_centre", "fitness_centre", "museum",
              "attraction", "viewpoint", "place_of_worship", "information")), ("alojamento", ("hotel", "hostel", "guest_house"))]

def categoria(t):
    v = {t.get("amenity"), t.get("leisure"), t.get("tourism")}
    for c, ks in CATEGORIAS:
        if v & set(ks):
            return c
    return "lojas" if t.get("shop") or t.get("amenity") == "marketplace" else "outro"

def tipo_de(t):
    if t.get("amenity") == "ferry_terminal": return "ferry"
    if t.get("railway") == "tram_stop" or t.get("light_rail") == "yes": return "metro"   # Metro Sul do Tejo
    if t.get("railway") in ("station", "halt"): return "comboio"
    return "autocarro"  # inclui terminais rodoviários (public_transport=station sem railway)

def largura_cm(v):
    m = re.match(r"[\d.]+", v or "")
    return round(float(m.group()) * 100) if m else None

def altitudes(nos):
    """Altitude de cada nó (Open Topo Data, modelo EU-DEM 25 m; grátis, até 100 pontos por pedido, 1 pedido/s).
    Serve para o tempo e o custo das subidas. Se falhar, o grafo funciona na mesma sem declives."""
    lista = list(nos.values())
    try:
        for i in range(0, len(lista), 100):
            bloco = lista[i:i + 100]
            locs = "|".join(f"{n['lat']:.6f},{n['lon']:.6f}" for n in bloco)
            url = "https://api.opentopodata.org/v1/eudem25m?locations=" + urllib.parse.quote(locs, safe=",|.")
            pedido = urllib.request.Request(url, headers={"User-Agent": "CacilhasSemDegraus/1.0 (projeto escolar, Instituto Piaget)"})
            for tentativa in range(4):
                try:
                    res = json.load(urllib.request.urlopen(pedido, timeout=60))["results"]
                    break
                except urllib.error.HTTPError as e:
                    if e.code != 429 or tentativa == 3: raise
                    time.sleep(5 * (tentativa + 1))   # demasiados pedidos: esperar e tentar outra vez
            if i % 1000 == 0: print(f"  altitudes: {i} de {len(lista)} pontos...")
            for n, r in zip(bloco, res):
                if r.get("elevation") is not None:
                    n["alt"] = round(r["elevation"], 1)
            time.sleep(1.1)
        print("Altitudes:", sum(1 for n in lista if "alt" in n), "de", len(lista), "nós")
    except (urllib.error.URLError, KeyError, ValueError) as e:
        print("Aviso: não foi possível obter altitudes (" + str(e) + "). O mapa funciona sem declives.")


SERVIDORES = ["https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter",
              "https://overpass.kumi.systems/api/interpreter", "https://overpass.openstreetmap.fr/api/interpreter"]


def so_ipv4():
    """Alguns computadores (e os servidores do GitHub) resolvem o nome para um endereço IPv6 sem rota e dão
    «Network is unreachable». Pedir só endereços IPv4 resolve."""
    import socket
    original = socket.getaddrinfo
    socket.getaddrinfo = lambda host, *a, **k: [r for r in original(host, *a, **k) if r[0] == socket.AF_INET] or original(host, *a, **k)


def descarregar():
    """Pede os dados ao Overpass. Se um servidor falhar (sem rede, ocupado, resposta que não é JSON), passa ao
    seguinte; se falharem todos, espera e tenta outra vez (até 3 voltas)."""
    erro = None
    for volta in range(3):
        for url in SERVIDORES:
            pedido = urllib.request.Request(url, data=urllib.parse.urlencode({"data": Q}).encode(),
                headers={"User-Agent": "CacilhasSemDegraus/1.0 (projeto escolar, Instituto Piaget)", "Accept": "application/json"})
            try:
                print(f"A descarregar do OpenStreetMap ({url.split('/')[2]}, volta {volta + 1})...")
                corpo = urllib.request.urlopen(pedido, timeout=200).read()
                try:
                    return json.loads(corpo)["elements"]
                except (ValueError, KeyError):
                    # O Overpass, quando está sobrecarregado, responde com uma página HTML ou com nada.
                    erro = "resposta que não é JSON: " + corpo[:150].decode("utf-8", "replace").replace("\n", " ")
                    print("  falhou:", erro)
            except urllib.error.URLError as e:
                # Nunca desligar a verificação do certificado: isso abre a porta a um ataque man-in-the-middle.
                if "CERTIFICATE_VERIFY_FAILED" in str(e):
                    raise SystemExit("O Python deste PC não tem os certificados instalados. Corre: pip install certifi  "
                                     "(no macOS: 'Install Certificates.command') e tenta outra vez.")
                erro = str(e); print("  falhou:", erro)
            except (OSError, TimeoutError) as e:
                erro = str(e); print("  falhou:", erro)
        if volta < 2:
            print(f"Nenhum servidor respondeu. A esperar {30 * (volta + 1)} s e a tentar outra vez...")
            time.sleep(30 * (volta + 1))
    raise SystemExit(f"Nenhum servidor do Overpass respondeu ({erro}). Espera uns minutos e tenta outra vez.")


def main():
    dados = descarregar()
    nos = {e["id"]: e for e in dados if e["type"] == "node"}
    vias = [e for e in dados if e["type"] == "way" and "highway" in e.get("tags", {}) and "center" not in e]
    uso = {}
    for v in vias:
        for n in v["nodes"]: uso[n] = uso.get(n, 0) + 1
    elev = {i for i, n in nos.items() if n.get("tags", {}).get("highway") == "elevator"}
    out_nos, troços = {}, []
    for v in vias:
        t = v.get("tags", {}); ns = v["nodes"]
        corte = [i for i, n in enumerate(ns) if i in (0, len(ns) - 1) or uso[n] > 1]
        for i, j in zip(corte, corte[1:]):
            seg = ns[i:j + 1]
            d = sum(haversine(nos[a], nos[b]) for a, b in zip(seg, seg[1:]))
            w = largura_cm(t.get("width"))
            troços.append({"a": str(seg[0]), "b": str(seg[-1]), "nome": t.get("name", t["highway"]), "d": round(d),
                "geom": [[round(nos[n]["lat"], 5), round(nos[n]["lon"], 5)] for n in seg],  # forma real da rua, para desenhar curvas no mapa
                "degraus": t["highway"] == "steps", "rampa": t.get("ramp") == "yes" or t.get("ramp:wheelchair") == "yes",
                "elevador": t["highway"] == "elevator" or any(n in elev for n in seg),
                "estreito": bool(w and w < 120), "largura": w,
                "degradado": t.get("smoothness") in ("bad", "very_bad", "horrible", "very_horrible") or t.get("surface") in ("unpaved", "dirt", "gravel")})
            for n in (seg[0], seg[-1]):
                out_nos[str(n)] = {"id": str(n), "nome": str(n), "lat": nos[n]["lat"], "lon": nos[n]["lon"]}
    altitudes(out_nos)
    pois = []  # pontos de interesse com a posição REAL; o servidor encaixa-os na rua mais próxima
    for e in nos.values():
        t = e.get("tags", {})
        transporte = (t.get("amenity") == "ferry_terminal" or t.get("highway") == "bus_stop"
                      or t.get("railway") in ("station", "halt", "tram_stop") or t.get("public_transport") == "station")
        if t.get("name") and not e["id"] in elev and transporte:
            pois.append({"id": str(e["id"]), "nome": t["name"], "lat": e["lat"], "lon": e["lon"], "tipo": tipo_de(t)})
    locais, vistos = [], set()  # lojas, cafés, farmácias, etc.: camada opcional e pesquisa
    for e in dados:
        t = e.get("tags", {})
        if not t.get("name") or not any(k in t for k in ("shop", "amenity", "tourism", "leisure")) or t.get("amenity") == "ferry_terminal":
            continue
        lat, lon = (e.get("lat"), e.get("lon")) if e["type"] == "node" else (e.get("center", {}).get("lat"), e.get("center", {}).get("lon"))
        if lat is None or (t["name"], round(lat, 4), round(lon, 4)) in vistos:
            continue
        vistos.add((t["name"], round(lat, 4), round(lon, 4)))
        locais.append({"nome": t["name"], "lat": lat, "lon": lon, "cat": categoria(t),
                       "tipo": t.get("shop") or t.get("amenity") or t.get("tourism") or t.get("leisure")})
    destino = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "osm.json")
    json.dump({"meta": {"fonte": "OpenStreetMap (Overpass)"}, "nos": list(out_nos.values()), "troços": troços, "pois": pois, "locais": locais},
              open(destino, "w", encoding="utf-8"), ensure_ascii=False)
    print(len(out_nos), "nós,", len(troços), "troços,", len(pois), "paragens,", len(locais), "locais ->", destino,
          f"({os.path.getsize(destino) / 1e6:.1f} MB)")

if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(line_buffering=True)   # as linhas aparecem pela ordem certa nos registos do GitHub
    so_ipv4()
    main()

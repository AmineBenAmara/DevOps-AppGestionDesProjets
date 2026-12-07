"""Vérifie l'interface, le proxy et un cycle CRUD sans supprimer les données métier."""
import json
from urllib.request import Request, urlopen
from uuid import uuid4

base = 'http://127.0.0.1:8282'


def api(path, method='GET', data=None):
    body = None if data is None else json.dumps(data).encode()
    request = Request(base + '/api' + path, data=body, method=method,
                      headers={'Content-Type': 'application/json'})
    with urlopen(request, timeout=15) as response:
        content = response.read()
        return json.loads(content) if content else None


with urlopen(base, timeout=15) as response:
    assert '<app-root' in response.read().decode()
print('Interface Angular : OK')
assert isinstance(api('/entreprise/all'), list)
print('Proxy Nginx et API Spring : OK')
name = 'Verification Docker ' + uuid4().hex[:10]
created = api('/entreprise/add', 'POST', {'nom': name, 'adresse': 'Test temporaire'})
identifier = created['id']
try:
    assert api(f'/entreprise/get/{identifier}')['nom'] == name
    print('Creation et lecture MySQL via API : OK')
finally:
    api(f'/entreprise/delete/{identifier}', 'DELETE')
assert all(item['id'] != identifier for item in api('/entreprise/all'))
print('Nettoyage de la seule donnee de verification : OK')

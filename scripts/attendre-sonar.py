"""Attend le traitement SonarQube et refuse le packaging si le Quality Gate échoue."""
import json
import os
from pathlib import Path
import time
import urllib.error
import urllib.parse
import urllib.request

server = os.environ['SONAR_HOST_URL'].rstrip('/')
token = os.environ['SONAR_AUTH_TOKEN']
metadata = dict(line.split('=', 1) for line in
    Path('backend/target/sonar/report-task.txt').read_text().splitlines() if '=' in line)
task_id = metadata['ceTaskId']
deadline = time.monotonic() + 600


def api(path, **params):
    url = server + '/api/' + path + '?' + urllib.parse.urlencode(params)
    request = urllib.request.Request(url, headers={'Authorization': 'Bearer ' + token})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        raise SystemExit(f'Appel SonarQube refusé : HTTP {error.code}') from None


while True:
    task = api('ce/task', id=task_id)['task']
    status = task['status']
    print('Traitement SonarQube : ' + status, flush=True)
    if status == 'SUCCESS':
        break
    if status in ('FAILED', 'CANCELED'):
        raise SystemExit('Analyse SonarQube interrompue ; packaging bloqué.')
    if time.monotonic() >= deadline:
        raise SystemExit('Délai de 10 minutes dépassé ; packaging bloqué.')
    time.sleep(5)

gate = api('qualitygates/project_status', analysisId=task['analysisId'])['projectStatus']
Path('backend/target/sonar/quality-gate.json').write_text(json.dumps(gate, indent=2))
print('Quality Gate : ' + gate['status'])
for condition in gate.get('conditions', []):
    print(f"{condition['metricKey']} : {condition['status']} ; valeur={condition.get('actualValue', 'n/a')} ; seuil={condition.get('errorThreshold', 'n/a')}")
if gate['status'] != 'OK':
    raise SystemExit('Quality Gate non validé ; packaging bloqué.')
print('Quality Gate validé ; packaging autorisé.')

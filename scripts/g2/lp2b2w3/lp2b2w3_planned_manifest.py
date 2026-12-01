"""LP2-B2.1-WP3-PREP: write the PLANNED campaign manifest docs/research/G2_LP2B2_1_evidence/w3/W3_PLANNED_MANIFEST.json from the committed readiness
(every pin re-hashed against the exec clone; any mismatch aborts). At release time the manifest is completed (release SHA, reviewed head,
instantiated driver hashes) and committed BEFORE the first MATLAB session; this planned version authorizes nothing.
usage: python -I lp2b2w3_planned_manifest.py <execRepo> <out.json>"""
import hashlib, json, os, sys
R, OUT = sys.argv[1:3]; P = lambda r: os.path.join(R, *r.split('/')); fsha = lambda r: hashlib.sha256(open(P(r), 'rb').read()).hexdigest()
RR = 'matlab/g2/lp2b2w3/G2_LP2B2_1_W3_READINESS.json'; RD = json.load(open(P(RR), encoding='utf-8'))
pins = {RD['contract']['path']: RD['contract']['sha256'], RD['acceptanceMatrix']['path']: RD['acceptanceMatrix']['sha256'], RD['campaign']['driverTemplate']['path']: RD['campaign']['driverTemplate']['sha256']}
pins.update({v['path']: v['sha256'] for v in RD['verifiers'].values()}); pins.update(RD['sourcePins'])
pins.update({RD['prep'][k]['path']: RD['prep'][k]['sha256'] for k in ('spec', 'analysis', 'callgraph')})
bad = sorted(k for k, v in pins.items() if fsha(k) != v); assert not bad, bad
arms = [{'step': i + 1, 'armKind': k, 'case': c, 'driver': f's_w3_{k.lower()}_{c}.m (template + 6 placeholders)', 'expectedAccounting': RD['campaign'].get('expectedAccounting') or
         ({'generateMeshMethodCalls': 0, 'decsg': 1, 'geometryFromEdges': 1, 'solver': 0} if k == 'CAD' else {'generateMeshMethodCalls': 1, 'decsg': 1, 'geometryFromEdges': 1, 'solver': 0})}
        for i, (k, c) in enumerate([('CAD', c) for c in RD['campaign']['order']] + [('MESH', c) for c in RD['campaign']['order']])]
man = {'schema': 'NewMetacomp.G2.LP2B2_1.W3PlannedManifest.v1', 'status': 'PLANNED_NOT_RELEASED', 'readiness': {'path': RR, 'sha256': fsha(RR), 'status': RD['status']},
       'pinsRehashed': len(pins), 'pinsChanged': bad, 'pins': dict(sorted(pins.items())), 'arms': arms,
       'gates': ['release (lp2b2w3_gates.py release) before each session', 'cad-acceptance after the four CAD arms, then independent review, then MESH release pinning it', 'mesh-gate before each MESH arm'],
       'meshBudget': RD['campaign']['meshBudget'], 'toFillAtRelease': ['release record path and SHA-256', 'reviewed head', 'instantiated driver SHA-256 per arm', 'manifest commit before the first session'],
       'outputRoot': RD['campaign']['outputRoot']}
assert not os.path.exists(OUT), OUT
json.dump(man, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1); print('PLANNED MANIFEST', len(pins), 'pins', hashlib.sha256(open(OUT, 'rb').read()).hexdigest())

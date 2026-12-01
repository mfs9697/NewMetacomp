"""LP2-B2.1-WP3-PREP: PROSPECTIVE corrected CAD-binding safeguard (replaces nothing historical; the frozen R5B supplement and its E4_HOLD stay as
recorded). Fixes the record-domain defect of the R5B s_cadBinding check by separating three record kinds explicitly:
 CAD-only record      the CAD arm: exterior output returned at the CADOnly branch -> summary with the CAD-only key domain, the cad record, the ring
                      and hole subdivision records; mesh-only fields (controls, native*, lip*, pair*, rim*, channelHalfWidth_mm, ...) are NOT defined
                      there and must be ABSENT (presence = schema violation, never compared)
 mesh record          the mesh arm: the same CAD summary fields + cad + subdivisions, AND every mesh-only field including summary.controls
 input contract       a SEPARATELY frozen JSON (W3_INPUT_CONTRACT.json): planned controls, planned summary values, parent polygon exports with
                      SHA-256, envelope definition, expected accounting; the actual mesher options are bound to THIS, never to a field that is
                      undefined in CAD-only output
Checks (all must hold; nothing is optional, nothing is relaxed relative to R5B):
 b01 schemaCad        CAD-only record: stage CAD_ONLY_READY; all 13 CAD summary fields present; no mesh-only summary field present; cad record with
                      all 14 fields; ring and hole subdivision records with all 7 binding fields
 b02 schemaMesh       mesh record: all 13 CAD fields + every mesh-only field present; controls with exactly the contract control fields; cad record
                      with all 14 fields; both subdivision records with all 7 binding fields
 b03 cad13            each of the 13 CAD summary fields equal in both records
 b04 cadRecord        the full cad records equal
 b05 subdivision      7 fields x {ring, hole} present, non-null and equal; subArcs = planned; pass true; breakpoint mismatch <= planned bound
 b06 controls         mesh summary.controls == contract plannedControls exactly (same key set, same values)
 b07 plannedSummary   planned summary values (Hedge ring / hole, seed spacing, hface, faces, hedge-edge counts) equal in BOTH records;
                      planned mesh-only values (channel half width, rim radius, rim chord) equal in the mesh record
 b08 parents          contract parent exports present with their SHA-256; the ring / hole parentOrdered of BOTH records equal the contract polygons
                      exactly (row sets); when the mesh export folder is given, its parentRing1..3 / parentHole1..3 are byte-identical to the contract
 b09 envelope         the arm envelope record (tip, centre, radii, buffers) of BOTH records equals the contract envelope exactly; controls radii and
                      buffers equal the contract
 b10 identity         both records carry the contract case, the contract parent STATE SHA-256 and matching arm kinds
 b11 accountingCad    CAD profiler record complete (every required key, rows present) and equal to the contract CAD expectation; no solver row
 b12 accountingMesh   mesh profiler record complete and equal to the contract mesh expectation (one EquationModel.generateMesh M-function row,
                      1 call, regex reconciled); no solver row
usage (CLI): python -P lp2b2w3_binding.py <contract.json> <case> <cadArm/ARM.json> <cadDriver/ARM_CALLS.json> <meshArm/ARM.json>
                                          <meshDriver/ARM_CALLS.json> <meshExportDir|-> <out.json>"""
import hashlib, json, os, sys
import numpy as np

CAD13 = ['cadEdges', 'cadVertices', 'cadFaces', 'cadPolygonSignedArea', 'faceIDs', 'hedgeEdges', 'holeEdgeIDs', 'ringEdgeIDs', 'hface', 'envelopeProbe',
         'seedsPerSegment', 'holeHedge_mm', 'ringHedge_mm']
SUB7 = ['pass', 'checks', 'subArcs', 'breakpointMismatch_mm', 'matches', 'faceAreas_mm2', 'parentOrdered']
ACC_KEYS = ['arm', 'head', 'readinessSHA256', 'exception', 'generateMeshMethodCalls', 'generateMeshMethodRows', 'generateMeshRegexTotal', 'decsg', 'geometryFromEdges',
            'solverFunctions', 'physicalSolves', 'rows']


def _lst(x):
    return x if isinstance(x, list) else ([] if x is None else [x])


def _poly(path):
    a = np.fromfile(path, dtype='<f8'); return a.reshape((-1, 2), order='F')


def _rows(a):
    return sorted(map(tuple, np.asarray(a, dtype=float).tolist()))


def _get(d, dotted):
    for p in dotted.split('.'):
        d = d.get(p) if isinstance(d, dict) else None
    return d


def cad_part(rec):
    """the exterior part of an arm record: CAD arms keep it under 'v2d', mesh arms under 'exterior'"""
    return (rec or {}).get('v2d') if 'v2d' in (rec or {}) else (rec or {}).get('exterior')


def accounting(K, exp, solverNames):
    K = K or {}; rows = _lst(K.get('rows'))
    complete = all(k in K for k in ACC_KEYS) and isinstance(K.get('rows'), (list, dict)) and len(rows) > 0 and all(
        all(f in r for f in ('FunctionName', 'FileName', 'Type', 'NumCalls')) for r in rows)
    if not complete:
        return False, 'incomplete profiler record'
    regexOK = K['generateMeshRegexTotal'] == sum(r['NumCalls'] for r in rows if 'generateMesh' in r['FunctionName'])
    solverRow = any(r['FunctionName'] in solverNames for r in rows)
    got = {k: K.get(k) for k in exp}
    ok = got == exp and regexOK and not solverRow and K.get('exception') == ''
    if exp.get('generateMeshMethodCalls') == 1:
        mrows = [r for r in rows if r.get('FunctionName') == 'EquationModel.generateMesh']
        ok = ok and len(mrows) == 1 and mrows[0].get('Type') == 'M-function' and mrows[0].get('NumCalls') == 1 and \
            str(mrows[0].get('FileName', '')).replace('\\', '/').endswith('+pde/@EquationModel/generateMesh.m') and _lst(K.get('generateMeshMethodRows')) == ['EquationModel.generateMesh']
    else:
        ok = ok and _lst(K.get('generateMeshMethodRows')) == [] and not any('generateMesh' in r['FunctionName'] or 'generateMesh' in str(r['FileName']) for r in rows)
    return bool(ok), {'got': got, 'regexReconciled': regexOK, 'solverRow': solverRow}


def bind(contract, case, cadRec, cadCalls, meshRec, meshCalls, meshExportDir=None, root=None):
    K = contract; cs = (K.get('cases') or {}).get(case); c = {}; info = {}
    if not cs or [K.get('cadSummaryFields'), K.get('subdivisionFields')] != [CAD13, SUB7]:
        return {'pass': False, 'checks': {'contract': False}, 'failed': ['contract'], 'info': {'reason': 'unknown case or contract field lists differ from the safeguard'}}
    root = root or K.get('_root', '.')
    xc = cad_part(cadRec) or {}; xm = cad_part(meshRec) or {}; sc = xc.get('summary') or {}; sm = xm.get('summary') or {}
    MO = K['meshOnlySummaryFields']; CR = K['cadRecordFields']; CF = K['controlFields']
    subOK = lambda x: all(isinstance(x.get(n), dict) and all(k in x[n] for k in SUB7) for n in ('ringSubdivision', 'holeSubdivision'))
    c['b01_schemaCad'] = bool((cadRec or {}).get('stage') == 'CAD_ONLY_READY' and xc.get('stage') == 'CAD_ONLY_READY' and all(k in sc for k in CAD13)
                              and not any(k in sc for k in MO) and isinstance(xc.get('cad'), dict) and all(k in xc['cad'] for k in CR) and subOK(xc))
    info['cadMeshOnlyFieldsPresent'] = sorted(k for k in MO if k in sc)
    c['b02_schemaMesh'] = bool(all(k in sm for k in CAD13) and all(k in sm for k in MO) and isinstance(sm.get('controls'), dict) and sorted(sm['controls']) == sorted(CF)
                               and isinstance(xm.get('cad'), dict) and all(k in xm['cad'] for k in CR) and subOK(xm))
    c['b03_cad13'] = bool(all(k in sc and k in sm and sc[k] == sm[k] for k in CAD13))
    info['cad13Differing'] = sorted(k for k in CAD13 if not (k in sc and k in sm and sc[k] == sm[k]))
    c['b04_cadRecord'] = bool(xc.get('cad') is not None and xc.get('cad') == xm.get('cad'))
    ps = K['plannedSubdivision']
    def subd(x, n, kind):
        s = x.get(n) or {}
        return all(s.get(k) is not None for k in SUB7) and s.get('pass') is True and _lst(s.get('subArcs')) == ps[kind]['subArcs'] and max(_lst(s.get('breakpointMismatch_mm')) or [9]) <= ps['breakpointMismatchMax_mm']
    c['b05_subdivision'] = bool(subOK(xc) and subOK(xm) and all((xc.get(n) or {}).get(k) == (xm.get(n) or {}).get(k) for n in ('ringSubdivision', 'holeSubdivision') for k in SUB7)
                                and subd(xc, 'ringSubdivision', 'ring') and subd(xc, 'holeSubdivision', 'hole') and subd(xm, 'ringSubdivision', 'ring') and subd(xm, 'holeSubdivision', 'hole'))
    pc = K['plannedControls']; mc = sm.get('controls') or {}
    c['b06_controls'] = bool(isinstance(sm.get('controls'), dict) and sorted(pc) == sorted(CF) and mc == pc)
    info['controlsDiffering'] = sorted(k for k in set(pc) | set(mc) if pc.get(k) != mc.get(k))
    c['b07_plannedSummary'] = bool(all(_get(sc, k) == v and _get(sm, k) == v for k, v in K['plannedSummary'].items()) and all(_get(sm, k) == v for k, v in K['plannedMeshSummary'].items()))
    pp = cs['parentPolygons']; okP = True; pol = {}
    for k, e in sorted(pp.items()):
        p = os.path.join(root, *e['path'].split('/')); okP &= os.path.isfile(p) and hashlib.sha256(open(p, 'rb').read()).hexdigest() == e['sha256']
        if os.path.isfile(p):
            pol[k] = _poly(p)
    if okP:
        for x in (xc, xm):
            for kind, n in (('ring', 'ringSubdivision'), ('hole', 'holeSubdivision')):
                po = _lst((x.get(n) or {}).get('parentOrdered'))
                okP &= len(po) == 3 and all(_rows(po[i]) == _rows(pol[f'{kind}{i + 1}']) for i in range(3))
        if meshExportDir:
            for i in (1, 2, 3):
                for kind, nm in (('ring', 'parentRing'), ('hole', 'parentHole')):
                    q = os.path.join(meshExportDir, f'{nm}{i}.f64'); src = os.path.join(root, *pp[f'{kind}{i}']['path'].split('/'))
                    okP &= os.path.isfile(q) and open(q, 'rb').read() == open(src, 'rb').read()
    c['b08_parents'] = bool(okP)
    env = cs['envelope']
    c['b09_envelope'] = bool((cadRec or {}).get('envelope') == env and (meshRec or {}).get('envelope') == env and mc.get('envelopeRadii_mm') == [env['r1_mm'], env['r2_mm']]
                             and mc.get('envelopeBuffer_mm') == env['buffers_mm'])
    c['b10_identity'] = bool((cadRec or {}).get('caseId') == case and (meshRec or {}).get('caseId') == case and str((cadRec or {}).get('stateSHA256', '')).lower() == cs['stateSHA256']
                             and str((meshRec or {}).get('stateSHA256', '')).lower() == cs['stateSHA256'] and (cadRec or {}).get('armKind') == 'CAD' and (meshRec or {}).get('armKind') == 'MESH')
    ea = K['expectedAccounting']; sn = set(K['solverFunctions'])
    c['b11_accountingCad'], info['accountingCad'] = accounting(cadCalls, ea['cad'], sn)
    c['b12_accountingMesh'], info['accountingMesh'] = accounting(meshCalls, ea['mesh'], sn)
    return {'pass': all(c.values()), 'checks': c, 'failed': [k for k, v in c.items() if not v], 'info': info}


def cad_only(contract, case, cadRec, cadCalls, root=None):
    """the CAD-arm part of the safeguard, evaluated right after the CAD arm (before any mesh exists): b01 schema, planned summary values that
    are DEFINED in the CAD-only domain, b05 subdivision (CAD record only), b08 parents (CAD record), b09 envelope (CAD record), b10 identity,
    b11 accounting. Mesh-only fields are never compared here."""
    K = contract; cs = (K.get('cases') or {}).get(case)
    if not cs:
        return {'pass': False, 'checks': {'contract': False}, 'failed': ['contract']}
    root = root or K.get('_root', '.'); xc = cad_part(cadRec) or {}; sc = xc.get('summary') or {}; c = {}
    c['b01_schemaCad'] = bool((cadRec or {}).get('stage') == 'CAD_ONLY_READY' and xc.get('stage') == 'CAD_ONLY_READY' and all(k in sc for k in CAD13)
                              and not any(k in sc for k in K['meshOnlySummaryFields']) and isinstance(xc.get('cad'), dict) and all(k in xc['cad'] for k in K['cadRecordFields'])
                              and all(isinstance(xc.get(n), dict) and all(k in xc[n] for k in SUB7) for n in ('ringSubdivision', 'holeSubdivision')))
    c['b07_plannedSummaryCad'] = bool(all(_get(sc, k) == v for k, v in K['plannedSummary'].items()))
    ps = K['plannedSubdivision']
    c['b05_subdivisionCad'] = bool(all((xc.get(n) or {}).get(k) is not None for n in ('ringSubdivision', 'holeSubdivision') for k in SUB7) and all(
        (xc.get(n) or {}).get('pass') is True and _lst((xc.get(n) or {}).get('subArcs')) == ps[kind]['subArcs'] and max(_lst((xc.get(n) or {}).get('breakpointMismatch_mm')) or [9]) <= ps['breakpointMismatchMax_mm']
        for kind, n in (('ring', 'ringSubdivision'), ('hole', 'holeSubdivision'))))
    okP = True
    for k, e in cs['parentPolygons'].items():
        p = os.path.join(root, *e['path'].split('/')); okP &= os.path.isfile(p) and hashlib.sha256(open(p, 'rb').read()).hexdigest() == e['sha256']
    if okP:
        for kind, n in (('ring', 'ringSubdivision'), ('hole', 'holeSubdivision')):
            po = _lst((xc.get(n) or {}).get('parentOrdered'))
            okP &= len(po) == 3 and all(_rows(po[i]) == _rows(_poly(os.path.join(root, *cs['parentPolygons'][f'{kind}{i + 1}']['path'].split('/')))) for i in range(3))
    c['b08_parentsCad'] = bool(okP)
    c['b09_envelopeCad'] = bool((cadRec or {}).get('envelope') == cs['envelope'])
    c['b10_identityCad'] = bool((cadRec or {}).get('caseId') == case and str((cadRec or {}).get('stateSHA256', '')).lower() == cs['stateSHA256'] and (cadRec or {}).get('armKind') == 'CAD')
    c['b11_accountingCad'], acc = accounting(cadCalls, K['expectedAccounting']['cad'], set(K['solverFunctions']))
    return {'pass': all(c.values()), 'checks': c, 'failed': [k for k, v in c.items() if not v], 'info': {'accountingCad': acc}}


if __name__ == '__main__':
    CJ, CASE, CA, CK, MA, MK, MX, OUT = sys.argv[1:9]
    J = lambda p: json.load(open(p, encoding='utf-8')) if os.path.isfile(p) else None
    K = J(CJ); K['_root'] = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(CJ)))))
    r = bind(K, CASE, J(CA), J(CK), J(MA), J(MK), None if MX == '-' else MX, K['_root'])
    r.update({'schema': 'NewMetacomp.G2.LP2B2_1.W3CadBinding.v1', 'case': CASE, 'contractSHA256': hashlib.sha256(open(CJ, 'rb').read()).hexdigest(),
              'verdict': 'BINDING_PASS' if r['pass'] else 'BINDING_HOLD'})
    json.dump(r, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=str)
    print('W3 BINDING', CASE, r['verdict'], r['failed'])

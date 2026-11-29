"""Build a verifier-format export of the accepted S11 soft1 arrays (copies of the protected R3A export files) for the supplement self-test.
usage: python -I prep_s11_export.py <execRepo> <outDir>"""
import json, os, shutil, sys
R, O = sys.argv[1:3]
REF = os.path.join(R, 'outputs', 'g2_lp2b2_1_v2', 'interface_audit_v2c'); IDX = json.load(open(os.path.join(REF, 'INTERFACE_EXPORT_INDEX.json'), encoding='utf-8'))
RD = json.load(open(os.path.join(R, 'matlab', 'g2', 'lp2b2v2c', 'G2_LP2B2_1_V2C_E3_READINESS.json'), encoding='utf-8'))
fs = {x['file'][:-4]: x for x in IDX['S11_soft1']['files']}; os.makedirs(O); IX = []
for n, s in (('X6', 'X6'), ('T6', 'T6'), ('owner', 'annulusOf'), ('parentRing1', 'stateRing1'), ('parentRing2', 'stateRing2'), ('parentRing3', 'stateRing3')):
    shutil.copyfile(os.path.join(REF, 'S11_soft1', fs[s]['file']), os.path.join(O, n + '.f64')); IX.append({'file': n + '.f64', 'shape': fs[s]['shape'], 'class': 'double'})
json.dump(IX, open(os.path.join(O, 'RAW_INDEX.json'), 'w')); json.dump({'state': RD['fixture']['state']['path'], 'stateSHA256': RD['fixture']['state']['sha256']}, open(os.path.join(O, 'PARENT_PINS.json'), 'w'))
print('export', O)

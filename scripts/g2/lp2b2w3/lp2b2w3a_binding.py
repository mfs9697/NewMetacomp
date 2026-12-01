"""LP2-B2.1-WP3 amendment W3A (review 6128611424, corrections 2 and 3): the corrected CAD-binding safeguard lp2b2w3_binding.py UNCHANGED
(imported) plus:
 b13 dlExact      the FULL decomposed geometry dl of the MESH arm (exterior.dl, now kept by g2_lp2b2w3a_pilot) equals the dl of the reviewed CAD
                  arm (v2d.dl) EXACTLY: same 10 x N shape, same column order, bitwise-equal float64 values (preregistered representation: exact;
                  a column-sorted canonical comparison is reported as information only and never replaces the exact criterion); when both
                  export folders are given, their dl.f64 files are byte-identical and equal to the records
 b14 arraysHash   the mesh arm arraysFileSHA256 is a 64-hex string and equals the SHA-256 of an EXISTING ARM_ARRAYS.mat (None never equals None)
 c12 dlCad        (CAD-only) the CAD record carries a 10 x N dl and its export dl.f64 equals it exactly
usage: imported by lp2b2w3a_accept.py and the W3A self-test"""
import os
import numpy as np
import lp2b2w3_binding as B
from lp2b2w3a_common import fsha, is64


def _dl(rec):
    x = (B.cad_part(rec) or {}).get('dl')
    try:
        a = np.asarray(x, dtype='<f8'); a = a if a.ndim == 2 and a.shape[0] == 10 else (a.T if a.ndim == 2 and a.shape[1] == 10 else None)
        return a
    except Exception:
        return None


def _dlexport(d):
    p = os.path.join(d, 'dl.f64') if d else None
    try:
        return np.fromfile(p, dtype='<f8').reshape((10, -1), order='F') if p and os.path.isfile(p) else None
    except Exception:
        return None


def cad_only2(contract, case, cadRec, cadCalls, cadExportDir, root=None):
    r = B.cad_only(contract, case, cadRec, cadCalls, root); a = _dl(cadRec); e = _dlexport(cadExportDir)
    r['checks']['c12_dlCad'] = bool(a is not None and a.shape[1] > 0 and e is not None and e.shape == a.shape and np.array_equal(e, a))
    r['failed'] = [k for k, v in r['checks'].items() if not v]; r['pass'] = not r['failed']; return r


def bind2(contract, case, cadRec, cadCalls, meshRec, meshCalls, meshExportDir, cadExportDir, meshArmDir, root=None):
    r = B.bind(contract, case, cadRec, cadCalls, meshRec, meshCalls, meshExportDir, root)
    a, m = _dl(cadRec), _dl(meshRec); ec, em = _dlexport(cadExportDir), _dlexport(meshExportDir)
    exact = a is not None and m is not None and a.shape == m.shape and np.array_equal(a, m)
    files = ec is not None and em is not None and fsha(os.path.join(cadExportDir, 'dl.f64')) == fsha(os.path.join(meshExportDir, 'dl.f64')) and np.array_equal(ec, a) and np.array_equal(em, m)
    canon = None
    if a is not None and m is not None and a.shape == m.shape:
        canon = bool(np.array_equal(a[:, np.lexsort(a[::-1])], m[:, np.lexsort(m[::-1])]))
    r['checks']['b13_dlExact'] = bool(exact and files)
    h = (meshRec or {}).get('arraysFileSHA256'); f = fsha(os.path.join(meshArmDir, 'ARM_ARRAYS.mat')) if meshArmDir else None
    r['checks']['b14_arraysHash'] = bool(is64(h) and f is not None and f == h)
    r.setdefault('info', {})['dlCanonicalEqual_informative'] = canon
    r['failed'] = [k for k, v in r['checks'].items() if not v]; r['pass'] = not r['failed']; return r

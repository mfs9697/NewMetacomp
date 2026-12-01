"""LP2-B2.1-WP2-R2: instantiate the four candidate drivers from the PINNED retry template (v2b readiness pilot.retryDriverTemplate.sourceSHA256)
by the three placeholder substitutions only (__HEAD__, __RSHA__, __CASE__), and the four profiler-detail wrappers. A wrapper runs the
UNCHANGED driver with run() and afterwards reads the still-available profiler table of that same session: per-row FunctionName, FileName, Type,
NumCalls for generateMesh / decsg / geometryFromEdges / exterior / join / block / vendor / solver rows, the generateMesh METHOD call count
(+pde/@EquationModel/generateMesh.m, non-nested, non-sub rows) and the MATLAB peak working set. Never overwrites.
usage: python -I make_drivers.py <readiness.json>"""
import hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); V2B = os.path.join(os.path.dirname(HERE), 'v2b')
RD = json.load(open(sys.argv[1], encoding='utf-8'))
HEAD = 'd22b0ec7eced1fb9fdd6697de8c50baafa268694'; RSHA = hashlib.sha256(open(sys.argv[1], 'rb').read()).hexdigest()
assert RSHA == '8187614a69a35eab6dcdcc4ebd9d982ca5addf82720e5da517ae40525d079ef1'
tb = open(os.path.join(V2B, 's_pilot_v2b_template.m'), 'rb').read()
assert hashlib.sha256(tb).hexdigest() == RD['pilot']['retryDriverTemplate']['sourceSHA256'], 'template differs from the readiness pin'
t = tb.decode('utf-8')
WR = r"""% LP2-B2.1-WP2-R2 profiler-detail wrapper for candidate __CASE__: runs the UNCHANGED pinned driver s_pilot___CASE__.m, then reads the
% profiler table of the same session (no further computation, no mesh, no solve) and writes <outRoot>/__CASE___driver/PROFILE_DETAIL.json.
here=fileparts(mfilename('fullpath'));if isempty(here),here=pwd;end
run(fullfile('__DIR__','s_pilot___CASE__.m'));
try
 p=profile('info');T=p.FunctionTable;fnm={T.FunctionName};ffl={T.FileName};fty={T.Type};nc=[T.NumCalls];
 pat='generateMesh|(^|\W)decsg$|geometryFromEdges|exterior_mesh$|_join$|^g2_kinked_regular_block$|main_m1i_increment_ring_geometry_only|^g2_m4b_sif_partial$|^g2_t6_elasticity|^g2_sif_|^g2_lp1_admit_state$|^g2_material_sif_on_mesh$|^g2_trajectory_sif_on_mesh$';
 sel=find(~cellfun(@isempty,regexp(fnm,pat,'once')));
 rows=struct('FunctionName',fnm(sel),'FileName',ffl(sel),'Type',fty(sel),'NumCalls',num2cell(nc(sel)));
 isM=~cellfun(@isempty,regexp(ffl,'[\\/]\+pde[\\/]@EquationModel[\\/]generateMesh\.m$','once'))&cellfun(@isempty,regexpi(fty,'sub|nested','once'));
 rx=~cellfun(@isempty,regexp(fnm,'generateMesh','once'));
 pk=System.Diagnostics.Process.GetCurrentProcess();pk.Refresh();
 Q=struct('caseId','__CASE__','rows',rows,'generateMeshMethodRows',{fnm(isM)},'generateMeshMethodCalls',sum(nc(isM)),'generateMeshRegexTotal',sum(nc(rx)), ...
  'peakWorkingSet_GiB',double(pk.PeakWorkingSet64)/2^30,'workingSetAtEnd_GiB',double(pk.WorkingSet64)/2^30);
 dd=fullfile('<repo>','outputs','g2_lp2b2_1_v2','pilot_v2b','__CASE___driver');
 assert(isfolder(dd),'WRAP:NoDriverFolder','Driver folder missing.');assert(~isfile(fullfile(dd,'PROFILE_DETAIL.json')),'WRAP:Exists','Detail exists.');
 fid=fopen(fullfile(dd,'PROFILE_DETAIL.json'),'w');fwrite(fid,jsonencode(Q,'PrettyPrint',true),'char');fclose(fid);
 fprintf('PROFILE_DETAIL __CASE__ generateMeshMethodCalls=%d regexTotal=%d rows=%d peakWS=%.2f GiB\n',Q.generateMeshMethodCalls,Q.generateMeshRegexTotal,numel(rows),Q.peakWorkingSet_GiB);
catch ME
 fprintf(2,'PROFILE_DETAIL_ERROR %s: %s\n',ME.identifier,ME.message);
end
"""
out = {}
for c in ['H', 'stiff13', 'soft2', 'soft1']:
    d = t
    for a, b in (('__HEAD__', HEAD), ('__RSHA__', RSHA), ('__CASE__', c)):
        n = d.count(a); assert n >= 1, (a, n); d = d.replace(a, b)
    assert '__' + 'HEAD' not in d and '__RSHA__' not in d and '__CASE__' not in d
    p = os.path.join(HERE, f's_pilot_{c}.m'); assert not os.path.exists(p), p
    open(p, 'w', encoding='utf-8', newline='\n').write(d)
    w = WR.replace('__CASE__', c).replace('__DIR__', HERE)
    q = os.path.join(HERE, f's_run_pilot_{c}.m'); assert not os.path.exists(q), q
    open(q, 'w', encoding='utf-8', newline='\n').write(w)
    out[c] = {'driver': hashlib.sha256(d.encode()).hexdigest(), 'wrapper': hashlib.sha256(w.encode()).hexdigest()}
json.dump({'template': hashlib.sha256(tb).hexdigest(), 'head': HEAD, 'readiness': RSHA, 'files': out}, open(os.path.join(HERE, 'DRIVERS.json'), 'x', encoding='utf-8', newline='\n'), indent=1)
print(json.dumps(out, indent=1))

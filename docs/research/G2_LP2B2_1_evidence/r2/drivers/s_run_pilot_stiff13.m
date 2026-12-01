% LP2-B2.1-WP2-R2 profiler-detail wrapper for candidate stiff13: runs the UNCHANGED pinned driver s_pilot_stiff13.m, then reads the
% profiler table of the same session (no further computation, no mesh, no solve) and writes <outRoot>/stiff13_driver/PROFILE_DETAIL.json.
here=fileparts(mfilename('fullpath'));if isempty(here),here=pwd;end
run(fullfile('<scratch>\lp2b2\r2','s_pilot_stiff13.m'));
try
 p=profile('info');T=p.FunctionTable;fnm={T.FunctionName};ffl={T.FileName};fty={T.Type};nc=[T.NumCalls];
 pat='generateMesh|(^|\W)decsg$|geometryFromEdges|exterior_mesh$|_join$|^g2_kinked_regular_block$|main_m1i_increment_ring_geometry_only|^g2_m4b_sif_partial$|^g2_t6_elasticity|^g2_sif_|^g2_lp1_admit_state$|^g2_material_sif_on_mesh$|^g2_trajectory_sif_on_mesh$';
 sel=find(~cellfun(@isempty,regexp(fnm,pat,'once')));
 rows=struct('FunctionName',fnm(sel),'FileName',ffl(sel),'Type',fty(sel),'NumCalls',num2cell(nc(sel)));
 isM=~cellfun(@isempty,regexp(ffl,'[\\/]\+pde[\\/]@EquationModel[\\/]generateMesh\.m$','once'))&cellfun(@isempty,regexpi(fty,'sub|nested','once'));
 rx=~cellfun(@isempty,regexp(fnm,'generateMesh','once'));
 pk=System.Diagnostics.Process.GetCurrentProcess();pk.Refresh();
 Q=struct('caseId','stiff13','rows',rows,'generateMeshMethodRows',{fnm(isM)},'generateMeshMethodCalls',sum(nc(isM)),'generateMeshRegexTotal',sum(nc(rx)), ...
  'peakWorkingSet_GiB',double(pk.PeakWorkingSet64)/2^30,'workingSetAtEnd_GiB',double(pk.WorkingSet64)/2^30);
 dd=fullfile('<repo>','outputs','g2_lp2b2_1_v2','pilot_v2b','stiff13_driver');
 assert(isfolder(dd),'WRAP:NoDriverFolder','Driver folder missing.');assert(~isfile(fullfile(dd,'PROFILE_DETAIL.json')),'WRAP:Exists','Detail exists.');
 fid=fopen(fullfile(dd,'PROFILE_DETAIL.json'),'w');fwrite(fid,jsonencode(Q,'PrettyPrint',true),'char');fclose(fid);
 fprintf('PROFILE_DETAIL stiff13 generateMeshMethodCalls=%d regexTotal=%d rows=%d peakWS=%.2f GiB\n',Q.generateMeshMethodCalls,Q.generateMeshRegexTotal,numel(rows),Q.peakWorkingSet_GiB);
catch ME
 fprintf(2,'PROFILE_DETAIL_ERROR %s: %s\n',ME.identifier,ME.message);
end
